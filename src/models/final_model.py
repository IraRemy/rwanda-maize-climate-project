"""
Stage 5c: Train the model the dashboard uses to estimate maize yield for new seasons.

The model is the one with the lowest error on the unseen test years in Stage 5:
Ridge with all features (including last year's yield), one model per season
(RMSE about 223 kg/ha on 2024-2025). Stage 5 trained it on 2018-2023 only, to test it
honestly. Here the same model, tuned the same way (walk-forward validation), is refitted
on ALL years, so the dashboard estimates the next season from every season we have.

Ridge is also the right model for a "what if" tool: it is linear, so moving one input
(e.g. more fertilizer) always moves the estimate in a smooth, explainable way.

Saved to outputs/models/maize_yield_model.joblib (not in git; rebuilt by main.py).

Run from the project root (after Stage 4):
    python -m src.models.final_model
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import GridSearchCV

from src.features.build_features import FEATURES, TARGET
from src.models.train_models import DATA_FILE, make_models, validation_folds

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_FILE = PROJECT_ROOT / "outputs" / "models" / "maize_yield_model.joblib"
COMPARISON_FILE = PROJECT_ROOT / "outputs" / "tables" / "model_comparison_by_season.csv"

MODEL_NAME = "Ridge"
TEST_NAME = "Ridge | A. All + last year's yield | separate seasons"   # its row in Stage 5 tables


def train(data):
    """One tuned Ridge pipeline per season, fitted on every row that has last year's yield.
    Returns a dict that also records the features, the chosen settings and the years used."""
    usable = data.dropna(subset=FEATURES + [TARGET])
    bundle = {"features": FEATURES, "models": {}, "alpha": {},
              "years": f"{usable['year'].min()}-{usable['year'].max()}", "rows": len(usable)}
    for season in ["A", "B"]:
        rows = usable[usable["season"] == season].reset_index(drop=True)
        estimator, grid = make_models()[MODEL_NAME]
        search = GridSearchCV(estimator, grid, cv=validation_folds(rows),
                              scoring="neg_root_mean_squared_error")
        search.fit(rows[FEATURES], rows[TARGET])           # refit=True: final fit on all rows
        bundle["models"][season] = search.best_estimator_
        bundle["alpha"][season] = search.best_params_["model__alpha"]
    return bundle


def test_error():
    """Test RMSE (kg/ha) of this model per season, from Stage 5, used as the typical error."""
    if not COMPARISON_FILE.exists():
        return {}
    table = pd.read_csv(COMPARISON_FILE)
    rows = table[table["model"] == TEST_NAME]
    return dict(zip(rows["season"], rows["RMSE"].round(0)))


def predict(bundle, rows):
    """Estimated yield (kg/ha) for a table with the FEATURES columns and a 'season' column."""
    rows = rows.reset_index(drop=True)
    estimate = pd.Series(index=rows.index, dtype=float)
    for season, part in rows.groupby("season"):
        estimate[part.index] = bundle["models"][season].predict(part[bundle["features"]])
    return estimate.values


def main():
    assert DATA_FILE.exists(), "Run Stage 4 first: python -m src.features.build_features"
    bundle = train(pd.read_csv(DATA_FILE))
    bundle["test_rmse"] = test_error()
    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_FILE)
    print(f"Trained on {bundle['rows']} rows ({bundle['years']}); "
          f"alpha A = {bundle['alpha']['A']}, B = {bundle['alpha']['B']}")
    print(f"Typical error from Stage 5 (kg/ha): {bundle['test_rmse']}")
    print("Saved", MODEL_FILE.relative_to(PROJECT_ROOT))


if __name__ == "__main__":
    main()
