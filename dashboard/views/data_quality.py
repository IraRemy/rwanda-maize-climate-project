"""
Data Quality & Model Monitoring (administration).

  Data quality      "Can I trust this table, and where did each value come from?"
  Coverage          missing values, years, districts and seasons
  Model             the model in use: version, years, real test metrics, inputs and their ranges
  Monitoring        how its estimates compared with actual yields, and a check of new actual
                    yields against this session's predictions. The model never updates itself.
"""

import io

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.controls import fmt
from dashboard.services import data, model
from dashboard.components.charts import GREEN, GREEN_LIGHT, GREY, GREY_LIGHT
from dashboard.utils.i18n import t, variable_name

# Survey variables used by the models; the others are kept for comparison only.
USED = {"maize_yield_kg_ha", "maize_harvested_area_ha", "organic_fertilizer_pct_plots",
        "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"}
CLIMATE_SOURCE = {"rain": "CHIRPS", "rainy": "CHIRPS", "max": "CHIRPS", "dry": "CHIRPS",
                  "tmax": "ERA5-Land", "tmin": "ERA5-Land", "tavg": "ERA5-Land", "hot": "ERA5-Land"}
DOWNLOADS = [  # file under outputs/dataset/, description key
    ("rwanda_maize_integrated_2018_2025.csv", "dl_integrated"),
    ("data_dictionary.csv", "dl_dictionary"),
    ("validation_checks.csv", "dl_checks"),
    ("logs/sas_extraction_log.csv", "dl_extraction"),
    ("logs/district_name_mapping.csv", "dl_mapping"),
    ("logs/raw_manifest.csv", "dl_manifest"),
    ("logs/sas_value_repairs.csv", "dl_repairs"),
    ("coverage_by_year_season.csv", "dl_coverage"),
]


def render():
    st.title("Data Quality & Model Monitoring")
    quality_tab, coverage_tab, model_tab, monitor_tab = st.tabs(
        ["Data quality", "Coverage and missing values", "Model", "Monitoring"])
    with quality_tab:
        quality()
    with coverage_tab:
        coverage()
    with model_tab:
        model_card()
    with monitor_tab:
        monitoring()


def coverage():
    df = data.read_dataset(data.INTEGRATED_FILE.name)
    cols = st.columns(4)
    cols[0].metric("Rows", len(df))
    cols[1].metric("Districts", df["district"].nunique())
    cols[2].metric("Years", f"{df['year'].min()}-{df['year'].max()}")
    cols[3].metric("Seasons", ", ".join(sorted(df["season"].unique())))
    missing = df.isna().sum().rename("missing").to_frame()
    missing["present"] = len(df) - missing["missing"]
    missing["share_missing"] = (missing["missing"] / len(df)).round(3)
    missing = missing.reset_index(names="column")
    missing.insert(1, "meaning", missing["column"].map(variable_name))
    st.markdown("**Missing values by column**")
    st.dataframe(missing, hide_index=True, width="stretch")
    st.caption("Missing values are never filled in the dataset. Farmer-share columns (% farmers) start in "
               "2019 and irrigation by plot exists only for 2019; the models use the complete columns.")
    grid = df.groupby(["year", "season"]).size().unstack()
    st.markdown("**Districts per year and season**")
    st.dataframe(grid, width="stretch")


def model_card():
    info = model.info()
    st.markdown(f"**{info['name']}** · version `{info['version']}` · scikit-learn {info['sklearn_version']} · "
                f"saved {info['created']}" + (" · rebuilt at start-up" if info["source"] == "rebuilt" else ""))
    st.caption(f"Trained on {info['n_train']} district-seasons ({info['training_years']}), tested on "
               f"{info['n_test']} unseen ones ({info['test_years']}). Identical to the Stage 5 model: its "
               f"test predictions match outputs/tables/test_predictions.csv within "
               f"{info['max_gap_vs_stage5']:.2f} kg/ha. Ridge penalty: A = {info['alpha']['A']}, "
               f"B = {info['alpha']['B']}.")
    m = info["metrics"]
    cols = st.columns(4)
    for col, (name, value) in zip(cols, [("RMSE", f"{m['RMSE']:.1f} kg/ha"), ("MAE", f"{m['MAE']:.1f} kg/ha"),
                                         ("MAPE", f"{m['MAPE_%']:.1f}%"), ("R²", f"{m['R2']:.3f}")]):
        col.metric(f"Test {name}", value)
    by_season = pd.DataFrame(info["metrics_by_season"]).T.round(3)
    by_season["8 in 10 errors between"] = [f"{info['error_range'][s]['p10']:+.0f} and "
                                          f"{info['error_range'][s]['p90']:+.0f} kg/ha" for s in by_season.index]
    st.dataframe(by_season, width="stretch")
    comparison = data.read_table("model_comparison.csv")
    rule = comparison[comparison["model"] == "Baseline: same as last year"]["RMSE"].iloc[0]
    st.caption(f"Metrics come from Stage 5 (outputs/tables/model_comparison*.csv). The simple rule 'same as "
               f"last year' had RMSE {rule:.0f} kg/ha on the same rows; see About the Project for whether "
               "the difference is real.")
    st.markdown("**Inputs required by the model, in order**")
    rows = [{"#": i + 1, "input": f, "meaning": variable_name(f),
             "lowest seen (2019-2025)": round(lo, 2), "highest seen": round(hi, 2)}
            for i, (f, (lo, hi)) in enumerate(info["input_ranges"].items())]
    st.dataframe(rows, hide_index=True, width="stretch")
    st.caption("Values outside these ranges are accepted but flagged as extrapolation; impossible values "
               "(e.g. a share above 100% or more rainy days than days in the season) are refused.")
    history = st.session_state.get("prediction_history", [])
    flagged = sum(1 for r in history if r["warnings"])
    st.markdown(f"**Input validation in this session:** {len(history)} predictions, {flagged} with at least "
                "one value outside the observed range.")


