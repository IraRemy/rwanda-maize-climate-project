"""
Maize yield estimator: the trained model, used for a season that has not happened yet.

Citizens (farmers, cooperatives, the public) choose their district and season, change the
farming and weather inputs they want to test, and get the expected district yield and
the harvest of their own field. Officials also get a policy scenario for all 30 districts
(e.g. 10 more points of plots with mineral fertilizer everywhere -> tonnes of maize).
"""

from urllib.parse import quote

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.services import data, geo, model
from dashboard.components.charts import GREEN, GREY_LIGHT, SEASON_COLORS, YIELD_SCALE
from dashboard.utils.i18n import province_name, t, variable_name
from dashboard.utils.seasons import season_on
from dashboard.components.controls import fmt

BAG_KG = 100                                       # a standard sack of maize grain
UNITS_HA = {"m2": 0.0001, "are": 0.01, "ha": 1.0}
INPUT_RANGES = {  # slider limits for the practice inputs (% of plots or farmers)
    "inorganic_fertilizer_pct_plots": (0, 100), "organic_fertilizer_pct_plots": (0, 100),
    "irrigation_pct_farmers": (0, 100),
}


def render_citizen():
    estimator(official=False)


def render_official():
    single, scenario = st.tabs([t("tab_single"), t("tab_scenario")])
    with single:
        estimator(official=True)
    with scenario:
        policy_scenario()


# =============================================================================
# 1. ONE DISTRICT, ONE SEASON
# =============================================================================

def season_choices():
    """Seasons after the latest survey, up to the one in the field today."""
    latest = model.latest_year()
    season, year, _ = season_on()
    year = max(year, latest + 1)
    choices = [(s, y) for y in range(latest + 1, year + 1) for s in ["A", "B"]]
    if season == "C":
        season = "A"
        year += 1
        choices.append(("A", year))
    default = (season, year) if (season, year) in choices else choices[-1]
    return choices, default


def estimator(official):
    name = st.session_state.get("user_name")
    st.title(t("predict_title"))
    st.caption(t("predict_sub_named", name=name) if name else t("predict_sub"))

    left, right = st.columns([5, 4], gap="large")
    with left:
        # --- step 1: where and when --------------------------------------
        st.markdown(f"#### 1 · {t('step_where')}")
        districts = sorted(data.DISTRICT_PROVINCE)
        current = st.session_state.get("district_choice")
        a, b = st.columns(2)
        district = a.selectbox(t("district"), districts,
                               index=districts.index(current) if current in districts else 0,
                               format_func=lambda d: f"{d} · {province_name(data.DISTRICT_PROVINCE[d])}")
        st.session_state["district_choice"] = district
        choices, default = season_choices()
        season, year = b.selectbox(t("season_to_estimate"), choices, index=choices.index(default),
                                   format_func=lambda c: t("season_x", season=c[0]) + f" {c[1]}")
        st.caption(t("season_months_" + season))
        reference, last_year = model.defaults(district, season, year)
        # Round the defaults as the inputs show them, so an untouched input changes nothing.
        reference.update({f: float(round(reference[f])) for f in model.PRACTICES},
                         yield_last_year=float(round(reference["yield_last_year"])),
                         log_harvested_area=float(np.log(round(np.exp(reference["log_harvested_area"])))))
        inputs = dict(reference)
        key = f"{district}_{season}_{year}"          # new defaults when the place or season changes

        # --- step 2: the field -------------------------------------------
        st.markdown(f"#### 2 · {t('step_field')}")
        a, b = st.columns([3, 2])
        size = a.number_input(t("field_size"), min_value=0.0, value=10.0, step=1.0)
        unit = b.selectbox(t("field_unit"), list(UNITS_HA), index=1,
                           format_func=lambda u: t("unit_" + u))
        hectares = size * UNITS_HA[unit]

        # --- step 3: farming practices -----------------------------------
        st.markdown(f"#### 3 · {t('step_practices')}")
        st.caption(t("practices_help", district=district, season=season, year=last_year))
        for feature in model.PRACTICES:
            low, high = INPUT_RANGES[feature]
            inputs[feature] = float(st.slider(
                t("in_" + feature), low, high, int(reference[feature]), step=1,
                format="%d%%", key=f"{feature}_{key}"))

        # --- step 4: weather ---------------------------------------------
        st.markdown(f"#### 4 · {t('step_weather')}")
        kind = st.segmented_control(t("weather_outlook"), ["dry", "normal", "wet", "custom"],
                                    default="normal", key=f"outlook_{key}",
                                    format_func=lambda k: t("outlook_" + k)) or "normal"
        if kind == "custom":
            past = model.history(district, season)
            normal = model.outlook(district, season, "normal")
            for feature in model.WEATHER:
                low, high = float(past[feature].min()), float(past[feature].max())
                pad = max((high - low) * 0.25, 1.0)
                inputs[feature] = st.slider(variable_name(feature), round(low - pad, 1),
                                            round(high + pad, 1), round(normal[feature], 1),
                                            key=f"{feature}_{key}")
        else:
            inputs.update(model.outlook(district, season, kind))
        st.caption(t("weather_help", district=district, season=season))

        with st.expander(t("advanced")):
            inputs["yield_last_year"] = st.number_input(
                t("in_yield_last_year", season=season, year=last_year), min_value=0.0,
                value=float(round(reference["yield_last_year"])), step=50.0, key=f"lag_{key}")
            area = st.number_input(t("in_area"), min_value=1.0,
                                   value=float(round(np.exp(reference["log_harvested_area"]))),
                                   step=100.0, key=f"area_{key}")
            inputs["log_harvested_area"] = float(np.log(area))
            st.caption(t("advanced_help", year=last_year))

    with right:
        result_panel(district, season, year, inputs, reference, hectares, last_year, official)


