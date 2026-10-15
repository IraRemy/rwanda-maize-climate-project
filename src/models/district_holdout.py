"""
Stage 5d: Grouped validation - how well do the models estimate yield for a district they
have never seen?

Stage 5 tests on unseen YEARS. This stage tests on unseen DISTRICTS: the 30 districts are
split into 5 groups of 6, and each group is held out once (GroupKFold). Every row of a
held-out district, for every year, is kept out of training, tuning and preprocessing.

    outer loop   5 folds, grouped by district     -> honest score on unseen districts
    inner loop   GroupKFold on training districts -> chooses the model settings
    preprocessing (imputer, scaler) is part of the Pipeline, so it is fitted on the
    training districts of each fold only

Features: feature set B from Stage 5 (all features, no last year's yield, no district 0/1
columns), because an unseen district has no district column and may have no yield history.

Baselines (they never use the held-out district's own yields):
    1. season average of the training districts (all years)
    2. same year and season average of the training districts
    3. same year and season average of the training districts in the same province

Results:
    outputs/tables/district_holdout.csv               scores per model and baseline
    outputs/tables/district_holdout_by_fold.csv       scores per fold
    outputs/tables/district_holdout_predictions.csv   one row per district, year, season

Run from the project root (after Stage 4):
    python -m src.models.district_holdout
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, GroupKFold

from src.features.build_features import TARGET
from src.models.train_models import DATA_FILE, NO_LAG, TABLE_DIR, make_models, score

OUTER_FOLDS = 5
INNER_FOLDS = 5
FEATURES = NO_LAG

PROVINCES = {
    "Kigali City": ["Nyarugenge", "Gasabo", "Kicukiro"],
    "Southern": ["Nyanza", "Gisagara", "Nyaruguru", "Huye", "Nyamagabe", "Ruhango", "Muhanga", "Kamonyi"],
    "Western": ["Karongi", "Rutsiro", "Rubavu", "Nyabihu", "Ngororero", "Rusizi", "Nyamasheke"],
    "Northern": ["Rulindo", "Gakenke", "Musanze", "Burera", "Gicumbi"],
    "Eastern": ["Rwamagana", "Nyagatare", "Gatsibo", "Kayonza", "Kirehe", "Ngoma", "Bugesera"],
}
PROVINCE_OF = {district: province for province, names in PROVINCES.items() for district in names}


def baselines(train, test):
    """Predictions that only use the training districts."""
    out = pd.DataFrame(index=test.index)
    season_mean = train.groupby("season")[TARGET].mean()
    out["Baseline: season average (training districts)"] = test["season"].map(season_mean)

    same_season = train.groupby(["year", "season"])[TARGET].mean().rename("pred")
    out["Baseline: same year-season average (training districts)"] = (
        test.merge(same_season, on=["year", "season"], how="left")["pred"].values)

    same_province = train.groupby(["province", "year", "season"])[TARGET].mean().rename("pred")
    predicted = test.merge(same_province, on=["province", "year", "season"], how="left")["pred"]
    # Kigali City has 3 districts, so a fold can hold all of them out; then use the national value
    out["Baseline: same year-season province average (training districts)"] = (
        predicted.fillna(out["Baseline: same year-season average (training districts)"]
                         .reset_index(drop=True)).values)
    return out


def main():
    assert DATA_FILE.exists(), "Run Stage 4 first: python -m src.features.build_features"
    data = pd.read_csv(DATA_FILE)
    assert data[TARGET].notna().all(), "Missing yield in the model-ready data"
    data["province"] = data["district"].map(PROVINCE_OF)
    assert data["province"].notna().all(), "District without a province"

    predictions = data[["district", "province", "year", "season", TARGET]].copy()
    fold_rows = []
    for fold, (train_index, test_index) in enumerate(
            GroupKFold(n_splits=OUTER_FOLDS).split(data, groups=data["district"]), start=1):
        train, test = data.iloc[train_index], data.iloc[test_index]
        assert not set(train["district"]) & set(test["district"]), "District in both train and test"
        predictions.loc[test.index, "fold"] = fold

        columns = baselines(train, test)
        for model_name, (estimator, grid) in make_models().items():
            search = GridSearchCV(estimator, grid,
                                  cv=list(GroupKFold(n_splits=INNER_FOLDS).split(train, groups=train["district"])),
                                  scoring="neg_root_mean_squared_error", n_jobs=-1)
            search.fit(train[FEATURES], train[TARGET])
            columns[model_name] = search.best_estimator_.predict(test[FEATURES])

        for name in columns:
            predictions.loc[test.index, name] = columns[name].values
            fold_rows.append({"fold": fold, "held_out_districts": ", ".join(sorted(test["district"].unique())),
                              "model": name, **score(test[TARGET], columns[name])})
        print(f"Fold {fold}: held out {', '.join(sorted(test['district'].unique()))}")

    names = [c for c in predictions.columns if c.startswith(("Baseline", "Ridge", "Random", "Gradient"))]
    overall = pd.DataFrame([{"model": name, "feature_set": "-" if name.startswith("Baseline") else "B. All, no last year's yield",
                             **score(predictions[TARGET], predictions[name])} for name in names])
    by_fold = pd.DataFrame(fold_rows)
    spread = by_fold.groupby("model")["RMSE"].agg(RMSE_fold_mean="mean", RMSE_fold_sd="std").reset_index()
    overall = overall.merge(spread, on="model").sort_values("RMSE").round(3)

    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    overall.to_csv(TABLE_DIR / "district_holdout.csv", index=False)
    by_fold.round(3).to_csv(TABLE_DIR / "district_holdout_by_fold.csv", index=False)
    predictions.round(1).to_csv(TABLE_DIR / "district_holdout_predictions.csv", index=False)
    print("\nScores on districts the model never saw (all 480 rows, pooled):\n")
    print(overall.to_string(index=False))
    return overall


if __name__ == "__main__":
    main()
