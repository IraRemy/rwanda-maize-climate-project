"""
National Overview (government): headline indicators, the district yield map, national
trends and patterns found automatically in the data. Everything follows the filters.
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import YIELD_SCALE
from dashboard.components.controls import data_download, evidence, filters, fmt, go_to
from dashboard.services import analytics as an
from dashboard.services import data, geo
from dashboard.utils.i18n import province_name, variable_name

TARGET = an.TARGET


def render():
    st.title("National Overview")
    st.caption("Maize yield across Rwanda's 30 districts. Every number below is computed from the "
               "integrated dataset for the filters you choose.")
    df = data.integrated()
    years, seasons, districts = filters(df, "national")
    sel = an.filtered(df, years, seasons, districts)
    if sel.empty:
        st.warning("No data for these filters.")
        return
    k = an.indicators(sel)
    scope = f"{', '.join('Season ' + s for s in seasons)}, {years[0]}-{years[1]}"

    row = st.columns(5)
    tiles = [
        ("Average maize yield", f"{fmt(k['avg_yield'])} kg/ha", scope),
        ("Maize production (tonnes)", short(k["production_t"]),
         f"sum of {k['seasons']} seasons (yield x area)"),
        ("Harvested area (hectares)", short(k["area_ha"]), f"sum of {k['seasons']} seasons"),
        ("Highest-yielding district", k["best"][0], f"{fmt(k['best'][1])} kg/ha on average"),
        ("Lowest-yielding district", k["worst"][0], f"{fmt(k['worst'][1])} kg/ha on average"),
    ]
    for col, (label, value, note) in zip(row, tiles):
        with col:
            charts.kpi(label, value, note)
    row = st.columns(5)
    tiles = [
        ("Average season rainfall", f"{fmt(k['avg_rain'])} mm", "CHIRPS, per season"),
        ("Average temperature", f"{fmt(k['avg_temp'], 1)} °C", "ERA5-Land, season mean"),
        ("Districts covered", f"{k['districts']} / 30", "every district has both seasons"),
        ("Years of data", f"{k['years'][0]}-{k['years'][1]}", "Seasons A and B"),
        ("District-seasons", f"{k['rows']}", "rows behind these numbers"),
    ]
    for col, (label, value, note) in zip(row, tiles):
        with col:
            charts.kpi(label, value, note)

    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.subheader("Average yield by district")
        st.caption(f"{scope} · kg/ha · red = lower, yellow = middle, green = higher · "
                   "click a district for its history")
        by_district = sel.groupby("district")[TARGET].mean().reset_index()
        event = charts.show(district_map(by_district), key=f"map_{years}_{seasons}",
                            on_select="rerun", selection_mode="points")
        points = event.selection.points if event and event.selection else []
        if points:
            st.session_state["map_district"] = points[0].get("location") or points[0].get("customdata")
        data_download(by_district.round(1), "district_average_yield")
    with right, st.container(border=True):
        district_card(df, st.session_state.get("map_district") or k["best"][0])

    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.subheader("National average yield by season")
        trend = sel.groupby(["year", "season"])[TARGET].mean().reset_index()
        fig = go.Figure()
        for season in seasons:
            part = trend[trend["season"] == season]
            fig.add_scatter(x=part["year"], y=part[TARGET], mode="lines+markers", name=f"Season {season}",
                            line=dict(color=charts.SEASON_COLORS[season], width=3),
                            hovertemplate="%{x}: %{y:,.0f} kg/ha<extra>Season " + season + "</extra>")
        fig.update_yaxes(title="Average yield (kg/ha)", rangemode="tozero")
        fig.update_xaxes(title="Year", dtick=1)
        charts.show(charts.style(fig, height=330))
        st.caption("Average of the selected districts; each district counts once per season.")
        data_download(trend.round(1), "national_trend")
    with right, st.container(border=True):
        st.subheader("Patterns in the data")
        for item in an.insights(sel):
            st.markdown(insight_text(item))
            evidence(item["evidence"])


def short(value):
    """3965299 -> '3.97 million', 812400 -> '812 thousand'."""
    if value >= 1e6:
        return f"{value / 1e6:,.2f} million"
    return f"{value / 1e3:,.0f} thousand"


def insight_text(item):
    key = item["key"]
    if key == "largest_increase":
        return f"📈 **Largest increase:** {item['district']} ({item['value']:+,.0f} kg/ha)"
    if key == "largest_decline":
        return f"📉 **Largest decline:** {item['district']} ({item['value']:+,.0f} kg/ha)"
    if key == "better_season":
        return (f"🌾 **Season {item['season']} yields more:** {item['value']:,.0f} vs "
                f"{item['other']:,.0f} kg/ha")
    if key == "strongest_climate":
        return (f"🌦️ **Strongest climate link:** {variable_name(item['variable'])} "
                f"(r = {item['value']:+.2f}, p = {item['p_value']:.3f}); an association, not a cause")
    if key == "most_variable":
        return f"🎢 **Most variable district:** {item['district']} (CV {item['value']:.0%})"
    if key == "best_trend":
        return f"🚀 **Steepest upward trend:** {item['district']} ({item['value']:+,.0f} kg/ha per year)"
    return str(item)


def district_card(df, name):
    """History of the district picked on the map, against the national average."""
    part = df[df["district"] == name]
    st.subheader(name)
    st.caption(province_name(part["province"].iloc[0]))
    nat = df.groupby(["year", "season"])[TARGET].mean().unstack()
    fig = go.Figure()
    for season in ["A", "B"]:
        rows = part[part["season"] == season].sort_values("year")
        fig.add_scatter(x=rows["year"], y=rows[TARGET], mode="lines+markers", name=f"{name}, {season}",
                        line=dict(color=charts.SEASON_COLORS[season], width=3))
        fig.add_scatter(x=nat.index, y=nat[season], mode="lines", name=f"National, {season}",
                        line=dict(color=charts.SEASON_COLORS[season], width=1.5, dash="dot"))
    fig.update_yaxes(title="kg/ha", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    charts.show(charts.style(fig, height=280))
    a, b, c = st.columns(3)
    for col, label, rows in [(a, "Average", part), (b, "Season A", part[part.season == "A"]),
                             (c, "Season B", part[part.season == "B"])]:
        with col:
            charts.kpi(label, fmt(rows[TARGET].mean()), "kg/ha")
    if st.button(f"Open {name} in District Intelligence", width="stretch"):
        st.session_state["district_choice"] = name
        go_to("district")


def district_map(by_district, value=TARGET, scale=YIELD_SCALE, unit="kg/ha"):
    """Choropleth of the 30 districts; dots at the centroids if the boundaries are missing."""
    names, values = list(by_district["district"]), list(by_district[value])
    hover = "<b>%{customdata}</b><br>%{z:,.0f} " + unit + "<extra></extra>"
    boundaries = geo.boundaries()
    colorbar = dict(orientation="h", thickness=10, len=0.9, y=-0.06, title=unit)
    if boundaries:
        fig = go.Figure(go.Choropleth(
            geojson=boundaries, featureidkey="properties.district", locations=names, z=values,
            customdata=names, colorscale=scale, marker_line_color="white",
            marker_line_width=1, hovertemplate=hover, colorbar=colorbar))
        fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    else:
        fig = go.Figure(go.Scattergeo(
            lat=[geo.CENTROIDS[d][0] for d in names], lon=[geo.CENTROIDS[d][1] for d in names],
            text=names, customdata=names, mode="markers+text", textposition="top center",
            marker=dict(size=18, color=values, colorscale=scale, showscale=True, colorbar=colorbar),
            hovertemplate="<b>%{customdata}</b><br>%{marker.color:,.0f} " + unit + "<extra></extra>"))
        fig.update_geos(fitbounds="locations", visible=False)
    return charts.style(fig, height=440, legend=False)