def result_panel(district, season, year, inputs, reference, hectares, last_year, official):
    value = model.estimate(season, inputs)
    error = model.typical_error(season)
    low, high = max(value - error, 0), value + error
    past = model.history(district, season)["maize_yield_kg_ha"]
    last = float(past.iloc[-1])

    with st.container(border=True):
        st.markdown(f'<div class="muted">{t("result_title", district=district, season=season, year=year)}</div>'
                    f'<div class="big-number">{fmt(value)} <span style="font-size:1.2rem">kg/ha</span></div>'
                    f'<div class="muted">{t("result_range", low=fmt(low), high=fmt(high))}</div>',
                    unsafe_allow_html=True)
        kg = value * hectares
        st.markdown(f'<div class="info" style="margin-top:12px">{t("your_field")}: '
                    f'<b style="font-size:1.25rem">{fmt(kg)} kg</b> · '
                    f'{t("bags", bags=f"{kg / BAG_KG:,.1f}")}<br><span class="muted">'
                    f'{t("field_range", low=fmt(low * hectares), high=fmt(high * hectares), ha=f"{hectares:,.2f}")}'
                    f'</span></div>', unsafe_allow_html=True)

        fig = go.Figure(go.Bar(
            x=[t("bar_estimate"), t("bar_last", season=season, year=last_year), t("bar_typical")],
            y=[value, last, past.median()],
            marker_color=[SEASON_COLORS[season], GREY_LIGHT, GREY_LIGHT],
            error_y=dict(type="data", array=[error, 0, 0], color=charts.INK_SOFT, thickness=1.2),
            text=[fmt(value), fmt(last), fmt(past.median())], textposition="inside",
            hovertemplate="%{x}: %{y:,.0f} kg/ha<extra></extra>"))
        charts.show(charts.style(fig, height=230, legend=False))

    # --- what moved the estimate -------------------------------------------
    with st.container(border=True):
        st.markdown(f"**{t('what_moved')}**")
        moved = model.contributions(season, inputs, reference)
        if not moved:
            st.caption(t("nothing_moved", district=district))
        for feature, change in sorted(moved.items(), key=lambda kv: -abs(kv[1])):
            color = GREEN if change >= 0 else charts.RED_TEXT
            st.markdown(f"{variable_name(feature)}: <b style='color:{color}'>{change:+,.0f} kg/ha</b>",
                        unsafe_allow_html=True)

        outlooks = {k: model.estimate(season, {**inputs, **model.outlook(district, season, k)})
                    for k in ["dry", "normal", "wet"]}
        spread = max(outlooks.values()) - min(outlooks.values())
        cols = st.columns(3)
        for col, (k, v) in zip(cols, outlooks.items()):
            col.metric(t("outlook_" + k), f"{fmt(v)}")
        st.caption(t("weather_spread", spread=fmt(spread), error=fmt(error)))

    with st.container(border=True):
        st.caption(t("estimate_note", years=model.bundle()["training_years"], error=fmt(error)))
        text = t("predict_share", district=district, season=season, year=year, value=fmt(value),
                 low=fmt(low), high=fmt(high), kg=fmt(value * hectares))
        st.code(text, language=None, wrap_lines=True)
        st.link_button(t("share_whatsapp"), "https://wa.me/?text=" + quote(text))


