# Rwanda Maize Yield, Climate and Farming Practices

Final-year data science project: how are climate and farming practices associated with
maize yield in Rwanda's 30 districts, and how well can district yields be estimated?

## Research objective

To analyze how climatic factors and selected farming practices are associated with
variations in maize yield across Rwanda's districts, and to test how well machine-learning
models can estimate district maize yield.

## Data

| | |
|---|---|
| Unit | one row per district, year and season |
| Coverage | 30 districts × 8 years (2018-2025) × 2 seasons (A: Sep-Feb, B: Mar-Jun) = 480 rows |
| Target | maize yield (kg/ha) |

### Variables used in the model
| Group | Variables | Source |
|---|---|---|
| Farming practices | % of farmers using organic fertilizer, inorganic fertilizer, irrigation | NISR SAS |
| Production | maize harvested area (used as its log) | NISR SAS |
| Climate, whole season | rainy days, longest dry spell, mean daily maximum temperature | CHIRPS, ERA5-Land |
| Climate, flowering stage | rainfall, longest dry spell, mean daily maximum temperature | CHIRPS, ERA5-Land |
| Other | season (A/B), year trend, last year's yield (same district and season) | derived |

### Data sources (not stored in git; place them in `data/raw/`)
| Folder | Data | Where to get it |
|---|---|---|
| `data/raw/agricultural/` | Seasonal Agricultural Survey (SAS) annual tables 2015-2025 (Excel) | National Institute of Statistics of Rwanda, https://www.statistics.gov.rw |
| `data/raw/climate/` | daily rainfall (CHIRPS) and temperature (ERA5-Land) per district, 2011-2025 | CHIRPS: https://www.chc.ucsb.edu/data/chirps, ERA5-Land: https://cds.climate.copernicus.eu (daily values averaged per district) |
| `data/raw/boundaries/` | district boundaries `gadm41_RWA_2.json` (maps only) | https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_RWA_2.json |

## How to run

```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

python main.py                  # run everything, raw data -> figures (about 10 minutes)
python main.py --start charts   # or start from a later stage
python -m pytest                # automatic checks of the data
```

## Pipeline

| Stage | Script | Output |
|---|---|---|
| 1. Clean SAS tables | `src/data/sas_cleaning.py` | `data/processed/rwanda_sas_agricultural_clean.csv` |
| 2. Clean climate, merge | `src/data/climate_cleaning.py` | `data/processed/rwanda_maize_climate_final.csv` (master dataset) |
| 3. Clean and build features | `src/features/build_features.py` | `data/processed/rwanda_maize_model_ready.csv` |
| 4. Train and test models | `src/models/train_models.py` | `outputs/tables/model_comparison.csv`, ... |
| 5. Rolling check 2020-2025 | `src/models/rolling_check.py` | `outputs/tables/rolling_check.csv` |
| 6. Bootstrap model differences | `src/models/compare_models.py` | `outputs/tables/model_difference_bootstrap.csv` |
| 7. Panel regression | `src/analysis/panel_regression.py` | `outputs/tables/panel_*.csv` |
| 8. Figures and maps | `src/visualization/make_charts.py` | `outputs/figures/*.png` |

## Project structure

```
data/raw/            original data (not in git)
data/processed/      cleaned datasets (not in git, rebuilt by main.py)
src/                 code for each stage (see Pipeline)
notebooks/           exploratory analysis notebook
outputs/tables/      result tables
outputs/figures/     figures for the thesis
docs/                modelling report (methods, results, limitations)
tests/               automatic checks
main.py              runs the whole pipeline
```

## Main results

See [docs/modelling_report.md](docs/modelling_report.md) for details.

1. Yield is very persistent: the simple rule "same as last year" was not beaten by any model on 2024-2025.
2. Knowing the district matters much more than the weather for estimating yield.
3. Within districts (panel regression), a higher share of farmers using inorganic fertilizer goes with
   higher yield. This result holds in all five robustness checks.
4. Season A yields jumped by about 300 kg/ha in 2024 in 27 of 30 districts. The data do not explain this.

## Future improvements

- More SAS variables: improved seed use, pesticide use, pure vs mixed cropping, erosion control.
- District elevation and soil properties.
- Contact NISR about the 2024 Season A change.

## Tools

Python, pandas, NumPy, scikit-learn, statsmodels, Matplotlib, Jupyter, pytest.
