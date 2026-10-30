# Implementation of a Reproducible Data Integration Pipeline for Machine Learning–Based Maize Yield Estimation in Rwanda

Final-year data science project.

The project builds a pipeline that turns three public data sources into one analysis-ready
dataset for Rwanda's 30 districts, then uses that dataset to train and evaluate
machine-learning models of maize yield. The sources are the NISR Seasonal Agricultural
Survey, CHIRPS rainfall and ERA5-Land temperature. One command rebuilds the whole pipeline,
from the original files to the final tables and figures.

## Aim and objectives

**Aim:** to implement a reproducible pipeline that integrates agricultural survey and climate
data, and to use it for machine-learning-based estimation of district maize yield in Rwanda.

1. **Integrate** the survey tables, daily rainfall and daily temperature into one table with one
   row per district, year and season, with automatic checks at every join.
2. **Make it reproducible**, so anyone with the raw files gets the same dataset and results.
   This uses one command, recorded raw-file checksums, pinned package versions, fixed random
   seeds and automatic tests.
3. **Estimate maize yield** with machine-learning models (Ridge, Random Forest, Gradient
   Boosting) and evaluate them honestly against simple baselines on unseen years.
4. **Interpret** the integrated data: which climate factors and farming practices are associated
   with yield (panel regression).

## The pipeline

```
NISR SAS tables (8 Excel workbooks) ───────────────► 1. clean SAS ──┐
                                                                    ├─► 2. merge ─► 3. features ─► 4-6. ML models
CHIRPS + ERA5-Land grids, GADM districts ─► 0a. extract ─► daily ───┘   (master      (model-ready   7. panel regression
                                           (optional)      per district  dataset)     dataset)       8. figures

Stage 0 checks every raw file against data/raw_manifest.csv before stage 1 starts.
```

| Stage | Script | Output |
|---|---|---|
| 0a. Extract daily district climate (optional, Google Earth Engine) | `src/data/climate_extraction.py` | `data/raw/climate/*.csv` |
| 0. Verify raw files against recorded checksums | `src/data/raw_manifest.py` | stops the pipeline if a raw file is missing or changed |
| 1. Clean SAS tables | `src/data/sas_cleaning.py` | `data/processed/rwanda_sas_agricultural_clean.csv` |
| 2. Clean climate, merge with SAS | `src/data/climate_cleaning.py` | `data/processed/rwanda_maize_climate_final.csv` (master dataset) |
| 3. Clean and build features | `src/features/build_features.py` | `data/processed/rwanda_maize_model_ready.csv` |
| 3b. Validate before modelling | `src/data/validate_dataset.py` | `outputs/dataset/` (dataset, data dictionary, coverage, logs) |
| 4. Train and test models | `src/models/train_models.py` | `outputs/tables/model_comparison.csv`, ... |
| 4b. Save the evaluated model for the dashboard | `src/models/final_model.py` | `outputs/models/maize_yield_model.joblib` |
| 5. Rolling check 2020-2025 | `src/models/rolling_check.py` | `outputs/tables/rolling_check.csv` |
| 6. Bootstrap model differences | `src/models/compare_models.py` | `outputs/tables/model_difference_bootstrap.csv` |
| 6b. Grouped test on unseen districts | `src/models/district_holdout.py` | `outputs/tables/district_holdout.csv` |
| 7. Panel regression | `src/analysis/panel_regression.py` | `outputs/tables/panel_*.csv` |
| 8. Figures and maps | `src/visualization/make_charts.py` | `outputs/figures/*.png` |

Stage 0a needs a free Google Earth Engine account, so `main.py` starts at stage 0 from the
exported files. The script still records exactly how those files were made, and its
`--compare` option checks a new export against the files the results came from.

### Reproducibility measures

| Measure | Where |
|---|---|
| One command runs every stage in order | `main.py` |
| Checksums of every raw file, verified before each run | `data/raw_manifest.csv`, `src/data/raw_manifest.py` |
| Climate extraction written as code, not done by hand | `src/data/climate_extraction.py` |
| Exact package versions | `requirements.txt` |
| Fixed random seeds for every model and the bootstrap | `src/models/` |
| Automatic checks of the cleaning functions, the joins and the final datasets | `tests/` |
| Result tables and figures kept in git, so a rerun can be compared with them | `outputs/` |

## Data

