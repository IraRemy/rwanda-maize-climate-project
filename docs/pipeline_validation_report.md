---
title: "Pipeline Validation Report"
subtitle: "Response to supervisor feedback on the data integration pipeline"
author: "Remy"
date: "12 October 2026"
---

# 1. Why this report

Thank you for the feedback. Before going further with the models, I went back through the whole
pipeline step by step and checked each point you raised against the actual source files. A few of the
checks changed things. The most important one is that the seven values I had been calling "missing"
in 2019 were not really missing, so I no longer fill them with an average. This report explains the
rules the pipeline follows, what I found, what I changed, and where each file is.

Everything described here is in code, not done by hand. One command (`python main.py`) rebuilds the
data from the original files, and a new validation stage now runs before any model is trained. If one
of its checks fails, the pipeline stops.

# 2. The data integration pipeline

## 2.1 Acquisition

The project uses three public sources:

| Source | What I use | Form | Period |
|---|---|---|---|
| NISR Seasonal Agricultural Survey (SAS) | maize yield, harvested area, fertilizer use, irrigation | one Excel workbook per year | 2015-2025 workbooks, 2018-2025 used |
| CHIRPS daily | rainfall | ~5.5 km grid | 2011-2025 |
| ERA5-Land daily | maximum and minimum temperature | ~11 km grid | 2011-2025 |

District boundaries come from GADM version 4.1. The raw files are never edited. When they are first
saved, the pipeline records the size and SHA-256 checksum of every one of them (18 files) in
`data/raw_manifest.csv`. The first stage of every run recomputes the checksums and stops if any file
is missing or has changed. This means the results can always be traced back to the exact files they
came from.

## 2.2 Extraction from Excel layouts that change every year

This was the hardest part. NISR moves the tables around from year to year. For example, maize yield is
in Table 13 in 2019, Table 19 in 2025 and Appendix 9 in 2018, and 2018 puts Seasons A and B in the
same sheet. I checked each workbook by hand once and wrote the sheet name for every variable, year and
season into one table map at the top of `src/data/sas_cleaning.py`. Nothing is guessed while the
program runs.

The tables also come in four different layouts:

1. one header row (District | Maize | Sorghum ...);
2. two header rows, where a merged group label sits above "Overall / SSF / LSF";
3. three header rows (2019 only), with "Yes / No" under each group;
4. a wide table (2018 yield and area), where districts are columns and crops are rows.

Each layout has its own small reader. The readers find the header cells by their text ("District",
"Maize", "Percentage of plots", "Overall") instead of by fixed cell positions. A table that has
shifted by a row or a column is still read correctly, and a table that no longer matches is reported
as "FAILED" instead of quietly returning wrong numbers. Every table read is written to the extraction
log with its source file, sheet, number of districts matched, unmatched rows, missing values, repaired
values and duplicates. For 2018-2025, all 110 tables were read with status OK.

## 2.3 Schema and unit standardisation

* All columns get one fixed name and unit, for example `maize_yield_kg_ha` or
  `organic_fertilizer_pct_plots`. The unit is part of the name and is listed in the data dictionary.
* Text numbers like "1,234" are converted to numbers. Cells with "-", "N/A" or nothing in them become
  missing, never zero (but see section 3 for the Yes/No tables).
* ERA5-Land temperatures arrive in Kelvin, even though the export columns end in "_c". They are
  converted to °C in one clearly marked step.
* Percentages must be between 0 and 100. Yield and area must be above 0. A value outside these limits
  is set to missing and counted in the log. None were found.

## 2.4 District and season alignment

**Districts.** The workbooks spell district names in 43 different ways (extra spaces, capital letters,
footnote marks like "Huye(1)"). Each name is cleaned and matched to one of the 30 official districts.
Rows that are not districts, like "National", "Total", "Kigali City" or "SSF Overall", are removed. Every
raw spelling and what it was matched to is saved in `district_name_mapping.csv`. Only 13 raw labels did
not match a district, and the validation stage checks that all of them are totals, regions or titles.

**Seasons.** I follow the SAS calendar:

| Season | Months | Belongs to year |
|---|---|---|
| A | September (Y-1) to February (Y) | Y, the year of the harvest |
| B | March (Y) to June (Y) | Y |

July and August fall between seasons and are not used, and Season C is not part of this study. Each climate day is labelled with its season and season year using these
rules, so Season A 2020 climate runs from 1 September 2019 to 29 February 2020.

## 2.5 Climate aggregation

1. **Grid to district (Google Earth Engine, `climate_extraction.py`).** Each daily grid is averaged over
   each district polygon at a 1 km scale. That makes it an area-weighted average of the grid cells the
   district overlaps. This matters for small districts like Nyarugenge, which is smaller than one
   ERA5-Land cell.
