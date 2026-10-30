"""
Risk & Decision Support (government): districts that may deserve attention, by transparent
rules on their own 2018-2025 record, and observations for decision-makers with the evidence
behind each. These are indicators for further investigation, not confirmed risks.
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import RISK_COLORS
from dashboard.components.controls import data_download, filters
from dashboard.services import analytics as an
from dashboard.services import data, geo

FLAG_NAMES = {"low_yield": "Low yield", "declining": "Declining", "variable": "Highly variable",
              "dry_sensitive": "Low yield in dry seasons", "low_irrigation": "Little irrigation"}


def render():
    st.title("Risk & Decision Support")
    st.caption("Indicators to help decide where to look more closely. Each flag is a simple rule on "
               "the district's own data; the category counts the flags. Statistical patterns are not "
               "confirmed agricultural risks.")
    df = data.integrated()
    years, seasons, _ = filters(df, "risk", districts=False)
    sel = an.filtered(df, years, seasons)
    table = an.risk_table(sel)

    with st.expander("How the flags and categories are set", expanded=False):
        for key, rule in an.RISK_RULES.items():
            st.markdown(f"- **{FLAG_NAMES[key]}**: {rule}")
        st.markdown("- **Category**: " + ", ".join(f"{label} = {low}-{high} flags" if low != high
                                                   else f"{label} = {low} flags"
                                                   for low, high, label in an.RISK_LEVELS))

    counts = table["category"].value_counts()
    cols = st.columns(3)
    for col, level in zip(cols, ["High", "Moderate", "Low"]):
        with col:
            charts.kpi(f"{level} category", f"{counts.get(level, 0)} district" + ("" if counts.get(level, 0) == 1 else "s"),
                       ", ".join(table[table["category"] == level]["district"].head(6)) or "-",
                       note_color=RISK_COLORS[level])

    left, right = st.columns([2, 3])
    with left, st.container(border=True):
        st.subheader("Map of categories")
        charts.show(risk_map(table))
    with right, st.container(border=True):
        st.subheader("Flags by district")
        shown = table.copy()
        for key in an.RISK_RULES:
            shown[key] = shown[key].map({True: "●", False: ""})
        shown = shown.rename(columns=FLAG_NAMES)
        st.dataframe(shown[["district", "category", "flags", *FLAG_NAMES.values(), "avg_yield",
                            "trend_kg_ha_per_year", "cv", "avg_irrigation_pct"]].round(2),
                     hide_index=True, width="stretch", height=420, column_config={
                         "avg_yield": st.column_config.NumberColumn("Avg yield", format="%.0f"),
                         "trend_kg_ha_per_year": st.column_config.NumberColumn("Trend/yr", format="%+.0f"),
                         "cv": st.column_config.NumberColumn("CV", format="%.2f"),
                         "avg_irrigation_pct": st.column_config.NumberColumn("Irrigation %", format="%.1f")})
        data_download(table.round(3), "district_risk_flags")

    st.subheader("Observations for decision-makers")
    st.caption("Each observation is computed from the data; the evidence is shown under it. They point "
               "to where further investigation may be useful, not to a policy.")
    for title, districts, evidence_text in observations(sel, table):
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.markdown(", ".join(districts) if districts else "_No district meets this rule for the "
                                                               "selected period._")
            st.caption(evidence_text)


def observations(df, table):
    summary = an.district_summary(df).set_index("district")
    flagged = table.set_index("district")
    coefs = data.read_table("panel_coefficients.csv")
    clear = coefs[(coefs["ci_low"] > 0) | (coefs["ci_high"] < 0)]
    out = [
        ("Districts to prioritise for further investigation",
         list(flagged[flagged["category"] == "High"].index) or list(flagged[flagged["flags"] >= 2].index),
         "High category (3 or more flags); if none, districts with 2 flags."),
        ("Persistent low yields",
         list(flagged[flagged["low_yield"]].sort_values("avg_yield").index),
         "Average yield in the lowest third of districts; listed lowest first."),
        ("Where irrigation may deserve attention",
         [d for d in flagged.index if flagged.loc[d, "low_irrigation"]
          and (flagged.loc[d, "variable"] or flagged.loc[d, "dry_sensitive"])],
         "Little irrigation AND either highly variable yields or low yields in dry seasons. Note: across "
         "district-seasons, irrigation share showed no clear association with yield in this data."),
        ("Greatest yield improvements",
         [f"{d} ({summary.loc[d, 'trend_kg_ha_per_year']:+,.0f} kg/ha/yr)" for d in
          summary.sort_values("trend_kg_ha_per_year", ascending=False).head(5).index],
         "Least-squares trend over the selected years, average of Seasons A and B."),
        ("Declining yields",
         [f"{d} ({summary.loc[d, 'trend_kg_ha_per_year']:+,.0f} kg/ha/yr)" for d in
          summary[summary["trend_kg_ha_per_year"] < -20].index],
         "Trend below -20 kg/ha per year."),
        ("Rainfall patterns that coincided with low yields",
         [d for d in flagged.index if flagged.loc[d, "dry_sensitive"]],
         "Yield below the district's median in more than half of its driest seasons."),
        ("Practices that deserve further evaluation",
         [f"{r.variable.replace('_', ' ')} ({r.coef_kg_ha_per_SD:+,.0f} kg/ha per SD)" for r in clear.itertuples()],
         "Panel regression (within districts, national shocks removed): 95% interval excludes zero."),
    ]
    return out


def risk_map(table):
    order = {"Low": 0, "Moderate": 1, "High": 2}
    names = list(table["district"])
    z = [order[c] for c in table["category"]]
    scale = [[0, RISK_COLORS["Low"]], [0.33, RISK_COLORS["Low"]], [0.34, RISK_COLORS["Moderate"]],
             [0.66, RISK_COLORS["Moderate"]], [0.67, RISK_COLORS["High"]], [1, RISK_COLORS["High"]]]
    boundaries = geo.boundaries()
    text = [f"{c} ({n} flags)" for c, n in zip(table["category"], table["flags"])]
    if boundaries:
        fig = go.Figure(go.Choropleth(geojson=boundaries, featureidkey="properties.district",
                                      locations=names, z=z, zmin=0, zmax=2, colorscale=scale,
                                      showscale=False, text=text, marker_line_color="white",
                                      hovertemplate="<b>%{location}</b><br>%{text}<extra></extra>"))
    else:
        fig = go.Figure(go.Scattergeo(lat=[geo.CENTROIDS[d][0] for d in names],
                                      lon=[geo.CENTROIDS[d][1] for d in names], text=text,
                                      marker=dict(size=16, color=z, colorscale=scale, cmin=0, cmax=2)))
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    st.caption("Green = Low, amber = Moderate, red = High")
    return charts.style(fig, height=400, legend=False)

