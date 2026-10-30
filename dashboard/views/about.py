"""
About the Project: objective, scope, data, methods, evaluation and limitations. All
metrics are read from the pipeline's result tables, not typed in.
"""

import streamlit as st

from dashboard.components.controls import fmt
from dashboard.config import APP_NAME
from dashboard.services import data, model
from dashboard.utils.i18n import t, tx, variable_name


def render():
    st.title(tx("About the Project", "Ibyerekeye umushinga", "À propos du projet"))
    st.markdown(f"**{APP_NAME}** · {t('tagline')}")
    st.caption(t("not_affiliated"))

    df = data.integrated()
    info = model.info()
    comparison = data.read_table("model_comparison.csv")
    boot = data.read_table("model_difference_bootstrap.csv")
    holdout = data.read_table("district_holdout.csv")
    checks = data.read_dataset("validation_checks.csv")

    st.header("Objective")
    st.markdown("To build a reproducible data-integration pipeline that combines agricultural survey and "
                "climate data for Rwanda, and to use it to (1) estimate district maize yield with machine "
                "learning and (2) understand how rainfall, temperature and farming practices relate to yield.")

    st.header("Scope")
    st.markdown(f"- **Where:** all {df['district'].nunique()} districts of Rwanda (GADM 4.1 boundaries).\n"
                f"- **When:** {df['year'].min()}-{df['year'].max()}, **Season A** (September-February) and "
                "**Season B** (March-June). Season C is outside the study: maize is grown in Seasons A and B.\n"
                f"- **Unit:** one row per district, year and season ({len(df)} rows). Yield is in kg of grain "
                "per hectare.")

    st.header("Data sources")
    st.markdown("- **NISR Seasonal Agricultural Survey** (2018-2025 annual reports): maize yield, harvested "
                "area, organic and mineral fertilizer use, irrigation.\n"
                "- **CHIRPS** daily rainfall (about 5 km), averaged over each district.\n"
                "- **ERA5-Land** daily temperature, averaged over each district.\n"
                "- **GADM 4.1** district boundaries.")

    st.header("Variables")
    dictionary = data.read_dataset("data_dictionary.csv")
    st.dataframe(dictionary[["column", "description", "unit", "source"]], hide_index=True, width="stretch",
                 height=300)

    st.header("Preprocessing")
    passed = int((checks["result"] == "PASS").sum())
    st.markdown("One command (`python main.py`) rebuilds everything from the original files: the raw files "
                "are checked against recorded checksums; the survey tables (whose layout changes every year) "
                "are extracted and district names standardised; daily climate is cleaned and summarised per "
                "district and season (including the flowering months); everything is merged and "
                f"checked by **{passed} of {len(checks)} automatic validation checks** that passed before any "
                "modelling. Missing values are never filled; 2019 Yes/No cells were repaired from the source "
                "and logged. See the Data Quality page for every check and the source of each value.")

    st.header("Analysis")
    st.markdown("- **Exploratory analysis:** trends, distributions, district and season comparisons.\n"
                "- **Correlations:** across all district-seasons and within districts (each season against "
                "the same district's normal).\n"
                "- **Panel regression:** yield on climate and practices with district and year-season "
                "effects and errors clustered by district, plus five robustness versions.")

    st.header("Machine learning")
    st.markdown("Models (Ridge, Random Forest, Gradient Boosting) were trained on **2018-2023** and tested on "
                "**2024-2025**, years they never saw. Settings were tuned with walk-forward validation inside "
                "the training years. Seven feature sets were compared, and every model had to beat simple "
                "baselines.")
    rule = comparison[comparison["model"] == "Baseline: same as last year"].iloc[0]
    district_avg = comparison[comparison["model"] == "Baseline: district-season average"].iloc[0]
    m = info["metrics"]
    cols = st.columns(4)
    cols[0].metric("Model used here: test RMSE", f"{m['RMSE']:.0f} kg/ha")
    cols[1].metric("Test R²", f"{m['R2']:.2f}")
    cols[2].metric("'Same as last year': RMSE", f"{rule['RMSE']:.0f} kg/ha")
    cols[3].metric("District average: RMSE", f"{district_avg['RMSE']:.0f} kg/ha")
    st.markdown(f"The dashboard uses **{info['name']}** (version `{info['version']}`), the most accurate model "
                f"on the test years. Its inputs: {', '.join(variable_name(f) for f in info['input_ranges'])}.")
    st.markdown("**Are the differences real?** (bootstrap over districts)")
    for r in boot.itertuples():
        st.markdown(f"- {r.question} Difference {r.difference:+.0f} kg/ha, 95% interval {r.ci_low:+.0f} to "
                    f"{r.ci_high:+.0f}: **{r.conclusion}**.")
    best = holdout[~holdout["model"].str.startswith("Baseline")].iloc[0]
    st.markdown(f"**Unseen districts:** without a district's own history, the best model ({best['model']}) had "
                f"RMSE {fmt(best['RMSE'])} kg/ha, close to simple averages.")

    st.header("Limitations")
    st.markdown("- Eight years and 30 districts are a small sample; estimates carry a real error (see the "
                "predictor's range).\n"
                "- The survey gives practices as district shares, not per farmer, so results describe "
                "districts, not individual fields.\n"
                "- The national 2024 Season A jump is not explained by the data, and the survey's fertilizer "
                "measures change in 2023 and 2025.\n"
                "- Weather explained little of the yield changes; soil, seed, prices and pests are not in the "
                "data.\n"
                "- All relationships are associations from observational data, not proof of cause.\n"
                "- Predictions for years after 2025 extend the model's trend beyond the tested years.")