def monitoring():
    st.markdown("**Estimates against actual yields on the test seasons (2024-2025)**")
    test = data.read_table("test_predictions.csv")
    column = "Ridge | A. All + last year's yield | separate seasons"
    fig = go.Figure()
    for season in ["A", "B"]:
        part = test[test["season"] == season]
        fig.add_scatter(x=part[column], y=part["actual"], mode="markers", name=f"Season {season}",
                        marker=dict(color=charts.SEASON_COLORS[season], size=8, opacity=0.75),
                        text=part["district"] + " " + part["year"].astype(str),
                        hovertemplate="%{text}<br>estimate %{x:,.0f} · actual %{y:,.0f} kg/ha<extra></extra>")
    top = float(max(test[column].max(), test["actual"].max())) * 1.05
    fig.add_scatter(x=[0, top], y=[0, top], mode="lines", name="Perfect estimate",
                    line=dict(color="#999", dash="dot"))
    fig.update_xaxes(title="Model estimate (kg/ha)")
    fig.update_yaxes(title="Actual yield (kg/ha)")
    charts.show(charts.style(fig, height=380))
    errors = pd.DataFrame({"year": test["year"], "season": test["season"],
                           "error": test["actual"] - test[column]})
    by_year = errors.groupby(["year", "season"])["error"].agg(
        mean_error="mean", rmse=lambda e: float(np.sqrt((e ** 2).mean())))
    st.dataframe(by_year.round(1), width="stretch")
    worst = by_year["rmse"].idxmax()
    st.caption(f"Mean error above 0 means the model underestimated. It missed most in Season {worst[1]} "
               f"{worst[0]} (RMSE {by_year['rmse'].max():.0f} kg/ha).")

    st.markdown("**Compare new actual yields with this session's predictions**")
    st.caption("Upload a CSV with columns district, year, season, actual_kg_ha (at most 2 MB). It is checked "
               "and compared in memory only; nothing is stored and the model is not changed.")
    upload = st.file_uploader("Actual yields (CSV)", type=["csv"])
    if upload is None:
        return
    try:
        actual = pd.read_csv(io.BytesIO(upload.getvalue()), nrows=5000)
    except Exception:
        st.error("The file could not be read as CSV.")
        return
    problems = check_upload(actual)
    if problems:
        for problem in problems:
            st.error(problem)
        return
    actual = actual.assign(year=actual["year"].astype(int), season=actual["season"].astype(str))
    history = pd.DataFrame([{"district": r["district"], "year": r["year"], "season": r["season"],
                             "estimate_kg_ha": r["estimate"], "time": r["time"]}
                            for r in st.session_state.get("prediction_history", [])])
    if history.empty:
        st.info("The file is valid, but there are no predictions in this session to compare with.")
        return
    merged = history.merge(actual[["district", "year", "season", "actual_kg_ha"]],
                           on=["district", "year", "season"])
    if merged.empty:
        st.info("No prediction in this session matches a row of the file.")
        return
    merged["error_kg_ha"] = merged["actual_kg_ha"] - merged["estimate_kg_ha"]
    st.dataframe(merged.round(1), hide_index=True, width="stretch")
    st.metric("Mean absolute error of these predictions", f"{fmt(merged['error_kg_ha'].abs().mean())} kg/ha")


