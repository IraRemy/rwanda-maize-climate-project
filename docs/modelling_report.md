# Implementation of a Reproducible Data Integration Pipeline for Machine Learning–Based Maize Yield Estimation in Rwanda

Project report: draft notes for the Methods, Results and Discussion chapters. Every number comes
from `outputs/tables/` and every figure from `outputs/figures/`. Reproduce everything with:

```
python main.py
```

## 0. What the project contributes

Maize yield data (NISR Seasonal Agricultural Survey) and climate data (CHIRPS, ERA5-Land) exist
for Rwanda, but in very different forms. The survey is a set of yearly Excel workbooks whose
table numbers and layouts change from year to year, and the climate data are daily grids.
Before any yield model can be trained, these sources must be cleaned, matched to the same
districts and seasons, and joined. If this is done by hand it cannot be checked or repeated.

The project therefore has two parts:

1. **A reproducible data integration pipeline** (sections 0.1-0.3) that rebuilds the
   analysis-ready dataset from the original files with one command.
2. **Machine-learning yield estimation** on that dataset (sections 1-3), which also shows what
   the integrated data can and cannot explain.

### 0.1 Pipeline design

| Stage | What it does | Main checks |
|---|---|---|
| 0a. Climate extraction (`src/data/climate_extraction.py`, optional) | Averages daily CHIRPS rainfall and ERA5-Land temperature over the 30 GADM district polygons on Google Earth Engine | 30 districts, one row per district and day |
| 0. Verify (`src/data/raw_manifest.py`) | Recomputes the SHA-256 checksum of every raw file and compares it with `data/raw_manifest.csv` | stops if a file is missing or changed |
| 1. SAS cleaning (`src/data/sas_cleaning.py`) | Finds the maize yield, harvested area and farming-practice tables in the 2018-2025 workbooks; the 2015-2017 workbooks are checked and logged as having no district-level maize table, standardizes district names and text numbers | every year's file present; district names map to the 30 official districts; a data-quality report |
| 2. Climate cleaning and merge (`src/data/climate_cleaning.py`) | Converts Kelvin to °C, assigns each day to Season A or B, summarizes each season, joins to the SAS table | one-to-one joins; every SAS district found in the climate data; incomplete seasons dropped |
| 3. Features (`src/features/build_features.py`) | Builds flowering-stage climate, last year's yield, log area; flags problem values (nothing is imputed) | model-ready table with missing values only where expected |
| 3b. Validate (`src/data/validate_dataset.py`) | Runs 23 named checks and writes the integrated dataset, data dictionary, coverage and gap tables and all logs to `outputs/dataset/` | stops the pipeline before modelling if any check fails |
| 4-8. Models, checks, regres sion, figures | Use only the model-ready table | fixed random seeds |

### 0.2 Integration problems the pipeline solves

- **Changing survey layouts.** The table holding maize yield moves between years (for example Table 13
  in 2019, Table 19 in 2025, an appendix in 2018), and 2018 puts both seasons in one sheet. The table
  locations are listed in one place in the code, so each year's source can be checked.
- **District names.** The workbooks spell districts in different ways and add footnote marks
  (for example `Huye(1)`, `NYAGATARE`). One function maps all spellings to the 30 official names,
  and province rows are removed.
- **Missing values written as text.** Values such as `-` and `N/A` are read as missing, not as zero.
- **Units and labels.** ERA5-Land temperatures arrive in Kelvin under `_c` column names and are
  converted to °C.
- **Different time steps.** Daily climate is turned into the survey's seasons: Season A of year Y
  runs from September of Y-1 to February of Y, and Season B from March to June of Y.
- **Result:** 164,370 district-days of climate and eight years of survey workbooks become one table of
  480 district-seasons, with no duplicated or missing district, year or season.

### 0.3 Reproducibility measures

| Measure | How it is checked |
|---|---|
| One command (`python main.py`) runs every stage in order; `--start` reruns from any stage | same outputs every run |
| Raw files are recorded with checksums in `data/raw_manifest.csv` (in git, while the data are not) | stage 0 stops on any difference |
| The climate extraction is code, with a `--compare` option against the archived files | mean and largest difference per variable |
| Exact package versions in `requirements.txt` | |
| Fixed random seeds for Random Forest, Gradient Boosting, tuning and the bootstrap | |
| Automatic tests (`python -m pytest`): cleaning functions, the raw-file manifest, the master and model-ready datasets | |
| Result tables and figures are kept in git | after a rerun, `git diff outputs/tables` shows any change |

## 1. Data

