"""Front matter (title, abstract, acknowledgement, abbreviations) and the appendices."""

from .blocks import P, B, T, F, CODE, AH, CODEFILE, CSVTABLE

TITLE = ("Implementation of a Reproducible Data Integration Pipeline for Machine Learning–Based "
         "Maize Yield Estimation in Rwanda")

# Placeholders the student must fill in are marked with [ ] and highlighted in the document.
STUDENT_NAME = "[Your full name]"
STUDENT_ID = "[Student ID]"
SUPERVISOR = "[Supervisor's name]"

ABSTRACT = [
    "Maize is a priority crop in Rwanda, and district yields vary strongly between seasons. Official "
    "district statistics from the Seasonal Agricultural Survey and free daily climate data exist, but they "
    "come in different formats, units and layouts, and combining them by hand is slow, error-prone and "
    "impossible to repeat. This project implemented a reproducible data integration pipeline for "
    "machine-learning-based maize yield estimation in Rwanda.",
    "The Python pipeline verifies every raw file against a recorded checksum, extracts maize yield, "
    "harvested area and farming-practice tables from survey workbooks whose layout changes every year, "
    "turns daily rainfall and temperature into seasonal and flowering-stage features, and joins everything "
    "into one checked dataset of 480 district-seasons for 2018 to 2025. One command runs the whole process "
    "and automatic tests check each stage. Ridge regression, Random Forest and Gradient Boosting models were "
    "trained on 2018 to 2023 and tested on 2024 and 2025 against three simple baselines, and a fixed-effects "
    "panel regression measured associations.",
    "A full rerun from the raw files reproduced every result exactly. The best models estimated district "
    "yield with an error of about 223 to 248 kilograms per hectare, clearly better than the district "
    "average but not significantly better than assuming last year's yield. Seasonal climate summaries did "
    "not improve the estimates once the district was known. Within districts, a higher share of farmers "
    "using inorganic fertilizer was robustly associated with higher yield. The project provides a tested, "
    "reusable path from official public data to evaluated yield estimates.",
]

KEYWORDS = "Data integration, Reproducibility, Machine learning, Maize yield, Climate data, Rwanda"

DEDICATION = ("I dedicate this work to my family, who inspired me and taught me the value of hard work "
              "and perseverance.")

ACKNOWLEDGEMENT = [
    "I would like to express my sincere gratitude to my supervisor, " + SUPERVISOR + ", for their guidance, "
    "patience and constructive feedback throughout this project, and in particular for helping me shape "
    "its title and focus. I also thank the members of the thesis committee and the academic and technical "
    "staff of the Department of Smart Computing at Kyungdong University Global for their support during my "
    "studies.",
    "This work would not have been possible without open data. I thank the National Institute of "
    "Statistics of Rwanda for publishing the Seasonal Agricultural Survey, the Climate Hazards Center of the "
    "University of California, Santa Barbara, for the CHIRPS rainfall data, the European Centre for "
    "Medium-Range Weather Forecasts and the Copernicus Climate Change Service for the ERA5-Land data, and "
    "the GADM project for the district boundaries. I am also grateful to the developers of the free, "
    "open-source software used in this project.",
    "Finally, I thank my family and friends for their encouragement and patience throughout the course of "
    "this study.",
]

ABBREVIATIONS = [
    ("CHIRPS", "Climate Hazards Group InfraRed Precipitation with Station data"),
    ("CIP", "Crop Intensification Program"),
    ("CRISP-DM", "Cross-Industry Standard Process for Data Mining"),
    ("CSV", "Comma-Separated Values"),
    ("ECMWF", "European Centre for Medium-Range Weather Forecasts"),
    ("EDA", "Exploratory Data Analysis"),
    ("ERA5-Land", "Fifth-generation ECMWF land reanalysis"),
    ("FAIR", "Findable, Accessible, Interoperable, Reusable"),
    ("FR / NFR", "Functional / Non-Functional Requirement"),
    ("GADM", "Database of Global Administrative Areas"),
    ("GB", "Gradient Boosting"),
    ("GEE", "Google Earth Engine"),
    ("MAE", "Mean Absolute Error"),
    ("MAPE", "Mean Absolute Percentage Error"),
    ("MINAGRI", "Ministry of Agriculture and Animal Resources"),
    ("ML", "Machine Learning"),
    ("NISR", "National Institute of Statistics of Rwanda"),
    ("OLS", "Ordinary Least Squares"),
    ("PSTA", "Strategic Plan for Agriculture Transformation"),
    ("R²", "Coefficient of determination"),
    ("RF", "Random Forest"),
    ("RMSE", "Root Mean Squared Error"),
    ("RQ", "Research Question"),
    ("SAS", "Seasonal Agricultural Survey"),
    ("SD", "Standard Deviation"),
    ("SHA-256", "Secure Hash Algorithm, 256-bit"),
    ("Tmax / Tmin", "Daily maximum / minimum air temperature"),
]

