"""
Run the whole project from raw data to figures with one command:

    python main.py

Or start from a later stage (earlier outputs must already exist), for example:

    python main.py --start features      # skip the two cleaning stages
    python main.py --start charts        # only redraw the figures

The raw data must be in data/raw/ (see README). The climate files there are produced by
the optional extraction step src/data/climate_extraction.py (Google Earth Engine), which
is not run here because it needs an Earth Engine account.

Stages, in order:
    verify      check raw files against data/raw_manifest.csv  (src/data/raw_manifest.py)
    sas         clean the NISR SAS agricultural tables         (src/data/sas_cleaning.py)
    climate     clean CHIRPS + ERA5-Land and merge with SAS    (src/data/climate_cleaning.py)
    features    clean the master table and build features      (src/features/build_features.py)
    validate    check the integrated data before modelling     (src/data/validate_dataset.py)
    models      train and test the prediction models (~15 min) (src/models/train_models.py)
    final       save the evaluated model for the dashboard     (src/models/final_model.py)
    rolling     check the result on test years 2020-2025       (src/models/rolling_check.py)
    compare     bootstrap test of model differences            (src/models/compare_models.py)
    holdout     grouped test on unseen districts               (src/models/district_holdout.py)
    panel       panel regression and robustness checks         (src/analysis/panel_regression.py)
    charts      make all figures                               (src/visualization/make_charts.py)
"""

import argparse
import time
import warnings

from src.analysis import panel_regression
from src.data import climate_cleaning, raw_manifest, sas_cleaning, validate_dataset
from src.features import build_features
from src.models import (compare_models, district_holdout, final_model, rolling_check,
                        train_models)
from src.visualization import make_charts

STAGES = {
    "verify": raw_manifest.main,
    "sas": sas_cleaning.main,
    "climate": climate_cleaning.main,
    "features": build_features.main,
    "validate": validate_dataset.main,
    "models": train_models.main,
    "final": final_model.main,
    "rolling": rolling_check.main,
    "compare": compare_models.main,
    "holdout": district_holdout.main,
    "panel": panel_regression.main,
    "charts": make_charts.main,
}


def main():
    parser = argparse.ArgumentParser(description="Rwanda maize yield project pipeline")
    parser.add_argument("--start", choices=STAGES, default="verify",
                        help="stage to start from (default: verify, the first stage)")
    start = parser.parse_args().start

    warnings.filterwarnings("ignore")          # keep the output readable
    names = list(STAGES)
    for name in names[names.index(start):]:
        print(f"\n{'=' * 70}\nSTAGE: {name}\n{'=' * 70}")
        began = time.time()
        STAGES[name]()
        print(f"--> {name} finished in {time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
