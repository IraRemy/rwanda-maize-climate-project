"""
My district (farmers): one district's maize yield, weather and farming practices, in simple
words and simple charts.
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import GREY_LIGHT
from dashboard.components.controls import fmt, go_to
from dashboard.services import data
from dashboard.utils.i18n import province_name, t, tx


def render():
    df = data.integrated()
    districts = sorted(df["district"].unique())
    current = st.session_state.get("district_choice")
    district = st.selectbox(t("district"), districts, index=districts.index(current) if current in districts else 0,
                            format_func=lambda d: f"{d} · {province_name(data.DISTRICT_PROVINCE[d])}")
    st.session_state["district_choice"] = district
    st.title(district)
    part = df[df["district"] == district]
    national = df.groupby("season")["maize_yield_kg_ha"].mean()

    cols = st.columns(3)
    with cols[0]:
        charts.kpi(tx("Average maize yield", "Umusaruro mpuzandengo", "Rendement moyen"),
                   f"{fmt(part['maize_yield_kg_ha'].mean())} kg/ha",
                   tx("both seasons, {a}-{b}", "ibihembwe byombi, {a}-{b}", "deux saisons, {a}-{b}",
                      a=part["year"].min(), b=part["year"].max()))
    for col, season in zip(cols[1:], ["A", "B"]):
        avg = part[part["season"] == season]["maize_yield_kg_ha"].mean()
        diff = avg - national[season]
        with col:
            charts.kpi(t("season_x", season=season), f"{fmt(avg)} kg/ha",
                       tx("{d} kg/ha {w} the Rwanda average", "{d} kg/ha {w} impuzandengo y'u Rwanda",
                          "{d} kg/ha {w} la moyenne du Rwanda", d=fmt(abs(diff)),
                          w=tx("above" if diff >= 0 else "below", "hejuru y'" if diff >= 0 else "munsi y'",
                               "au-dessus de" if diff >= 0 else "en dessous de")))
    st.caption(tx("kg/ha = kilograms of maize grain harvested per hectare. 1 hectare = 100 ares = 10,000 m².",
                  "kg/ha = ibiro by'ibigori bisarurwa kuri hegitari. Hegitari 1 = ari 100 = m² 10,000.",
                  "kg/ha = kilos de grains récoltés par hectare. 1 hectare = 100 ares = 10 000 m²."))

    season = st.radio(t("season"), ["A", "B"], horizontal=True, format_func=lambda s: t("season_x", season=s))
    rows = part[part["season"] == season].sort_values("year")
    nat = df[df["season"] == season].groupby("year")["maize_yield_kg_ha"].mean()
    fig = go.Figure()
    fig.add_bar(x=rows["year"], y=rows["maize_yield_kg_ha"], name=district,
                marker_color=charts.SEASON_COLORS[season],
                text=[fmt(v) for v in rows["maize_yield_kg_ha"]], textposition="outside")
    fig.add_scatter(x=nat.index, y=nat.values, mode="lines+markers", name=tx("Rwanda average", "Impuzandengo y'u Rwanda",
                                                                            "Moyenne du Rwanda"),
                    line=dict(color="#777", dash="dot"))
    fig.update_yaxes(title="kg/ha", rangemode="tozero")
    fig.update_xaxes(dtick=1)
    fig.update_layout(title=tx("Maize yield each year, Season {s}", "Umusaruro buri mwaka, Igihembwe {s}",
                               "Rendement chaque année, saison {s}", s=season))
    charts.show(charts.style(fig, height=330))
    first, last = rows.iloc[0], rows.iloc[-1]
    st.markdown(tx("From {y0} to {y1}, Season {s} yield in {d} went from **{a}** to **{b} kg/ha**.",
                   "Kuva {y0} kugeza {y1}, umusaruro w'Igihembwe {s} muri {d} wavuye kuri **{a}** ugera kuri **{b} kg/ha**.",
                   "De {y0} à {y1}, le rendement de la saison {s} à {d} est passé de **{a}** à **{b} kg/ha**.",
                   y0=int(first["year"]), y1=int(last["year"]), s=season, d=district,
                   a=fmt(first["maize_yield_kg_ha"]), b=fmt(last["maize_yield_kg_ha"])))

    st.markdown(f'<div class="section-label">{tx("Weather", "Ikirere", "Météo")}</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    with cols[0]:
        charts.kpi(tx("Rain in a usual Season {s}", "Imvura mu Gihembwe {s} gisanzwe", "Pluie d'une saison {s} habituelle", s=season),
                   f"{fmt(rows['rain_total_mm'].median())} mm",
                   tx("driest {a} mm, wettest {b} mm", "nke cyane {a} mm, nyinshi cyane {b} mm",
                      "plus sèche {a} mm, plus humide {b} mm", a=fmt(rows["rain_total_mm"].min()),
                      b=fmt(rows["rain_total_mm"].max())))
    with cols[1]:
        charts.kpi(tx("Rainy days", "Iminsi y'imvura", "Jours de pluie"), f"{fmt(rows['rainy_days'].median())}",
                   tx("in a usual season", "mu gihembwe gisanzwe", "dans une saison habituelle"))
    with cols[2]:
        charts.kpi(tx("Temperature", "Ubushyuhe", "Température"), f"{fmt(rows['tavg_mean_c'].mean(), 1)} °C",
                   tx("day and night average; daytime high {h} °C", "impuzandengo; ku manywa {h} °C",
                      "moyenne jour et nuit ; maximum {h} °C", h=fmt(rows["tmax_mean_c"].mean(), 1)))
    fig = go.Figure(go.Bar(x=rows["year"], y=rows["rain_total_mm"], marker_color=GREY_LIGHT,
                           text=[fmt(v) for v in rows["rain_total_mm"]], textposition="outside"))
    fig.update_layout(title=tx("Season rain each year (mm)", "Imvura y'igihembwe buri mwaka (mm)",
                               "Pluie de la saison chaque année (mm)"))
    fig.update_xaxes(dtick=1)
    charts.show(charts.style(fig, height=260, legend=False))

    st.markdown(f'<div class="section-label">{tx("Farming practices", "Uburyo bwo guhinga", "Pratiques agricoles")}</div>',
                unsafe_allow_html=True)
    last = rows.iloc[-1]
    cols = st.columns(3)
    items = [
        (tx("Fields with mineral fertilizer", "Imirima ifite ifumbire mvaruganda", "Champs avec engrais minéral"),
         last["inorganic_fertilizer_pct_plots"], df[(df["season"] == season) & (df["year"] == last["year"])]["inorganic_fertilizer_pct_plots"].mean()),
        (tx("Fields with manure or compost", "Imirima ifite imborera", "Champs avec fumier ou compost"),
         last["organic_fertilizer_pct_plots"], df[(df["season"] == season) & (df["year"] == last["year"])]["organic_fertilizer_pct_plots"].mean()),
        (tx("Farmers who irrigate", "Abahinzi buhira", "Agriculteurs qui irriguent"),
         last["irrigation_pct_farmers"], df[(df["season"] == season) & (df["year"] == last["year"])]["irrigation_pct_farmers"].mean()),
    ]
    for col, (name, value, rwanda) in zip(cols, items):
        with col:
            charts.kpi(name, f"{fmt(value)}%", tx("Rwanda: {v}% · Season {s} {y}", "U Rwanda: {v}% · Igihembwe {s} {y}",
                                                  "Rwanda : {v} % · saison {s} {y}", v=fmt(rwanda), s=season,
                                                  y=int(last["year"])))
    st.caption(tx("Out of every 100 maize fields (or farmers, for irrigation) in the survey.",
                  "Kuri buri mirima 100 y'ibigori (cyangwa abahinzi 100, ku kuhira) mu bushakashatsi.",
                  "Sur 100 champs de maïs (ou agriculteurs, pour l'irrigation) dans l'enquête."))
    if st.button(tx("🌽  Estimate the coming season", "🌽  Teganya igihembwe kizaza", "🌽  Estimer la saison à venir"),
                 type="primary", width="stretch"):
        go_to("predict")
