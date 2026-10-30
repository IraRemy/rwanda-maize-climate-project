"""
Model inference for the dashboard: the evaluated model saved by src/models/final_model.py.

Every estimate goes through the model's own sklearn pipeline (median imputer -> scaler ->
Ridge, one per season), with the 13 inputs in the order used in training. Nothing here
retrains the model; if the saved file is missing, the same Stage 5 code rebuilds it once
(checked against the Stage 5 test predictions) and the dashboard says so.
"""

import numpy as np
import pandas as pd
import streamlit as st

from dashboard.config import MODEL_FILE
from dashboard.services import data
from dashboard.utils.seasons import season_on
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
SEASON_DAYS = {"A": 182, "B": 122}
# Values that are physically impossible are refused; values outside what the model has
# seen are allowed but flagged.
HARD_LIMITS = {
    "inorganic_fertilizer_pct_plots": (0, 100), "organic_fertilizer_pct_plots": (0, 100),
    "irrigation_pct_farmers": (0, 100), "tmax_mean_c": (5, 40), "tmax_flowering_c": (5, 40),
    "rain_flowering_mm": (0, 2000), "yield_last_year": (0, 10000),
}
COMPARE_BAND = 0.10       # within ±10% of the district average counts as "close to average"


# =============================================================================
# 1. THE MODEL
# =============================================================================

@st.cache_resource(show_spinner="Loading the model...")
def _bundle(_stamp):
    if MODEL_FILE.exists():
        import joblib
        bundle = joblib.load(MODEL_FILE)
        bundle["source"] = "saved"
        return bundle
    bundle = final_model.build()
    bundle["source"] = "rebuilt"
    return bundle


def bundle():
    return _bundle(MODEL_FILE.stat().st_mtime if MODEL_FILE.exists() else 0)


def info():
    """Model name, version, years and metrics, for display."""
    b = bundle()
    return {k: b[k] for k in ["name", "version", "training_years", "test_years", "n_train",
                              "n_test", "metrics", "metrics_by_season", "error_range",
                              "input_ranges", "alpha", "sklearn_version", "created", "source",
                              "max_gap_vs_stage5"]}


def typical_error(season):
    """Test RMSE of the model for the season (kg/ha), from Stage 5."""
    return bundle()["metrics_by_season"][season]["RMSE"]


def error_range(season, value):
    """(low, high): the estimate shifted by the model's 10th and 90th percentile test errors.
    8 in 10 of its test seasons fell inside this range."""
    r = bundle()["error_range"][season]
    return max(value + r["p10"], 0.0), value + r["p90"]


# =============================================================================
# 2. INPUTS
# =============================================================================

def _model_ready():
    return data.read_dataset(data.MODEL_READY_FILE.name)


def history(district, season):
    rows = _model_ready()
    return rows[(rows["district"] == district) & (rows["season"] == season)].sort_values("year")


def latest_year():
    return int(_model_ready()["year"].max())


def first_year():
    rows = _model_ready()
    return int((rows["year"] - rows["year_trend"]).iloc[0])


def target_seasons():
    """Seasons that can be estimated: from the one after the latest survey up to the one in
    the field today (Season C months point to the next Season A). Returns (choices, default)."""
    latest = latest_year()
    season, year, _ = season_on()
    if season == "C":
        season, year = "A", year + 1
    year = max(year, latest + 1)
    choices = [(s, y) for y in range(latest + 1, year + 1) for s in ["A", "B"]]
    default = (season, year) if (season, year) in choices else choices[0]
    return choices, default


def outlook(district, season, kind):
    """Weather inputs for a dry, normal or wet season, from the district's own 2018-2025 seasons."""
    past = history(district, season)
    q = OUTLOOKS[kind]
    return {v: float(past[v].quantile(q if DRY_SIDE[v] < 0 else 1 - q)) for v in WEATHER}


