"""
Stage 4b: Validate the integrated dataset before any modelling, and export it with its
documentation.

Runs a list of named checks on the outputs of Stages 1-4. If any check fails, the pipeline
stops here, so no model is ever trained on data that did not pass. It also writes the files
that describe the dataset:

    outputs/dataset/rwanda_maize_integrated_2018_2025.csv   integrated (master) dataset
    outputs/dataset/rwanda_maize_model_ready.csv            columns used by the models
    outputs/dataset/data_dictionary.csv                     every column: meaning, unit, source
    outputs/dataset/source_coverage.csv                     which variable exists for which year
    outputs/dataset/coverage_by_year_season.csv             present / missing / zero per year-season
    outputs/dataset/gaps_by_district.csv                    missing / zero per district
    outputs/dataset/definition_check.csv                    % of plots vs % of farmers, by year
    outputs/dataset/validation_checks.csv                   every check and its result
    outputs/dataset/logs/                                   extraction, repair, name and climate logs

Run from the project root (after Stage 4):
    python -m src.data.validate_dataset
"""

import shutil
from pathlib import Path
import pandas as pd

from src.data import raw_manifest
from src.data.sas_cleaning import DISTRICTS

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = PROJECT_ROOT / "data" / "processed"
OUT = PROJECT_ROOT / "outputs" / "dataset"
KEYS = ["district", "year", "season"]
YEARS = list(range(2018, 2026))

PRACTICES = ["organic_fertilizer_pct_plots", "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers",
             "organic_fertilizer_pct_farmers", "inorganic_fertilizer_pct_farmers", "irrigation_pct_plots"]
SAS_VARIABLES = ["maize_yield_kg_ha", "maize_harvested_area_ha"] + PRACTICES
CLIMATE_VARIABLES = ["rain_total_mm", "rainy_days", "rain_max_day_mm", "max_dry_spell_days",
                     "tmax_mean_c", "tmin_mean_c", "tavg_mean_c", "hot_days"]

# Raw row labels that are not districts (totals, regions, titles). Anything else that does
# not match one of the 30 districts makes the check fail.
NON_DISTRICT_WORDS = ["total", "overall", "yield", "farmer", "national", "survey",
                      "east", "west", "north", "south"]

SEASON_DAYS = {"A": [181, 182], "B": [122]}

# meaning, unit, source (table numbers per year are in logs/sas_extraction_log.csv)
DICTIONARY = {
    "district": ("District name, standardized to the 30 official districts", "-", "SAS / GADM 4.1"),
    "year": ("Agricultural year. Season A of year Y runs Sep (Y-1) - Feb Y", "year", "-"),
    "season": ("SAS season: A = Sep-Feb, B = Mar-Jun (Season C not used)", "A/B", "-"),
    "maize_yield_kg_ha": ("Average maize yield (target variable). Never imputed", "kg/ha", "NISR SAS district yield tables"),
    "maize_harvested_area_ha": ("Maize harvested area", "ha", "NISR SAS harvested area tables"),
    "organic_fertilizer_pct_plots": ("Share of plots with organic fertilizer (Overall). Same definition 2018-2025; used by the models", "% of plots", "NISR SAS fertilizer tables"),
    "inorganic_fertilizer_pct_plots": ("Share of plots with inorganic fertilizer (Overall). Used by the models; 2025 level is much higher than 2024 in the source", "% of plots", "NISR SAS fertilizer tables"),
    "organic_fertilizer_pct_farmers": ("Share of farmers who applied organic fertilizer. Not published for 2018 (left missing); jumps in 2023", "% of farmers", "NISR SAS fertilizer tables"),
    "inorganic_fertilizer_pct_farmers": ("Share of farmers who applied inorganic fertilizer. Not published for 2018 (left missing); jumps in 2023", "% of farmers", "NISR SAS fertilizer tables"),
    "irrigation_pct_farmers": ("Share of farmers who irrigated. 2018 table does not state its unit (flagged). 0 = nobody irrigated", "% of farmers", "NISR SAS irrigation / practice tables"),
    "irrigation_pct_plots": ("Share of plots irrigated. Published for 2019 only; kept for the definition check", "% of plots", "NISR SAS 2019 Tables 48-49"),
    "rain_total_mm": ("Total season rainfall, district average", "mm", "CHIRPS daily"),
    "rainy_days": ("Days with at least 1 mm of rain", "days", "CHIRPS daily"),
    "rain_max_day_mm": ("Wettest day of the season", "mm", "CHIRPS daily"),
    "max_dry_spell_days": ("Longest run of days with less than 1 mm of rain", "days", "CHIRPS daily"),
    "tmax_mean_c": ("Mean daily maximum temperature", "deg C", "ERA5-Land daily (converted from Kelvin)"),
    "tmin_mean_c": ("Mean daily minimum temperature", "deg C", "ERA5-Land daily (converted from Kelvin)"),
    "tavg_mean_c": ("Mean of (Tmax + Tmin) / 2", "deg C", "ERA5-Land daily"),
    "hot_days": ("Days with Tmax above 30 deg C", "days", "ERA5-Land daily"),
    "log_harvested_area": ("Natural log of maize harvested area", "log(ha)", "derived"),
    "is_season_B": ("1 for Season B, 0 for Season A", "0/1", "derived"),
    "year_trend": ("Years since 2018", "years", "derived"),
    "yield_last_year": ("Yield of the same district and season one year earlier. Missing for 2018 (no 2017 district yield); those rows are left out, not imputed", "kg/ha", "derived"),
    "rain_flowering_mm": ("Rainfall during flowering (Season A: Dec-Jan, Season B: May)", "mm", "CHIRPS daily, derived"),
    "dry_spell_flowering_days": ("Longest dry spell during flowering", "days", "CHIRPS daily, derived"),
    "tmax_flowering_c": ("Mean daily maximum temperature during flowering", "deg C", "ERA5-Land daily, derived"),
}


