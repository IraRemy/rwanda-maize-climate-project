"""
Automatic checks of the dashboard (dashboard/).

Run from the project root:
    python -m pytest tests/test_dashboard.py

The page tests are skipped if the pipeline has not been run yet (python main.py).
"""

import re
import string
from datetime import date
from pathlib import Path

import pytest

from dashboard.services import auth, data, geo, model
from dashboard.utils.i18n import LANGUAGES, STRINGS
from dashboard.utils.seasons import season_on

DASHBOARD = Path(__file__).resolve().parents[1] / "dashboard"
PAGES = [("services.auth", None), ("views.national", "official"), ("views.district", "official"),
         ("views.data_quality", "official"), ("views.predict", "citizen"),
         ("views.predict", "official")]


# ---------------------------------------------------------------------------
# 1. Text in three languages
# ---------------------------------------------------------------------------

def used_keys():
    """Every literal key passed to t(...) in the dashboard code (built keys such as
    t("w_" + column) are covered by the page tests)."""
    keys = set()
    for path in DASHBOARD.rglob("*.py"):
        keys |= set(re.findall(r"\bt\(\s*[\"']([a-z0-9_]+)[\"']\s*[,)]",
                               path.read_text(encoding="utf-8")))
    return keys


def test_every_used_text_is_translated():
    missing = sorted(k for k in used_keys() if k not in STRINGS)
    assert not missing, f"no text for: {missing}"


def test_every_text_has_all_languages_with_same_placeholders():
    for key, texts in STRINGS.items():
        assert len(texts) == len(LANGUAGES), key
        fields = [{f for _, f, _, _ in string.Formatter().parse(text) if f} for text in texts]
        assert all(text.strip() for text in texts), key
        assert all(f == fields[0] for f in fields), f"{key}: placeholders differ {fields}"


# ---------------------------------------------------------------------------
# 2. Calendar and geography
# ---------------------------------------------------------------------------

def test_agricultural_calendar():
    assert season_on(date(2026, 10, 30)) == ("A", 2027, "planting")   # Season A 2027 starts in Sep 2026
    assert season_on(date(2026, 1, 15)) == ("A", 2026, "harvest")
    assert season_on(date(2026, 4, 1)) == ("B", 2026, "growing")
    assert season_on(date(2026, 8, 1))[0] == "C"


def test_thirty_districts_with_symmetric_neighbours():
    assert len(geo.CENTROIDS) == len(geo.NEIGHBOURS) == len(data.DISTRICT_PROVINCE) == 30
    for district, neighbours in geo.NEIGHBOURS.items():
        assert neighbours, district
        for other in neighbours:
            assert district in geo.NEIGHBOURS[other], (district, other)


# ---------------------------------------------------------------------------
# 3. Sign-in and the trained model
# ---------------------------------------------------------------------------

def test_password_check(tmp_path, monkeypatch):
    monkeypatch.setattr(auth, "SECRETS_FILE", tmp_path / "secrets.toml")
    auth.add("Test.User", "Test User", "NISR", "a long password")
    assert auth.check("test.user", "a long password")["name"] == "Test User"
    assert auth.check("test.user", "wrong password") is None
    assert auth.check("nobody", "a long password") is None
    assert "a long password" not in (tmp_path / "secrets.toml").read_text()


def test_model_follows_its_inputs():
    if not data.outputs_present():
        pytest.skip("pipeline outputs not found - run python main.py first")
    inputs, _ = model.defaults("Huye", "A", model.latest_year() + 1)
    base = model.estimate("A", inputs)
    assert 300 < base < 5000
    more = model.estimate("A", {**inputs, "inorganic_fertilizer_pct_plots": inputs[
        "inorganic_fertilizer_pct_plots"] + 20})
    assert more > base                       # more mineral fertilizer -> higher estimate
    table = model.all_districts("B", model.latest_year() + 1)
    assert len(table) == 30 and table["estimate_kg_ha"].between(300, 5000).all()


# ---------------------------------------------------------------------------
# 4. Every page renders in every language, for the right role
# ---------------------------------------------------------------------------

def render_page(view, lang, role):
    import importlib
    import streamlit as st
    st.session_state.update(lang=lang, role=role, district_choice="Nyagatare", pages={})
    module = importlib.import_module("dashboard." + view)
    if view == "services.auth":
        module.login_page()
    elif view == "views.predict":
        getattr(module, "render_" + role)()
    else:
        module.render()


@pytest.mark.parametrize("lang", list(LANGUAGES))
@pytest.mark.parametrize("view, role", PAGES)
def test_page_renders(view, role, lang):
    if not data.outputs_present():
        pytest.skip("pipeline outputs not found - run python main.py first")
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_function(render_page, args=(view, lang, role), default_timeout=120).run()
    assert not app.exception, [e.value for e in app.exception]


def test_citizen_sees_only_the_estimator():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(DASHBOARD / "app.py"), default_timeout=120)
    app.session_state["role"] = "citizen"
    app.run()
    assert not app.exception
    assert [p for p in app.main.children] and "Estimate your maize harvest" in [x.value for x in app.title]