def check_upload(actual):
    """Problems with an uploaded file of actual yields (empty list = valid)."""
    needed = {"district", "year", "season", "actual_kg_ha"}
    missing = needed - set(actual.columns)
    if missing:
        return [f"Missing columns: {', '.join(sorted(missing))}"]
    problems = []
    unknown = set(actual["district"].astype(str)) - set(data.DISTRICT_PROVINCE)
    if unknown:
        problems.append(f"Unknown districts: {', '.join(sorted(unknown)[:5])}")
    if not actual["season"].astype(str).isin(["A", "B"]).all():
        problems.append("Season must be A or B (Season C is outside the study).")
    values = pd.to_numeric(actual["actual_kg_ha"], errors="coerce")
    if values.isna().any() or not values.between(0, 10000).all():
        problems.append("actual_kg_ha must be numbers between 0 and 10,000.")
    if not pd.to_numeric(actual["year"], errors="coerce").between(2000, 2100).all():
        problems.append("year must be a year such as 2026.")
    return problems


def quality():
    title, button = st.columns([4, 1], vertical_alignment="bottom")
    with title:
        st.caption(t("quality_sub"))
    with button:
        path = data.INTEGRATED_FILE
        st.download_button(t("download_dataset"), path.read_bytes(), file_name=path.name,
                           mime="text/csv", type="primary")

    checks_banner()

    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.subheader(t("coverage_title"))
        charts.show(coverage_chart())
    with right, st.container(border=True):
        definition_check()

    with st.container(border=True):
        trace_value()

    with st.container(border=True):
        head, side = st.columns([3, 1])
        head.subheader(t("repairs_title"))
        side.caption(t("repairs_side"))
        repairs = data.read_dataset("logs/sas_value_repairs.csv")
        table = repairs.assign(
            season=repairs["year"].astype(str) + " " + repairs["season"],
            variable=repairs["variable"].map(variable_name),
            source=repairs["source_file"].str.extract(r"(\d{4})")[0].radd("SAS ")
            + ", " + repairs["source_sheet"],
            cells=repairs["raw_yes_cell"].astype(str) + " / " + repairs["raw_no_cell"].astype(str),
            now=repairs["repaired_value"].astype(str) + " (" + repairs["rule"] + ")")
        st.dataframe(table[["district", "season", "variable", "source", "cells", "now"]].rename(
            columns={"district": t("district"), "season": t("season"), "variable": t("variable"),
                     "source": t("source"), "cells": t("yes_no_cells"), "now": t("value_now")}),
            hide_index=True, width="stretch")

    with st.container(border=True):
        st.subheader(t("downloads_title"))
        cols = st.columns(4)
        for i, (name, key) in enumerate(DOWNLOADS):
            path = data.DATASET_DIR / name
            if not path.exists():
                continue
            with cols[i % 4]:
                st.download_button(path.name, path.read_bytes(), file_name=path.name,
                                   mime="text/csv", key="dl_" + name, width="stretch")
                st.caption(t(key))


def checks_banner():
    checks = data.read_dataset("validation_checks.csv")
    passed = int((checks["result"] == "PASS").sum())
    chips, start = [], 0
    for group, size in data.CHECK_GROUPS:
        ok = (checks["result"].iloc[start:start + size] == "PASS").all()
        chips.append(f'<span class="chip">{"✓" if ok else "✗"} <b>{size}</b> {t("group_" + group.replace(" ", "_"))}</span>')
        start += size
    kind = "ok" if passed == len(checks) else "flag"
    st.markdown(f'<div class="{kind}"><b style="font-size:1.2rem">'
                f'{t("checks_banner", passed=passed, total=len(checks))}</b><br>'
                f'<span class="muted">{t("checks_banner_sub")}</span><br>{"".join(chips)}</div>',
                unsafe_allow_html=True)
    with st.expander(t("see_checks")):
        st.dataframe(checks.rename(columns={"check": t("check"), "result": t("result"),
                                            "detail": t("detail")}),
                     hide_index=True, width="stretch")