# =============================================================================
# CHECKS
# =============================================================================

CHECKS = []


def check(name, passed, detail=""):
    CHECKS.append({"check": name, "result": "PASS" if passed else "FAIL", "detail": detail})


def run_checks(master, model, log, names, completeness, climate_log, repairs):
    check("raw files match recorded checksums", raw_manifest.verify_manifest(), "data/raw_manifest.csv")

    usable = log[log["year"].between(2018, 2025)]
    bad = usable[usable["status"] != "OK"]
    check("every SAS table 2018-2025 extracted", bad.empty, f"{len(usable)} tables read; {len(bad)} not OK")

    unexpected = names[names["standardized_district_name"].isna()
                       & ~names["raw_district_name"].str.lower().str.contains("|".join(NON_DISTRICT_WORDS))]
    check("every unmatched raw name is a total, region or title", unexpected.empty,
          ", ".join(unexpected["raw_district_name"]) or f"{names['standardized_district_name'].isna().sum()} non-district labels")

    check("one row per district, year and season", not master.duplicated(KEYS).any() and len(master) == 480,
          f"{len(master)} rows")
    check("30 districts, years 2018-2025, seasons A and B",
          set(master["district"]) == set(DISTRICTS) and sorted(master["year"].unique()) == YEARS
          and set(master["season"]) == {"A", "B"})
    check("yield present for every row (never imputed)", master["maize_yield_kg_ha"].notna().all())
    check("yield within 300-5000 kg/ha", master["maize_yield_kg_ha"].between(300, 5000).all(),
          f"min {master['maize_yield_kg_ha'].min():.0f}, max {master['maize_yield_kg_ha'].max():.0f}")
    check("harvested area present and above 0", (master["maize_harvested_area_ha"] > 0).all())
    for column in PRACTICES:
        values = master[column].dropna()
        check(f"{column} within 0-100", values.between(0, 100).all(), f"{len(values)} values")
    for column in ["organic_fertilizer_pct_plots", "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"]:
        check(f"{column} complete (no imputation needed)", master[column].notna().all())
    check("2019 Yes/No cells repaired and logged", len(repairs) > 0, f"{len(repairs)} cells, see logs/sas_value_repairs.csv")

    check("no missing or duplicate climate days",
          climate_log.loc[climate_log["check"].str.contains("missing|duplicate"), "count"].sum() == 0)
    in_scope = completeness[completeness["year"].between(2018, 2025)]
    lengths_ok = all(in_scope.loc[in_scope["season"] == s, "n_days"].isin(days).all() for s, days in SEASON_DAYS.items())
    check("every 2018-2025 climate season complete (A 181-182 days, B 122 days)",
          in_scope["complete"].all() and lengths_ok, f"{len(in_scope)} district-seasons")
    check("every SAS row has climate", master[CLIMATE_VARIABLES].notna().all().all())
    check("Tmin below Tmax in every season", (master["tmin_mean_c"] < master["tmax_mean_c"]).all())

    features = [c for c in model.columns if c not in KEYS + ["maize_yield_kg_ha"]]
    missing = model[features].isna().sum()
    check("model-ready data: only yield_last_year has gaps (2018 rows)",
          set(missing[missing > 0].index) <= {"yield_last_year"}
          and (model.loc[model["yield_last_year"].isna(), "year"] == 2018).all(),
          f"{int(model['yield_last_year'].isna().sum())} rows without last year's yield")


# =============================================================================
# COVERAGE AND GAP TABLES
# =============================================================================

