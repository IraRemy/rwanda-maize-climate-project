"""
Automatic checks of the dashboard (dashboard/).

Run from the project root:
    python -m pytest tests/test_dashboard.py

Tests that need the pipeline outputs are skipped if `python main.py` has not been run.
"""

import re
import string
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from dashboard.services import analytics, auth, data, geo, model, reports
from dashboard.utils.i18n import LANGUAGES, STRINGS
from dashboard.utils.seasons import season_on

DASHBOARD = Path(__file__).resolve().parents[1] / "dashboard"
APP = str(DASHBOARD / "app.py")
GOVERNMENT_VIEWS = ["national", "yield_analysis", "climate", "practices", "risk", "district", "simulator",
                    "reports", "explorer", "data_quality"]
PUBLIC_VIEWS = ["home", "farmer_home", "farmer_district", "farmer_insights", "about", "signin"]
GOVERNMENT_PATHS = {"national", "yield-analysis", "climate", "practices", "risk", "district",
                    "predictor-pro", "simulator", "reports", "explorer", "data-quality"}


def needs_outputs():
    if not data.outputs_present():
        pytest.skip("pipeline outputs not found - run python main.py first")


# ---------------------------------------------------------------------------
# 1. Text, calendar and geography
# ---------------------------------------------------------------------------

def used_keys():
    """Every literal key passed to t(...) in the dashboard code."""
    keys = set()
    for path in DASHBOARD.rglob("*.py"):
        keys |= set(re.findall(r"\bt\(\s*[\"']([a-z0-9_]+)[\"']\s*[,)]", path.read_text(encoding="utf-8")))
    return keys


def test_every_used_text_exists():
    missing = sorted(k for k in used_keys() if k not in STRINGS)
    assert not missing, f"no text for: {missing}"


def test_translations_keep_the_same_placeholders():
    for key, texts in STRINGS.items():
        assert texts and texts[0].strip(), key
        assert len(texts) <= len(LANGUAGES), key
        fields = [{f for _, f, _, _ in string.Formatter().parse(text) if f} for text in texts if text]
        assert all(f == fields[0] for f in fields), f"{key}: placeholders differ {fields}"


def test_agricultural_calendar():
    assert season_on(date(2026, 10, 30)) == ("A", 2027, "planting")   # Season A 2027 starts in Sep 2026
    assert season_on(date(2026, 1, 15)) == ("A", 2026, "harvest")
    assert season_on(date(2026, 4, 1)) == ("B", 2026, "growing")
    assert season_on(date(2026, 8, 1))[0] == "C"


def test_thirty_districts_with_symmetric_neighbours():
    assert len(geo.CENTROIDS) == len(geo.NEIGHBOURS) == len(data.DISTRICT_PROVINCE) == 30
    for district, neighbours in geo.NEIGHBOURS.items():
        for other in neighbours:
            assert district in geo.NEIGHBOURS[other], (district, other)


def test_password_check(tmp_path, monkeypatch):
    monkeypatch.setattr(auth, "SECRETS_FILE", tmp_path / "secrets.toml")
    auth.add("Test.User", "Test User", "NISR", "a long password")
    assert auth.check("test.user", "a long password")["name"] == "Test User"
    assert auth.check("test.user", "wrong password") is None
    assert auth.check("nobody", "a long password") is None
    assert "a long password" not in (tmp_path / "secrets.toml").read_text()


# ---------------------------------------------------------------------------
# 2. The model: the evaluated one, used correctly
# ---------------------------------------------------------------------------

def test_saved_model_reproduces_stage5_test_predictions():
    needs_outputs()
    rows = data.read_dataset(data.MODEL_READY_FILE.name)
    rows = rows[rows["year"].isin([2024, 2025])]
    saved = data.read_table("test_predictions.csv")
    column = "Ridge | A. All + last year's yield | separate seasons"
    merged = rows.merge(saved[["district", "year", "season", column]], on=["district", "year", "season"])
    estimates = np.concatenate([model.estimate(s, part[model.FEATURES]) for s, part in merged.groupby("season")])
    expected = np.concatenate([part[column].values for _, part in merged.groupby("season")])
    assert len(merged) == 120
    # The dashboard reads the delivered dataset copy, rounded to 2 decimals, and the saved
    # predictions are rounded to 0.1 kg/ha; together that moves estimates by under 1 kg/ha.
    assert np.abs(estimates - expected).max() <= 1.0


def test_metrics_come_from_stage5_tables():
    needs_outputs()
    table = data.read_table("model_comparison.csv")
    row = table[(table["model"] == "Ridge") & (table["feature_set"] == "A. All + last year's yield")
                & (table["seasons"] == "separate")].iloc[0]
    assert model.info()["metrics"]["RMSE"] == pytest.approx(row["RMSE"])


def test_explanation_adds_up_and_inputs_are_checked():
    needs_outputs()
    inputs, _ = model.defaults("Huye", "A", model.latest_year() + 1)
    value = model.estimate("A", inputs)
    baseline, parts = model.explain("A", inputs)
    assert baseline + sum(parts.values()) == pytest.approx(value, abs=1e-6)
    low, high = model.error_range("A", value)
    assert low < value < high
    errors, _ = model.validate("A", {**inputs, "inorganic_fertilizer_pct_plots": 130})
    assert errors and errors[0][0] == "inorganic_fertilizer_pct_plots"
    errors, warnings = model.validate("A", {**inputs, "rainy_days": 160})
    assert not errors and any(w[0] == "rainy_days" for w in warnings)
    more = model.estimate("A", {**inputs, "inorganic_fertilizer_pct_plots": inputs["inorganic_fertilizer_pct_plots"] + 20})
    assert more > value
    table = model.all_districts("B", model.latest_year() + 1)
    assert len(table) == 30 and table["estimate_kg_ha"].between(300, 5000).all()