def defaults(district, season, year):
    """Inputs for a season: the district's latest survey values and its usual weather.
    Last year's yield is the latest known yield of the same season."""
    past = history(district, season)
    last = past.iloc[-1]
    inputs = {f: float(last[f]) for f in FEATURES}
    inputs.update(outlook(district, season, "normal"))
    inputs.update(year_trend=float(year - first_year()), is_season_B=float(season == "B"),
                  yield_last_year=float(last["maize_yield_kg_ha"]))
    return inputs, int(last["year"])


def validate(season, inputs):
    """(errors, warnings). Errors: missing or impossible values, the estimate is refused.
    Warnings (feature, 'outside' or 'far', lowest seen, highest seen, value): values outside
    the range of the 2019-2025 data the model was trained and tested on, so the estimate is
    an extrapolation ('far' = more than a quarter of the range beyond it)."""
    errors, warnings = [], []
    limits = dict(HARD_LIMITS, rainy_days=(0, SEASON_DAYS[season]),
                  max_dry_spell_days=(0, SEASON_DAYS[season]),
                  dry_spell_flowering_days=(0, SEASON_DAYS[season]))
    for feature in FEATURES:
        value = inputs.get(feature)
        if value is None or not np.isfinite(value):
            errors.append((feature, "missing"))
            continue
        low, high = limits.get(feature, (-np.inf, np.inf))
        if not low <= value <= high:
            errors.append((feature, "impossible"))
            continue
        seen_low, seen_high = bundle()["input_ranges"][feature]
        if not seen_low <= value <= seen_high:
            span = seen_high - seen_low or 1
            far = value < seen_low - 0.25 * span or value > seen_high + 0.25 * span
            warnings.append((feature, "far" if far else "outside", seen_low, seen_high, value))
    return errors, warnings


# =============================================================================
# 3. ESTIMATES AND EXPLANATIONS
# =============================================================================

def estimate(season, inputs):
    """Estimated yield (kg/ha) for one set of inputs (dict), or for a table of them."""
    rows = pd.DataFrame([inputs] if isinstance(inputs, dict) else inputs).copy()
    rows["season"] = season
    values = final_model.predict(bundle(), rows[FEATURES + ["season"]])
    return float(values[0]) if isinstance(inputs, dict) else values


def explain(season, inputs):
    """Exact contribution of every input to the estimate (kg/ha), for this linear model:
    estimate = baseline + sum of contributions, where the baseline is the estimate for
    the average training season and each contribution is coefficient x standardized
    distance from the training average. (For a linear model this equals SHAP values.)"""
    pipeline = bundle()["models"][season]
    scaler, ridge = pipeline.named_steps["scale"], pipeline.named_steps["model"]
    x = pipeline.named_steps["impute"].transform(pd.DataFrame([inputs])[FEATURES])[0]
    parts = ridge.coef_ * (x - scaler.mean_) / scaler.scale_
    baseline = float(ridge.intercept_)
    return baseline, dict(zip(FEATURES, parts.astype(float)))


def importance(season):
    """How strongly the model's estimate moves with one standard deviation of each input
    (absolute standardized coefficient, kg/ha), largest first."""
    ridge = bundle()["models"][season].named_steps["model"]
    return pd.Series(np.abs(ridge.coef_), index=FEATURES).sort_values(ascending=False)


def contributions(season, inputs, reference):
    """How much each changed input moved the estimate away from the reference inputs."""
    base = estimate(season, reference)
    moved = {}
    for feature in FEATURES:
        if not np.isclose(inputs[feature], reference[feature]):
            moved[feature] = estimate(season, {**reference, feature: inputs[feature]}) - base
    return moved


def compare(value, reference):
    """'below', 'close' or 'above' a reference yield (±10% band)."""
    if value < reference * (1 - COMPARE_BAND):
        return "below"
    if value > reference * (1 + COMPARE_BAND):
        return "above"
    return "close"


def sweep(season, inputs, feature, points=25):
    """The estimate as one input moves across the range seen in the data (others fixed):
    the model's partial dependence for this district and season."""
    low, high = bundle()["input_ranges"][feature]
    grid = np.linspace(low, high, points)
    rows = pd.DataFrame([{**inputs, feature: v} for v in grid])
    return grid, estimate(season, rows)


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
