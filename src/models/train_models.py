"""
Stage 5: Train and compare models that estimate maize yield per district.

Reads data/processed/rwanda_maize_model_ready.csv (Stage 4) and answers three questions:
    1. Can a model beat simple baselines?                (baselines vs. models)
    2. How much do climate and farming practices explain on their own, without
       knowing last year's yield?                         (feature sets)
    3. Which variables matter most?                       (feature importance)

Results are saved as tables in outputs/tables/ and used by the charts stage.

Run from the project root (after Stage 4):
    python -m src.models.train_models
"""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.features.build_features import FEATURES, TARGET


# =============================================================================
# 1. SETTINGS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "rwanda_maize_model_ready.csv"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"

SEED = 42                  # fixed so that anyone running the code gets the same numbers

# WHY split by year, not randomly: a random split would put 2024 Bugesera in the test set
# and 2023 Bugesera in the training set, so the model would "see" almost the same
# row. In real use we estimate FUTURE seasons, so we train on the past (2018-2023)
# and test on the future (2024-2025).
TEST_YEARS = [2024, 2025]
VALIDATION_YEARS = [2021, 2022, 2023]    # used only for tuning, inside the training years

# WHY several feature sets: each one answers a different question.
CLIMATE_FEATURES = ["rainy_days", "max_dry_spell_days", "tmax_mean_c",
                    "rain_flowering_mm", "dry_spell_flowering_days", "tmax_flowering_c"]
NO_LAG = [f for f in FEATURES if f != "yield_last_year"]
NO_CLIMATE = [f for f in NO_LAG if f not in CLIMATE_FEATURES]
CLIMATE_ONLY = CLIMATE_FEATURES + ["is_season_B", "year_trend"]


def make_feature_sets(district_columns):
    """`district_columns` are 0/1 columns, one per district ("district fixed effects").
    WHY: the first run showed that models which do not know WHICH district a row belongs
    to are worse than simply using the district average. The 0/1 columns tell the model
    each district's normal level, so the other variables only have to explain the
    ups and downs around that level. This is the standard panel-data approach."""
    return {
        # best possible accuracy: includes last year's yield
        "A. All + last year's yield": FEATURES,
        # no history and no district identity
        "B. All, no last year's yield": NO_LAG,
        "C. No climate": NO_CLIMATE,
        "D. Climate only": CLIMATE_ONLY,
        # the main research question: same as B/C/D but with district identity.
        # E vs F = what climate adds; E vs G = what practices and area add.
        "E. All + district": NO_LAG + district_columns,
        "F. No climate + district": NO_CLIMATE + district_columns,
        "G. Climate only + district": CLIMATE_ONLY + district_columns,
    }


# Season A and Season B behave very differently (Season B is much easier to predict),
# so for the main feature sets we also try one model per season.
SEPARATE_SEASON_SETS = ["A. All + last year's yield", "E. All + district",
                        "F. No climate + district"]


# =============================================================================
# 2. LOAD AND SPLIT
# =============================================================================

def add_district_columns(data):
    """Add one 0/1 column per district (e.g. district_Bugesera = 1 for Bugesera rows)."""
    dummies = pd.get_dummies(data["district"], prefix="district", dtype=int)
    return pd.concat([data, dummies], axis=1), list(dummies.columns)


def load_and_split():
    data, district_columns = add_district_columns(pd.read_csv(DATA_FILE))
    # missing yield is never filled in: such a row could be neither trained on nor scored
    assert data[TARGET].notna().all(), "Missing yield in the model-ready data"
    train = data[~data["year"].isin(TEST_YEARS)].reset_index(drop=True)
    test = data[data["year"].isin(TEST_YEARS)].reset_index(drop=True)
    return train, test, district_columns


def validation_folds(train):
    """'Walk-forward' validation used to choose model settings.
    Fold 1: train on years before 2021, check on 2021. Fold 2: train before 2022,
    check on 2022. And so on. WHY: it copies the real task (predict the next year
    from the past) and never touches the test years, so the final test stays honest."""
    folds = []
    for year in VALIDATION_YEARS:
        train_index = np.where(train["year"] < year)[0]
        valid_index = np.where(train["year"] == year)[0]
        folds.append((train_index, valid_index))
    return folds


# =============================================================================
# 3. METRICS
# =============================================================================

