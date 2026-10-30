"""
Rwanda Maize Intelligence: data-driven insights for better maize production in Rwanda.

A decision-support dashboard on the project's validated dataset (30 districts, Seasons A
and B, 2018-2025) and its evaluated machine-learning model. Two portals:

    Farmers & Citizens          open to everyone, simple language, phone-first:
                                home, my district, insights and guidance, yield predictor
    Government & Officers       sign-in required (see dashboard/services/auth.py):
                                national overview, yield analysis, climate, farming
                                practices, risk and decision support, district
                                intelligence, full predictor, what-if simulator, reports;
                                administration: data explorer, data quality and model monitoring

The dashboard only reads files (outputs/ by default, see dashboard/config.py); run
`python main.py` to refresh them.

Run from the project root:
    streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit puts dashboard/ on the path; the project root is needed for `import dashboard`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dashboard.components.charts import CSS                                # noqa: E402
from dashboard.config import APP_NAME                                      # noqa: E402
from dashboard.services import auth, data                                  # noqa: E402
from dashboard.utils.i18n import LANGUAGES, month_year, t, tx              # noqa: E402
from dashboard.utils.seasons import season_on                              # noqa: E402
from dashboard.views import (about, climate, data_quality, district, explorer,  # noqa: E402
                             farmer_district, farmer_home, farmer_insights, home, national,
                             practices, predictor, reports, risk, signin, simulator,
                             yield_analysis)

st.set_page_config(page_title=APP_NAME, page_icon="🌽", layout="wide",
                   initial_sidebar_state="auto")
st.markdown(CSS, unsafe_allow_html=True)


def language():
    """Language from the page link the first time, then from the switch."""
    lang = st.query_params.get("lang", "en")
    st.session_state.setdefault("lang", lang if lang in LANGUAGES else "en")


def page(view, title, icon, path, default=False):
    return st.Page(view, title=title, icon=icon, url_path=path, default=default)


def pages():
    """Sections and pages. Government pages are only registered for signed-in officials."""
    official = st.session_state.get("role") == "official"
    sections = {
        "": [page(home.render, tx("Home", "Ahabanza", "Accueil"), "🏠", "home", default=True)],
        tx("Farmers & Citizens", "Abahinzi n'abaturage", "Agriculteurs et citoyens"): [
            page(farmer_home.render, tx("Farmer home", "Ahabanza h'umuhinzi", "Accueil agriculteur"),
                 "🌱", "farmers"),
            page(predictor.render_farmer, tx("Maize Yield Predictor", "Teganya umusaruro w'ibigori",
                                             "Prédire le rendement du maïs"), "🌽", "predict"),
            page(farmer_district.render, tx("My district", "Akarere kanjye", "Mon district"),
                 "📍", "my-district"),
            page(farmer_insights.render, tx("Insights & guidance", "Inama n'ibyo twize",
                                            "Constats et conseils"), "💡", "insights"),
        ],
    }
    government = tx("Government & Officers", "Abakozi ba Leta", "Gouvernement et agents")
    if official:
        sections[government] = [
            page(national.render, tx("National Overview", "Igihugu cyose", "Vue nationale"), "🗺️", "national"),
            page(yield_analysis.render, "Yield Analysis", "📈", "yield-analysis"),
            page(climate.render, "Climate Insights", "🌦️", "climate"),
            page(practices.render, "Farming Practices", "🧪", "practices"),
            page(risk.render, "Risk & Decision Support", "🧭", "risk"),
            page(district.render, tx("District Intelligence", "Amakuru y'akarere", "Intelligence du district"),
                 "🏘️", "district"),
            page(predictor.render_official, tx("Maize Yield Predictor (full)", "Teganya umusaruro (byose)",
                                               "Prédicteur (complet)"), "🎯", "predictor-pro"),
            page(simulator.render, "What-if Simulator", "🎛️", "simulator"),
            page(reports.render, "Reports & Downloads", "📄", "reports"),
        ]
        sections[tx("Administration", "Ubuyobozi", "Administration")] = [
            page(explorer.render, "Data Explorer", "🔎", "explorer"),
            page(data_quality.render, "Data Quality & Model Monitoring", "✅", "data-quality"),
        ]
    else:
        sections[government] = [page(signin.render, tx("Officer sign-in", "Kwinjira kw'abakozi",
                                                       "Connexion des agents"), "🔐", "sign-in")]
    sections[tx("About", "Ibyerekeye", "À propos")] = [
        page(about.render, tx("About the Project", "Ibyerekeye umushinga", "À propos du projet"),
             "ℹ️", "about")]
    return sections


def sidebar():
    with st.sidebar:
        st.markdown(f'<div class="brand">🌽 {APP_NAME.upper()}</div>'
                    f'<div class="brand-sub">{t("tagline")}</div>', unsafe_allow_html=True)
        st.radio(t("language"), list(LANGUAGES), key="lang", horizontal=True,
                 format_func=LANGUAGES.get)
        if st.session_state.get("role") == "official":
            name = st.session_state.get("user_name", "")
            institution = st.session_state.get("user_institution")
            st.caption(f"{t('signed_in_as')} **{name}**" + (f" · {institution}" if institution else ""))
            if st.button(t("sign_out"), width="stretch"):
                auth.sign_out()

        season, year, stage = season_on()
        now = t("season_now", season=season, year=year, stage=t("stage_" + stage))
        if season != "C":
            latest = data.integrated().query("season == @season")["year"].max()
            now += "<br>" + t("season_latest", season=season, year=latest)
        st.markdown(f'<div class="season-now">{now}</div>', unsafe_allow_html=True)


def footer():
    run = data.last_pipeline_run()
    with st.sidebar:
        st.markdown(f'<div class="muted" style="margin-top:1.2rem">{t("sources")}<br>'
                    f'{t("last_run")}: {month_year(run) if run else "-"}<br><br>'
                    f'{t("not_affiliated")}</div>', unsafe_allow_html=True)


if not data.outputs_present():
    st.error(t("no_outputs"))
    st.stop()

language()
sidebar()
sections = pages()
st.session_state["pages"] = {p.url_path: p for group in sections.values() for p in group}
navigation = st.navigation(sections)
if st.session_state.pop("just_signed_in", False):
    st.switch_page(st.session_state["pages"]["national"])
footer()
st.query_params["lang"] = st.session_state["lang"]
navigation.run()