- 480 rows: 30 districts × 8 years (2018-2025) × 2 seasons (A: Sep-Feb, B: Mar-Jun).
- Target: maize yield in kg/ha (NISR Seasonal Agricultural Survey, SAS).
- 13 predictors (`src/features/build_features.py`):
  - farming practices: % of plots with organic and with inorganic fertilizer (the only definition
    published for every year 2018-2025), % of farmers using irrigation
  - production: log of maize harvested area
  - climate (CHIRPS rainfall, ERA5-Land temperature): rainy days, longest dry spell, mean Tmax for
    the whole season, and rainfall, longest dry spell and mean Tmax at flowering
  - other: season (A/B), year trend, last year's yield of the same district and season
- Cleaning: the 7 practice values that first looked missing (2019) were traced to the workbooks and
  recovered from the Yes/No pair (6 genuine zeros, 1 = 100 - No; see `outputs/dataset/logs/sas_value_repairs.csv`),
  so nothing is imputed; any imputation that new data might need is fitted inside the training folds;
  4 yield outliers flagged but kept; overlapping columns (`tavg_mean_c`) and an almost-always-zero column (`hot_days`) removed.

## 2. Methods and the reason for each choice

| Choice | Reason |
|---|---|
| Train on 2018-2023, test on 2024-2025 | The real task is estimating future seasons. A random split would put almost identical rows of the same district in both sets and give flattering scores. |
| Walk-forward validation for tuning (validate on 2021, 2022, 2023, training on earlier years only) | Copies the real task and never touches the test years. |
| Three baselines: season average, district-season average, "same as last year" | A model is only useful if it beats simple rules. |
| Three model families: Ridge, Random Forest, Gradient Boosting | From simple and explainable to flexible. Small tuning grids because there are only 300-360 training rows. |
| Seven feature sets (A-G) | Each answers one question: what last year's yield adds (A vs B), what district identity adds (B vs E), what climate adds (E vs F), what climate does alone (G). |
| District fixed effects (0/1 column per district) in sets E-G | The first run showed that models that do not know the district lose to the district average. Sets E, F and G were added AFTER seeing the first results; this should be stated openly. |
| Separate Season A and Season B models (sets A, E, F) | The two seasons have different yield levels and weather. |
| Bootstrap over districts (2,000 repeats) | With 120 test rows a difference in RMSE can be luck. Resampling whole districts keeps related rows together. |
| Rolling check (test years 2020-2025) | Two test years, one unusual, are not enough to trust a conclusion. |
| Panel regression with district and year-season effects, standardized variables, district-clustered errors | Answers the research objective (association) and removes country-wide shifts such as the 2024 Season A jump. |
| Five robustness versions of the panel regression | A result is convincing only if it survives small changes to the data and the model. |

## 3. Results

### 3.1 Prediction on the test years 2024-2025 (`model_comparison.csv`, Figure 2)

