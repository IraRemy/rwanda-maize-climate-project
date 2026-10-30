"""
Settings of the dashboard. Paths can be changed with environment variables, so the
dashboard can run on a server where the pipeline outputs live somewhere else:

    MAIZE_OUTPUTS_DIR     folder with dataset/, tables/ and models/   (default: outputs/)
    MAIZE_BOUNDARY_FILE   GADM 4.1 district boundaries (GeoJSON)
    MAIZE_SECRETS_FILE    official accounts (password hashes)         (default: .streamlit/secrets.toml)
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _path(variable, default):
    value = os.environ.get(variable)
    return Path(value).expanduser().resolve() if value else default


OUTPUTS_DIR = _path("MAIZE_OUTPUTS_DIR", PROJECT_ROOT / "outputs")
DATASET_DIR = OUTPUTS_DIR / "dataset"
TABLE_DIR = OUTPUTS_DIR / "tables"
MODEL_FILE = OUTPUTS_DIR / "models" / "maize_yield_model.joblib"
BOUNDARY_FILE = _path("MAIZE_BOUNDARY_FILE",
                      PROJECT_ROOT / "data" / "raw" / "boundaries" / "gadm41_RWA_2.json")
SECRETS_FILE = _path("MAIZE_SECRETS_FILE", PROJECT_ROOT / ".streamlit" / "secrets.toml")

APP_NAME = "Rwanda Maize Intelligence"
SEASONS = ["A", "B"]          # Season C is outside the scope of the study (no maize)