def score(actual, predicted):
    """The errors are in kg/ha, the same unit as yield, so they are easy to explain."""
    return {
        "RMSE": np.sqrt(mean_squared_error(actual, predicted)),    # punishes big mistakes
        "MAE": mean_absolute_error(actual, predicted),             # average mistake
        "MAPE_%": np.mean(np.abs((actual - predicted) / actual)) * 100,  # mistake in % of yield
        "R2": r2_score(actual, predicted),                         # 1 = perfect, 0 = as bad as the mean
    }


# =============================================================================
# 4. BASELINES (the models must beat these)
# =============================================================================

def run_baselines(train, test):
    """WHY baselines: a model with RMSE 300 sounds fine, but if 'just use the average'
    gives 310, the model is not worth anything. Baselines give a fair comparison."""
    rows, predictions = [], pd.DataFrame(test[["district", "year", "season"]])
    predictions["actual"] = test[TARGET]

    # 1. Season average: one number for Season A and one for Season B
    season_mean = train.groupby("season")[TARGET].mean()
    predictions["Baseline: season average"] = test["season"].map(season_mean)

    # 2. District + season average over the training years
    district_mean = train.groupby(["district", "season"])[TARGET].mean().rename("pred")
    predictions["Baseline: district-season average"] = (
        test.merge(district_mean, on=["district", "season"], how="left")["pred"].values)

    # 3. Persistence: "this year will be like last year"
    predictions["Baseline: same as last year"] = test["yield_last_year"]

    for name in predictions.columns[4:]:
        rows.append({"model": name, "feature_set": "-", "seasons": "-",
                     **score(test[TARGET], predictions[name])})
    return rows, predictions


# =============================================================================
# 5. MODELS
# =============================================================================

def make_models():
    """Three model families, from simple to flexible, each with a small tuning grid.
    WHY these three:
      Ridge             - a linear model with a penalty. Simple, easy to explain, handles
                          columns that are correlated with each other, and it can follow
                          the upward time trend.
      Random Forest     - many decision trees averaged. Finds curved effects and
                          interactions (e.g. rain matters only when it is warm) without
                          us writing them.
      Gradient Boosting - trees built one after the other, each fixing the mistakes of
                          the previous one. Often the most accurate on small tables.
    The grids are small on purpose: we only have about 300-360 training rows, and a
    large grid would just fit the validation years by luck.

    Every model is a Pipeline that starts with an imputer (median), so if a predictor is
    missing, the fill value is learned from the training fold only and never from the
    validation or test rows. Scaling (Ridge) is fitted inside the fold in the same way.
    The current model-ready data has no missing predictors, so the imputer changes nothing;
    it is there so the rule holds if new data arrives with gaps."""
    def pipeline(*steps):
        return Pipeline([("impute", SimpleImputer(strategy="median")), *steps])

    return {
        "Ridge": (
            pipeline(("scale", StandardScaler()), ("model", Ridge())),
            {"model__alpha": [0.01, 0.1, 1, 10, 100]},
        ),
        "Random Forest": (
            pipeline(("model", RandomForestRegressor(n_estimators=300, random_state=SEED))),
            {"model__max_depth": [3, 5, 8, None], "model__min_samples_leaf": [1, 3, 5],
             "model__max_features": [0.5, 1.0]},
        ),
        "Gradient Boosting": (
            pipeline(("model", GradientBoostingRegressor(random_state=SEED, subsample=0.8))),
            {"model__n_estimators": [100, 300], "model__learning_rate": [0.03, 0.1],
             "model__max_depth": [2, 3]},
        ),
    }


def fit_one(model_name, features, train, test):
    """Tune on the validation years, refit on all training years, predict the test years."""
    # last-year yield does not exist for 2018, so those rows cannot be used with it
    usable = train.dropna(subset=features).reset_index(drop=True)

    estimator, grid = make_models()[model_name]
    search = GridSearchCV(estimator, grid, cv=validation_folds(usable),
                          scoring="neg_root_mean_squared_error", n_jobs=-1)
    search.fit(usable[features], usable[TARGET])

    best = search.best_estimator_
    params = {name.replace("model__", ""): value for name, value in search.best_params_.items()}
    return best, params, best.predict(test[features]), len(usable)


