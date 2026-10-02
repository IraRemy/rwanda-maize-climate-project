"""
Stage 5d: Are the differences between models real, or just luck?

The test set has only 120 rows (30 districts x 2 years x 2 seasons), so a difference
such as "RMSE 286 vs 248" could appear by chance. We use a BOOTSTRAP:
    1. pick 30 districts at random WITH replacement (some twice, some not at all)
    2. compute the RMSE of both models on the rows of those districts
    3. repeat 2,000 times and look at the spread of the difference

WHY resample districts and not single rows: rows of the same district are related
(same soil, same farmers), so they must stay together.

If the 95% interval of the difference does not include 0, the difference is unlikely
to be luck.

Run from the project root (after Stage 5):
    python -m src.models.compare_models
"""

import numpy as np
import pandas as pd

from src.models.train_models import SEED, TABLE_DIR

N_BOOTSTRAP = 2000

# (model 1, model 2, question it answers)
COMPARISONS = [
    ("Random Forest | E. All + district", "Random Forest | F. No climate + district",
     "Does adding climate change the error?"),
    ("Random Forest | F. No climate + district", "Baseline: district-season average",
     "Does the best model beat the district average?"),
    ("Random Forest | A. All + last year's yield", "Baseline: same as last year",
     "Does the best model beat 'same as last year'?"),
    ("Random Forest | E. All + district | separate seasons", "Random Forest | E. All + district",
     "Do separate season models change the error?"),
]


def rmse(errors):
    return np.sqrt(np.mean(errors ** 2))


def bootstrap_difference(predictions, model_1, model_2, rng):
    """RMSE(model 1) - RMSE(model 2). Negative = model 1 is better."""
    error_1 = (predictions["actual"] - predictions[model_1]).to_numpy()
    error_2 = (predictions["actual"] - predictions[model_2]).to_numpy()
    districts = predictions["district"].unique()
    rows_of = {d: np.where(predictions["district"] == d)[0] for d in districts}

    differences = []
    for _ in range(N_BOOTSTRAP):
        sample = rng.choice(districts, size=len(districts), replace=True)
        rows = np.concatenate([rows_of[d] for d in sample])
        differences.append(rmse(error_1[rows]) - rmse(error_2[rows]))
    differences = np.array(differences)

    return {
        "rmse_model_1": rmse(error_1), "rmse_model_2": rmse(error_2),
        "difference": rmse(error_1) - rmse(error_2),
        "ci_low": np.percentile(differences, 2.5), "ci_high": np.percentile(differences, 97.5),
        "share_model_1_better": np.mean(differences < 0),
    }


def main():
    predictions = pd.read_csv(TABLE_DIR / "test_predictions.csv")
    rng = np.random.default_rng(SEED)

    rows = []
    for model_1, model_2, question in COMPARISONS:
        result = bootstrap_difference(predictions, model_1, model_2, rng)
        significant = result["ci_low"] > 0 or result["ci_high"] < 0
        rows.append({"question": question, "model_1": model_1, "model_2": model_2, **result,
                     "conclusion": "real difference" if significant else "could be luck"})

    table = pd.DataFrame(rows).round(3)
    table.to_csv(TABLE_DIR / "model_difference_bootstrap.csv", index=False)
    for row in table.itertuples():
        print(f"{row.question}\n   RMSE {row.rmse_model_1:.0f} vs {row.rmse_model_2:.0f}, "
              f"difference {row.difference:+.0f} (95% interval {row.ci_low:+.0f} to "
              f"{row.ci_high:+.0f}) -> {row.conclusion}\n")


if __name__ == "__main__":
    main()
