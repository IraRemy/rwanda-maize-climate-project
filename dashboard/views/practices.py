"""
Farming Practices (government): fertilizer and irrigation across districts and over time,
and how they relate to maize yield.

The survey gives each practice as a district share (% of maize plots or % of farmers), not
farmer-level records. So "high adoption" compares district-seasons where many plots used a
practice with district-seasons where few did; it cannot compare individual farmers.
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import GREEN, GREEN_LIGHT, GREY
from dashboard.components.controls import data_download, filters, fmt
from dashboard.services import analytics as an
from dashboard.services import data
from dashboard.utils.i18n import variable_name

TARGET = an.TARGET
LABELS = {"inorganic_fertilizer_pct_plots": "Mineral fertilizer (% of maize plots)",
          "organic_fertilizer_pct_plots": "Organic fertilizer (% of maize plots)",
          "irrigation_pct_farmers": "Irrigation (% of farmers, any crop)"}


def render():
    st.title("Farming Practices")
    st.caption("Fertilizer and irrigation from the NISR Seasonal Agricultural Survey. Practices are "
               "district shares, so every comparison is between district-seasons, not farmers. "
               "Associations here are not proof that a practice causes higher yield.")
    df = data.integrated()
    years, seasons, districts = filters(df, "practices")
    sel = an.filtered(df, years, seasons, districts)
    practice = st.radio("Practice", list(LABELS), format_func=LABELS.get, horizontal=True)

    adoption, relation, panel = st.tabs(["Adoption", "Practice and yield", "Within-district analysis"])

    with adoption:
        left, right = st.columns(2)
        with left:
            by_district = sel.groupby("district")[practice].mean().sort_values(ascending=False)
            charts.show(charts.hbar(list(by_district.index), list(by_district.values),
                                    [GREEN] * len(by_district), number_format=",.1f",
                                    title=f"{LABELS[practice]}, district average"))
        with right:
            trend = sel.groupby(["year", "season"])[practice].mean().reset_index()
            fig = go.Figure()
            for season in seasons:
                part = trend[trend["season"] == season]
                fig.add_scatter(x=part["year"], y=part[practice], mode="lines+markers", name=f"Season {season}",
                                line=dict(color=charts.SEASON_COLORS[season], width=3))
            fig.update_layout(title="National average over time (%)")
            fig.update_yaxes(title="%", rangemode="tozero")
            fig.update_xaxes(dtick=1)
            charts.show(charts.style(fig, height=380))
            if practice == "inorganic_fertilizer_pct_plots":
                charts.note("The national share of plots with mineral fertilizer jumps in 2025 (about 29% "
                            "to 54%), and the share of farmers jumps in 2023. These look like changes in "
                            "how the survey measured it; compare across those years with care (see Data "
                            "Quality).")
            season_table = sel.groupby("season")[practice].mean()
            st.caption(" · ".join(f"Season {s}: {fmt(v, 1)}%" for s, v in season_table.items()))
        data_download(sel.groupby(["district", "year", "season"])[practice].mean().reset_index(),
                      f"{practice}_by_district")

    with relation:
        relation_tab(sel, practice)

    with panel:
        coefs = data.read_table("panel_coefficients.csv")
        robust = data.read_table("panel_robustness.csv")
        st.markdown("The project's **panel regression** compares each district with itself over time and "
                    "removes national shocks of each season (district and year-season effects, errors "
                    "clustered by district). Effects are per one standard deviation of each variable.")
        practice_rows = coefs[coefs["variable"].isin(list(LABELS) + ["log_harvested_area"])]
        fig = go.Figure(go.Scatter(
            x=practice_rows["coef_kg_ha_per_SD"], y=[variable_name(v) for v in practice_rows["variable"]],
            mode="markers", marker=dict(size=12, color=[GREEN if lo > 0 or hi < 0 else GREY for lo, hi in
                                                        zip(practice_rows["ci_low"], practice_rows["ci_high"])]),
            error_x=dict(type="data", symmetric=False,
                         array=practice_rows["ci_high"] - practice_rows["coef_kg_ha_per_SD"],
                         arrayminus=practice_rows["coef_kg_ha_per_SD"] - practice_rows["ci_low"], color=GREY),
            hovertemplate="%{y}: %{x:+,.0f} kg/ha per SD<extra></extra>"))
        fig.add_vline(x=0, line_color=charts.INK_SOFT)
        fig.update_xaxes(title="Change in yield per standard deviation (kg/ha), 95% interval")
        charts.show(charts.style(fig, height=300, legend=False))
        rows = []
        for r in practice_rows.itertuples():
            versions = robust[robust["variable"] == r.variable]
            holds = ((versions["effect"] * r.coef_kg_ha_per_SD > 0) & (versions["p_value"] < 0.05)).sum()
            rows.append({"variable": variable_name(r.variable), "kg/ha per SD": round(r.coef_kg_ha_per_SD, 1),
                         "95% interval": f"{r.ci_low:+.0f} to {r.ci_high:+.0f}", "p-value": round(r.p_value, 3),
                         "significant in robustness checks": f"{holds} of {versions['version'].nunique()}"})
        st.dataframe(rows, hide_index=True, width="stretch")
        clear = [variable_name(r.variable) for r in practice_rows.itertuples() if r.ci_low > 0 or r.ci_high < 0]
        st.caption("Green: the 95% interval excludes zero. Clear associations: "
                   + (", ".join(clear) if clear else "none") + ". These are associations; other things "
                   "that come with a practice (seed, advice, market access) may play a part.")


def relation_tab(sel, practice):
    """Yield in district-seasons with low, middle and high adoption of the practice."""
    mode = st.radio("Compare", ["pooled", "within"], horizontal=True, key="practice_mode",
                    format_func=lambda m: {"pooled": "All district-seasons",
                                           "within": "Within districts"}[m])
    summary, p = an.adoption_groups(sel, practice, mode)
    if summary.empty:
        st.info("Too few district-seasons for these filters to compare adoption groups (at least 6 "
                "are needed). Widen the period, seasons or districts.")
        return
    left, right = st.columns([2, 3])
    with left:
        fig = go.Figure(go.Bar(
            x=summary["group"].astype(str), y=summary["mean_yield"],
            marker_color=[GREY, GREEN_LIGHT, GREEN],
            text=[fmt(v) for v in summary["mean_yield"]], textposition="outside",
            customdata=summary[["n", "practice_min", "practice_max"]].values,
            hovertemplate="%{x} adoption (%{customdata[1]:.0f}-%{customdata[2]:.0f}%): "
                          "%{y:,.0f} kg/ha, n = %{customdata[0]}<extra></extra>"))
        y_title = "Yield difference from district average (kg/ha)" if mode == "within" else "Average yield (kg/ha)"
        fig.update_yaxes(title=y_title)
        fig.update_xaxes(title="Adoption group (thirds)")
        charts.show(charts.style(fig, height=340, legend=False))
        gap = summary["mean_yield"].iloc[-1] - summary["mean_yield"].iloc[0]
        verdict = "a difference unlikely to be chance" if p < 0.05 else "a difference that could be chance"
        st.markdown(f"High-adoption district-seasons averaged **{gap:+,.0f} kg/ha** compared with "
                    f"low-adoption ones: {verdict} (Mann-Whitney p = {p:.3f}).")
        st.dataframe(summary.round(1), hide_index=True, width="stretch")
    with right:
        names = sel["district"] + " " + sel["year"].astype(str) + sel["season"]
        frame = an.within(sel, [practice, TARGET]) if mode == "within" else sel[[practice, TARGET]]
        suffix = " (difference from district average)" if mode == "within" else ""
        charts.show(charts.scatter_trend(frame[practice], frame[TARGET], names,
                                         LABELS[practice] + suffix, "Yield (kg/ha)" + suffix))
    st.caption("Thirds: the district-seasons are split into three equal groups by adoption. "
               "Within districts: each district's seasons are ranked against its own other seasons.")
