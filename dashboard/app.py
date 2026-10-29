"""
Rwanda maize yield dashboard.

Four views on the same validated pipeline outputs, one per user group (see the wireframes):
    National overview    policy makers (MINAGRI, NISR management)
    District profile     district agronomists and extension staff, also on a phone
    Data quality         NISR data team
    Model evaluation     supervisor, examiners and researchers

The dashboard only reads files in outputs/; run `python main.py` to refresh it.

Run from the project root:
    streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit puts dashboard/ on the path; the project root is needed for `import dashboard`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dashboard import data                                   # noqa: E402
from dashboard.charts import CSS                             # noqa: E402
from dashboard.i18n import LANGUAGES, t, month_year         # noqa: E402
from dashboard.seasons import season_on                      # noqa: E402
from dashboard.views import data_quality, district, model_evaluation, national  # noqa: E402

st.set_page_config(page_title="Maize Yield Rwanda", page_icon="🌽", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)


def sidebar():
    with st.sidebar:
        st.markdown(f"### {t('app_title')}")
        codes = list(LANGUAGES)
        lang = st.query_params.get("lang", "en")
        st.session_state.setdefault("lang", lang if lang in codes else "en")
        st.radio(t("language"), codes, key="lang", horizontal=True,
                 format_func=LANGUAGES.get)
        st.query_params["lang"] = st.session_state["lang"]

        # Which season is in the field today, and which is the latest with survey data.
        season, year, stage = season_on()
        latest = data.integrated().query("season == @season")["year"].max() if season != "C" else None
        now = t("season_now", season=season, year=year, stage=t("stage_" + stage))
        if latest:
            now += "<br>" + t("season_latest", season=season, year=latest)
        st.markdown(f'<div class="season-now">{now}</div>', unsafe_allow_html=True)


def footer():
    run = data.last_pipeline_run()
    with st.sidebar:
        st.markdown(f'<div class="muted" style="margin-top:1.5rem">{t("sources")}<br>'
                    f'{t("last_run")}: {month_year(run) if run else "-"}</div>',
                    unsafe_allow_html=True)


if not data.outputs_present():
    st.error(t("no_outputs"))
    st.stop()

sidebar()
pages = [st.Page(national.render, title=t("nav_national"), icon="🗺️", url_path="national",
                 default=True),
         st.Page(district.render, title=t("nav_district"), icon="📍", url_path="district"),
         st.Page(data_quality.render, title=t("nav_quality"), icon="✅", url_path="data-quality"),
         st.Page(model_evaluation.render, title=t("nav_models"), icon="📊", url_path="models")]
st.session_state["pages"] = {p.url_path: p for p in pages}
navigation = st.navigation(pages)
footer()
navigation.run()