def coverage_chart():
    """Which survey variable exists in which SAS year: used, kept for comparison, or absent."""
    coverage = data.read_dataset("source_coverage.csv").set_index("variable")
    order = [v for v in ["maize_yield_kg_ha", "maize_harvested_area_ha",
                         "inorganic_fertilizer_pct_plots", "inorganic_fertilizer_pct_farmers",
                         "organic_fertilizer_pct_plots", "organic_fertilizer_pct_farmers",
                         "irrigation_pct_farmers", "irrigation_pct_plots"] if v in coverage.index]
    coverage = coverage.loc[order]
    z = [[(2 if v in USED else 1) if cell == "yes" else 0 for cell in coverage.loc[v]] for v in order]
    status = {0: t("cov_absent"), 1: t("cov_comparison"), 2: t("cov_used")}
    fig = go.Figure(go.Heatmap(
        z=z, x=[str(y) for y in coverage.columns], y=[variable_name(v) for v in order],
        zmin=0, zmax=2, xgap=3, ygap=3, showscale=False,
        colorscale=[[0, GREY_LIGHT], [0.33, GREY_LIGHT], [0.34, GREEN_LIGHT], [0.66, GREEN_LIGHT],
                    [0.67, GREEN], [1, GREEN]],
        customdata=[[status[c] for c in r] for r in z],
        hovertemplate="%{y}, %{x}: %{customdata}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(side="top")
    for value, color in [(2, GREEN), (1, GREEN_LIGHT), (0, GREY_LIGHT)]:
        fig.add_scatter(x=[None], y=[None], mode="markers", name=status[value],
                        marker=dict(size=12, symbol="square", color=color))
    fig = charts.style(fig, height=360)
    fig.update_layout(legend=dict(y=-0.12, yanchor="top"))
    return fig


def definition_check():
    """National average of each practice as % of farmers and as % of plots, per year."""
    check = data.read_dataset("definition_check.csv")
    practices = list(check["practice"].unique())
    practice = st.selectbox(t("practice"), practices, index=practices.index("inorganic_fertilizer")
                            if "inorganic_fertilizer" in practices else 0,
                            format_func=lambda p: t("practice_" + p))
    st.subheader(t("definition_title", practice=t("practice_" + practice)))
    st.caption(t("definition_sub"))
    rows = check[check["practice"] == practice].set_index("year")
    fig = go.Figure()
    fig.add_bar(y=rows.index.astype(str), x=rows["mean_pct_farmers"], orientation="h",
                name=t("pct_farmers"), marker_color=GREY)
    fig.add_bar(y=rows.index.astype(str), x=rows["mean_pct_plots"], orientation="h",
                name=t("pct_plots_used"), marker_color=GREEN)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(ticksuffix="%")
    fig.update_layout(barmode="group", bargap=0.3)
    charts.show(charts.style(fig, height=330))

    jumps = []
    for column, label in [("mean_pct_farmers", t("pct_farmers")), ("mean_pct_plots", t("pct_plots"))]:
        series = rows[column].dropna()
        for year in series.index[1:]:
            if abs(series[year] - series[year - 1]) >= 15:
                jumps.append(t("jump_in", what=label, year=year,
                               before=f"{series[year - 1]:.0f}", now=f"{series[year]:.0f}"))
    if jumps:
        charts.note("; ".join(jumps) + ". " + t("flagged"))


def trace_value():
    """Pick any cell of the dataset and see its value and where it came from."""
    st.subheader(t("trace_title"))
    st.caption(t("trace_sub"))
    df = data.integrated()
    columns = [c for c in data.read_dataset(data.INTEGRATED_FILE.name).columns
               if c not in ("district", "year", "season")]
    c1, c2, c3, c4 = st.columns([2, 1, 1, 3])
    district = c1.selectbox(t("district"), sorted(df["district"].unique()), key="trace_d")
    year = c2.selectbox(t("year"), sorted(df["year"].unique(), reverse=True), key="trace_y")
    season = c3.selectbox(t("season"), ["A", "B"], key="trace_s")
    column = c4.selectbox(t("variable"), columns, key="trace_v", format_func=variable_name)

    value = df[(df["district"] == district) & (df["year"] == year)
               & (df["season"] == season)][column].iloc[0]
    log = data.read_dataset("logs/sas_extraction_log.csv")
    source = log[(log["year"] == year) & (log["season"] == season) & (log["variable"] == column)]
    repairs = data.read_dataset("logs/sas_value_repairs.csv")
    repair = repairs[(repairs["district"] == district) & (repairs["year"] == year)
                     & (repairs["season"] == season) & (repairs["variable"] == column)]

    if value != value:
        shown = t("missing_value")
    else:
        shown = f"{value:,.2f}"
    if not source.empty:
        where = t("trace_sas", file=source["source_file"].iloc[0], sheet=source["source_sheet"].iloc[0])
    else:
        where = t("trace_climate", source=CLIMATE_SOURCE.get(column.split("_")[0], "-"))
    lines = f"<b style='font-size:1.4rem'>{shown}</b><br>{where}"
    if not repair.empty:
        r = repair.iloc[0]
        lines += "<br>" + t("trace_repair", yes=r["raw_yes_cell"], no=r["raw_no_cell"], rule=r["rule"])
    st.markdown(f'<div class="info">{lines}</div>', unsafe_allow_html=True)