2. **Day to season.** For each district and season the pipeline computes total rain, the number of rainy
   days (at least 1 mm), the wettest day, the longest dry spell (consecutive days under 1 mm), and the
   mean maximum and minimum temperature.
3. **Flowering window.** Rain, longest dry spell and mean maximum temperature are also computed for the
   flowering months (December-January for Season A, May for Season B), because maize is most
   sensitive to water stress at flowering.
4. **Completeness.** A season is only kept if every day is present and has a value: 181 or 182 days for
   Season A, depending on a leap year, and 122 days for Season B. A missing rain day is never counted
   as a dry day or as 0 mm. If any day were missing, the season's rainfall values would be left
   missing. In practice there are no missing days (164,370 district-days, all complete). The only
   incomplete seasons are 2011-A and 2026-A, which fall outside the study years.

## 2.6 Merging

All tables are joined on the same three keys: district, year and season. After the SAS tables are
joined, the pipeline checks that no key appears twice. The climate joins are declared one-to-one, so
pandas raises an error if a key appears twice on either side. The SAS table is the left
side of the climate join, and the pipeline stops if any SAS row does not find a complete climate season
(zero did not). The final integrated table has exactly 480 rows: 30 districts x 8 years x 2 seasons.

## 2.7 How problems are handled

| Problem | Rule | What happened in this data |
|---|---|---|
| Duplicate district in a table | identical repeats are dropped and counted; two different values for one district stop the run | 0 |
| Duplicate climate day | identical repeats dropped and counted; conflicting values stop the run | 0 |
| Duplicate key after merging | the run stops | 0 |
| Invalid value (percentage outside 0-100, yield or area at or below 0, negative rain, Tmin above Tmax, impossible temperature) | set to missing and counted, never replaced by 0 | 0 |
| Row label that is not a district | removed and logged; must be a total, region or title | 13 labels, all totals or titles |
| SAS row with no climate match | the run stops | 0 |
| Table not found or layout not recognised | logged as FAILED or ERROR; the validation stage stops the pipeline | 0 for 2018-2025 |
| Raw file changed or missing | the run stops at stage 0 | 0 |

# 3. Missing values

## 3.1 Missing is not the same as zero

The pipeline keeps three cases apart:

* **Missing:** the source has no value. It stays empty (NaN) and is never written as 0.
* **Genuine zero:** the source says the amount is zero. For example, 0% of farmers irrigated, or no
  day was hotter than 30 °C. It stays 0.
* **Repaired from the source:** a cell is blank, but the true value can be read from the same table.
  This is logged cell by cell (next section).

## 3.2 What I found in the 2019 fertilizer and irrigation tables

Earlier I reported 7 missing practice values, all in 2019, and filled them with the district average.
When I opened the workbooks again I saw why they looked missing. The 2019 tables give a "Yes" and a
"No" column for each group, and the two add up to 100. In six cases the "Yes" cell is "-" and the "No"
cell is 100. That means nobody used the practice: a real zero, not a gap. In the seventh case
(Gakenke, organic fertilizer, Season A) the "Yes" cell is empty but "No" is 15.4, so "Yes" must be
84.6. The plot column next to it (85.0) agrees.

| District | Season 2019 | Variable | Yes cell | No cell | Value now |
|---|---|---|---|---|---|
| Rutsiro | A | irrigation | - | 100 | 0 (genuine zero) |
| Rubavu | A | irrigation | - | 100 | 0 (genuine zero) |
| Nyabihu | A | irrigation | - | 100 | 0 (genuine zero) |
| Burera | A | irrigation | - | 100 | 0 (genuine zero) |
| Rubavu | B | irrigation | - | 100 | 0 (genuine zero) |
| Ngororero | B | irrigation | - | 100 | 0 (genuine zero) |
| Gakenke | A | organic fertilizer | - | 15.4 | 84.6 (100 - No) |

The pipeline now applies this rule automatically. It also checks that Yes + No is close to 100 in every
other row of these tables (it is). The district-average filling has been removed. Every repair is listed
in `sas_value_repairs.csv` with the original cells.

## 3.3 Gap report

After the repair, the variables used by the models have no gaps. The remaining missing values are all
structural, meaning the source simply does not publish that measure:

| Variable | Missing | Genuine zeros | Why |
|---|---|---|---|
| maize yield | 0 / 480 | 0 | |
| harvested area | 0 / 480 | 0 | |
| fertilizer, % of plots (organic, inorganic) | 0 / 480 | 0 | |
| irrigation, % of farmers | 0 / 480 | 17 | zeros are real (e.g. Rubavu, Nyabihu) |
| fertilizer, % of farmers | 60 / 480 | 0 | not published in 2018 (all 30 districts, both seasons) |
| irrigation, % of plots | 420 / 480 | 0 | only published in 2019; kept only to compare definitions |
| all climate variables | 0 / 480 | 440 for hot days | no day above 30 °C in most highland seasons |
| last year's yield (model feature) | 60 / 480 | 0 | 2018 rows, because there is no district yield for 2017 |