def coverage_tables(master, log, repairs):
    variables = SAS_VARIABLES + CLIMATE_VARIABLES
    long = master.melt(id_vars=KEYS, value_vars=variables, var_name="variable")
    long["missing"] = long["value"].isna()
    long["zero"] = long["value"] == 0
    repaired = repairs.assign(repaired=1)[["variable", "district", "year", "season", "repaired"]]
    long = long.merge(repaired, on=["variable"] + KEYS, how="left").fillna({"repaired": 0})

    by_period = (long.groupby(["variable", "year", "season"])
                 .agg(districts=("district", "size"), present=("missing", lambda m: int((~m).sum())),
                      missing=("missing", "sum"), genuine_zero=("zero", "sum"), repaired_from_source=("repaired", "sum"))
                 .reset_index())
    by_district = (long.groupby(["variable", "district"])
                   .agg(rows=("year", "size"), missing=("missing", "sum"), genuine_zero=("zero", "sum"),
                        repaired_from_source=("repaired", "sum"))
                   .reset_index())
    by_district = by_district[(by_district[["missing", "genuine_zero", "repaired_from_source"]].sum(axis=1)) > 0]

    source = (log.assign(available=log["status"].eq("OK"))
              .groupby(["variable", "year"])["available"].all().unstack("year"))
    source = source.reindex(columns=range(2015, 2026)).replace({True: "yes", False: "no"}).fillna("not extracted")
    return by_period, by_district, source.reset_index()


def definition_check(master):
    rows = []
    for kind in ["organic_fertilizer", "inorganic_fertilizer", "irrigation"]:
        farmers, plots = master[f"{kind}_pct_farmers"], master[f"{kind}_pct_plots"]
        for year, index in master.groupby("year").groups.items():
            f, p = farmers[index], plots[index]
            both = f.notna() & p.notna()
            rows.append({"practice": kind, "year": year,
                         "mean_pct_farmers": round(f.mean(), 1) if f.notna().any() else None,
                         "mean_pct_plots": round(p.mean(), 1) if p.notna().any() else None,
                         "mean_abs_difference": round((f - p)[both].abs().mean(), 2) if both.any() else None,
                         "correlation": round(f[both].corr(p[both]), 3) if both.sum() > 2 else None})
    return pd.DataFrame(rows)


def data_dictionary(master, model):
    rows = []
    for column in master.columns.tolist() + [c for c in model.columns if c not in master.columns]:
        values = master[column] if column in master else model[column]
        meaning, unit, source = DICTIONARY.get(column, ("", "", ""))
        numeric = pd.api.types.is_numeric_dtype(values)
        rows.append({"column": column, "description": meaning, "unit": unit, "source": source,
                     "in_model": column in model.columns and column not in KEYS + ["maize_yield_kg_ha"],
                     "type": "number" if numeric else "text", "missing": int(values.isna().sum()),
                     "min": round(values.min(), 2) if numeric else "", "max": round(values.max(), 2) if numeric else ""})
    return pd.DataFrame(rows)


# =============================================================================
# RUN
# =============================================================================

def main():
    read = lambda name: pd.read_csv(PROCESSED / name)
    master, model = read("rwanda_maize_climate_final.csv"), read("rwanda_maize_model_ready.csv")
    log, names, repairs = read("sas_extraction_log.csv"), read("district_name_mapping.csv"), read("sas_value_repairs.csv")
    completeness, climate_log = read("climate_season_completeness.csv"), read("climate_quality_log.csv")

    CHECKS.clear()
    run_checks(master, model, log, names, completeness, climate_log, repairs)
    by_period, by_district, source = coverage_tables(master, log, repairs)

    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    outputs = {
        "rwanda_maize_integrated_2018_2025.csv": master,
        "rwanda_maize_model_ready.csv": model,
        "data_dictionary.csv": data_dictionary(master, model),
        "source_coverage.csv": source,
        "coverage_by_year_season.csv": by_period,
        "gaps_by_district.csv": by_district,
        "definition_check.csv": definition_check(master),
        "validation_checks.csv": pd.DataFrame(CHECKS),
    }
    # Delivered copies use 2 decimals throughout; data/processed keeps full precision for the models
    for name, table in outputs.items():
        table.round(2).to_csv(OUT / name, index=False)
    for name in ["sas_extraction_log.csv", "sas_value_repairs.csv", "district_name_mapping.csv",
                 "sas_data_quality_report.csv", "climate_quality_log.csv", "climate_season_completeness.csv"]:
        shutil.copy(PROCESSED / name, OUT / "logs" / name)
    shutil.copy(raw_manifest.MANIFEST_FILE, OUT / "logs" / "raw_manifest.csv")

    checks = pd.DataFrame(CHECKS)
    print(checks.to_string(index=False))
    failed = checks[checks["result"] == "FAIL"]
    assert failed.empty, f"{len(failed)} validation check(s) failed - fix the data before modelling"
    print(f"\nAll {len(checks)} checks passed. Files written to {OUT.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
