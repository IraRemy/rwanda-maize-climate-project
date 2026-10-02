"""
Stage 4: Clean the master dataset and build features for modelling.

Reads the master dataset from Stage 3 (one row per district, year and season) and
the daily climate data, then:
    1. fixes data problems found in the exploratory analysis
       (missing values, weak hot_days, overlapping climate columns, outliers)
    2. adds new features that should help predict maize yield

Results:
    data/processed/rwanda_maize_model_ready.csv   only the columns used by the model
    data/processed/rwanda_maize_features_full.csv every cleaned column and feature

Run from the project root (after Stages 2 and 3):
    python -m src.features.build_features
"""

from pathlib import Path
import numpy as np
import pandas as pd

from src.data.climate_cleaning import add_season, longest_dry_spell, RAINY_DAY_MM


# =============================================================================
# 1. FILE PATHS AND SETTINGS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MASTER_FILE = PROCESSED_DIR / "rwanda_maize_climate_final.csv"
DAILY_FILE = PROCESSED_DIR / "climate_daily_clean.csv"
SEASONAL_FILE = PROCESSED_DIR / "climate_seasonal_clean.csv"
OUTPUT_FILE = PROCESSED_DIR / "rwanda_maize_model_ready.csv"
FULL_FILE = PROCESSED_DIR / "rwanda_maize_features_full.csv"

KEYS = ["district", "year", "season"]
FIRST_YEAR = 2018          # first year of the master dataset

# Months of each growth stage. This is a simplification: maize needs about
# 4-5 months, so the stages are placed on the SAS season calendar.
#   Season A = Sep-Feb, Season B = Mar-Jun
GROWTH_STAGES = {
    "A": {"planting": [9], "vegetative": [10, 11], "flowering": [12, 1], "filling": [2]},
    "B": {"planting": [3], "vegetative": [4], "flowering": [5], "filling": [6]},
}

# Climate variables for which we compute "anomalies"
ANOMALY_VARIABLES = ["rain_total_mm", "rainy_days", "tmax_mean_c", "max_dry_spell_days"]

# Columns kept for the model: identifiers, the target, and the features chosen
# because each one adds information the others do not.
ID_COLUMNS = ["district", "year", "season"]
TARGET = "maize_yield_kg_ha"
FEATURES = [
    "log_harvested_area",
    "is_season_B",
    "year_trend",
    "yield_last_year",
    "organic_fertilizer_pct_farmers",
    "inorganic_fertilizer_pct_farmers",
    "irrigation_pct_farmers",
    "rainy_days",
    "max_dry_spell_days",
    "tmax_mean_c",
    "rain_flowering_mm",
    "dry_spell_flowering_days",
    "tmax_flowering_c",
]

OUTLIER_Z = 2.5            # |z-score| above this (inside the district) is flagged


# =============================================================================
# 2. CLEANING
# =============================================================================

def fill_missing_practices(data):
    """Fill missing farming-practice values with the district's own average.

    There are only 7 missing values (all in 2019). Dropping those rows would lose
    data, so we fill them and keep a flag column so the model (and we) know
    which values were filled."""
    columns = ["organic_fertilizer_pct_farmers", "inorganic_fertilizer_pct_farmers",
               "irrigation_pct_farmers"]
    for column in columns:
        data[column + "_was_missing"] = data[column].isna().astype(int)
        district_mean = data.groupby("district")[column].transform("mean")
        data[column] = data[column].fillna(district_mean)
    return data


def flag_survey_difference(data):
    """In 2018 the survey reported % of PLOTS, not % of FARMERS (see sas_cleaning.py),
    so the fertilizer and irrigation numbers for 2018 are not exactly comparable."""
    data["practices_measured_on_plots"] = (data["year"] == 2018).astype(int)
    return data


def flag_yield_outliers(data):
    """Mark yields that are very far from the district's own average.
    We only FLAG them (not delete them) because they may be real."""
    grouped = data.groupby("district")["maize_yield_kg_ha"]
    z_score = (data["maize_yield_kg_ha"] - grouped.transform("mean")) / grouped.transform("std")
    data["yield_outlier_flag"] = (z_score.abs() > OUTLIER_Z).astype(int)
    return data


def drop_overlapping_columns(data):
    """tavg is almost a copy of tmax (r = 0.95) and tmin (r = 0.91), and hot_days was
    0 in 440 of 480 rows, so it told the model almost nothing."""
    return data.drop(columns=["tavg_mean_c", "hot_days"])


# =============================================================================
# 3. SIMPLE FEATURES
# =============================================================================

def add_basic_features(data):
    # Harvested area is very skewed (113 to 32,000 ha), so we use its log.
    data["log_harvested_area"] = np.log(data["maize_harvested_area_ha"])

    # Season B is clearly less productive than Season A.
    data["is_season_B"] = (data["season"] == "B").astype(int)

    # Years since the first year: captures slow improvement over time
    # (better seeds, more fertilizer, ...).
    data["year_trend"] = data["year"] - FIRST_YEAR
    return data


