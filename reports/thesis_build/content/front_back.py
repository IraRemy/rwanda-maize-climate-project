"""Front matter (title, abstract, acknowledgement, abbreviations) and the appendices."""

from .blocks import P, B, T, F, CODE, AH, CODEFILE, CSVTABLE

TITLE = ("Implementation of a Reproducible Data Integration Pipeline for Machine Learning–Based "
         "Maize Yield Estimation in Rwanda")

# Placeholders the student must fill in are marked with [ ] and highlighted in the document.
STUDENT_NAME = "[Your full name]"
STUDENT_ID = "[Student ID]"
SUPERVISOR = "[Supervisor's name]"
# Replaces the template's sample date on the title, approval and declaration pages.
SUBMISSION_DATE = "[Submission date, 2027]"

ABSTRACT = [
    "Maize is a priority crop in Rwanda, and district yields vary strongly between seasons. Official district "
    "statistics from the Seasonal Agricultural Survey and free daily climate data exist, but they come in "
    "different formats, units, layouts and definitions, and combining them by hand is slow, error-prone and "
    "impossible to repeat. This project implemented a reproducible data integration pipeline for "
    "machine-learning-based maize yield estimation in Rwanda.",
    "The Python pipeline verifies every raw file against a recorded checksum, extracts maize yield, harvested "
    "area and farming-practice tables from survey workbooks whose layout changes every year, keeps missing "
    "values, genuine zeros and source repairs apart, turns daily rainfall and temperature into seasonal and "
    "flowering-stage features, and joins everything into one dataset of 480 district-seasons for 2018 to 2025. "
    "A validation stage runs 23 checks before any model is trained, and one command runs the whole process. "
    "Ridge regression, Random Forest and Gradient Boosting models were tested on unseen years (2024 and 2025) "
    "and on unseen districts against simple baselines, and a fixed-effects panel regression measured "
    "associations.",
    "All validation checks and tests passed, and a full rerun from the raw files reproduced every result "
    "exactly. On unseen years, the best models estimated district yield with an error of about 223 to 257 "
    "kilograms per hectare, clearly better than the district average but not significantly better than "
    "assuming last year's yield. For unseen districts, the models barely improved on the national seasonal "
    "average. Seasonal climate summaries did not improve the estimates once the district was known. Within "
    "districts, a larger share of plots receiving inorganic fertilizer was robustly associated with higher "
    "yield.",
    "Finally, the validated data and the best evaluated model were put to use in a decision-support "
    "dashboard, Rwanda Maize Intelligence. It has an open portal for farmers, in Kinyarwanda, English and "
    "French, and a signed-in portal for government and agricultural officers. Its yield predictor uses the "
    "saved model, which reproduces the evaluated test predictions, and always shows the model's measured "
    "error range and the reasons behind each estimate. The project provides a tested, validated and reusable "
    "path from official public data to evaluated yield estimates that people can use.",
]

KEYWORDS = ("Data integration, Reproducibility, Machine learning, Maize yield, Climate data, "
            "Decision-support dashboard, Rwanda")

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
    ("PBKDF2", "Password-Based Key Derivation Function 2"),
    ("PDF", "Portable Document Format"),
    ("PSTA", "Strategic Plan for Agriculture Transformation"),
    ("R²", "Coefficient of determination"),
    ("RF", "Random Forest"),
    ("RMSE", "Root Mean Squared Error"),
    ("RQ", "Research Question"),
    ("SAS", "Seasonal Agricultural Survey"),
    ("RAB", "Rwanda Agriculture and Animal Resources Development Board"),
    ("SD", "Standard Deviation"),
    ("SHA-256", "Secure Hash Algorithm, 256-bit"),
    ("SHAP", "SHapley Additive exPlanations"),
    ("Tmax / Tmin", "Daily maximum / minimum air temperature"),
]