The full breakdown is in two files. `coverage_by_year_season.csv` gives, for every variable, year and
season, how many districts are present, missing, genuine zero and repaired. `gaps_by_district.csv`
gives the same by district. `source_coverage.csv` shows which variables exist for which year from 2015
to 2025.

## 3.4 Imputation decision

* **Missing yield is never imputed.** The pipeline checks that every row has a yield, and the model code
  stops if a missing yield ever reaches it. A filled-in yield would be scored against itself.
* **Last year's yield in 2018** cannot exist, because NISR did not publish district yield for 2017. Those
  60 rows are left out of the model that uses this feature. They are not filled in.
* **Practice variables** need no imputation now.
* **If new data ever has gaps,** each model is now a pipeline that starts with a median imputer. The fill
  value is learned from the training fold only, inside cross-validation, and never from validation or
  test rows. The same is true for scaling.
* **Missing rainfall is never treated as a dry day** (section 2.5).

# 4. Consistency and validation

## 4.1 Are the practice definitions comparable?

You asked me to confirm the definitions before standardising to percentage of plots. I compared the
table titles year by year and, where both measures exist, their values:

| Practice | 2018 | 2019 | 2020-2022 | 2023-2024 | 2025 |
|---|---|---|---|---|---|
| Fertilizer, % of plots | published | published | published | published | published |
| Fertilizer, % of farmers | not published | published | published | published | published |
| Irrigation, % of plots | unit not stated | published | not published | not published | not published |
| Irrigation, % of farmers | unit not stated | published | published (different table) | published | published |

What the numbers show (`definition_check.csv`):

* From 2019 to 2022 the plot and farmer measures for fertilizer move together almost perfectly
  (correlation 0.97 or higher, mean difference 1.4 to 8 points).
* In 2023 the farmer measure jumps (organic from 61% to 86%, inorganic from 33% to 55%), but the plot
  measure barely moves. This looks like a change in how farmers were counted, not a real change on farms.
* In 2025 the plot measure for inorganic fertilizer jumps from 28% to 54%, while the farmer measure stays
  at 59%. Some districts even show more plots than farmers using it (Nyanza: 60% of plots, 33% of
  farmers), which is odd. The extraction is correct; these numbers are in the NISR tables.
* For irrigation in 2019, the only year with both, plots and farmers differ by only 0.4 points on
  average (correlation 0.98). From 2020 irrigation comes from a different "agricultural practices"
  table, and the average rises from 3% to 9%.

**Decision.** For fertilizer I now use the percentage of plots, because it is the only measure published
with the same wording in every year from 2018 to 2025, and 2018 has nothing else. Irrigation stays as
percentage of farmers, because plots are not published after 2019; 2018 is flagged because its unit is
not stated, and the 2019 comparison shows the two are almost the same. The 2025 inorganic jump and the
2020 irrigation jump are flagged and reported as limitations. The panel regression robustness check now
drops 2025 instead of 2018.

## 4.2 Should 2017 be included?

I checked the 2017 workbook again. It has district tables for fertilizer and irrigation (by plots), but
its maize yield table (Table 99) is by province, even though its title says "by district". The 2015 and
2016 workbooks report yield by stratum. Without district yield there is no target, so these years
cannot be model rows. Using 2017 practices alone would add nothing to the models. I therefore keep
**2018-2025**, as you suggested. The reason for each of 2015, 2016 and 2017 is written in the
extraction log.

## 4.3 Seasonal completeness

Every one of the 480 district-seasons has a full climate season (section 2.5) and a value for every SAS
variable used. Both seasons are present for all 30 districts in all 8 years.

## 4.4 Raw files, sources and transformation logs

* Raw files are kept unchanged and verified by checksum on every run (`raw_manifest.csv`).
* Every value can be traced to its source file and sheet (`sas_extraction_log.csv`).
* Every changed value is listed with its original cells (`sas_value_repairs.csv`).
* Every district spelling and its match is listed (`district_name_mapping.csv`).
* Climate checks and season completeness are logged (`climate_quality_log.csv`,
  `climate_season_completeness.csv`).

## 4.5 Validation before modelling

