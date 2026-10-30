"""
Maize yield estimates for new seasons with the trained model (src/models/final_model.py).

The model estimates a district's average yield (kg/ha) for one season from the same 13
inputs it was trained on. The dashboard fills them with the district's latest survey
values and its usual weather, and the user changes what they want to test.
"""

import numpy as np
import pandas as pd
import streamlit as st

from dashboard.services import data
from src.features.build_features import FEATURES
from src.models import final_model

WEATHER = ["rainy_days", "max_dry_spell_days", "tmax_mean_c", "rain_flowering_mm",
           "dry_spell_flowering_days", "tmax_flowering_c"]
PRACTICES = ["inorganic_fertilizer_pct_plots", "organic_fertilizer_pct_plots",
             "irrigation_pct_farmers"]
# -1: a lower value means a drier season (fewer rainy days); +1: a higher value does.
DRY_SIDE = {"rainy_days": -1, "max_dry_spell_days": 1, "tmax_mean_c": 1,
            "rain_flowering_mm": -1, "dry_spell_flowering_days": 1, "tmax_flowering_c": 1}
# A dry outlook takes the district's drier seasons (20th percentile), a wet one its wetter ones.
OUTLOOKS = {"dry": 0.2, "normal": 0.5, "wet": 0.8}


def _model_ready():
    return data.read_dataset(data.MODEL_READY_FILE.name)


@st.cache_resource(show_spinner=False)
def _bundle(_stamp):
    """The saved model if it is newer than the data, else the same model trained now."""
    model_file = final_model.MODEL_FILE
    if model_file.exists() and model_file.stat().st_mtime >= data.MODEL_READY_FILE.stat().st_mtime:
        import joblib
        return joblib.load(model_file)
    bundle = final_model.train(_model_ready())
    bundle["test_rmse"] = final_model.test_error()
    return bundle


def bundle():
    return _bundle(data.MODEL_READY_FILE.stat().st_mtime)


def typical_error(season):
    """Test RMSE of the model for the season (kg/ha): the usual size of its mistakes."""
    return float(bundle()["test_rmse"].get(season, np.nan))


def history(district, season):
    rows = _model_ready()
    return rows[(rows["district"] == district) & (rows["season"] == season)].sort_values("year")


def latest_year():
    return int(_model_ready()["year"].max())


def outlook(district, season, kind):
    """Weather inputs for a dry, normal or wet season, from the district's own 2018-2025 seasons."""
    past = history(district, season)
    q = OUTLOOKS[kind]
    return {v: float(past[v].quantile(q if DRY_SIDE[v] < 0 else 1 - q)) for v in WEATHER}


def defaults(district, season, year):
    """Inputs for a season: the district's latest survey values and normal weather.
    Last year's yield is the latest known yield of the same season."""
    past = history(district, season)
    last = past.iloc[-1]
    first_year = int(last["year"] - last["year_trend"])
    inputs = {f: float(last[f]) for f in FEATURES}
    inputs.update(outlook(district, season, "normal"))
    inputs.update(year_trend=year - first_year, is_season_B=int(season == "B"),
                  yield_last_year=float(last["maize_yield_kg_ha"]))
    return inputs, int(last["year"])


def estimate(season, inputs):
    """Estimated yield (kg/ha) for one set of inputs, or for a table of them."""
    rows = pd.DataFrame([inputs] if isinstance(inputs, dict) else inputs).copy()
    rows["season"] = season
    values = final_model.predict(bundle(), rows)
    return float(values[0]) if isinstance(inputs, dict) else values


def contributions(season, inputs, reference):
    """How much each changed input moved the estimate away from the reference inputs.
    Exact for a linear model: change one input at a time."""
    base = estimate(season, reference)
    moved = {}
    for feature in FEATURES:
        if not np.isclose(inputs[feature], reference[feature]):
            moved[feature] = estimate(season, {**reference, feature: inputs[feature]}) - base
    return moved


def all_districts(season, year, kind="normal", changes=None):
    """Inputs and estimates for every district, with optional changes to the practices
    (e.g. {'inorganic_fertilizer_pct_plots': +10} = 10 more points in every district)."""
    rows = []
    for district in sorted(data.DISTRICT_PROVINCE):
        inputs, _ = defaults(district, season, year)
        inputs.update(outlook(district, season, kind))
        for feature, change in (changes or {}).items():
            inputs[feature] = float(np.clip(inputs[feature] + change, 0, 100))
        rows.append({"district": district, **inputs})
    table = pd.DataFrame(rows)
    table["estimate_kg_ha"] = estimate(season, table[FEATURES])
    table["area_ha"] = np.exp(table["log_harvested_area"])
    table["production_t"] = table["estimate_kg_ha"] * table["area_ha"] / 1000
    return table
