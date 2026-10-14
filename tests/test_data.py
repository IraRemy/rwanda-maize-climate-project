"""
Automatic checks of the cleaning functions and of the final datasets.

Run from the project root:
    python -m pytest

The dataset tests are skipped if the pipeline has not been run yet (python main.py).
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.data.climate_cleaning import longest_dry_spell
from src.data.sas_cleaning import DISTRICTS, standardize_district, to_numeric

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
KEYS = ["district", "year", "season"]


def load(name):
    path = PROCESSED / name
    if not path.exists():
        pytest.skip(f"{name} not found - run python main.py first")
    return pd.read_csv(path)


# ---------------------------------------------------------------------------
# 1. Cleaning functions
# ---------------------------------------------------------------------------

def test_district_names_are_standardized():
    assert standardize_district("Huye(1)") == "Huye"          # footnote removed
    assert standardize_district("NYAGATARE") == "Nyagatare"    # case ignored
    assert standardize_district("Southern Province") is None   # not a district


def test_text_numbers_are_converted():
    values = to_numeric(pd.Series(["1,234", "-", "N/A", "56.5"]))
    assert values[0] == 1234
    assert values[1:3].isna().all()                            # "-" and "N/A" are missing, not 0
    assert values[3] == 56.5


def test_longest_dry_spell():
    rain = pd.Series([5, 0, 0, 0, 2, 0, 0, 3])                 # 3 dry days in a row is the longest
    assert longest_dry_spell(rain) == 3


def test_missing_rain_is_not_a_dry_day():
    rain = pd.Series([5, 0, np.nan, 0, 2])
    assert np.isnan(longest_dry_spell(rain))                   # unknown, not a 3-day dry spell


def test_yes_no_repair_rule():
    from src.data import sas_cleaning
    raw = pd.DataFrame({"district": ["Rubavu", "Gakenke", "Huye", "Musanze"],
                        "raw_value": ["-", "-", 11.4, None],
                        "value": [np.nan, np.nan, 11.4, np.nan],
                        "value_no": [100, 15.4, 88.6, None]})
    value, repaired, inconsistent = sas_cleaning.repair_from_no_column(raw, 2019, "A", "test", "Table 0")
    assert value.tolist()[:3] == [0, 84.6, 11.4]               # No = 100 -> 0; otherwise 100 - No
    assert np.isnan(value[3])                                  # both cells empty -> stays missing
    assert repaired == 2 and inconsistent == 0


# ---------------------------------------------------------------------------
# 2. Master dataset
# ---------------------------------------------------------------------------

def test_master_has_every_district_year_and_season_once():
    data = load("rwanda_maize_climate_final.csv")
    assert len(data) == 480                                    # 30 districts x 8 years x 2 seasons
    assert set(data["district"]) == set(DISTRICTS)
    assert sorted(data["year"].unique()) == list(range(2018, 2026))
    assert set(data["season"]) == {"A", "B"}
    assert not data.duplicated(subset=KEYS).any()


def test_master_values_are_realistic():
    data = load("rwanda_maize_climate_final.csv")
    assert data["maize_yield_kg_ha"].between(300, 5000).all()
    assert (data["maize_harvested_area_ha"] > 0).all()
    for column in ["organic_fertilizer_pct_plots", "inorganic_fertilizer_pct_plots",
                   "irrigation_pct_farmers"]:
        assert data[column].notna().all(), column                # complete after the Yes/No repair
        assert data[column].between(0, 100).all(), column
    assert (data["rain_total_mm"] >= 0).all()
    assert (data["tmin_mean_c"] < data["tmax_mean_c"]).all()


# ---------------------------------------------------------------------------
# 3. Model-ready dataset
# ---------------------------------------------------------------------------

def test_model_ready_missing_values_only_in_2018_lag():
    data = load("rwanda_maize_model_ready.csv")
    missing = data.isna().sum()
    assert set(missing[missing > 0].index) == {"yield_last_year"}
    assert (data.loc[data["yield_last_year"].isna(), "year"] == 2018).all()


def test_lag_is_previous_year_of_same_district_and_season():
    data = load("rwanda_maize_model_ready.csv").set_index(KEYS)
    for district, year, season in [("Bugesera", 2020, "A"), ("Musanze", 2025, "B")]:
        assert np.isclose(data.loc[(district, year, season), "yield_last_year"],
                          data.loc[(district, year - 1, season), "maize_yield_kg_ha"])


# ---------------------------------------------------------------------------
# 4. Reproducibility: raw-file manifest
# ---------------------------------------------------------------------------

def test_manifest_detects_a_changed_file(tmp_path, monkeypatch):
    from src.data import raw_manifest

    raw = tmp_path / "raw"
    (raw / "climate").mkdir(parents=True)
    data_file = raw / "climate" / "rain.csv"
    data_file.write_text("district,date,rain_mm\nHuye,2020-01-01,3.5\n")
    monkeypatch.setattr(raw_manifest, "RAW_DIR", raw)
    monkeypatch.setattr(raw_manifest, "MANIFEST_FILE", tmp_path / "manifest.csv")

    raw_manifest.write_manifest()
    assert raw_manifest.verify_manifest()                      # unchanged file passes

    data_file.write_text("district,date,rain_mm\nHuye,2020-01-01,9.9\n")
    with pytest.raises(AssertionError, match="changed: climate/rain.csv"):
        raw_manifest.verify_manifest()

    data_file.unlink()
    with pytest.raises(AssertionError, match="missing: climate/rain.csv"):
        raw_manifest.verify_manifest()


def test_raw_files_match_manifest():
    from src.data import raw_manifest

    if not any(raw_manifest.RAW_DIR.rglob("*.csv")):
        pytest.skip("raw data not found - see README, Data sources")
    assert raw_manifest.verify_manifest()