# ---------------------------------------------------------------------------
# 3. Analysis, reports and uploads
# ---------------------------------------------------------------------------

def test_indicators_and_risk_come_from_the_data():
    needs_outputs()
    df = data.integrated()
    k = analytics.indicators(df)
    assert k["districts"] == 30 and k["rows"] == len(df) == 480
    assert k["avg_yield"] == pytest.approx(df["maize_yield_kg_ha"].mean())
    risk = analytics.risk_table(df)
    assert len(risk) == 30 and set(risk["category"]) <= {"Low", "Moderate", "High"}
    assert (risk["flags"] == risk[list(analytics.RISK_RULES)].sum(axis=1)).all()


def test_every_report_is_a_pdf():
    needs_outputs()
    df = data.integrated()
    documents = [reports.national_report(df), reports.district_report(df, "Huye"),
                 reports.climate_report(df), reports.practices_report(df),
                 reports.comparison_report(df, ["Huye", "Musanze"])]
    assert all(doc[:4] == b"%PDF" for doc in documents)
    assert reports.to_excel({"x": df.head()})[:2] == b"PK"


def test_upload_check_rejects_bad_files():
    from dashboard.views.data_quality import check_upload
    good = pd.DataFrame({"district": ["Huye"], "year": [2026], "season": ["A"], "actual_kg_ha": [1800]})
    assert check_upload(good) == []
    assert check_upload(good.drop(columns="actual_kg_ha"))
    assert check_upload(good.assign(district="Atlantis"))
    assert check_upload(good.assign(season="C"))
    assert check_upload(good.assign(actual_kg_ha=-5))


# ---------------------------------------------------------------------------
# 4. Pages
# ---------------------------------------------------------------------------

def render_page(view, lang, role, function="render"):
    import importlib
    import streamlit as st
    st.session_state.update(lang=lang, district_choice="Nyagatare", pages={})
    if role:
        st.session_state["role"] = role
    getattr(importlib.import_module("dashboard.views." + view), function)()


def run_page(*args):
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_function(render_page, args=args, default_timeout=180).run()
    assert not app.exception, [e.value for e in app.exception]
    return app


@pytest.mark.parametrize("view", GOVERNMENT_VIEWS)
def test_government_page_renders(view):
    needs_outputs()
    run_page(view, "en", "official")


@pytest.mark.parametrize("lang", list(LANGUAGES))
@pytest.mark.parametrize("view", PUBLIC_VIEWS)
def test_public_page_renders(view, lang):
    needs_outputs()
    run_page(view, lang, None)


@pytest.mark.parametrize("lang", list(LANGUAGES))
@pytest.mark.parametrize("function", ["render_farmer", "render_official"])
def test_predictor_renders(function, lang):
    needs_outputs()
    run_page("predictor", lang, None, function)


@pytest.mark.parametrize("function", ["render_farmer", "render_official"])
def test_predictor_estimates(function):
    """Press Estimate and get a result in the history. (English only: AppTest formats the
    dropdown labels outside the app session, where the language is always English.)"""
    needs_outputs()
    app = run_page("predictor", "en", None, function)
    app.button[0].click().run()                       # the only button before a result: Estimate
    assert not app.exception, [e.value for e in app.exception]
    history = app.session_state["prediction_history"]
    assert len(history) == 1 and 300 < history[0]["estimate"] < 5000


def registered_paths(role):
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(APP, default_timeout=180)
    if role:
        app.session_state["role"] = role
        app.session_state["user_name"] = "Test"
    app.run()
    assert not app.exception, [e.value for e in app.exception]
    return set(app.session_state["pages"])


def test_government_pages_need_sign_in():
    needs_outputs()
    public = registered_paths(None)
    assert not public & GOVERNMENT_PATHS
    assert {"", "farmers", "predict", "my-district", "insights", "about", "sign-in"} <= public   # "" = home
    official = registered_paths("official")
    assert GOVERNMENT_PATHS <= official and "sign-in" not in official


def render_filtered(view, key, years, seasons, districts):
    import importlib
    import streamlit as st
    st.session_state.update(lang="en", role="official", district_choice="Huye", pages={})
    st.session_state.setdefault(f"{key}_years", years)
    st.session_state.setdefault(f"{key}_seasons", seasons)
    st.session_state.setdefault(f"{key}_districts", districts)
    importlib.import_module("dashboard.views." + view).render()


NARROW = [((2025, 2025), ["A", "B"], []),            # one year: no within-district variation
          ((2018, 2025), ["A"], ["Huye"]),           # one district, one season
          ((2024, 2024), ["B"], ["Huye"])]           # a single row


@pytest.mark.parametrize("years, seasons, districts", NARROW)
@pytest.mark.parametrize("view, key", [("national", "national"), ("yield_analysis", "yield"),
                                       ("climate", "climate"), ("practices", "practices"),
                                       ("risk", "risk"), ("explorer", "explorer")])
def test_pages_survive_narrow_filters(view, key, years, seasons, districts):
    """A filter that leaves little data shows a message instead of an error."""
    needs_outputs()
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_function(render_filtered, args=(view, key, years, seasons, districts),
                                default_timeout=180).run()
    assert not app.exception, [e.value for e in app.exception]


def test_climate_report_with_one_year():
    needs_outputs()
    assert reports.climate_report(data.integrated(), (2025, 2025), ["A"])[:4] == b"%PDF"
