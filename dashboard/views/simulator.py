"""
What-if Simulator (government): model-based hypothetical scenarios with the evaluated model.

  One district     change any input and see the estimate move immediately
  Response curve   how the estimate changes as one input moves across its observed range
                   (partial dependence for this district and season)
  All districts    a change applied everywhere (e.g. +10 points of plots with mineral
                   fertilizer), in kg/ha and tonnes

These are hypothetical model outputs, not guaranteed real-world outcomes.
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import GOLD, GREEN, YIELD_SCALE
from dashboard.components.controls import data_download, fmt
from dashboard.services import data, geo, model
from dashboard.utils.i18n import province_name, t
from dashboard.views.predictor import FARMER_INPUTS, WEATHER_INPUTS, label, number


def render():
    st.title("What-if Simulator")
    st.caption("Hypothetical scenarios computed by the project's evaluated model (Ridge, one model per "
               "season). They show how the model responds, not what will happen in the field.")
    one, curve, everywhere = st.tabs(["One district", "Response curve", "All districts"])
    with one:
        one_district()
    with curve:
        response_curve()
    with everywhere:
        all_districts()


def pick(key):
    districts = sorted(data.DISTRICT_PROVINCE)
    current = st.session_state.get("district_choice")
    choices, default = model.target_seasons()
    a, b = st.columns(2)
    district = a.selectbox(t("district"), districts, key=f"{key}_district",
                           index=districts.index(current) if current in districts else 0)
    season, year = b.selectbox("Season", choices, index=choices.index(default), key=f"{key}_season",
                               format_func=lambda c: f"Season {c[0]} {c[1]}")
    return district, season, year


def one_district():
    district, season, year = pick("sim")
    reference, last_year = model.defaults(district, season, year)
    inputs = dict(reference)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.caption(f"Baseline: {district}'s Season {season} {last_year} survey values and its median weather.")
        key = f"sim_{district}_{season}_{year}"
        for feature in FARMER_INPUTS + WEATHER_INPUTS:
            inputs[feature] = number(feature, season, reference[feature], f"{feature}_{key}")
        inputs["yield_last_year"] = number("yield_last_year", season, reference["yield_last_year"], f"lag_{key}")
    base = model.estimate(season, reference)
    value = model.estimate(season, inputs)
    errors, warnings = model.validate(season, inputs)
    with right:
        with st.container(border=True):
            charts.kpi("Scenario estimate", f"{fmt(value)} kg/ha",
                       f"baseline {fmt(base)} kg/ha · change {value - base:+,.0f} kg/ha")
            low, high = model.error_range(season, value)
            st.caption(f"8 in 10 test seasons fell between {fmt(low)} and {fmt(high)} kg/ha around "
                       "estimates like this one.")
            moved = model.contributions(season, inputs, reference)
            if moved:
                order = sorted(moved.items(), key=lambda kv: -abs(kv[1]))
                fig = go.Figure(go.Bar(x=[v for _, v in order], y=[label(f) for f, _ in order], orientation="h",
                                       marker_color=[GREEN if v >= 0 else charts.RED_TEXT for _, v in order],
                                       hovertemplate="%{y}: %{x:+,.0f} kg/ha<extra></extra>"))
                fig.update_yaxes(autorange="reversed")
                fig.update_xaxes(title="Change from baseline (kg/ha)")
                charts.show(charts.style(fig, height=90 + 32 * len(order), legend=False), key="sim_moved")
            else:
                st.caption("Move a slider to see its effect.")
            for feature, level, lo, hi, _ in warnings:
                if feature != "year_trend":
                    charts.note(f"{label(feature)} is outside the 2019-2025 range ({fmt(lo, 1)}-{fmt(hi, 1)}): "
                                "extrapolation.", "danger" if level == "far" else "flag")
            if errors:
                st.error("Some values are impossible; the estimate is not valid.")


def response_curve():
    district, season, year = pick("curve")
    inputs, _ = model.defaults(district, season, year)
    options = FARMER_INPUTS + WEATHER_INPUTS + ["yield_last_year"]
    feature = st.selectbox("Input to vary", options, format_func=label)
    grid, values = model.sweep(season, inputs, feature)
    fig = go.Figure(go.Scatter(x=grid, y=values, mode="lines", line=dict(color=GREEN, width=3),
                               hovertemplate=label(feature) + ": %{x:,.1f}<br>%{y:,.0f} kg/ha<extra></extra>"))
    fig.add_scatter(x=[inputs[feature]], y=[model.estimate(season, inputs)], mode="markers",
                    marker=dict(color=GOLD, size=13), name=f"{district} today")
    fig.update_xaxes(title=label(feature) + " (range seen in 2019-2025)")
    fig.update_yaxes(title="Estimated yield (kg/ha)")
    charts.show(charts.style(fig, height=380))
    slope = (values[-1] - values[0]) / (grid[-1] - grid[0]) if grid[-1] != grid[0] else 0
    st.markdown(f"Across the observed range, the model's estimate changes by **{slope:+,.1f} kg/ha per unit** "
                f"of {label(feature).lower()} (all other inputs fixed at {district}'s values).")
    st.caption("The model is linear, so the curve is a straight line. Its slope comes from the training data "
               "(2019-2023) and describes the model, not a proven effect in the field.")
    importance = model.importance(season).drop("is_season_B")
    st.markdown("**Which inputs move the model most** (change in estimate for one standard deviation)")
    charts.show(charts.hbar([label(f) for f in importance.index], list(importance.values),
                            [GREEN] * len(importance)), key="importance")


def all_districts():
    st.subheader("What if every district changed its practices?")
    st.caption("The evaluated model applied to all 30 districts. Production = estimated yield x the latest "
               "maize area harvested in each district.")
    choices, default = model.target_seasons()
    a, b, c = st.columns(3)
    season, year = a.selectbox("Season", choices, index=choices.index(default), key="scenario_season",
                               format_func=lambda x: f"Season {x[0]} {x[1]}")
    kind = b.selectbox("Weather", ["dry", "normal", "wet"], index=1, key="scenario_weather",
                       format_func=lambda k: t("outlook_" + k))
    fert = c.slider("Change in plots with mineral fertilizer (points)", -20, 40, 10, step=5,
                    format="%+d", key="scenario_fert")
    irrigation = c.slider("Change in farmers who irrigate (points)", -10, 30, 0, step=5, format="%+d",
                          key="scenario_irr")
    base = model.all_districts(season, year, kind)
    plan = model.all_districts(season, year, kind, {"inorganic_fertilizer_pct_plots": fert,
                                                    "irrigation_pct_farmers": irrigation})
    plan["change_kg_ha"] = plan["estimate_kg_ha"] - base["estimate_kg_ha"]
    plan["change_t"] = plan["production_t"] - base["production_t"]

    tiles = st.columns(3)
    with tiles[0]:
        charts.kpi("Average estimated yield", f"{fmt(plan['estimate_kg_ha'].mean())} kg/ha",
                   f"{plan['change_kg_ha'].mean():+,.0f} kg/ha vs no change")
    with tiles[1]:
        charts.kpi("Estimated maize production", f"{fmt(plan['production_t'].sum())} t",
                   f"{plan['change_t'].sum():+,.0f} t vs no change")
    with tiles[2]:
        top = plan.loc[plan["change_t"].abs().idxmax()]
        charts.kpi("Largest change", top["district"], f"{top['change_t']:+,.0f} t")
    left, right = st.columns([3, 2])
    with left:
        names, values = list(plan["district"]), list(plan["estimate_kg_ha"])
        boundaries = geo.boundaries()
        if boundaries:
            fig = go.Figure(go.Choropleth(geojson=boundaries, featureidkey="properties.district",
                                          locations=names, z=values, colorscale=YIELD_SCALE,
                                          marker_line_color="white",
                                          colorbar=dict(orientation="h", thickness=10, y=-0.06, title="kg/ha"),
                                          hovertemplate="<b>%{location}</b><br>%{z:,.0f} kg/ha<extra></extra>"))
        else:
            fig = go.Figure(go.Scattergeo(lat=[geo.CENTROIDS[d][0] for d in names],
                                          lon=[geo.CENTROIDS[d][1] for d in names], text=names,
                                          marker=dict(size=16, color=values, colorscale=YIELD_SCALE)))
        fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
        charts.show(charts.style(fig, height=400, legend=False), key="scenario_map")
    with right:
        gains = plan.sort_values("change_t", ascending=False).head(10)
        charts.show(charts.hbar(list(gains["district"]), list(gains["change_t"]), [GREEN] * len(gains),
                                number_format="+,.0f", title="Change in production (t), top 10"))
    table = plan[["district", "estimate_kg_ha", "change_kg_ha", "area_ha", "production_t", "change_t",
                  "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"]].round(1)
    table.insert(1, "province", table["district"].map(lambda d: province_name(data.DISTRICT_PROVINCE[d])))
    st.dataframe(table, hide_index=True, width="stretch")
    data_download(table, f"scenario_{season}{year}", "Download the scenario (CSV)")
    st.caption("The model learned from 2019-2023 district averages, so changes far beyond what districts "
               "have done are uncertain (practice shares are kept within 0-100%). Use it to compare "
               "options, not as a promise.")
