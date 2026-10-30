"""
Rwanda maize yield dashboard.

Uses the cleaned and validated data and the trained model to help two kinds of users:
    citizens    farmers, cooperatives and the public (no account):
                    Yield estimator   expected yield and harvest for a coming season
    officials   MINAGRI, RAB, NISR and district staff (account and password):
                    National overview, District profile, Yield estimator with a policy
                    scenario for all districts, Data quality

The dashboard only reads files in outputs/; run `python main.py` to refresh it.
Official accounts: see dashboard/auth.py.

Run from the project root:
    streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit puts dashboard/ on the path; the project root is needed for `import dashboard`.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dashboard.services import auth, data                                           # noqa: E402
from dashboard.components.charts import CSS                                           # noqa: E402
from dashboard.utils.i18n import LANGUAGES, month_year, t                        # noqa: E402
from dashboard.utils.seasons import season_on                                    # noqa: E402
from dashboard.views import data_quality, district, national, predict     # noqa: E402

st.set_page_config(page_title="Maize Yield Rwanda", page_icon="🌽", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)


def language():
    """Language from the page link the first time, then from the switch."""
    lang = st.query_params.get("lang", "en")
    st.session_state.setdefault("lang", lang if lang in LANGUAGES else "en")


def sidebar():
    with st.sidebar:
        st.markdown(f'<div class="brand">🌽 {t("app_title")}</div>', unsafe_allow_html=True)
        role = st.session_state["role"]
        who = st.session_state.get("user_name") or t("role_" + role)
        institution = st.session_state.get("user_institution")
        st.caption(f"{t('signed_in_as')} **{who}**" + (f" · {institution}" if institution else "")
                   + f" · {t('role_' + role)}")
        if st.button(t("sign_out"), width="stretch"):
            auth.sign_out()
        st.radio(t("language"), list(LANGUAGES), key="lang", horizontal=True,
                 format_func=LANGUAGES.get)

        # Which season is in the field today, and which is the latest with survey data.
        season, year, stage = season_on()
        now = t("season_now", season=season, year=year, stage=t("stage_" + stage))
        if season != "C":
            latest = data.integrated().query("season == @season")["year"].max()
            now += "<br>" + t("season_latest", season=season, year=latest)
        st.markdown(f'<div class="season-now">{now}</div>', unsafe_allow_html=True)


def footer():
    run = data.last_pipeline_run()
    with st.sidebar:
        st.markdown(f'<div class="muted" style="margin-top:1.5rem">{t("sources")}<br>'
                    f'{t("last_run")}: {month_year(run) if run else "-"}</div>',
                    unsafe_allow_html=True)


def pages_for(role):
    """Each role sees only its own pages; other pages are not registered at all."""
    if role == "citizen":
        return [st.Page(predict.render_citizen, title=t("nav_predict"), icon="🌱",
                        url_path="estimate", default=True)]
    return [
        st.Page(national.render, title=t("nav_national"), icon="🗺️", url_path="national",
                default=True),
        st.Page(district.render, title=t("nav_district"), icon="📍", url_path="district"),
        st.Page(predict.render_official, title=t("nav_predict"), icon="🌱", url_path="estimate"),
        st.Page(data_quality.render, title=t("nav_quality"), icon="✅", url_path="data-quality"),
    ]


if not data.outputs_present():
    st.error(t("no_outputs"))
    st.stop()

language()
role = st.session_state.get("role")
if role is None:
    navigation = st.navigation([st.Page(auth.login_page, title=t("sign_in"), icon="🔐",
                                        url_path="login", default=True)], position="hidden")
    navigation.run()
    st.query_params["lang"] = st.session_state["lang"]
    st.stop()

sidebar()
pages = pages_for(role)
st.session_state["pages"] = {p.url_path: p for p in pages}
navigation = st.navigation(pages)
footer()
st.query_params["lang"] = st.session_state["lang"]
navigation.run()