# =============================================================================
# 2. ALL DISTRICTS (officials)
# =============================================================================

def policy_scenario():
    st.subheader(t("scenario_title"))
    st.caption(t("scenario_sub"))
    choices, default = season_choices()
    a, b, c = st.columns(3)
    season, year = a.selectbox(t("season_to_estimate"), choices, index=choices.index(default),
                               format_func=lambda x: t("season_x", season=x[0]) + f" {x[1]}",
                               key="scenario_season")
    kind = b.selectbox(t("weather_outlook"), ["dry", "normal", "wet"], index=1,
                       format_func=lambda k: t("outlook_" + k), key="scenario_weather")
    fert = c.slider(t("scenario_fert"), -20, 40, 10, step=5, format="%+d", key="scenario_fert")
    irrigation = c.slider(t("scenario_irrigation"), -10, 30, 0, step=5, format="%+d",
                          key="scenario_irr")

    base = model.all_districts(season, year, kind)
    changes = {"inorganic_fertilizer_pct_plots": fert, "irrigation_pct_farmers": irrigation}
    plan = model.all_districts(season, year, kind, changes)
    plan["change_kg_ha"] = plan["estimate_kg_ha"] - base["estimate_kg_ha"]
    plan["change_t"] = plan["production_t"] - base["production_t"]

    tiles = st.columns(4)
    with tiles[0]:
        charts.kpi(t("scen_avg"), f"{fmt(plan['estimate_kg_ha'].mean())} kg/ha",
                   t("scen_vs_base", value=f"{plan['change_kg_ha'].mean():+,.0f}"))
    with tiles[1]:
        charts.kpi(t("scen_production"), f"{fmt(plan['production_t'].sum())} t",
                   t("scen_vs_base", value=f"{plan['change_t'].sum():+,.0f} t"))
    with tiles[2]:
        top = plan.loc[plan["change_t"].idxmax()]
        charts.kpi(t("scen_most_gain"), top["district"], f"{top['change_t']:+,.0f} t")
    with tiles[3]:
        charts.kpi(t("scen_error"), f"±{fmt(model.typical_error(season))} kg/ha", t("scen_error_note"))

    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.markdown(f"**{t('scen_map', season=season, year=year)}**")
        charts.show(scenario_map(plan), key="scenario_map")
    with right, st.container(border=True):
        st.markdown(f"**{t('scen_gain_title')}**")
        gains = plan.sort_values("change_t", ascending=False).head(10)
        charts.show(charts.hbar(list(gains["district"]), list(gains["change_t"].clip(lower=0)),
                                [GREEN] * len(gains), number_format="+,.0f"))
        st.caption(t("scen_area_note"))

    table = plan[["district", "estimate_kg_ha", "change_kg_ha", "area_ha", "production_t", "change_t",
                  "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"]].round(0)
    table.insert(1, "province", table["district"].map(lambda d: province_name(data.DISTRICT_PROVINCE[d])))
    st.dataframe(table, hide_index=True, width="stretch")
    st.download_button(t("scen_download"), table.to_csv(index=False).encode("utf-8"),
                       file_name=f"maize_scenario_{season}{year}.csv", mime="text/csv")
    st.caption(t("scen_caveat"))


def scenario_map(plan):
    names, values = list(plan["district"]), list(plan["estimate_kg_ha"])
    boundaries = geo.boundaries()
    hover = "<b>%{customdata}</b><br>%{z:,.0f} kg/ha<extra></extra>"
    if boundaries:
        fig = go.Figure(go.Choropleth(
            geojson=boundaries, featureidkey="properties.district", locations=names, z=values,
            customdata=names, colorscale=YIELD_SCALE, marker_line_color="white",
            marker_line_width=1, hovertemplate=hover,
            colorbar=dict(orientation="h", thickness=10, len=0.9, y=-0.05, title="kg/ha")))
    else:
        fig = go.Figure(go.Scattergeo(
            lat=[geo.CENTROIDS[d][0] for d in names], lon=[geo.CENTROIDS[d][1] for d in names],
            customdata=names, mode="markers", marker=dict(size=18, color=values,
                                                         colorscale=YIELD_SCALE, showscale=True),
            hovertemplate="<b>%{customdata}</b><br>%{marker.color:,.0f} kg/ha<extra></extra>"))
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    return charts.style(fig, height=400, legend=False)
