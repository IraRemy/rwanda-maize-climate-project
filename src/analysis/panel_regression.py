"""
Stage 5b: Panel regression - the "association" part of the research objective.

The prediction models (Stage 5) answer "how well can we ESTIMATE yield?". This stage
answers "which variables are ASSOCIATED with yield, and by how much?".

Model:
    yield = climate variables + farming practices + district effect + year-season effect + error

WHY this design (and how to explain it to the panel):
  * District effect (one 0/1 column per district): each district has its own normal
    yield level because of soil, altitude, culture... We remove it so we compare a
    district with ITSELF in other seasons, not with other districts.
  * Year-season effect (one 0/1 column per year and season, e.g. "2024 A"): removes
    anything that hits the whole country in one season, such as the 2024 Season A jump,
    survey changes, national policy or prices. What is left is the difference between
    districts in the same season.
  * Standardized variables: each variable is converted to "standard deviations", so the
    coefficient means "kg/ha change in yield for a 1-standard-deviation increase" and
    different variables can be compared fairly.
  * Cluster-robust standard errors by district: the same district appears many times
    and its errors are not independent, so normal standard errors would be too small.

Robustness checks: the main model is re-estimated four more times with one change each
(no outliers, no 2018, log yield, one temperature variable). A result that keeps its sign
and stays significant in all versions is much more convincing.

Results are associations, not proof of cause and effect.

Run from the project root (after Stage 4):
    python -m src.analysis.panel_regression
"""

from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from src.features.build_features import FULL_FILE, KEYS, TARGET
from src.models.train_models import CLIMATE_FEATURES

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "rwanda_maize_model_ready.csv"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"

PRACTICE_FEATURES = ["organic_fertilizer_pct_farmers", "inorganic_fertilizer_pct_farmers",
                     "irrigation_pct_farmers", "log_harvested_area"]
ALL_VARIABLES = CLIMATE_FEATURES + PRACTICE_FEATURES


def load_data():
    data = pd.read_csv(DATA_FILE)
    flags = pd.read_csv(FULL_FILE)[KEYS + ["yield_outlier_flag"]]
    data = data.merge(flags, on=KEYS, how="left", validate="one_to_one")
    data["year_season"] = data["year"].astype(str) + data["season"]
    data["log_yield"] = np.log(data[TARGET])
    for column in ALL_VARIABLES:                               # standardize
        data[column] = (data[column] - data[column].mean()) / data[column].std()
    return data


def fit(data, variables, target=TARGET):
    """OLS with district and year-season effects and district-clustered errors."""
    terms = variables + ["C(district)", "C(year_season)"]
    return smf.ols(f"{target} ~ " + " + ".join(terms), data).fit(
        cov_type="cluster", cov_kwds={"groups": data["district"]})


def coefficient_table(model, variables):
    ci = model.conf_int().loc[variables]
    return pd.DataFrame({
        "variable": variables,
        "coef_kg_ha_per_SD": model.params[variables].values,
        "std_error": model.bse[variables].values,
        "ci_low": ci[0].values, "ci_high": ci[1].values,
        "p_value": model.pvalues[variables].values,
    })


def robustness_checks(data):
    """Re-estimate the main model with one change at a time."""
    one_temperature = [v for v in ALL_VARIABLES if v != "tmax_mean_c"]
    versions = {
        "1. Main model": (data, ALL_VARIABLES, TARGET),
        "2. Without the 4 outlier rows": (data[data["yield_outlier_flag"] == 0], ALL_VARIABLES, TARGET),
        "3. Without 2018 (measured plots, not farmers)": (data[data["year"] != 2018], ALL_VARIABLES, TARGET),
        "4. Log yield (effect in %)": (data, ALL_VARIABLES, "log_yield"),
        "5. One temperature variable (no tmax_mean_c)": (data, one_temperature, TARGET),
    }
    rows = []
    for name, (subset, variables, target) in versions.items():
        model = fit(subset, variables, target)
        for variable in variables:
            effect = model.params[variable]
            if target == "log_yield":
                effect = (np.exp(effect) - 1) * 100            # change in % of yield
            rows.append({"version": name, "variable": variable, "effect": effect,
                         "unit": "% per SD" if target == "log_yield" else "kg/ha per SD",
                         "p_value": model.pvalues[variable], "n_rows": int(model.nobs)})
    return pd.DataFrame(rows)


def main():
    data = load_data()

    # --- 1. how much does each group of variables add? -------------------------
    models = {
        "Effects only (district + year-season)": fit(data, []),
        "+ climate": fit(data, CLIMATE_FEATURES),
        "+ farming practices and area": fit(data, PRACTICE_FEATURES),
        "+ climate + farming practices": fit(data, ALL_VARIABLES),
    }
    r2 = pd.DataFrame({"model": list(models),
                       "R2": [m.rsquared for m in models.values()],
                       "adjusted_R2": [m.rsquared_adj for m in models.values()]}).round(3)

    # --- 2. coefficients of the full model ---------------------------------------
    full = models["+ climate + farming practices"]
    coefficients = coefficient_table(full, ALL_VARIABLES).round(3)

    # --- 3. are the groups significant together? (Wald test) ---------------------
    def group_test(names):
        test = full.wald_test(", ".join(f"{n} = 0" for n in names), use_f=True, scalar=True)
        return round(float(test.pvalue), 4)
    groups = pd.DataFrame({
        "group": ["climate variables", "farming practices and area"],
        "p_value_all_zero": [group_test(CLIMATE_FEATURES), group_test(PRACTICE_FEATURES)],
    })

    # --- 4. robustness checks -------------------------------------------------------
    robustness = robustness_checks(data).round(3)

    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    r2.to_csv(TABLE_DIR / "panel_r2.csv", index=False)
    coefficients.to_csv(TABLE_DIR / "panel_coefficients.csv", index=False)
    groups.to_csv(TABLE_DIR / "panel_group_tests.csv", index=False)
    robustness.to_csv(TABLE_DIR / "panel_robustness.csv", index=False)

    print("R-squared of each model:\n", r2.to_string(index=False))
    print("\nCoefficients (kg/ha per 1 SD):\n", coefficients.to_string(index=False))
    print("\nJoint significance:\n", groups.to_string(index=False))
    key = ["inorganic_fertilizer_pct_farmers", "irrigation_pct_farmers",
           "tmax_flowering_c", "organic_fertilizer_pct_farmers"]
    summary = robustness[robustness["variable"].isin(key)].pivot_table(
        index="version", columns="variable", values=["effect", "p_value"])
    print("\nRobustness of the key results:\n", summary.round(3).to_string())


if __name__ == "__main__":
    main()
