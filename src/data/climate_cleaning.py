"""
Stage 3: Clean the climate data and merge it with the SAS agricultural data.

Reads the daily CHIRPS rainfall and ERA5-Land temperature CSVs (2011-2025, 30
districts), turns them into one row per district, year and season (A and B),
and joins them to the clean SAS table from Stage 2.

Season definitions (NISR Seasonal Agricultural Survey):
    Season A of year Y = September (Y-1) to February (Y)
    Season B of year Y = March (Y) to June (Y)

Run from the project root (after Stage 2):
    python -m src.data.climate_cleaning
"""

from pathlib import Path
import pandas as pd


# =============================================================================
# 1. FILE PATHS AND SETTINGS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "climate"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
SAS_FILE = OUTPUT_DIR / "rwanda_sas_agricultural_clean.csv"

PERIODS = ["2011_2015", "2016_2020", "2021_2025"]

RAINY_DAY_MM = 1.0     # a day with at least 1 mm of rain counts as a rainy day
HOT_DAY_C = 30.0       # a day with Tmax above 30 °C counts as a hot day
KELVIN = 273.15


# =============================================================================
# 2. LOAD AND CLEAN THE DAILY FILES
# =============================================================================

def load_source(prefix):
    """Stack the three 5-year files of one source into one table."""
    files = [RAW_DIR / f"{prefix}_{period}.csv" for period in PERIODS]
    for file in files:
        assert file.exists(), f"Missing climate file: {file.name}"
    data = pd.concat([pd.read_csv(file) for file in files], ignore_index=True)
    data["district"] = data["district"].str.strip()
    data["date"] = pd.to_datetime(data["date"])
    return data.drop_duplicates(["district", "date"])


def load_daily():
    rain = load_source("chirps")
    temp = load_source("era5land")

    # ERA5-Land columns are named "_c" but the values are in Kelvin (~297).
    temp = temp.rename(columns={"tmax_c": "tmax_k", "tmin_c": "tmin_k"})
    temp["tmax_c"] = temp["tmax_k"] - KELVIN
    temp["tmin_c"] = temp["tmin_k"] - KELVIN
    temp["tavg_c"] = (temp["tmax_c"] + temp["tmin_c"]) / 2
    temp = temp.drop(columns=["tmax_k", "tmin_k"])

    daily = rain.merge(temp, on=["district", "date"], how="outer", validate="one_to_one")

    # Basic sanity checks: rain cannot be negative, Tmin cannot exceed Tmax.
    daily.loc[daily["rain_mm"] < 0, "rain_mm"] = pd.NA
    bad_temp = daily["tmin_c"] > daily["tmax_c"]
    daily.loc[bad_temp, ["tmax_c", "tmin_c", "tavg_c"]] = pd.NA
    return daily.sort_values(["district", "date"]).reset_index(drop=True)


# =============================================================================
# 3. ASSIGN EACH DAY TO A SEASON
# =============================================================================

def add_season(daily):
    """Label each day with its SAS season and season year. July and August
    fall between seasons and are dropped."""
    month = daily["date"].dt.month
    year = daily["date"].dt.year

    daily["season"] = pd.NA
    daily.loc[month.isin([9, 10, 11, 12]), "season"] = "A"
    daily.loc[month.isin([1, 2]), "season"] = "A"
    daily.loc[month.isin([3, 4, 5, 6]), "season"] = "B"

    # Sep-Dec belongs to the next year's Season A.
    daily["year"] = year + month.isin([9, 10, 11, 12]).astype(int)
    return daily.dropna(subset=["season"])


# =============================================================================
# 4. SUMMARISE EACH SEASON
# =============================================================================

def longest_dry_spell(rain):
    """Longest run of consecutive days with less than RAINY_DAY_MM of rain."""
    dry = rain < RAINY_DAY_MM
    runs = dry.groupby((~dry).cumsum()).sum()
    return int(runs.max()) if len(runs) else 0


def seasonal_summary(daily):
    groups = daily.groupby(["district", "year", "season"])
    seasonal = groups.agg(
        n_days=("date", "count"),
        rain_total_mm=("rain_mm", "sum"),
        rainy_days=("rain_mm", lambda r: (r >= RAINY_DAY_MM).sum()),
        rain_max_day_mm=("rain_mm", "max"),
        tmax_mean_c=("tmax_c", "mean"),
        tmin_mean_c=("tmin_c", "mean"),
        tavg_mean_c=("tavg_c", "mean"),
        hot_days=("tmax_c", lambda t: (t > HOT_DAY_C).sum()),
    )
    seasonal["max_dry_spell_days"] = groups["rain_mm"].apply(longest_dry_spell)
    seasonal = seasonal.reset_index()

    # Season A 2011 only has Jan-Feb data (no Sep-Dec 2010), so drop seasons
    # that are not complete. A full season is about 120-181 days.
    expected = {"A": 181, "B": 122}
    complete = seasonal["n_days"] >= seasonal["season"].map(expected) - 1
    return seasonal[complete].drop(columns="n_days").round(2).reset_index(drop=True)


# =============================================================================
# 5. MERGE WITH THE SAS AGRICULTURAL DATA
# =============================================================================

def merge_with_sas(seasonal):
    assert SAS_FILE.exists(), "Run Stage 2 first: python -m src.data.sas_cleaning"
    sas = pd.read_csv(SAS_FILE)

    unmatched = set(sas["district"]) - set(seasonal["district"])
    assert not unmatched, f"District names not in climate data: {unmatched}"

    final = sas.merge(seasonal, on=["district", "year", "season"], how="left",
                      validate="one_to_one")
    return final.sort_values(["year", "season", "district"]).reset_index(drop=True)


# =============================================================================
# 6. RUN THE WHOLE PIPELINE
# =============================================================================

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    daily = load_daily()
    seasonal = seasonal_summary(add_season(daily.copy()))
    final = merge_with_sas(seasonal)

    outputs = {
        "climate_daily_clean.csv": daily,
        "climate_seasonal_clean.csv": seasonal,
        "rwanda_maize_climate_final.csv": final,
    }
    for file_name, table in outputs.items():
        table.to_csv(OUTPUT_DIR / file_name, index=False)
        print(f"Saved {file_name} ({len(table)} rows)")

    print("\nFinal dataset:", final.shape)
    print("Years:", sorted(final["year"].unique().tolist()))
    print("Districts:", final["district"].nunique())
    print("\nMissing values per column:\n", final.isna().sum())
    return final


if __name__ == "__main__":
    main()
