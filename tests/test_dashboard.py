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

from dashboard import data, geo
from dashboard.i18n import LANGUAGES, STRINGS
from dashboard.seasons import season_on

DASHBOARD = Path(__file__).resolve().parents[1] / "dashboard"
VIEWS = ["national", "district", "data_quality", "model_evaluation"]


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
# 3. Every page renders in every language
# ---------------------------------------------------------------------------

def render_page(view, lang, test=None):
    import importlib
    import streamlit as st
    st.session_state["lang"] = lang
    st.session_state["district_choice"] = "Nyagatare"
    st.session_state["pages"] = {}
    module = importlib.import_module("dashboard.views." + view)
    if test == "districts":
        module.unseen_districts()
    else:
        module.render()


@pytest.mark.parametrize("lang", list(LANGUAGES))
@pytest.mark.parametrize("view", VIEWS)
def test_page_renders(view, lang):
    if not data.outputs_present():
        pytest.skip("pipeline outputs not found - run python main.py first")
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_function(render_page, args=(view, lang), default_timeout=120).run()
    assert not app.exception, [e.value for e in app.exception]


def test_unseen_districts_panel_renders():
    if not data.outputs_present():
        pytest.skip("pipeline outputs not found - run python main.py first")
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_function(render_page, args=("model_evaluation", "en", "districts"),
                                default_timeout=120).run()
    assert not app.exception, [e.value for e in app.exception]
