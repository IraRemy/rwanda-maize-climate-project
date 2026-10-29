"""
Data layer of the dashboard: reads the pipeline outputs and nothing else.

The dashboard never recomputes a result. Every number comes from a file written by
`python main.py` in outputs/dataset/ or outputs/tables/, so rerunning the pipeline
refreshes the dashboard.
"""

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st


# =============================================================================
# 1. SETTINGS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "outputs" / "dataset"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"

INTEGRATED_FILE = DATASET_DIR / "rwanda_maize_integrated_2018_2025.csv"
MODEL_READY_FILE = DATASET_DIR / "rwanda_maize_model_ready.csv"

# The model and the baseline shown next to every estimate (see Model evaluation).
BEST_MODEL = "Random Forest | F. No climate + district"
SIMPLE_RULE = "Baseline: same as last year"

# Province of each district. English names as in NISR tables, Kinyarwanda as in GADM.
PROVINCES = {
    "Kigali City": ["Gasabo", "Kicukiro", "Nyarugenge"],
    "Northern": ["Burera", "Gakenke", "Gicumbi", "Musanze", "Rulindo"],
    "Southern": ["Gisagara", "Huye", "Kamonyi", "Muhanga", "Nyamagabe", "Nyanza",
                 "Nyaruguru", "Ruhango"],
    "Eastern": ["Bugesera", "Gatsibo", "Kayonza", "Kirehe", "Ngoma", "Nyagatare", "Rwamagana"],
    "Western": ["Karongi", "Ngororero", "Nyabihu", "Nyamasheke", "Rubavu", "Rusizi", "Rutsiro"],
}
DISTRICT_PROVINCE = {d: p for p, districts in PROVINCES.items() for d in districts}

# The 23 validation checks, in the order validate_dataset.py writes them, grouped by stage.
CHECK_GROUPS = [("raw files", 1), ("extraction", 2), ("structure", 2), ("values", 13),
                ("climate", 4), ("model data", 1)]


# =============================================================================
# 2. LOADERS (cached; the cache is cleared when a file changes)
# =============================================================================

def _stamp(path):
    """File modification time, passed to the loaders so a pipeline rerun refreshes the cache."""
    return path.stat().st_mtime if path.exists() else 0


@st.cache_data(show_spinner=False)
def _read(path, _stamp):
    return pd.read_csv(path)


def read_table(name):
    """A CSV from outputs/tables/."""
    path = TABLE_DIR / name
    return _read(path, _stamp(path))


def read_dataset(name):
    """A CSV from outputs/dataset/ (logs are under 'logs/...')."""
    path = DATASET_DIR / name
    return _read(path, _stamp(path))


def integrated():
    """The integrated dataset, one row per district, year and season, with province and
    the flowering-stage climate variables from the model-ready file."""
    data = read_dataset(INTEGRATED_FILE.name)
    flowering = read_dataset(MODEL_READY_FILE.name)[
        ["district", "year", "season", "yield_last_year", "rain_flowering_mm",
         "dry_spell_flowering_days", "tmax_flowering_c"]]
    data = data.merge(flowering, on=["district", "year", "season"], how="left",
                      validate="one_to_one")
    data["province"] = data["district"].map(DISTRICT_PROVINCE)
    return data


def last_pipeline_run():
    """When the pipeline last wrote its validation results."""
    path = DATASET_DIR / "validation_checks.csv"
    return datetime.fromtimestamp(path.stat().st_mtime) if path.exists() else None


def outputs_present():
    return INTEGRATED_FILE.exists() and (TABLE_DIR / "model_comparison.csv").exists()


# =============================================================================
# 3. SUMMARIES USED BY SEVERAL VIEWS
# =============================================================================

def national_by_season(data):
    """National average yield (simple mean over the 30 districts) per year and season."""
    return (data.groupby(["year", "season"])["maize_yield_kg_ha"].mean()
            .unstack("season").round(0))


def district_normal(data, district, season, column):
    """The district's 2018-2025 average of a column for one season (its 'normal')."""
    rows = data[(data["district"] == district) & (data["season"] == season)]
    return rows[column].mean()


def estimates(district, year, season):
    """Actual yield, 'same as last year' and the best model for one test row (2024-2025),
    or None if the row is not in the test set."""
    test = read_table("test_predictions.csv")
    row = test[(test["district"] == district) & (test["year"] == year) & (test["season"] == season)]
    if row.empty:
        return None
    row = row.iloc[0]
    return {"actual": row["actual"], "rule": row[SIMPLE_RULE], "model": row[BEST_MODEL]}


def typical_error(model_name, feature_set="-"):
    """Test RMSE (kg/ha) of a model from model_comparison.csv, pooled seasons."""
    results = read_table("model_comparison.csv")
    rows = results[(results["model"] == model_name) & (results["feature_set"] == feature_set)]
    if "seasons" in rows and len(rows) > 1:
        rows = rows[rows["seasons"] == "pooled"]
    return float(rows["RMSE"].iloc[0])