A new stage, `src/data/validate_dataset.py`, runs right after the dataset is built and before any model.
It runs 23 named checks: raw files unchanged; all 110 SAS tables extracted; unmatched names are only
totals; exactly one row per district, year and season; all 30 districts and both seasons; yield present
and between 300 and 5,000 kg/ha; percentages between 0 and 100; model variables complete; climate days
complete and not duplicated; every season the right length; Tmin below Tmax; and gaps in the model data
only where expected. **All 23 checks pass.** The results are saved in `validation_checks.csv`, and the
pipeline stops if any check fails. The automatic tests (`python -m pytest`) also pass, including new
tests for the Yes/No repair rule and for missing rain.

# 5. Model evaluation

## 5.1 Unseen years (main test)

The models are trained on 2018-2023 and tested once on 2024-2025, which they never see during training
or tuning. Inside the training years, the settings are chosen by walk-forward validation: train on the
years before 2021 and check on 2021, then before 2022 and check on 2022, then 2023. The baselines are
the season average, the district-season average, and "same as last year".

## 5.2 Unseen districts (grouped validation)

To show how the models do for a district they have never seen, I added `src/models/district_holdout.py`:

* **Outer loop:** the 30 districts are split into 5 groups of 6 (GroupKFold). Each group is held out
  once, with all its years, so no row of a test district is used for training, tuning or preprocessing.
* **Inner loop:** the settings are tuned with another GroupKFold, using only the training districts.
* **Features:** all features except last year's yield and the district indicators, since an unseen
  district has neither.
* **Baselines:** these use only the training districts, never the held-out district's own yields:
  (1) the season average, (2) the average for the same year and season, and (3) the average of the
  same province for the same year and season. The third is the hardest to beat, because neighbouring
  districts share weather and markets.

## 5.3 Keeping everything inside the training folds

* **Preprocessing:** the imputer and the scaler are part of each model pipeline, so they are fitted on
  the training fold only.
* **Tuning:** grid search runs only on training data (walk-forward years, or training districts).
* **Feature selection:** there is no automatic, data-driven selection step. The feature list is fixed
  in advance. Two climate columns were dropped because they duplicate others (mean temperature
  correlates 0.95 with maximum temperature) or are almost always zero (hot days). Neither check uses
  yield. I want to be open that the district indicator columns (sets E-G) were added after seeing the
  first test results. This is recorded as a post-hoc decision in the thesis, and the grouped test does
  not use them.
* **Climate anomaly columns** use 2011-2025 averages, so they are kept for description only and are not
  model features.

**Status.** The model code has been updated for both tests. On my laptop, Windows Smart App Control
has started blocking one scikit-learn file, so I could not rerun the model stages today. The data
stages and all checks ran fine. Since the dataset changed (fertilizer by plots), I will rerun the models
as soon as this is fixed and send you the new results, after you have looked at the validated dataset.

# 6. Reference [3] completed

Reference [3] supports the sentence "In the 2023 agricultural year, maize was cultivated on about
227,000 hectares in Season A alone, with an average yield of about 1.7 tonnes per hectare". The
report gives 226,982 ha cultivated and 1.7 t/ha, and the 2023 tables give 1,737 kg/ha (Table 16). The
full entry is now:

> [3] National Institute of Statistics of Rwanda (NISR), "Seasonal Agricultural Survey - 2023 Annual
> Report (agricultural year 2022/2023: Seasons A, B and C)," NISR, Kigali, Rwanda, 2024. [Online].
> Available: https://www.statistics.gov.rw/publication/seasonal-agricultural-survey-2023-annual-report.
> [Accessed: Oct. 12, 2026].

# 7. Files shared

All in the repository: https://github.com/IraRemy/rwanda-maize-climate-project

| File | Content |
|---|---|
| `outputs/dataset/rwanda_maize_integrated_2018_2025.csv` | integrated dataset, 480 rows |
| `outputs/dataset/rwanda_maize_model_ready.csv` | the columns used by the models |
| `outputs/dataset/data_dictionary.csv` | every column: meaning, unit, source, missing count, range |
| `outputs/dataset/source_coverage.csv` | which variable exists for which year, 2015-2025 |
| `outputs/dataset/coverage_by_year_season.csv` | present / missing / zero / repaired by variable, year and season |
| `outputs/dataset/gaps_by_district.csv` | the same by district |
| `outputs/dataset/definition_check.csv` | plots versus farmers, by year |
| `outputs/dataset/validation_checks.csv` | the 23 checks and their results |
| `outputs/dataset/logs/` | extraction log, value repairs, district names, climate checks, season completeness, raw-file checksums |

The raw NISR, CHIRPS and ERA5-Land files are not stored in the repository because of their size. Each
one is listed with its download link in the README and its checksum in the manifest.

# 8. Next steps

1. Rerun the model stages on the validated dataset (unseen years and unseen districts) and share the
   results.
2. Build the dashboard on top of the integrated dataset and the model outputs.
3. Continue drafting Chapters 1-3, adding the rules in this report to the methodology chapter.
