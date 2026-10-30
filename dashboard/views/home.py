"""
Home: what the platform is, the two entry points, and a few facts from the data.
"""

import streamlit as st

from dashboard.components.controls import fmt, go_to
from dashboard.config import APP_NAME
from dashboard.services import data, model
from dashboard.utils.i18n import t, tx


def render():
    st.markdown(
        f'<div class="hero"><div class="hero-title">🌽 {APP_NAME}</div>'
        f'<div class="hero-sub">{t("tagline")}</div>'
        f'<p>{tx("Maize yield, weather and farming practices for all 30 districts of Rwanda, "
                 "Seasons A and B, 2018-2025, with a tested machine-learning model to estimate "
                 "the yield of a coming season.",
                 "Umusaruro w'ibigori, ikirere n'uburyo bwo guhinga mu turere 30 tw'u Rwanda, "
                 "Ibihembwe A na B, 2018-2025, hamwe na modeli yageragejwe iteganya umusaruro "
                 "w'igihembwe kizaza.",
                 "Rendement du maïs, météo et pratiques agricoles pour les 30 districts du "
                 "Rwanda, saisons A et B, 2018-2025, avec un modèle testé pour estimer le "
                 "rendement d'une saison à venir.")}</p></div>', unsafe_allow_html=True)

    farmer, officer = st.columns(2, gap="large")
    with farmer:
        st.markdown(f'<div class="entry gold"><div style="font-size:2rem">👩🏾‍🌾</div>'
                    f'<h3>{tx("Farmers & Citizens", "Abahinzi n'abaturage", "Agriculteurs et citoyens")}</h3>'
                    f'<p class="muted">{tx("Estimate your maize harvest, see how your district is doing, "
                                           "and read what the data says in simple words. No account needed.",
                                           "Teganya umusaruro w'ibigori byawe, urebe uko akarere kawe "
                                           "gahagaze, kandi usome ibyo amakuru avuga mu magambo yoroshye. "
                                           "Nta konti ikenewe.",
                                           "Estimez votre récolte, voyez où en est votre district et lisez "
                                           "ce que disent les données, simplement. Sans compte.")}</p></div>',
                    unsafe_allow_html=True)
        a, b = st.columns(2)
        if a.button(tx("Predict my yield", "Teganya umusaruro", "Prédire mon rendement"), type="primary",
                    width="stretch", icon="🌽"):
            go_to("predict")
        if b.button(tx("Farmers portal", "Ahagenewe abahinzi", "Portail agriculteurs"), width="stretch"):
            go_to("farmers")
    with officer:
        st.markdown(f'<div class="entry"><div style="font-size:2rem">🏛️</div>'
                    f'<h3>{tx("Government & Agricultural Officers", "Abakozi ba Leta n'ab'ubuhinzi",
                              "Gouvernement et agents agricoles")}</h3>'
                    f'<p class="muted">{tx("National and district analysis, climate and farming practices, "
                                           "risk indicators, a what-if simulator, reports and data quality. "
                                           "Sign-in required.",
                                           "Isesengura ry'igihugu n'uturere, ikirere n'uburyo bwo guhinga, "
                                           "ibipimo by'ibyago, igerageza, raporo n'ubuziranenge bw'amakuru. "
                                           "Bisaba kwinjira.",
                                           "Analyses nationale et par district, climat et pratiques, "
                                           "risques, simulateur, rapports et qualité des données. "
                                           "Connexion requise.")}</p></div>', unsafe_allow_html=True)
        signed_in = st.session_state.get("role") == "official"
        label = tx("Open the government portal", "Fungura ahagenewe abakozi", "Ouvrir le portail") \
            if signed_in else tx("Officer sign-in", "Kwinjira kw'abakozi", "Connexion des agents")
        if st.button(label, type="primary", width="stretch", icon="🔐"):
            go_to("national" if signed_in else "sign-in")

    st.markdown(f'<div class="section-label">{tx("What is inside", "Ibirimo", "Contenu")}</div>',
                unsafe_allow_html=True)
    df = data.integrated()
    checks = data.read_dataset("validation_checks.csv")
    info = model.info()
    cols = st.columns(4)
    facts = [
        (tx("Districts", "Uturere", "Districts"), df["district"].nunique(),
         tx("all of Rwanda", "u Rwanda rwose", "tout le Rwanda")),
        (tx("Seasons of data", "Ibihembwe by'amakuru", "Saisons de données"),
         df[["year", "season"]].drop_duplicates().shape[0],
         f"A + B, {df['year'].min()}-{df['year'].max()}"),
        (tx("Data checks passed", "Igenzura ryatsinze", "Contrôles réussis"),
         f"{(checks['result'] == 'PASS').sum()} / {len(checks)}",
         tx("before any analysis", "mbere y'isesengura", "avant toute analyse")),
        (tx("Typical model error", "Ikosa risanzwe rya modeli", "Erreur typique du modèle"),
         f"±{fmt(info['metrics']['RMSE'])} kg/ha",
         tx("on seasons it had not seen", "ku bihembwe itari yarabonye", "sur des saisons non vues")),
    ]
    for col, (label, value, note) in zip(cols, facts):
        with col:
            st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div>'
                        f'<div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',
                        unsafe_allow_html=True)

    st.caption(tx("Data: NISR Seasonal Agricultural Survey, CHIRPS rainfall, ERA5-Land temperature. "
                  "Season C is not covered: maize is grown in Seasons A and B.",
                  "Amakuru: Ubushakashatsi bwa NISR ku buhinzi bw'ibihembwe, imvura ya CHIRPS, "
                  "ubushyuhe bwa ERA5-Land. Igihembwe C ntikirimo: ibigori bihingwa mu bihembwe A na B.",
                  "Données : enquête agricole saisonnière du NISR, pluie CHIRPS, température ERA5-Land. "
                  "La saison C n'est pas couverte : le maïs est cultivé en saisons A et B.")
               + " " + t("not_affiliated"))