| Model | RMSE (kg/ha) | R² |
|---|---|---|
| Baseline: same as last year | 210 | 0.78 |
| Ridge, set A (with last year's yield), separate seasons | 223 | 0.75 |
| Random Forest, set F (no climate, with district), separate seasons | 239 | 0.71 |
| Random Forest, set A (with last year's yield) | 245 | 0.70 |
| Random Forest, set F (no climate, with district) | 248 | 0.69 |
| Random Forest, set E (all, with district) | 286 | 0.59 |
| Baseline: district-season average | 313 | 0.51 |
| Ridge, set B (all, no district) | 338 | 0.43 |
| Baseline: season average | 367 | 0.32 |
| Ridge, set D (climate only) | 368 | 0.32 |

### 3.2 Are the differences real? (`model_difference_bootstrap.csv`)

| Question | Difference in RMSE | 95% interval | Conclusion |
|---|---|---|---|
| Does adding climate change the error? (E vs F) | +38 | +6 to +81 | real: climate makes prediction **worse** |
| Does the best model beat the district average? (F vs baseline) | -65 | -114 to -19 | real: the model is better |
| Does the best model beat "same as last year"? (A vs baseline) | +35 | -21 to +103 | could be luck |
| Do separate season models help? (E separate vs pooled) | -1 | -14 to +14 | could be luck |

### 3.3 Rolling check, test years 2020-2025 (`rolling_check.csv`)

Average RMSE: district-season average 291, Random Forest with climate (E) 267, without climate (F) 244,
climate only (G) 285. The model without climate has the lower error in every one of the six years.
The conclusion of 3.1 is therefore not caused by the two test years alone.

### 3.4 Association: panel regression (`panel_*.csv`, Figure 6)

| Variable (+1 standard deviation) | Effect on yield | p-value |
|---|---|---|
| Flowering-stage Tmax | +532 kg/ha | 0.001 |
| Inorganic fertilizer (% farmers) | +155 kg/ha (+11%) | 0.003 |
| Irrigation (% farmers) | -51 kg/ha (-3%) | 0.004 |
| All other variables | not significant | > 0.2 |

- R²: effects only 0.574, + climate 0.593, + practices and area 0.598, + both 0.615.
- Climate variables are jointly significant (p = 0.013), and so are the practices (p = 0.003), but each
  adds only about 2 percentage points of R².

Robustness (`panel_robustness.csv`): inorganic fertilizer (+155 to +157 kg/ha, p ≤ 0.005), irrigation
(negative, p ≤ 0.017) and flowering Tmax (positive, p ≤ 0.03) keep their sign and stay significant in all
five versions: main model, without outliers, without 2018, log yield, one temperature variable.
Organic fertilizer is never significant.

### 3.5 The 2024 Season A jump (Figure 1)

- The Season A average rose from 1,537 kg/ha (2023) to 1,846 kg/ha (2024); 27 of 30 districts rose.
- It is **not weather**: Season A 2024 was the second driest of 14 seasons in the CHIRPS record
  (577 mm, district average).
- It is **not fertilizer**: inorganic fertilizer use rose mainly in 2023 (38% → 59%), when yield stayed flat.
- It is **not a change in sample size**: SAS 2023 and 2024 both used 1,200 segments with almost the same
  allocation per stratum (SAS Table 4).
- Maize area also rose (227,000 → 249,000 ha, SAS sampling-error tables).
- Conclusion: the jump is unexplained by the data. A change in yield measurement or an unobserved factor
  (seed, prices, policy) cannot be ruled out. Most of the prediction error in Season A comes from this.

## 4. Key messages for the presentation

1. The pipeline turns eight years of differently formatted survey workbooks and daily climate grids into one
   checked dataset of 480 district-seasons, and the whole analysis reruns from the original files
   with one command.
2. Yield is very persistent: last year's yield is the best single predictor, and no model clearly beat it.
3. District identity explains much more than weather. Adding seasonal climate summaries made prediction
   worse, and this was confirmed by the bootstrap and the rolling check.
4. Within districts, inorganic fertilizer use is the clearest farming-practice association with yield:
   +155 kg/ha (+11%) per standard deviation, robust to every check.
5. The 2024 Season A jump shows the limit of the data: something important changed that none of the
   variables capture.

### Likely questions from the panel

- *"What makes the pipeline reproducible?"* Every step from the original files to the figures is
  code run by one command. The raw files are checked against recorded checksums before each run.
  Package versions and random seeds are fixed, and automatic tests check each join.
- *"Why not just download a ready-made dataset?"* None exists at district and season level for
  Rwanda. Building it is the integration problem the project solves.

- *"Why does your model not beat 'same as last year'?"* Yield persists strongly, and the test years
  include an unexplained national jump that no model trained on earlier years can foresee. The difference
  is also within the range of luck (bootstrap interval -21 to +103).
- *"Does climate not matter for maize?"* Climate matters, but district-level seasonal averages are too
  coarse to add predictive power beyond district identity. In the panel regression climate is jointly
  significant, but small.
- *"Why is irrigation negative?"* The SAS measures irrigation use by farmers for any crop, not for maize,
  and irrigation is more common where conditions are difficult. It must not be read as cause.
- *"Is the fertilizer effect causal?"* No, it is an association within districts after removing national
  shocks. Richer districts may use more fertilizer and also farm better in other ways.

## 5. Limitations

- **The climate extraction needs Google Earth Engine,** and the source datasets can be reprocessed
  by their providers. The pipeline therefore starts from archived, checksummed exports. The
  extraction script records the method; its district averaging may differ slightly from the
  original export, which `--compare` measures.
- **The raw data cannot be shared in git** (licensing and size), so a reader must download them;
  the manifest shows whether they have the same files.

- **Few data:** 480 rows, 30 districts, 8 years.
- **Association is not cause.** Flowering Tmax and mean Tmax are collinear; read them together: in cool
  highland districts, warmer flowering weather goes with higher yield.
- **Survey definitions changed:** 2018 fertilizer is reported by plots only, so plots are used for all
  years. Fertilizer by farmers jumps in 2023 (organic 61% to 86%), inorganic fertilizer by plots jumps in
  2025 (28% to 54%), and irrigation by farmers jumps between 2019 and 2020 (3% to 9%) when the source
  table changes (`outputs/dataset/definition_check.csv`).
- **Growth-stage months are an assumption** based on the SAS calendar, not real planting dates.
- **Tree models cannot predict above the highest training values** (flat top of Figure 3).
- **Climate is averaged per district** and misses local weather and planting dates.
- **SAS yields are survey estimates** with their own sampling error.

## 6. Future improvements

- More SAS variables already available in the workbooks: improved seed use, pesticide use, pure vs mixed
  cropping, area under erosion control.
- District elevation and soil properties.
- Ask NISR whether the yield measurement changed in SAS 2024.