APPENDICES = [
    AH("Repository Structure and Usage"),
    P("The project is organised as a standard Python data-science repository. The raw data are not "
      "stored in the repository; their checksums are."),
    CODE("data/raw/               original data (not in git)\n"
         "data/raw_manifest.csv   SHA-256 checksums of the original data (in git)\n"
         "data/processed/         cleaned and integrated datasets (rebuilt by main.py)\n"
         "src/data/               stages 0a, 0, 1, 2: extraction, verification, cleaning, merge\n"
         "src/features/           stage 3: feature building\n"
         "src/models/             stages 4-6: models, rolling check, bootstrap\n"
         "src/analysis/           stage 7: panel regression\n"
         "src/visualization/      stage 8: figures and maps\n"
         "notebooks/              exploratory analysis notebook\n"
         "outputs/tables/         result tables (CSV)\n"
         "outputs/figures/        figures (PNG)\n"
         "tests/                  automatic checks (pytest)\n"
         "reports/                thesis drafts and build scripts\n"
         "main.py                 runs the whole pipeline"),
    P("To reproduce all results on a new computer:"),
    CODE("python -m venv .venv\n"
         ".venv\\Scripts\\activate            # Windows\n"
         "pip install -r requirements.txt\n"
         "python main.py                    # about 20 minutes\n"
         "python -m pytest                  # 9 tests\n"
         "git diff --stat outputs/tables    # empty if results reproduced"),

    AH("Project Gantt Chart / Timeline"),
    F("reports/thesis_build/figures/gantt.png", "Approximate project timeline, March to December 2026.",
      15.5, label="Figure B.1"),

    AH("Source Code Listing / Repository Link"),
    P("The complete source code, tests, result tables and figures are available in the project "
      "repository: https://github.com/IraRemy/rwanda-maize-climate-project. The listing below is the "
      "pipeline runner, which shows the order of all stages."),
    CODEFILE("main.py"),

    AH("Data Dictionary"),
    P("Columns of the model-ready dataset, the input to all models."),
    T("Columns of the model-ready dataset",
      ["Column", "Type", "Unit / values", "Source"],
      [
          ["district", "text", "30 official district names", "SAS (standardised)"],
          ["year", "integer", "2018-2025", "SAS"],
          ["season", "text", "A (Sep-Feb), B (Mar-Jun)", "SAS"],
          ["maize_yield_kg_ha", "number", "kg/ha (target)", "SAS"],
          ["log_harvested_area", "number", "log of hectares", "SAS, derived"],
          ["is_season_B", "0/1", "1 = Season B", "derived"],
          ["year_trend", "integer", "years since 2018", "derived"],
          ["yield_last_year", "number", "kg/ha; missing for 2018", "SAS, derived"],
          ["organic_fertilizer_pct_farmers", "number", "% of farmers", "SAS"],
          ["inorganic_fertilizer_pct_farmers", "number", "% of farmers", "SAS"],
          ["irrigation_pct_farmers", "number", "% of farmers", "SAS"],
          ["rainy_days", "integer", "days ≥ 1 mm per season", "CHIRPS"],
          ["max_dry_spell_days", "integer", "days", "CHIRPS"],
          ["tmax_mean_c", "number", "°C", "ERA5-Land"],
          ["rain_flowering_mm", "number", "mm", "CHIRPS"],
          ["dry_spell_flowering_days", "integer", "days", "CHIRPS"],
          ["tmax_flowering_c", "number", "°C", "ERA5-Land"],
      ],
      widths=[3500, 1100, 2600, 2150], label="Table D.1", font=20),

    AH("Complete Model Comparison"),
    P("All baselines and model runs on the test years 2024-2025 (from the model comparison table produced "
      "by the pipeline). \"Pooled\" means one model for both seasons; \"separate\" means one model per season."),
    CSVTABLE("All baselines and models on the test years 2024-2025",
             "outputs/tables/model_comparison.csv",
             ["model", "feature_set", "seasons", "RMSE", "MAE", "MAPE_%", "R2"],
             ["Model", "Feature set", "Seasons", "RMSE", "MAE", "MAPE %", "R²"],
             [1900, 2600, 1050, 850, 850, 850, 600], label="Table E.1",
             number_format={"RMSE": "{:.0f}", "MAE": "{:.0f}", "MAPE_%": "{:.1f}", "R2": "{:.2f}"}),
]