def fit_by_season(model_name, features, train, test):
    """Train one model on Season A rows only and another on Season B rows only.
    WHY: the two seasons have different yield levels and different weather, so one
    model per season may learn each season better than one shared model."""
    predicted = pd.Series(np.nan, index=test.index)
    for season in ["A", "B"]:
        season_train = train[train["season"] == season].reset_index(drop=True)
        season_test = test[test["season"] == season]
        predicted[season_test.index] = fit_one(model_name, features, season_train, season_test)[2]
    return predicted.values


# =============================================================================
# 6. IMPORTANCE AND ERROR TABLES
# =============================================================================

def importance_table(model, model_name, set_name, features, test):
    """Permutation importance: shuffle one column on the test years and see how much
    the error grows. A big increase = the model relied on that column.
    WHY: it works for any model and is easy to explain to non-specialists."""
    result = permutation_importance(model, test[features], test[TARGET], n_repeats=30,
                                    random_state=SEED, scoring="neg_root_mean_squared_error")
    return pd.DataFrame({
        "model": model_name, "feature_set": set_name, "feature": features,
        "rmse_increase": result.importances_mean, "std": result.importances_std,
    })


def ridge_coefficients(model, set_name, features):
    """Ridge coefficients on standardized columns: the change in yield (kg/ha) for a
    one-standard-deviation increase in the variable. Sign shows the direction."""
    return pd.DataFrame({"feature_set": set_name, "feature": features,
                         "coefficient_kg_ha": model.named_steps["model"].coef_})


# =============================================================================
# 7. RUN THE WHOLE STAGE
# =============================================================================

def main():
    assert DATA_FILE.exists(), "Run Stage 4 first: python -m src.features.build_features"
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    train, test, district_columns = load_and_split()
    feature_sets = make_feature_sets(district_columns)
    print(f"Training rows: {len(train)} (years {train.year.min()}-{train.year.max()})")
    print(f"Test rows: {len(test)} (years {TEST_YEARS})\n")

    results, predictions = run_baselines(train, test)
    params, importance, coefficients = [], [], []

    for set_name, features in feature_sets.items():
        for model_name in make_models():
            model, best_params, predicted, n_train = fit_one(model_name, features, train, test)
            column = f"{model_name} | {set_name}"
            predictions[column] = predicted
            results.append({"model": model_name, "feature_set": set_name, "seasons": "pooled",
                            "n_train": n_train, **score(test[TARGET], predicted)})
            params.append({"model": model_name, "feature_set": set_name, **best_params})
            print(f"{set_name:32s} {model_name:18s} RMSE = {results[-1]['RMSE']:.0f}")

            if model_name != "Ridge":
                importance.append(importance_table(model, model_name, set_name, features, test))
            else:
                coefficients.append(ridge_coefficients(model, set_name, features))

            if set_name in SEPARATE_SEASON_SETS:
                predicted = fit_by_season(model_name, features, train, test)
                predictions[f"{column} | separate seasons"] = predicted
                results.append({"model": model_name, "feature_set": set_name,
                                "seasons": "separate", "n_train": n_train,
                                **score(test[TARGET], predicted)})
                print(f"{set_name:32s} {model_name:18s} RMSE = {results[-1]['RMSE']:.0f}"
                      "  (separate seasons)")

    by_season = []
    for season, rows in test.groupby("season"):
        for column in predictions.columns[4:]:
            by_season.append({"season": season, "model": column,
                              **score(rows[TARGET], predictions.loc[rows.index, column])})
    pd.DataFrame(by_season).round(3).to_csv(TABLE_DIR / "model_comparison_by_season.csv", index=False)

    results = pd.DataFrame(results).round(3)
    results.to_csv(TABLE_DIR / "model_comparison.csv", index=False)
    pd.DataFrame(params).to_csv(TABLE_DIR / "best_parameters.csv", index=False)
    predictions.round(1).to_csv(TABLE_DIR / "test_predictions.csv", index=False)
    pd.concat(importance).round(3).to_csv(TABLE_DIR / "feature_importance.csv", index=False)
    pd.concat(coefficients).round(3).to_csv(TABLE_DIR / "ridge_coefficients.csv", index=False)

    print("\n", results.sort_values("RMSE").to_string(index=False))
    return results


if __name__ == "__main__":
    main()
