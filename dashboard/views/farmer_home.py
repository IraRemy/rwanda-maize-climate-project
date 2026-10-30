"""
Farmer home: what the platform does, the predictor button, a few findings in simple words,
and the way to a district's page. Phone-first; every number comes from the data.
"""

import streamlit as st

from dashboard.components import charts
from dashboard.components.controls import fmt, go_to
from dashboard.services import analytics as an
from dashboard.services import data
from dashboard.utils.i18n import province_name, t, tx


def render():
    df = data.integrated()
    st.markdown(f'<div class="hero"><div class="hero-title">🌱 '
                f'{tx("Welcome, farmer!", "Murakaza neza, muhinzi!", "Bienvenue, agriculteur !")}</div>'
                f'<p>{tx("See how maize is doing in your district, estimate your harvest for the coming "
                         "season, and learn what the data says. Free, no account needed.",
                         "Reba uko ibigori byera mu karere kawe, uteganye umusaruro w'igihembwe kizaza, "
                         "kandi umenye ibyo amakuru avuga. Ni ubuntu, nta konti ikenewe.",
                         "Voyez où en est le maïs dans votre district, estimez votre récolte et découvrez "
                         "ce que disent les données. Gratuit, sans compte.")}</p></div>', unsafe_allow_html=True)
    if st.button(tx("🌽  Estimate my maize harvest", "🌽  Teganya umusaruro w'ibigori byanjye",
                    "🌽  Estimer ma récolte de maïs"), type="primary", width="stretch"):
        go_to("predict")

    st.markdown(f'<div class="section-label">{tx("My district", "Akarere kanjye", "Mon district")}</div>',
                unsafe_allow_html=True)
    districts = sorted(df["district"].unique())
    current = st.session_state.get("district_choice")
    a, b = st.columns([3, 1], vertical_alignment="bottom")
    district = a.selectbox(t("district"), districts, index=districts.index(current) if current in districts else 0,
                           format_func=lambda d: f"{d} · {province_name(data.DISTRICT_PROVINCE[d])}")
    st.session_state["district_choice"] = district
    if b.button(tx("Open", "Fungura", "Ouvrir"), width="stretch"):
        go_to("my-district")
    part = df[df["district"] == district]
    cols = st.columns(3)
    for col, season in zip(cols[:2], ["A", "B"]):
        rows = part[part["season"] == season].sort_values("year")
        last = rows.iloc[-1]
        with col:
            charts.kpi(tx("Season {s}, latest ({y})", "Igihembwe {s}, giheruka ({y})", "Saison {s}, dernière ({y})",
                          s=season, y=int(last["year"])),
                       f"{fmt(last['maize_yield_kg_ha'])} kg/ha",
                       tx("usual: {v} kg/ha", "bisanzwe: {v} kg/ha", "habituel : {v} kg/ha",
                          v=fmt(rows["maize_yield_kg_ha"].median())))
    with cols[2]:
        rank = int(an.district_summary(df).reset_index(drop=True).query("district == @district").index[0]) + 1
        charts.kpi(tx("Rank in Rwanda", "Umwanya mu Rwanda", "Rang au Rwanda"), f"{rank} / 30",
                   tx("by average yield 2018-2025", "ku musaruro mpuzandengo 2018-2025",
                      "selon le rendement moyen 2018-2025"))

    st.markdown(f'<div class="section-label">{tx("What the data shows", "Ibyo amakuru agaragaza", "Ce que montrent les données")}</div>',
                unsafe_allow_html=True)
    season_avg = df.groupby("season")["maize_yield_kg_ha"].mean()
    trend = df.groupby("year")["maize_yield_kg_ha"].mean()
    groups, _ = an.adoption_groups(df, "inorganic_fertilizer_pct_plots")
    c1, c2, c3 = st.columns(3)
    with c1:
        charts.card(tx("Season A gives more maize", "Igihembwe A cyera cyane", "La saison A produit plus"),
                    tx("Across Rwanda, Season A averaged {a} kg/ha and Season B {b} kg/ha.",
                       "Mu Rwanda, Igihembwe A cyeze {a} kg/ha ugereranyije, Igihembwe B {b} kg/ha.",
                       "Au Rwanda, la saison A a donné {a} kg/ha en moyenne et la B {b} kg/ha.",
                       a=fmt(season_avg["A"]), b=fmt(season_avg["B"])), "🌾")
    with c2:
        charts.card(tx("Yields went up", "Umusaruro wiyongereye", "Les rendements ont augmenté"),
                    tx("The national average went from {a} kg/ha in {y0} to {b} kg/ha in {y1}.",
                       "Impuzandengo y'igihugu yavuye kuri {a} kg/ha muri {y0} igera kuri {b} kg/ha muri {y1}.",
                       "La moyenne nationale est passée de {a} kg/ha en {y0} à {b} kg/ha en {y1}.",
                       a=fmt(trend.iloc[0]), y0=trend.index[0], b=fmt(trend.iloc[-1]), y1=trend.index[-1]), "📈")
    with c3:
        charts.card(tx("Fertilizer goes with more maize", "Ifumbire ijyana n'umusaruro mwinshi",
                       "L'engrais va avec plus de maïs"),
                    tx("Where many fields got mineral fertilizer, yield averaged {h} kg/ha; where few did, "
                       "{l} kg/ha. Other things also differ between these places.",
                       "Aho imirima myinshi yahawe ifumbire mvaruganda, umusaruro wari {h} kg/ha; aho ari mike, "
                       "{l} kg/ha. Hari n'ibindi bitandukanya aho hantu.",
                       "Là où beaucoup de champs ont reçu de l'engrais minéral : {h} kg/ha ; là où peu : "
                       "{l} kg/ha. D'autres facteurs diffèrent aussi.",
                       h=fmt(groups["mean_yield"].iloc[-1]), l=fmt(groups["mean_yield"].iloc[0])), "🧪")
    if st.button(tx("More insights and advice", "Ibindi byo kumenya n'inama", "Plus de constats et de conseils"),
                 width="stretch"):
        go_to("insights")