def add_lag_yield(data):
    """Yield of the same district and season in the previous year.
    Yields are persistent (correlation 0.72), so this is a strong predictor.
    It is missing for 2018 because we have no 2017 yield."""
    data = data.sort_values(["district", "season", "year"])
    data["yield_last_year"] = data.groupby(["district", "season"])["maize_yield_kg_ha"].shift(1)

    # Only keep the lag when the previous row really is the previous year.
    previous_year = data.groupby(["district", "season"])["year"].shift(1)
    data.loc[data["year"] - previous_year != 1, "yield_last_year"] = np.nan
    return data.sort_values(["year", "season", "district"]).reset_index(drop=True)


# =============================================================================
# 4. CLIMATE ANOMALIES
# =============================================================================

def add_climate_anomalies(data):
    """Anomaly = this season's value minus the district's normal value.

    Example: Bugesera is always warmer than Burera, but what matters for the crop
    is whether THIS season was hotter or drier than normal for that district.
    The 'normal' is the average of the same district and season over 2011-2025.
    (Note: this uses all years, so it is a description of the climate, not a forecast.)"""
    seasonal = pd.read_csv(SEASONAL_FILE)
    normals = (seasonal.groupby(["district", "season"])[ANOMALY_VARIABLES]
               .mean().add_suffix("_normal").reset_index())

    data = data.merge(normals, on=["district", "season"], how="left", validate="many_to_one")
    for variable in ANOMALY_VARIABLES:
        data[variable + "_anomaly"] = data[variable] - data[variable + "_normal"]
    return data.drop(columns=[v + "_normal" for v in ANOMALY_VARIABLES])


# =============================================================================
# 5. GROWTH-STAGE CLIMATE
# =============================================================================

def build_stage_climate():
    """Rain and temperature during each growth stage of each season.

    Maize is most sensitive to water stress around flowering, so rain at flowering
    should say more about yield than the rain total of the whole season."""
    daily = pd.read_csv(DAILY_FILE, parse_dates=["date"])
    daily = add_season(daily)
    month = daily["date"].dt.month

    daily["stage"] = pd.NA
    for season, stages in GROWTH_STAGES.items():
        for stage, months in stages.items():
            daily.loc[(daily["season"] == season) & month.isin(months), "stage"] = stage
    daily = daily.dropna(subset=["stage"])

    # rain in each stage
    rain = (daily.pivot_table(index=KEYS, columns="stage", values="rain_mm", aggfunc="sum")
            .add_prefix("rain_").add_suffix("_mm"))

    # temperature and dry spell at flowering
    flowering = daily[daily["stage"] == "flowering"].groupby(KEYS)
    flower = pd.DataFrame({
        "tmax_flowering_c": flowering["tmax_c"].mean(),
        "dry_spell_flowering_days": flowering["rain_mm"].apply(longest_dry_spell),
    })

    return pd.concat([rain, flower], axis=1).round(2).reset_index()


# =============================================================================
# 6. QUALITY CHECKS
# =============================================================================

def check_result(data):
    assert not data.duplicated(subset=KEYS).any(), "Duplicate rows found"
    assert len(data) == 480, f"Expected 480 rows, got {len(data)}"
    assert data["maize_yield_kg_ha"].notna().all(), "Missing yield values"
    assert data["maize_harvested_area_ha"].notna().all(), "Missing harvested area"

    # The only columns allowed to have missing values are the lag (2018 rows)
    allowed = {"yield_last_year"}
    missing = data.isna().sum()
    unexpected = missing[(missing > 0) & (~missing.index.isin(allowed))]
    assert unexpected.empty, f"Unexpected missing values:\n{unexpected}"


# =============================================================================
# 7. RUN THE WHOLE STAGE
# =============================================================================

def main():
    assert MASTER_FILE.exists(), "Run Stage 3 first: python -m src.data.climate_cleaning"
    data = pd.read_csv(MASTER_FILE)

    # cleaning
    data = fill_missing_practices(data)
    data = flag_survey_difference(data)
    data = flag_yield_outliers(data)
    data = drop_overlapping_columns(data)

    # new features
    data = add_basic_features(data)
    data = add_lag_yield(data)
    data = add_climate_anomalies(data)
    data = data.merge(build_stage_climate(), on=KEYS, how="left", validate="one_to_one")

    data = data.sort_values(["year", "season", "district"]).reset_index(drop=True)
    check_result(data)

    data.to_csv(FULL_FILE, index=False)
    print(f"Saved {FULL_FILE.name}  ({data.shape[0]} rows, {data.shape[1]} columns)")
    print("Rows flagged as yield outliers:", int(data["yield_outlier_flag"].sum()))

    model_data = data[ID_COLUMNS + [TARGET] + FEATURES]
    model_data.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {OUTPUT_FILE.name}  ({model_data.shape[0]} rows, {model_data.shape[1]} columns)")
    print("Missing values left:\n", model_data.isna().sum()[model_data.isna().sum() > 0])
    return model_data


if __name__ == "__main__":
    main()
