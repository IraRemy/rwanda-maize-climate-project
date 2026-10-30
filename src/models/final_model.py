"""
Stage 5c: Save the evaluated model so the dashboard can use it for predictions.

Stage 5 (train_models.py) trains and tests the models but does not save them. This stage
rebuilds the best model of Stage 5 EXACTLY as it was evaluated and saves it:

    Ridge regression, feature set "A. All + last year's yield", one model per season,
    tuned with the same walk-forward validation, trained on 2018-2023 (usable rows
    2019-2023, because 2018 has no previous year), tested on 2024-2025.

Nothing is retrained differently: the stage calls the same Stage 5 functions, then checks
that the rebuilt model reproduces the saved test predictions (outputs/tables/
test_predictions.csv) before saving. The reported metrics are the ones from Stage 5, and
the error range comes from the model's real errors on the 120 test rows.

Saved to outputs/models/maize_yield_model.joblib with its metadata (features, training
years, metrics, error range, the range of every input in the data).

Run from the project root (after Stage 5):
    python -m src.models.final_model
"""

import hashlib
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from src.features.build_features import FEATURES, TARGET
from src.models.train_models import DATA_FILE, TEST_YEARS, add_district_columns, fit_one

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
MODEL_FILE = PROJECT_ROOT / "outputs" / "models" / "maize_yield_model.joblib"

MODEL_NAME = "Ridge"
FEATURE_SET = "A. All + last year's yield"
TEST_COLUMN = f"{MODEL_NAME} | {FEATURE_SET} | separate seasons"   # its column in Stage 5 tables
TOLERANCE = 0.1      # kg/ha; test_predictions.csv is rounded to 0.1


def train(data):
    """Rebuild the evaluated model: one Ridge pipeline per season, Stage 5 code and years.
    Returns the models and their predictions for the test rows."""
    data, _ = add_district_columns(data)
    train_rows = data[~data["year"].isin(TEST_YEARS)].reset_index(drop=True)
    test_rows = data[data["year"].isin(TEST_YEARS)].reset_index(drop=True)
    models, alpha, n_train = {}, {}, 0
    predicted = pd.Series(np.nan, index=test_rows.index)
    for season in ["A", "B"]:
        season_train = train_rows[train_rows["season"] == season].reset_index(drop=True)
        season_test = test_rows[test_rows["season"] == season]
        model, params, values, n = fit_one(MODEL_NAME, FEATURES, season_train, season_test)
        models[season], alpha[season] = model, params["alpha"]
        predicted[season_test.index] = values
        n_train += n
    return models, alpha, n_train, test_rows.assign(predicted=predicted.values)


def check_against_stage5(test_rows):
    """The rebuilt model must give the same test predictions as Stage 5."""
    saved = pd.read_csv(TABLE_DIR / "test_predictions.csv")
    merged = test_rows.merge(saved[["district", "year", "season", TEST_COLUMN]],
                             on=["district", "year", "season"], validate="one_to_one")
    gap = (merged["predicted"] - merged[TEST_COLUMN]).abs().max()
    assert len(merged) == len(saved) and gap <= TOLERANCE, \
        f"Rebuilt model differs from Stage 5 by {gap:.2f} kg/ha; rerun Stage 5 first"
    return float(gap)


def stage5_metrics():
    """Test metrics of this model as reported by Stage 5 (all rows and per season)."""
    overall = pd.read_csv(TABLE_DIR / "model_comparison.csv")
    row = overall[(overall["model"] == MODEL_NAME) & (overall["feature_set"] == FEATURE_SET)
                  & (overall["seasons"] == "separate")].iloc[0]
    by_season = pd.read_csv(TABLE_DIR / "model_comparison_by_season.csv")
    by_season = by_season[by_season["model"] == TEST_COLUMN].set_index("season")
    keys = ["RMSE", "MAE", "MAPE_%", "R2"]
    return ({k: float(row[k]) for k in keys},
            {s: {k: float(by_season.loc[s, k]) for k in keys} for s in by_season.index})


def error_range(test_rows):
    """The model's real errors (actual - estimate) on the test rows, per season: the 10th
    and 90th percentiles, so 8 in 10 test seasons fell between estimate + p10 and + p90."""
    errors = test_rows[TARGET] - test_rows["predicted"]
    return {season: {"p10": float(part.quantile(0.10)), "p90": float(part.quantile(0.90)),
                     "n": int(part.size)}
            for season, part in errors.groupby(test_rows["season"])}


def input_ranges(data):
    """Smallest and largest value of every input in the rows the model was trained and
    tested on (2019-2025), used to warn when a user enters something the model never saw."""
    rows = data.dropna(subset=FEATURES)
    return {f: (float(rows[f].min()), float(rows[f].max())) for f in FEATURES}


def build():
    """The model and its metadata, ready to save."""
    data = pd.read_csv(DATA_FILE)
    models, alpha, n_train, test_rows = train(data)
    gap = check_against_stage5(test_rows)
    metrics, metrics_by_season = stage5_metrics()
    fingerprint = hashlib.sha256(
        b"".join(np.asarray(models[s].named_steps["model"].coef_).tobytes() for s in ["A", "B"])
    ).hexdigest()[:12]
    return {
        "models": models, "features": FEATURES, "target": TARGET, "unit": "kg/ha",
        "name": f"{MODEL_NAME}, {FEATURE_SET}, one model per season",
        "version": fingerprint, "alpha": alpha,
        "training_years": "2019-2023", "test_years": f"{min(TEST_YEARS)}-{max(TEST_YEARS)}",
        "n_train": n_train, "n_test": len(test_rows),
        "metrics": metrics, "metrics_by_season": metrics_by_season,
        "error_range": error_range(test_rows), "input_ranges": input_ranges(data),
        "max_gap_vs_stage5": gap, "sklearn_version": sklearn.__version__,
        "created": datetime.now().isoformat(timespec="seconds"),
    }


def predict(bundle, rows):
    """Estimated yield (kg/ha) for a table with the FEATURES columns and a 'season' column.
    Each row goes through its season's full pipeline (imputer, scaler, Ridge)."""
    rows = rows.reset_index(drop=True)
    estimate = pd.Series(index=rows.index, dtype=float)
    for season, part in rows.groupby("season"):
        estimate[part.index] = bundle["models"][season].predict(part[bundle["features"]])
    return estimate.values


def main():
    assert DATA_FILE.exists(), "Run Stage 4 first: python -m src.features.build_features"
    bundle = build()
    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_FILE)
    print(f"{bundle['name']} (version {bundle['version']})")
    print(f"Trained on {bundle['n_train']} rows ({bundle['training_years']}); "
          f"alpha A = {bundle['alpha']['A']}, B = {bundle['alpha']['B']}")
    print(f"Matches Stage 5 test predictions (largest gap {bundle['max_gap_vs_stage5']:.3f} kg/ha)")
    print(f"Test RMSE {bundle['metrics']['RMSE']:.1f} kg/ha, R2 {bundle['metrics']['R2']:.3f}")
    print("Saved", MODEL_FILE.relative_to(PROJECT_ROOT))


if __name__ == "__main__":
    main()
