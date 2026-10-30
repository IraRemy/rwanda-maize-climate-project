"""
Sign-in for the Government & Officers portal. Accounts: dashboard/services/auth.py.
"""

import time

import streamlit as st

from dashboard.components.controls import go_to
from dashboard.services import auth
from dashboard.utils.i18n import t, tx


def render():
    st.title(tx("Officer sign-in", "Kwinjira kw'abakozi", "Connexion des agents"))
    st.caption(t("official_desc"))
    left, right = st.columns([3, 2], gap="large")
    with left, st.container(border=True):
        if not auth.officials():
            st.info(t("no_accounts"))
        paused = time.time() < st.session_state.get("paused_until", 0)
        with st.form("official"):
            username = st.text_input(t("username"), max_chars=60)
            password = st.text_input(t("password"), type="password", max_chars=200)
            submitted = st.form_submit_button(t("sign_in"), type="primary", width="stretch")
        if submitted and paused:
            st.error(t("paused", seconds=auth.PAUSE_SECONDS))
        elif submitted:
            account = auth.check(username, password)
            if account:
                st.session_state["failed_logins"] = 0
                auth.sign_in("official", account.get("name", username), account.get("institution", ""))
            failed = st.session_state.get("failed_logins", 0) + 1
            st.session_state["failed_logins"] = failed
            if failed >= auth.MAX_TRIES:
                st.session_state.update(failed_logins=0, paused_until=time.time() + auth.PAUSE_SECONDS)
            st.error(t("wrong_login"))
    with right:
        st.markdown(f'<div class="info">{tx("Farmers and citizens do not need an account.",
                                             "Abahinzi n'abaturage ntibakeneye konti.",
                                             "Les agriculteurs et citoyens n'ont pas besoin de compte.")}</div>',
                    unsafe_allow_html=True)
        if st.button(tx("Go to the Farmers portal", "Jya ahagenewe abahinzi", "Aller au portail agriculteurs"),
                     width="stretch", icon="🌱"):
            go_to("farmers")
        st.caption(t("privacy_note"))