| | |
|---|---|
| Unit | one row per district, year and season |
| Coverage | 30 districts × 8 years (2018-2025) × 2 seasons (A: Sep-Feb, B: Mar-Jun) = 480 rows |
| Target | maize yield (kg/ha) |

### Variables used in the models
| Group | Variables | Source |
|---|---|---|
| Farming practices | % of plots with organic / inorganic fertilizer, % of farmers using irrigation | NISR SAS |
| Production | maize harvested area (used as its log) | NISR SAS |
| Climate, whole season | rainy days, longest dry spell, mean daily maximum temperature | CHIRPS, ERA5-Land |
| Climate, flowering stage | rainfall, longest dry spell, mean daily maximum temperature | CHIRPS, ERA5-Land |
| Other | season (A/B), year trend, last year's yield (same district and season) | derived |

### Data sources (not stored in git; place them in `data/raw/`)
| Folder | Data | Where to get it |
|---|---|---|
| `data/raw/agricultural/` | Seasonal Agricultural Survey (SAS) annual tables 2015-2025 (Excel) | National Institute of Statistics of Rwanda, https://www.statistics.gov.rw |
| `data/raw/climate/` | daily rainfall (CHIRPS) and temperature (ERA5-Land) per district, 2011-2025 | made by `src/data/climate_extraction.py` from CHIRPS (https://www.chc.ucsb.edu/data/chirps) and ERA5-Land (https://cds.climate.copernicus.eu) on Google Earth Engine |
| `data/raw/boundaries/` | district boundaries `gadm41_RWA_2.json` | https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_RWA_2.json |

The exact files used are listed with their checksums in `data/raw_manifest.csv`.

## How to run

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

python main.py                  # run everything, raw data -> figures (about 20 minutes)
python main.py --start charts   # or start from a later stage
python -m pytest                # automatic checks of the code and the data
```

Optional, to rebuild the climate files from the original grids:

```
pip install earthengine-api
earthengine authenticate
python -m src.data.climate_extraction --project YOUR-GEE-PROJECT
python -m src.data.climate_extraction --compare FOLDER_WITH_DOWNLOADED_FILES
```

### Checking that the results reproduce

After `python main.py`, the result tables are rewritten. If nothing changed, git shows no
difference:

```
git diff --stat outputs/tables
```

If you deliberately add or replace raw data, record the new files with
`python -m src.data.raw_manifest --write`.

## Dashboard: Rwanda Maize Intelligence

*Data-Driven Insights for Better Maize Production in Rwanda.* A decision-support platform
built on the project's validated dataset and its evaluated model. It is an independent
academic project and is not affiliated with MINAGRI, NISR or RAB.

```
python -m dashboard.services.auth add USERNAME "Full name" "Institution"   # once per officer
streamlit run dashboard/app.py
```

**Why Streamlit:** the project is a Python pipeline (pandas, scikit-learn). Streamlit runs
the saved sklearn model and the project's own functions directly, without a separate web
backend, and gives interactive Plotly charts, maps and downloads that work on a phone.

### Two portals

| Portal | Access | Pages |
|---|---|---|
| **Farmers & Citizens** | open, no account | Farmer home, Maize Yield Predictor, My district, Insights & guidance |
| **Government & Officers** | sign-in | National Overview, Yield Analysis, Climate Insights, Farming Practices, Risk & Decision Support, District Intelligence, Maize Yield Predictor (full), What-if Simulator, Reports & Downloads |
| Administration | sign-in | Data Explorer, Data Quality & Model Monitoring |
| Both | open | Home (two entry points), About the Project |

Government pages are only registered after sign-in, so their links do not open for anyone
else. Accounts are kept in `.streamlit/secrets.toml` (not in git) as salted PBKDF2 hashes;
after 5 wrong passwords sign-in pauses for 30 seconds.

### The predictor uses the evaluated model

Stage 5 trained and tested the models but did not save them. Stage 5c
(`src/models/final_model.py`, `python main.py --start final`) rebuilds the best model
**exactly as it was evaluated** with the Stage 5 code (Ridge regression, all features
including last year's yield, one model per season, trained on 2018-2023), checks that it
reproduces the saved test predictions, and saves it with its metadata to
`outputs/models/maize_yield_model.joblib` (in git, 5 KB).

- **Inputs:** exactly the model's 13 features in training order. District is not a model
  input; it fills the inputs with the district's latest survey values and gives the
  comparisons. Weather can be set as drier / usual / wetter (the district's own 20th / 50th
  / 80th percentile seasons) or entered value by value.
- **Checks:** impossible values are refused; values outside the 2019-2025 data are flagged as
  extrapolation (including years after the tested ones).
- **Accuracy shown:** test RMSE 223 kg/ha, MAE 160, R² 0.75 (Stage 5 tables). Each estimate
  has the model's real error range: 8 in 10 test seasons fell inside it. No confidence
  percentage is invented.
- **Explanation:** exact contribution of every input (for a linear model these equal SHAP
  values), and a response curve per input in the simulator.
- **History and reports:** predictions are kept for the session only, and can be downloaded
  as CSV, Excel or a PDF report.

### Analysis pages

Every number is computed from the data when the page opens; nothing is typed in. Climate and
practice relationships are shown both across all district-seasons and within districts
(each season against the district's own normal), with p-values, and always as
associations. Risk categories count five documented flags (low yield, declining trend, high
variability, low yield in dry seasons, little irrigation); the rules are shown on the page.
Reports (national, district, climate, practices, comparison, prediction) are PDFs with
filters, indicators, charts, interpretation, sources, method notes and date.

### Languages, devices and settings

- Kinyarwanda, English and French: the farmer pages, the predictor, the navigation and the
  home page are in all three; the government analysis pages are in English. The text should
  be checked by a native speaker before wide use.
- Phone-first farmer pages with large buttons; the layout stacks to one column.
- Paths can be set with environment variables (`MAIZE_OUTPUTS_DIR`, `MAIZE_BOUNDARY_FILE`,
  `MAIZE_SECRETS_FILE`, see `dashboard/config.py`). The map needs the GADM boundaries in
  `data/raw/boundaries/` (see Data sources); without them it shows one dot per district.

```
dashboard/
    app.py          navigation by portal and role
    config.py       paths and settings
    services/       data loading, model inference, analytics, reports, geography, sign-in
    components/     theme, chart builders, shared controls
    utils/          translations, agricultural calendar
    views/          one module per page
```

## Project structure

```
data/raw/            original data (not in git)
data/raw_manifest.csv  checksums of the original data (in git)
data/processed/      cleaned and integrated datasets (not in git, rebuilt by main.py)
src/                 code for each stage (see The pipeline)
dashboard/           Streamlit dashboard on the pipeline outputs (see Dashboard)
notebooks/           exploratory analysis notebook
outputs/dataset/     integrated dataset, data dictionary, coverage tables, quality logs, validation checks
outputs/tables/      result tables
outputs/figures/     figures for the thesis
docs/                project reports (pipeline validation, methods, results, limitations)
reports/final/       Word and PDF versions of the reports and the thesis draft
tests/               automatic checks
main.py              runs the whole pipeline
```

## Main results

See [docs/modelling_report.md](docs/modelling_report.md) for details.

**Pipeline**

1. The pipeline integrates the 2018-2025 SAS workbooks, whose table layouts change every
   year, and 164,370 district-days of rainfall and temperature, into one complete dataset of 480 district-seasons. No duplicate or
   missing join keys remain.
2. The whole analysis reruns from the original files with one command, and the raw inputs
   are verified before every run.

**Machine-learning yield estimation (test years 2024-2025)**

3. The best model (Ridge, separate season models) estimates yield with an error of about
   223 kg/ha (R² 0.75). It clearly beats the district average, but not the simple rule
   "same as last year" (210 kg/ha). The difference between the two could be luck.
4. Knowing the district matters much more than the weather. Adding seasonal climate
   summaries made the models slightly worse. A rolling check over 2020-2025 confirms this.

**Interpretation**

5. Within districts (panel regression), a higher share of farmers using inorganic fertilizer
   goes with higher yield. This result holds in all five robustness checks.
6. Season A yields jumped by about 300 kg/ha in 2024 in 27 of 30 districts. The data do not
   explain this.

## Future improvements

- More SAS variables: improved seed use, pesticide use, pure vs mixed cropping, erosion control.
- District elevation and soil properties.
- Finer climate data, such as satellite vegetation indices, matched to maize-growing areas.
- Contact NISR about the 2024 Season A change.

## Tools

Python, pandas, NumPy, scikit-learn, statsmodels, Matplotlib, Jupyter, pytest, Google Earth Engine,
Streamlit, Plotly, fpdf2.


