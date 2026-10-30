"""
Data quality and provenance (NISR data team).

"Can I trust this table, and where did each value come from?"
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.services import data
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
    title, button = st.columns([4, 1], vertical_alignment="bottom")
    with title:
        st.title(t("nav_quality"))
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
