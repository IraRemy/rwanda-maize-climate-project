"""
Sign-in for the dashboard.

The Farmers & Citizens portal is open to everyone. The Government & Officers portal
(national and district analysis, simulator, reports, data explorer, data quality and model
monitoring) needs an official account; the sign-in page is dashboard/views/signin.py.

Official accounts are kept in .streamlit/secrets.toml (never in git) as salted PBKDF2
hashes, so the file does not contain any password. Add an account from the project root:
    python -m dashboard.services.auth add USERNAME "Full name" "Institution"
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

from dashboard.config import SECRETS_FILE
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
# 2. SESSION
# =============================================================================

def sign_in(role, name, institution=""):
    import streamlit as st
    st.session_state.update(role=role, user_name=name, user_institution=institution,
                            just_signed_in=True)
    st.rerun()


def sign_out():
    import streamlit as st
    for key in ["role", "user_name", "user_institution", "district_choice"]:
        st.session_state.pop(key, None)
    st.rerun()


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