APPENDICES = [
    AH("Repository Structure and Usage"),
    P("The project is organised as a standard Python data-science repository. The raw data are not "
      "stored in the repository; their checksums are."),
    CODE("data/raw/               original data (not in git)\n"
         "data/raw_manifest.csv   SHA-256 checksums of the original data (in git)\n"
         "data/processed/         cleaned and integrated datasets (rebuilt by main.py)\n"
         "src/data/               stages 0a-2 and 4: extraction, verification, cleaning,\n"
         "                        merge, validation\n"
         "src/features/           stage 3: feature building\n"
         "src/models/             stages 5-8: models, saved evaluated model, rolling check,\n"
         "                        bootstrap, unseen districts\n"
         "src/analysis/           stage 9: panel regression\n"
         "src/visualization/      stage 10: figures and maps\n"
         "dashboard/              decision-support dashboard (Streamlit): config, services,\n"
         "                        components, utils (languages, calendar), views (pages)\n"
         "notebooks/              exploratory analysis notebook\n"
         "outputs/dataset/        delivered dataset, data dictionary, coverage, checks, logs\n"
         "outputs/tables/         result tables (CSV)\n"
         "outputs/models/         the evaluated model used by the dashboard\n"
         "outputs/figures/        figures (PNG)\n"
         "tests/                  automatic checks (pytest)\n"
         "reports/                thesis drafts and build scripts\n"
         "main.py                 runs the whole pipeline"),
    P("To reproduce all results on a new computer and open the dashboard:"),
    CODE("python -m venv .venv\n"
         ".venv\\Scripts\\activate            # Windows\n"
         "pip install -r requirements.txt\n"
         "python main.py                    # about 10 minutes\n"
         "python -m pytest                  # 78 tests\n"
         "git diff --stat outputs           # empty if results reproduced\n"
         "python -m dashboard.services.auth add USERNAME \"Full name\" \"Institution\"\n"
         "streamlit run dashboard/app.py    # opens the dashboard in a browser"),

    AH("Project Gantt Chart / Timeline"),
    F("reports/thesis_build/figures/gantt.png", "Project timeline from March 2026 to graduation in August "
      "2027. Work after October 2026 is planned.", 15.5, label="Figure B.1"),

    AH("Source Code Listing / Repository Link"),
    P("The complete source code, tests, result tables and figures are available in the project "
      "repository: https://github.com/IraRemy/rwanda-maize-climate-project. The listing below is the "
      "pipeline runner, which shows the order of all stages."),
    CODEFILE("main.py"),

    AH("Data Dictionary and Validation Checks"),
    P("Every column of the integrated dataset, as written by the validation stage "
      "(outputs/dataset/data_dictionary.csv). Columns marked \"yes\" are used by the models."),
    CSVTABLE("Columns of the integrated dataset",
             "outputs/dataset/data_dictionary.csv",
             ["column", "unit", "source", "in_model", "missing", "min", "max"],
             ["Column", "Unit", "Source", "Model", "Missing", "Min", "Max"],
             [2900, 1100, 2700, 700, 750, 850, 850], label="Table D.1",
             value_map={"in_model": {"True": "yes", "False": "-"}}),
    P("The 23 checks run by the validation stage before any model is trained "
      "(outputs/dataset/validation_checks.csv). The pipeline stops if any check fails."),
    CSVTABLE("Validation checks and their results",
             "outputs/dataset/validation_checks.csv",
             ["check", "result", "detail"],
             ["Check", "Result", "Detail"],
             [5000, 900, 3200], label="Table D.2"),

    AH("Complete Model Comparison"),
    P("All baselines and model runs on the test years 2024-2025 (from the model comparison table produced "
      "by the pipeline). \"Pooled\" means one model for both seasons; \"separate\" means one model per season."),
    CSVTABLE("All baselines and models on the test years 2024-2025",
             "outputs/tables/model_comparison.csv",
             ["model", "feature_set", "seasons", "RMSE", "MAE", "MAPE_%", "R2"],
             ["Model", "Feature set", "Seasons", "RMSE", "MAE", "MAPE %", "R²"],
             [1900, 2600, 1050, 850, 850, 850, 600], label="Table E.1",
             number_format={"RMSE": "{:.0f}", "MAE": "{:.0f}", "MAPE_%": "{:.1f}", "R2": "{:.2f}"}),

    AH("Dashboard Pages and User Guide"),
    P("The dashboard opens on a home page with two entry points. The Farmers & Citizens portal needs no "
      "account; the Government & Officers portal needs an account created with the command in Appendix A. "
      "Every page can be switched between Kinyarwanda, English and French in the sidebar (the government "
      "analysis pages are in English in the current version)."),
    T("Pages of the dashboard and what each is for",
      ["Portal", "Page", "What the user can do"],
      [
          ["Both", "Home", "Read what the platform is and choose a portal"],
          ["Farmers", "Farmer home", "Open the predictor; see the district's latest yields and three findings"],
          ["Farmers", "Maize Yield Predictor", "Estimate a coming season's yield and the harvest of one field"],
          ["Farmers", "My district", "Yield, weather and farming practices of one district in simple words"],
          ["Farmers", "Insights & guidance", "Findings from the data, and general advice kept separate from them"],
          ["Officers", "National Overview", "Headline indicators, district map, national trend, automatic insights"],
          ["Officers", "Yield Analysis", "Rankings, top and bottom 10, trends, Season A vs B, spread, production"],
          ["Officers", "Climate Insights", "Climate trends, correlations, heatmap, weather in poor seasons"],
          ["Officers", "Farming Practices", "Fertilizer and irrigation adoption and their association with yield"],
          ["Officers", "Risk & Decision Support", "Five documented flags per district and observations with evidence"],
          ["Officers", "District Intelligence", "One district in depth, next-season outlook, compare districts"],
          ["Officers", "Predictor (full)", "The predictor with every model input visible"],
          ["Officers", "What-if Simulator", "Change inputs, response curves, scenario for all 30 districts"],
          ["Officers", "Reports & Downloads", "Six PDF reports with their data in CSV and Excel"],
          ["Admin", "Data Explorer", "Search, filter, sort and download the dataset and dictionary"],
          ["Admin", "Data Quality & Monitoring", "Checks, coverage, model card, estimates against actual yields"],
          ["Both", "About the Project", "Objective, data, methods, metrics and limitations"],
      ],
      widths=[1300, 2700, 5350], label="Table F.1"),
]
