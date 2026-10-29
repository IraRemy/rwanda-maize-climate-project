"""
Sign-in for the dashboard.

Two kinds of users, each with their own pages:
    citizen    farmers and the public: no account needed, yield estimator only
    official   government staff (MINAGRI, RAB, NISR, districts): account and password;
               national and district views, policy scenarios and data quality

Official accounts are kept in .streamlit/secrets.toml (never in git) as salted PBKDF2
hashes, so the file does not contain any password. Add an account from the project root:
    python -m dashboard.auth add USERNAME "Full name" "Institution"
(the password is asked for, or read from the DASHBOARD_PASSWORD environment variable).
"""

import argparse
import getpass
import hashlib
import hmac
import os
import sys
import time
import tomllib
from pathlib import Path

SECRETS_FILE = Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml"
ITERATIONS = 310_000               # PBKDF2-SHA256 work factor (OWASP recommendation)
MAX_TRIES = 5                      # failed sign-ins before a pause
PAUSE_SECONDS = 30


# =============================================================================
# 1. ACCOUNTS
# =============================================================================

def hash_password(password, salt_hex=None):
    salt_hex = salt_hex or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex),
                                 ITERATIONS)
    return salt_hex, digest.hex()


def officials():
    """{username: {'name', 'institution', 'salt', 'hash'}} from the secrets file."""
    if not SECRETS_FILE.exists():
        return {}
    with open(SECRETS_FILE, "rb") as file:
        return tomllib.load(file).get("officials", {})


def check(username, password):
    """The account if the password is right, else None (same work either way)."""
    account = officials().get(username.strip().lower())
    salt = account["salt"] if account else "00" * 16
    _, digest = hash_password(password, salt)
    if account and hmac.compare_digest(digest, account["hash"]):
        return account
    return None


def add(username, name, institution, password):
    username = username.strip().lower()
    if not username.replace(".", "").replace("_", "").isalnum():
        raise SystemExit("Username: letters, numbers, '.' and '_' only")
    if username in officials():
        raise SystemExit(f"'{username}' already exists; remove its section from {SECRETS_FILE}")
    if len(password) < 10:
        raise SystemExit("Use a password of at least 10 characters")
    salt, digest = hash_password(password)
    SECRETS_FILE.parent.mkdir(exist_ok=True)
    clean = lambda text: text.replace('"', "'")
    with open(SECRETS_FILE, "a", encoding="utf-8") as file:
        file.write(f'\n[officials."{username}"]\nname = "{clean(name)}"\n'
                   f'institution = "{clean(institution)}"\nsalt = "{salt}"\nhash = "{digest}"\n')
    print(f"Added official account '{username}' to {SECRETS_FILE}")


# =============================================================================
# 2. SIGN-IN PAGE
# =============================================================================

def sign_in(role, name, institution=""):
    import streamlit as st
    st.session_state.update(role=role, user_name=name, user_institution=institution)
    st.rerun()


def sign_out():
    import streamlit as st
    for key in ["role", "user_name", "user_institution", "district_choice"]:
        st.session_state.pop(key, None)
    st.rerun()


def login_page():
    import streamlit as st

    from dashboard.i18n import LANGUAGES, t

    top = st.columns([3, 2])
    with top[1]:
        st.radio(t("language"), list(LANGUAGES), key="lang", horizontal=True,
                 format_func=LANGUAGES.get)
    st.markdown(f'<div class="hero"><div style="font-size:2.2rem">🌽</div>'
                f'<h1>{t("app_title")}</h1><p>{t("login_tagline")}</p></div>',
                unsafe_allow_html=True)
    st.write("")

    citizen, official = st.columns(2, gap="large")
    with citizen, st.container(border=True):
        st.markdown(f'<div class="icon" style="font-size:2rem">👩🏾‍🌾</div>'
                    f'<h3>{t("citizen_title")}</h3><p class="muted">{t("citizen_desc")}</p>',
                    unsafe_allow_html=True)
        with st.form("citizen"):
            name = st.text_input(t("your_name_optional"), max_chars=60)
            if st.form_submit_button(t("continue"), type="primary", width="stretch"):
                sign_in("citizen", name.strip())

    with official, st.container(border=True):
        st.markdown(f'<div class="icon" style="font-size:2rem">🏛️</div>'
                    f'<h3>{t("official_title")}</h3><p class="muted">{t("official_desc")}</p>',
                    unsafe_allow_html=True)
        if not officials():
            st.info(t("no_accounts"))
        paused = time.time() < st.session_state.get("paused_until", 0)
        with st.form("official"):
            username = st.text_input(t("username"), max_chars=60)
            password = st.text_input(t("password"), type="password", max_chars=200)
            submitted = st.form_submit_button(t("sign_in"), type="primary", width="stretch")
        if submitted and paused:
            st.error(t("paused", seconds=PAUSE_SECONDS))
        elif submitted:
            account = check(username, password)
            if account:
                st.session_state["failed_logins"] = 0
                sign_in("official", account.get("name", username), account.get("institution", ""))
            failed = st.session_state.get("failed_logins", 0) + 1
            st.session_state["failed_logins"] = failed
            if failed >= MAX_TRIES:
                st.session_state.update(failed_logins=0, paused_until=time.time() + PAUSE_SECONDS)
            st.error(t("wrong_login"))

    st.caption(t("sources") + " · " + t("privacy_note"))


# =============================================================================
# 3. COMMAND LINE
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Manage official dashboard accounts")
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("add", help="add an official account")
    new.add_argument("username")
    new.add_argument("name")
    new.add_argument("institution", nargs="?", default="")
    sub.add_parser("list", help="list official accounts")
    args = parser.parse_args()

    if args.command == "list":
        for username, account in officials().items():
            print(f"{username:20s} {account.get('name', '')} ({account.get('institution', '')})")
        return
    password = os.environ.get("DASHBOARD_PASSWORD")
    if not password:
        if not sys.stdin.isatty():
            raise SystemExit("Set DASHBOARD_PASSWORD or run in a terminal to type the password")
        password = getpass.getpass("Password: ")
        if password != getpass.getpass("Repeat password: "):
            raise SystemExit("Passwords do not match")
    add(args.username, args.name, args.institution, password)


if __name__ == "__main__":
    main()
