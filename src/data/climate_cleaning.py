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

LOG = []               # data problems found while loading, saved to climate_quality_log.csv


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

    # The 5-year files must not overlap. An exact repeat of a day is dropped and logged;
    # the same district-day with two different values stops the run.
    keys = ["district", "date"]
    repeated = data.duplicated(keys, keep=False)
    conflicting = data[repeated].drop_duplicates().duplicated(keys).sum()
    assert conflicting == 0, f"{prefix}: {conflicting} district-days with conflicting values"
    LOG.append({"source": prefix, "check": "duplicate district-days dropped",
                "count": int(data.duplicated(keys).sum())})
    return data.drop_duplicates(keys)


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

    # Basic sanity checks: rain cannot be negative, Tmin cannot exceed Tmax, and
    # temperatures must be plausible for Rwanda. Bad values become missing, never 0.
    bad_rain = daily["rain_mm"] < 0
    bad_temp = ((daily["tmin_c"] > daily["tmax_c"]) | ~daily["tmax_c"].between(0, 45)
                | ~daily["tmin_c"].between(-5, 35))
    bad_temp &= daily[["tmax_c", "tmin_c"]].notna().all(axis=1)
    daily.loc[bad_rain, "rain_mm"] = pd.NA
    daily.loc[bad_temp, ["tmax_c", "tmin_c", "tavg_c"]] = pd.NA
    LOG.extend([
        {"source": "chirps", "check": "negative rain set to missing", "count": int(bad_rain.sum())},
        {"source": "era5land", "check": "impossible temperature set to missing", "count": int(bad_temp.sum())},
        {"source": "chirps", "check": "missing rain days", "count": int(daily["rain_mm"].isna().sum())},
        {"source": "era5land", "check": "missing temperature days", "count": int(daily["tmax_c"].isna().sum())},
    ])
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
    """Longest run of consecutive days with less than RAINY_DAY_MM of rain.
    A missing day is not treated as dry: if any day is missing the result is missing."""
    if rain.isna().any():
        return float("nan")
    dry = rain < RAINY_DAY_MM
    runs = dry.groupby((~dry).cumsum()).sum()
    return int(runs.max()) if len(runs) else 0


def seasonal_summary(daily):
    groups = daily.groupby(["district", "year", "season"])
    seasonal = groups.agg(
        n_days=("date", "count"),
        n_rain_days_observed=("rain_mm", "count"),
        n_temp_days_observed=("tmax_c", "count"),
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

    # Season A 2011 only has Jan-Feb data (no Sep-Dec 2010), and Season A 2026 only has
    # Sep-Dec 2025, so seasons that are not complete are dropped. A full Season A has 181
    # or 182 days (leap February) and a full Season B has 122 days. Every day must also have
    # an observed value: a missing rain day is never counted as a dry day or as 0 mm.
    expected = seasonal["season"].map({"A": 181, "B": 122})
    seasonal["complete"] = ((seasonal["n_days"] >= expected)
                            & (seasonal["n_rain_days_observed"] == seasonal["n_days"])
                            & (seasonal["n_temp_days_observed"] == seasonal["n_days"]))
    seasonal.round(2).to_csv(OUTPUT_DIR / "climate_season_completeness.csv",
                             columns=["district", "year", "season", "n_days", "n_rain_days_observed",
                                      "n_temp_days_observed", "complete"], index=False)
    complete = seasonal[seasonal["complete"]]
    return (complete.drop(columns=["n_days", "n_rain_days_observed", "n_temp_days_observed", "complete"])
            .round(2).reset_index(drop=True))


# =============================================================================
# 5. MERGE WITH THE SAS AGRICULTURAL DATA
# =============================================================================

def merge_with_sas(seasonal):
    assert SAS_FILE.exists(), "Run Stage 2 first: python -m src.data.sas_cleaning"
    sas = pd.read_csv(SAS_FILE)

    unmatched = set(sas["district"]) - set(seasonal["district"])
    assert not unmatched, f"District names not in climate data: {unmatched}"

    final = sas.merge(seasonal, on=["district", "year", "season"], how="left",
                      validate="one_to_one", indicator=True)
    no_climate = final[final["_merge"] == "left_only"]
    LOG.append({"source": "merge", "check": "SAS rows without a complete climate season",
                "count": len(no_climate)})
    assert no_climate.empty, f"SAS rows without climate:\n{no_climate[['district', 'year', 'season']]}"
    final = final.drop(columns="_merge")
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
        "climate_quality_log.csv": pd.DataFrame(LOG),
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
