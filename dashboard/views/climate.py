"""
Climate Insights (government): rainfall and temperature over time and across districts,
their relationship with maize yield, and the weather in each district's poor seasons.

Two views of every relationship:
  all district-seasons   compares districts with each other (a dry district vs a wet one)
  within districts       compares each season with the same district's other seasons,
                         which is closer to "what happens in a drier or hotter season"
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import GOLD, GREEN, RED_TEXT
from dashboard.components.controls import data_download, filters, fmt
from dashboard.services import analytics as an
from dashboard.services import data
from dashboard.utils.i18n import variable_name

TARGET = an.TARGET
UNITS = {"rain_total_mm": "mm", "rainy_days": "days", "rain_max_day_mm": "mm", "max_dry_spell_days": "days",
         "tmax_mean_c": "°C", "tmin_mean_c": "°C", "tavg_mean_c": "°C", "hot_days": "days",
         "rain_flowering_mm": "mm", "dry_spell_flowering_days": "days", "tmax_flowering_c": "°C"}


def label(v):
    return f"{variable_name(v)} ({UNITS.get(v, '')})"


def render():
    st.title("Climate Insights")
    st.caption("Rainfall from CHIRPS and temperature from ERA5-Land, averaged over each district and "
               "season. Correlation is not causation: a variable that moves with yield may not cause it.")
    df = data.integrated()
    years, seasons, districts = filters(df, "climate")
    sel = an.filtered(df, years, seasons, districts)

    trends, districts_tab, relation, poor = st.tabs(
        ["Trends", "Districts compared", "Climate and yield", "Poor seasons"])

    with trends:
        left, right = st.columns(2)
        national = sel.groupby(["year", "season"])[["rain_total_mm", "tavg_mean_c", "tmax_mean_c",
                                                    "rainy_days"]].mean().reset_index()
        for col, column, title in [(left, "rain_total_mm", "Season rainfall (mm)"),
                                   (right, "tavg_mean_c", "Mean temperature (°C)")]:
            fig = go.Figure()
            for season in seasons:
                part = national[national["season"] == season]
                fig.add_scatter(x=part["year"], y=part[column], mode="lines+markers", name=f"Season {season}",
                                line=dict(color=charts.SEASON_COLORS[season], width=3))
            fig.update_layout(title=title)
            fig.update_xaxes(dtick=1)
            with col:
                charts.show(charts.style(fig, height=320))
        st.caption("Season A runs September-February (182 days), Season B March-June (122 days), so "
                   "Season A totals are naturally larger.")
        st.markdown("**Rainfall spread by year**: each box is the 30 districts' season rainfall.")
        fig = go.Figure()
        for season in seasons:
            part = sel[sel["season"] == season]
            fig.add_box(x=part["year"], y=part["rain_total_mm"], name=f"Season {season}",
                        marker_color=charts.SEASON_COLORS[season])
        fig.update_layout(boxmode="group")
        fig.update_yaxes(title="Season rainfall (mm)")
        charts.show(charts.style(fig, height=330))
        data_download(national.round(2), "climate_trends")

    with districts_tab:
        by_district = sel.groupby("district").agg(
            rain=("rain_total_mm", "mean"), rain_sd=("rain_total_mm", "std"),
            temp=("tavg_mean_c", "mean"), temp_sd=("tavg_mean_c", "std"),
            dry_spell=("max_dry_spell_days", "mean"), yield_=(TARGET, "mean")).reset_index()
        left, right = st.columns(2)
        with left:
            r = by_district.sort_values("rain", ascending=False)
            charts.show(charts.hbar(list(r["district"]), list(r["rain"]), [GREEN] * len(r),
                                    title="Average season rainfall (mm)"))
        with right:
            r = by_district.sort_values("temp", ascending=False)
            charts.show(charts.hbar(list(r["district"]), list(r["temp"]), [GOLD] * len(r),
                                    number_format=",.1f", title="Average temperature (°C)"))
        st.markdown("**Variability**: how much rainfall and temperature change from season to season "
                    "(standard deviation) in each district.")
        st.dataframe(by_district.round(1).rename(columns={
            "rain": "rain mm", "rain_sd": "rain SD", "temp": "temp °C", "temp_sd": "temp SD",
            "dry_spell": "longest dry spell (days)", "yield_": "yield kg/ha"}),
            hide_index=True, width="stretch")
        data_download(by_district.round(2), "district_climate")

    with relation:
        relation_tab(sel)

    with poor:
        table, n_poor = an.low_yield_conditions(sel, an.CLIMATE)
        st.markdown(f"A district's **poor seasons** are the {n_poor} district-seasons whose yield was in "
                    "the lowest quarter of that district's own record for the season. Below, the weather "
                    "in those seasons is compared with the same districts' other seasons (difference from "
                    "each district's normal).")
        table = table.assign(variable=table["variable"].map(label))
        st.dataframe(table.round(3), hide_index=True, width="stretch", column_config={
            "poor_seasons": st.column_config.NumberColumn("Poor seasons", format="%+.2f"),
            "other_seasons": st.column_config.NumberColumn("Other seasons", format="%+.2f"),
            "difference": st.column_config.NumberColumn("Difference", format="%+.2f"),
            "p_value": st.column_config.NumberColumn("p-value (Welch t-test)", format="%.3f")})
        rain = table.set_index("variable").loc[label("rain_total_mm")]
        direction = "more" if rain["difference"] > 0 else "less"
        charts.note(f"In this data, poor seasons had on average <b>{fmt(abs(rain['difference']))} mm "
                    f"{direction}</b> rainfall than the same district's other seasons "
                    f"(p = {rain['p_value']:.3f}). Low yields were not mainly a drought story here; the "
                    "project's models also found that weather explained little of the yield changes.",
                    "info")
        sensitivity = an.dry_sensitivity(sel).reset_index()
        sensitive = sensitivity[sensitivity["share"] > 0.5].sort_values("share", ascending=False)
        st.markdown("**Districts where yield was below normal in most of their driest seasons**")
        if sensitive.empty:
            st.caption("No district for these filters.")
        else:
            st.dataframe(sensitive.rename(columns={"dry": "driest seasons", "low_in_dry": "of which below median",
                                                   "share": "share"}).round(2), hide_index=True)
        st.caption("Driest seasons = lowest quarter of the district's own rainfall record for that season.")
        data_download(table.round(4), "poor_season_conditions")


def relation_tab(sel):
    """Climate variables against yield: correlations, scatter plot and heatmap."""
    mode = st.radio("Compare", ["within", "pooled"], horizontal=True,
                    format_func=lambda m: {"within": "Within districts (season to season)",
                                           "pooled": "All district-seasons"}[m])
    corr = an.correlations(sel, an.CLIMATE, mode)
    if corr.empty:
        st.info("Not enough data for correlations with these filters. "
                + ("Within districts needs at least two years, so each season can be compared "
                   "with the district's other seasons." if mode == "within" else
                   "At least 10 district-seasons are needed."))
        return
    left, right = st.columns([2, 3])
    with left:
        st.markdown("**Correlation of each climate variable with yield**")
        colors = [GREEN if r > 0 else RED_TEXT for r in corr["r"]]
        charts.show(charts.hbar([variable_name(v) for v in corr["variable"]], list(corr["r"]),
                                colors, number_format="+.2f"))
        significant = corr[corr["p_value"] < 0.05]
        st.caption(f"{len(significant)} of {len(corr)} correlations have p < 0.05 "
                   f"(n = {corr['n'].max()} district-seasons). r ranges from -1 to +1; values near 0 "
                   "mean no linear relationship.")
    with right:
        options = list(corr["variable"])
        x_var = st.selectbox("Climate variable", options, format_func=label)
        frame = an.within(sel, [x_var, TARGET]) if mode == "within" else sel[[x_var, TARGET]]
        names = sel["district"] + " " + sel["year"].astype(str) + sel["season"]
        suffix = " (difference from district average)" if mode == "within" else ""
        charts.show(charts.scatter_trend(frame[x_var], frame[TARGET], names, label(x_var) + suffix,
                                         "Yield (kg/ha)" + suffix))
    st.markdown("**Correlation heatmap**")
    variables = ["rain_total_mm", "rainy_days", "max_dry_spell_days", "rain_flowering_mm",
                 "tmax_mean_c", "tmin_mean_c", "tavg_mean_c", "tmax_flowering_c", TARGET]
    matrix = an.correlation_matrix(sel, variables, mode)
    charts.show(charts.heatmap(matrix, [variable_name(v) for v in variables]))
    data_download(corr.round(4), "climate_yield_correlations")
