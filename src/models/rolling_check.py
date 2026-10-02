"""
Stage 5c: Rolling check - is the Stage 5 conclusion only true for the test years 2024-2025?

For each test year from 2020 to 2025, train on ALL earlier years and predict that year.
Compare Random Forest with climate (set E), without climate (set F), climate only (set G)
and the district-season average baseline. Settings come from Stage 5 (best_parameters.csv),
so nothing is re-tuned here.

WHY: with only two test years (one of them unusual) the Stage 5 result could be luck.
Six test years give a more reliable picture.

Run from the project root (after Stage 5):
    python -m src.models.rolling_check
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from src.features.build_features import TARGET
from src.models.train_models import (DATA_FILE, SEED, TABLE_DIR, add_district_columns,
                                     make_feature_sets)

TEST_YEARS = [2020, 2021, 2022, 2023, 2024, 2025]
SETS = ["E. All + district", "F. No climate + district", "G. Climate only + district"]


def forest_settings(best, set_name):
    row = best[(best["model"] == "Random Forest") & (best["feature_set"] == set_name)].iloc[0]
    depth = row["max_depth"]
    return {"max_depth": None if pd.isna(depth) else int(depth),
            "min_samples_leaf": int(row["min_samples_leaf"]),
            "max_features": float(row["max_features"])}


def rmse(actual, predicted):
    return float(np.sqrt(np.mean((np.asarray(actual) - np.asarray(predicted)) ** 2)))


def main():
    data, district_columns = add_district_columns(pd.read_csv(DATA_FILE))
    feature_sets = make_feature_sets(district_columns)
    best = pd.read_csv(TABLE_DIR / "best_parameters.csv")

    rows = []
    for year in TEST_YEARS:
        train, test = data[data["year"] < year], data[data["year"] == year]
        row = {"test_year": year}

        average = train.groupby(["district", "season"])[TARGET].mean().rename("pred")
        predicted = test.merge(average, on=["district", "season"], how="left")["pred"]
        row["Baseline: district-season average"] = rmse(test[TARGET], predicted)

        for set_name in SETS:
            features = feature_sets[set_name]
            model = RandomForestRegressor(n_estimators=300, random_state=SEED, n_jobs=-1,
                                          **forest_settings(best, set_name))
            model.fit(train[features], train[TARGET])
            row[f"Random Forest | {set_name}"] = rmse(test[TARGET], model.predict(test[features]))
        rows.append(row)

    table = pd.DataFrame(rows).set_index("test_year")
    table.loc["average"] = table.mean()
    table = table.round(0)
    table.to_csv(TABLE_DIR / "rolling_check.csv")
    print("RMSE (kg/ha) when predicting each year from all earlier years:\n")
    print(table.to_string())


if __name__ == "__main__":
    main()
