"""Chapter 3 (Methodology) and Chapter 4 (System design and implementation)."""

from .blocks import H1, H2, H3, P, B, T, F, CODE, EQ

DIAGRAMS = "reports/thesis_build/figures/"

CH3 = [
    H1("RESEARCH METHODOLOGY"),

    H2("Introduction"),
    P("This chapter explains how the project was carried out, in enough detail for another student to "
      "repeat it. Section 3.2 presents the overall methodology, an adapted version of the CRISP-DM "
      "process. Section 3.3 sets out the functional and non-functional requirements of the pipeline. "
      "Section 3.4 describes the study area, data sources, variables and experimental design. Section 3.5 "
      "lists the tools used and why they were chosen. Section 3.6 defines how success is measured, and "
      "Section 3.7 discusses ethical considerations."),

    H2("Research / Development Methodology"),
    P("The project follows the Cross-Industry Standard Process for Data Mining (CRISP-DM) "
      "[@chapman2000], adapted to put more weight on data preparation and reproducibility. CRISP-DM was "
      "chosen over a classic Waterfall or Scrum process because it was designed for data projects. It "
      "accepts that the data are not fully understood at the start, and that results from modelling "
      "often send the analyst back to prepare the data differently. Figure 3.1 shows the six phases as "
      "they were applied."),
    F(DIAGRAMS + "methodology.png", "CRISP-DM-based methodology used in this project. The data "
      "preparation phase (orange) is the core of the work; the dashed arrow shows the feedback loop from "
      "evaluation back to feature design.", 13.0),
    B([
        "**Problem understanding.** The title and research questions were agreed with the supervisor. The "
        "main question was how well district maize yield can be estimated from public data, and how to "
        "make that answer reproducible.",
        "**Data understanding.** The SAS workbooks for 2015 to 2025 were inspected table by table, and the "
        "daily climate files were explored in a Jupyter notebook. This phase showed that 2015 to 2017 "
        "have no district-level maize table, that table numbers change every year, and that ERA5-Land "
        "temperatures are stored in Kelvin.",
        "**Data preparation.** The cleaning and integration steps were written as pipeline stages 0 to 3 "
        "(Chapter 4), each with automatic checks.",
        "**Modelling.** Three baselines and three model families were trained on seven feature sets, and a "
        "panel regression was estimated.",
        "**Evaluation.** Models were tested on future years, compared with a bootstrap and checked with a "
        "rolling evaluation over 2020 to 2025.",
        "**Deployment.** For a research project, deployment means a one-command run, documentation and "
        "this thesis, so that others can use and extend the work.",
    ]),
    P("The feedback loop was used in practice. The first model runs showed that models which did not know "
      "which district a row belonged to performed worse than the simple district average. This result led "
      "back to the preparation phase, where district indicator columns were added and three new feature "
      "sets (E, F and G) were defined. This change was made after seeing results, and it is reported "
      "openly in Chapter 5."),

    H2("Requirements Gathering and Analysis"),
    P("There are no external users or clients for this project, so the requirements were derived from "
      "three sources: the research questions, the reproducibility rules of Sandve et al. [@sandve2013] "
      "and the FAIR principles [@wilkinson2016], and the problems found during data understanding. "
      "Table 3.1 lists the functional requirements, that is, what the pipeline must do. Table 3.2 lists "
      "the non-functional requirements, that is, the qualities it must have."),
    T("Functional requirements of the pipeline",
      ["ID", "Requirement", "Implemented in"],
      [
          ["FR1", "Read the maize yield, harvested area and farming-practice tables from every SAS workbook, "
                  "whatever its layout", "Stage 1, sas_cleaning.py"],
          ["FR2", "Map every district spelling to one of the 30 official district names", "Stage 1"],
          ["FR3", "Convert text values to numbers, treating \"-\" and \"N/A\" as missing, not zero", "Stage 1"],
          ["FR4", "Convert daily climate to SAS seasons and compute seasonal summaries", "Stage 2, climate_cleaning.py"],
          ["FR5", "Join survey and climate data one-to-one on district, year and season", "Stage 2"],
          ["FR6", "Build model features: lagged yield, flowering-stage climate, log area, trend", "Stage 3, build_features.py"],
          ["FR7", "Train and evaluate models against baselines on future years", "Stages 4-6"],
          ["FR8", "Estimate associations with a fixed-effects panel regression", "Stage 7"],
          ["FR9", "Produce result tables and figures for the thesis", "Stages 4-8"],
          ["FR10", "Run every stage in order with one command, or from any stage onwards", "main.py"],
      ],
      widths=[800, 6050, 2500]),
    T("Non-functional requirements of the pipeline",
      ["ID", "Requirement", "How it is met"],
      [
          ["NFR1", "Reproducibility: the same inputs give the same outputs", "Fixed seeds, pinned packages, rerun compared with stored results"],
          ["NFR2", "Input integrity: detect missing or changed raw files", "SHA-256 manifest verified in Stage 0"],
          ["NFR3", "Correctness: every join and dataset is checked", "Assertions in each stage and pytest tests"],
          ["NFR4", "Traceability: every value can be traced to its source table", "Extraction log and name-mapping file"],
          ["NFR5", "Maintainability: code is readable and modular", "One script per stage, settings at the top of each file"],
          ["NFR6", "Portability: runs on a normal laptop", "Pure Python, about 20 minutes on a laptop"],
          ["NFR7", "Transparency: decisions are documented", "Comments explaining each choice, README, report"],
      ],
      widths=[900, 4000, 4450]),

    H2("System / Experimental Design"),

    H3("Study area and unit of analysis"),
    P("The study covers all 30 districts of Rwanda. The unit of analysis is the district-season: one "
      "district in Season A or Season B of one year. Season A of year Y runs from September of year Y-1 "
      "to February of year Y, and Season B from March to June of year Y, following the SAS definitions. "
      "With 30 districts, 8 years (2018 to 2025) and 2 seasons, the integrated dataset has 480 rows."),

    H3("Data sources"),
    P("Table 3.3 lists the data sources. All are public. The raw files are not stored in the code "
      "repository because of their size and licences, but each is listed with its checksum in the raw "
      "data manifest."),
    T("Data sources used by the pipeline",
      ["Source", "Content", "Resolution / period", "Provider"],
      [
          ["Seasonal Agricultural Survey (SAS) [@nisr_sas2025]", "Maize yield, harvested area, % of plots with organic and inorganic fertilizer, % of farmers using irrigation",
           "District, Seasons A and B, 2018-2025 (workbooks 2015-2025)", "NISR"],
          ["CHIRPS daily [@funk2015]", "Daily rainfall (mm)", "~5.5 km grid, 2011-2025", "Climate Hazards Center, UC Santa Barbara"],
          ["ERA5-Land daily [@munoz2021]", "Daily maximum and minimum 2 m temperature", "~11 km grid, 2011-2025", "ECMWF / Copernicus"],
          ["GADM 4.1 [@gadm]", "District boundaries", "30 districts", "GADM project"],
      ],
      widths=[2350, 3100, 2250, 1650]),
    P("CHIRPS combines satellite infrared observations with rain-gauge data and is widely used for "
      "drought monitoring in Africa [@funk2015]. ERA5-Land is a reanalysis that reconstructs land-surface "
      "conditions from a weather model constrained by observations [@munoz2021]. Both were averaged over "
      "each district polygon on Google Earth Engine [@gorelick2017], giving one value per district and "
      "day. Climate data from 2011 onward were kept so that long-term district normals could be computed."),

    H3("Variables"),
    P("Table 3.4 lists the target and the 13 features used by the models. They were chosen during "
      "exploratory analysis so that each adds information that the others do not. For example, average "
      "temperature was dropped because it correlated at 0.95 with maximum temperature, and the number of "
      "hot days above 30 °C was dropped because it was zero in 440 of 480 rows."),
    T("Target and features of the model-ready dataset",
      ["Group", "Variable", "Description"],
      [
          ["Target", "maize_yield_kg_ha", "Maize yield (kg/ha), from SAS"],
          ["Practices", "organic_fertilizer_pct_plots", "% of plots with organic fertilizer"],
          ["Practices", "inorganic_fertilizer_pct_plots", "% of plots with inorganic fertilizer"],
          ["Practices", "irrigation_pct_farmers", "% of farmers using irrigation"],
          ["Production", "log_harvested_area", "Natural log of maize harvested area (ha)"],
          ["Climate, season", "rainy_days", "Days with at least 1 mm of rain"],
          ["Climate, season", "max_dry_spell_days", "Longest run of days with less than 1 mm"],
          ["Climate, season", "tmax_mean_c", "Mean daily maximum temperature (°C)"],
          ["Climate, flowering", "rain_flowering_mm", "Rainfall in Dec-Jan (Season A) or May (Season B)"],
          ["Climate, flowering", "dry_spell_flowering_days", "Longest dry spell at flowering"],
          ["Climate, flowering", "tmax_flowering_c", "Mean daily maximum temperature at flowering (°C)"],
          ["Other", "is_season_B", "1 for Season B, 0 for Season A"],
          ["Other", "year_trend", "Years since 2018"],
          ["Other", "yield_last_year", "Yield of the same district and season one year earlier"],
      ],
      widths=[1750, 3500, 4100], font=20),

    H3("Experimental design"),
    P("**Temporal split.** Models are trained on 2018 to 2023 and tested on 2024 and 2025, which gives "
      "120 test rows. This copies the real task of estimating seasons that have not yet been seen. A "
      "random split was rejected because rows of the same district in neighbouring years are very "
      "similar, which would make scores too optimistic [@roberts2017]."),
    P("**Walk-forward tuning.** Each model has a small grid of settings. The best setting is chosen with "
      "three validation folds inside the training years: train on years before 2021 and validate on 2021, "
      "then before 2022 and validate on 2022, then before 2023 and validate on 2023. The test years are "
      "never used for tuning."),
    P("**Baselines.** Three simple rules give a fair comparison: the average yield of the season over the "
      "training years, the average yield of the same district and season, and \"same as last year\", "
      "which predicts last year's yield of the same district and season."),
    P("**Feature sets.** Seven feature sets each answer one question (Table 3.5). Comparing them shows "
      "what last year's yield, district identity, climate and farming practices each add. Sets A, E and F "
      "were also trained as two separate models, one per season."),
    T("Feature sets and the question each one answers",
      ["Set", "Features", "Question"],
      [
          ["A", "All 13 features", "Best accuracy, including last year's yield"],
          ["B", "All except last year's yield", "What can be done without yield history?"],
          ["C", "B without climate", "How much do practices and area explain?"],
          ["D", "Climate only (+ season, trend)", "How much does climate explain alone?"],
          ["E", "B + district indicators", "Main set: all information, district known"],
          ["F", "C + district indicators", "E vs F: what does climate add?"],
          ["G", "D + district indicators", "E vs G: what do practices and area add?"],
      ],
      widths=[700, 3600, 5050]),
    P("**Robustness of the evaluation.** Two extra checks guard against conclusions that depend on luck. A "
      "rolling check retrains the Random Forest for each test year from 2020 to 2025 using all earlier "
      "years. A bootstrap over districts, with 2,000 repetitions, gives a 95 percent interval for the "
      "difference in error between two models [@efron1993]."),
    P("**Panel regression.** To answer RQ4, yield is regressed on the six climate variables, three practice "
      "variables and log area, with district effects and year-season effects, and standard errors "
      "clustered by district [@wooldridge2010; @cameron2015]. All variables are standardised, so each "
      "coefficient is the change in yield in kg/ha for a one-standard-deviation increase. The model is "
      "re-estimated in four alternative versions to test robustness."),

    H2("Tools and Technologies"),
    P("Table 3.6 lists the tools used. Python was chosen because it has mature, free libraries for every "
      "step, from reading Excel files to machine learning and statistics, and because it runs the same "
      "way on Windows, macOS and Linux. Exact package versions are pinned in the requirements file."),
    T("Tools and technologies",
      ["Tool", "Version", "Use and reason"],
      [
          ["Python [@vanrossum2009]", "3.14", "Main language; free, portable, rich ecosystem"],
          ["pandas [@mckinney2010]", "3.0.5", "Reading Excel and CSV, cleaning, joining tables"],
          ["NumPy [@harris2020]", "2.5.2", "Numerical arrays and calculations"],
          ["scikit-learn [@pedregosa2011]", "1.9.0", "Ridge, Random Forest, Gradient Boosting, tuning, metrics"],
          ["statsmodels [@seabold2010]", "0.15.0", "Panel regression with clustered standard errors"],
          ["Matplotlib [@hunter2007]", "3.11.1", "Figures and district maps"],
          ["openpyxl / xlrd", "3.1.5 / 2.0.2", "Reading .xlsx and old .xls workbooks"],
          ["pytest [@pytest]", "9.1.1", "Automatic tests of functions and datasets"],
          ["Jupyter [@kluyver2016]", "1.1.1", "Exploratory data analysis notebook"],
          ["Google Earth Engine [@gorelick2017]", "earthengine-api", "Averaging climate grids over districts"],
          ["Git", "-", "Version control of all code and results"],
      ],
      widths=[2900, 1650, 4800]),
    P("The hardware was an ordinary Windows 11 laptop. No graphics card or cloud computing was needed "
      "except for the optional climate extraction on Google Earth Engine."),

    H2("Evaluation Plan"),
    P("Success is measured at two levels: the pipeline and the models."),
    P("**Pipeline evaluation.** The pipeline is successful if (1) all automatic tests pass; (2) the "
      "integrated dataset has exactly 480 rows, one per district, year and season, with no duplicates and "
      "no unexpected missing values; (3) every raw file matches its recorded checksum; and (4) a complete "
      "rerun from the raw files reproduces the stored result tables exactly."),
    P("**Model evaluation.** Models are compared on the 120 test rows with four metrics, where y is the "
      "actual yield, ŷ the predicted yield, ȳ the mean actual yield and n the number of rows:"),
    EQ("RMSE = √[ (1/n) Σ (yᵢ − ŷᵢ)² ]"),
    EQ("MAE = (1/n) Σ |yᵢ − ŷᵢ|"),
    EQ("MAPE = (100/n) Σ |yᵢ − ŷᵢ| / yᵢ"),
    EQ("R² = 1 − Σ (yᵢ − ŷᵢ)² / Σ (yᵢ − ȳ)²"),
    P("The root mean squared error (RMSE) is the main metric because it is in kg/ha, like yield, and "
      "penalises large errors. The mean absolute error (MAE) is the average error, the mean absolute "
      "percentage error (MAPE) expresses it relative to yield, and R² compares the model with predicting "
      "the mean. A model is considered useful only if its RMSE is lower than that of the best baseline, "
      "and a difference is considered real only if its bootstrap 95 percent interval excludes zero."),

    H2("Ethical Considerations"),
    P("The project uses only public, aggregated data. The SAS tables report district-level averages and "
      "percentages, so no individual farmer, household or plot can be identified. The climate data and "
      "boundaries are open datasets. No human participants were involved, no questionnaire or interview "
      "was conducted, and therefore no informed consent or ethics committee approval was required."),
    P("Two ethical points were nevertheless considered. First, the data providers are acknowledged and "
      "cited, and the raw files are not redistributed, in line with their terms of use. Second, results "
      "are reported honestly, including results that did not support the initial hypotheses, and the "
      "panel regression is presented as association rather than cause, so that it is not used to justify "
      "policy claims it cannot support."),
]


CH4 = [
    H1("SYSTEM DESIGN AND IMPLEMENTATION"),

    H2("Introduction"),
    P("This chapter describes what was built and how. Section 4.2 presents the architecture of the "
      "pipeline. Section 4.3 describes the data design, that is, the tables the pipeline creates and the "
      "keys that link them, and the command-line interface. Section 4.4 explains the implementation of "
      "each stage with short code excerpts, and Section 4.4.9 discusses the challenges met during "
      "development. The complete source code is listed in Appendix C."),

    H2("System Architecture"),
    P("The system is a batch data pipeline organised in three layers (Figure 4.1). The source layer holds "
      "the raw files. The integration layer verifies, cleans and joins them into one dataset. The analysis "
      "layer trains models, estimates the regression and draws the figures. Each stage is a separate "
      "Python module with one main function. A runner script calls these functions in order, so the "
      "whole pipeline runs with one command."),
    F(DIAGRAMS + "pipeline_architecture.png", "Architecture of the reproducible data integration "
      "pipeline. Grey: raw data sources. Orange: integrity check. Blue: processing and analysis stages.", 15.5),
    P("The components and their interactions are as follows:"),
    B([
        "**Stage 0a, climate extraction (optional).** Averages daily CHIRPS rainfall and ERA5-Land "
        "temperature over the 30 GADM district polygons on Google Earth Engine and exports one CSV file "
        "per source and five-year period. It is not run by default because it needs an Earth Engine "
        "account.",
        "**Stage 0, verify.** Recomputes the SHA-256 checksum of every raw file and compares it with the "
        "manifest stored in the repository. The pipeline stops if a file is missing or changed.",
        "**Stage 1, SAS cleaning.** Locates the maize tables in each workbook, standardises district names, "
        "converts values to numbers and writes one clean table plus a data-quality report and an "
        "extraction log.",
        "**Stage 2, climate cleaning and merge.** Converts temperatures to °C, assigns each day to a "
        "season, computes seasonal summaries and joins them to the SAS table.",
        "**Stage 3, feature building.** Fixes the problems found in exploratory analysis and builds the "
        "model features.",
        "**Stages 4 to 6, models.** Train and test the models, run the rolling check and the bootstrap.",
        "**Stage 7, panel regression.** Estimates the associations and their robustness.",
        "**Stage 8, figures.** Draws all charts and maps used in this thesis.",
    ]),
    P("Stages communicate only through files in the processed-data and output folders. This loose "
      "coupling means any stage can be rerun on its own, and every intermediate result can be inspected."),

    H2("Database / Data Design"),
    P("The pipeline does not use a database server; it stores each intermediate table as a CSV file. "
      "This keeps the project simple and lets any tool, including Excel, open the results. The design "
      "nevertheless follows database principles: every table has a primary key, and joins are declared "
      "as one-to-one or many-to-one and checked by the code. Figure 4.2 shows the main tables and how "
      "they are linked, and Table 4.1 lists the files."),
    F(DIAGRAMS + "data_model.png", "Data design: main tables, primary keys (PK) and the joins between "
      "them.", 15.5),
    T("Main datasets produced by the pipeline",
      ["File", "Rows", "Key", "Content"],
      [
          ["rwanda_sas_agricultural_clean.csv", "480", "district, year, season", "Yield, area and practices from SAS"],
          ["climate_daily_clean.csv", "164,370", "district, date", "Daily rain, Tmax, Tmin, Tavg in °C"],
          ["climate_seasonal_clean.csv", "870", "district, year, season", "Seasonal climate summaries 2011-2025"],
          ["rwanda_maize_climate_final.csv", "480", "district, year, season", "Master dataset: SAS + seasonal climate"],
          ["rwanda_maize_features_full.csv", "480", "district, year, season", "All cleaned columns, flags and features"],
          ["rwanda_maize_model_ready.csv", "480", "district, year, season", "Target and 13 model features"],
          ["sas_extraction_log.csv", "86", "year, season, variable", "One row per table read, with status"],
          ["sas_data_quality_report.csv", "16", "year, season", "Yield range and missing values per season"],
      ],
      widths=[3300, 950, 2200, 2900]),
    P("Two supporting files make the integration traceable. The extraction log records, for every table "
      "read, the source sheet, how many districts were matched, how many raw rows could not be matched and "
      "how many values were missing. The district name mapping lists every raw spelling seen in the "
      "workbooks and the official name it was mapped to. A reader can therefore trace any value in the "
      "final dataset back to the exact table it came from."),

    H3("User Interface Design"),
    P("The pipeline is used by analysts and researchers, so it has a command-line interface rather than a "
      "graphical one. The interface was designed to need as few commands as possible:"),
    CODE("python main.py                    # run every stage, raw data -> figures\n"
         "python main.py --start features   # rerun from a later stage\n"
         "python -m pytest                  # run the automatic checks\n"
         "python -m src.data.raw_manifest --write   # record new raw files"),
    P("While running, the pipeline prints the name of each stage, its main results and the time it took, "
      "so that the user can follow progress. The outputs are designed for two audiences: CSV tables for "
      "further analysis, and PNG figures sized for a thesis or a slide. A Jupyter notebook provides an "
      "interactive view of the exploratory analysis."),

    H2("Implementation Details"),

    H3("Stage 0: verifying the raw data"),
    P("The raw data cannot be stored in the repository, so the project stores their fingerprints instead. "
      "The manifest module computes the SHA-256 checksum of each file in chunks, so large files do not "
      "fill the memory, and compares the result with the recorded manifest. The core of the check is:"),
    CODE("merged = expected.merge(current, on=\"file\", how=\"outer\", indicator=True)\n"
         "missing = merged.loc[merged[\"_merge\"] == \"left_only\", \"file\"].tolist()\n"
         "both = merged[merged[\"_merge\"] == \"both\"]\n"
         "changed = both.loc[both[\"sha256_expected\"] != both[\"sha256_found\"], \"file\"].tolist()\n"
         "problems = [f\"missing: {n}\" for n in missing] + [f\"changed: {n}\" for n in changed]\n"
         "assert not problems, \"Raw data differ from data/raw_manifest.csv ...\""),
    P("If a user has a different version of a SAS workbook or a re-downloaded climate file, the pipeline "
      "stops before any result is produced and names the file. The manifest is updated only on purpose, "
      "with an explicit command, when new raw data are added."),

    H3("Stage 1: cleaning the survey workbooks"),
    P("This stage solves the hardest integration problem. The table holding each variable moves between "
      "years. For maize yield it is Table 13 in 2019, Table 14 in 2020, Table 17 in 2021 and 2022, Table 16 "
      "in 2023 and 2024, Table 19 in 2025, and Appendices 9 and 10 in 2018. The location of every table was "
      "checked by hand once and recorded in one dictionary per variable at the top of the module, so "
      "adding a new year means adding one line:"),
    CODE("YIELD_TABLES = {\n"
         "    2019: {\"A\": \"Table 13\", \"B\": \"Table 14\"},\n"
         "    2020: {\"A\": \"Table 14\", \"B\": \"Table 15\"},\n"
         "    ...\n"
         "    2025: {\"A\": \"Table 19\", \"B\": \"Table 20\"},\n"
         "}"),
    P("Four different table layouts were found, and the module has one reader for each: a simple "
      "two-column table, a table with grouped column headers, a three-level header, and a wide table with "
      "one column per crop. District names are matched to the 30 official names after removing extra "
      "spaces, footnote marks and case differences. Rows that are totals, provinces or notes are removed:"),
    CODE("def standardize_district(name):\n"
         "    \"\"\"Match a name to one of the 30 official districts, or return None.\"\"\"\n"
         "    low = name.lower()\n"
         "    low_no_footnote = re.sub(r\"[0-9*()]\", \"\", low).strip()  # \"Huye(1)\" -> \"huye\"\n"
         "    standard = DISTRICT_LOOKUP.get(low) or DISTRICT_LOOKUP.get(low_no_footnote)\n"
         "    NAME_PAIRS.append((name, standard))\n"
         "    return standard"),
    P("Values are converted to numbers with a function that removes thousands separators and treats \"-\", "
      "\"N/A\" and blank cells as missing rather than zero. Treating them as zero would have created "
      "false zero yields. After extraction, the three variables are merged on (district, year, season), "
      "and the code asserts that no key is duplicated. The 2015 to 2017 workbooks were inspected by hand "
      "and report maize yield only by province or stratum; the pipeline checks that they are present and "
      "logs them as having no district-level maize table."),

    H3("Stage 2: cleaning climate and assigning seasons"),
    P("The six climate files (two sources, three five-year periods) are stacked, duplicate days are "
      "removed, and ERA5-Land values are converted from Kelvin to degrees Celsius. Physically impossible "
      "values, such as negative rain or a minimum temperature above the maximum, are set to missing. Each "
      "day is then assigned to its SAS season:"),
    CODE("daily.loc[month.isin([9, 10, 11, 12]), \"season\"] = \"A\"\n"
         "daily.loc[month.isin([1, 2]), \"season\"] = \"A\"\n"
         "daily.loc[month.isin([3, 4, 5, 6]), \"season\"] = \"B\"\n"
         "# Sep-Dec belongs to the next year's Season A\n"
         "daily[\"year\"] = year + month.isin([9, 10, 11, 12]).astype(int)"),
    P("July and August fall between the main seasons and are dropped. For each district and season the "
      "stage computes total rainfall, the number of rainy days (at least 1 mm), the heaviest daily "
      "rainfall, mean maximum, minimum and average temperatures, and the longest dry spell. Incomplete "
      "seasons at the edges of the record, such as Season A 2011 which lacks September to December 2010, "
      "are removed. The seasonal table is then joined to the SAS table with a declared one-to-one join, "
      "after checking that every SAS district exists in the climate data."),

    H3("Stage 3: building features"),
    P("Nothing is imputed at this stage. The seven practice values that first looked missing, all in "
      "2019, were traced back to the workbooks: six are cells marked \"-\" next to a \"No\" value of 100, "
      "which means no farmer used the practice (a real zero), and one is an empty \"Yes\" cell that equals "
      "100 minus the \"No\" cell. Stage 1 now recovers these from the source and logs each one. "
      "Fertilizer is measured as the percentage of plots, the only definition published for every year "
      "from 2018 to 2025. Yields more than 2.5 standard deviations from their district's mean are flagged "
      "as outliers but kept, because they may be real. Two redundant climate columns are removed. Flags "
      "mark the 2018 irrigation table, whose unit is not stated, and the 2025 jump in inorganic "
      "fertilizer by plots."),
    P("The new features are then built. Harvested area, which ranges from 113 to 32,000 hectares, is "
      "replaced by its logarithm. Last year's yield is added, but only when the previous row really is the "
      "previous year:"),
    CODE("data = data.sort_values([\"district\", \"season\", \"year\"])\n"
         "data[\"yield_last_year\"] = data.groupby([\"district\", \"season\"])[TARGET].shift(1)\n"
         "previous_year = data.groupby([\"district\", \"season\"])[\"year\"].shift(1)\n"
         "data.loc[data[\"year\"] - previous_year != 1, \"yield_last_year\"] = np.nan"),
    P("Flowering-stage climate is computed from the daily data. Based on the SAS crop calendar, flowering "
      "is placed in December and January for Season A and in May for Season B. The stage ends with "
      "assertions: exactly 480 rows, no duplicated keys, and missing values only in last year's yield for "
      "2018, for which no 2017 district yield exists."),

    H3("Stages 4 to 6: training and evaluating the models"),
    P("Each model is wrapped with its tuning grid. Ridge is placed in a pipeline with a standard scaler, "
      "because its penalty depends on the scale of the features. Random Forest uses 300 trees and Gradient "
      "Boosting uses a subsample of 0.8; both use a fixed random seed of 42. The grids are deliberately "
      "small because there are only 300 to 360 training rows. Walk-forward validation folds are built "
      "from the years:"),
    CODE("def validation_folds(train):\n"
         "    folds = []\n"
         "    for year in [2021, 2022, 2023]:\n"
         "        train_index = np.where(train[\"year\"] < year)[0]\n"
         "        valid_index = np.where(train[\"year\"] == year)[0]\n"
         "        folds.append((train_index, valid_index))\n"
         "    return folds"),
    P("These folds are passed to scikit-learn's grid search, which chooses the setting with the lowest "
      "validation RMSE, refits on all training years and predicts the test years. District identity is "
      "added as 30 indicator columns for sets E to G. For every model, permutation importance is computed "
      "on the test years with 30 repetitions, and Ridge coefficients are saved."),
    P("The rolling check reuses the best settings and retrains the Random Forest for each test year from "
      "2020 to 2025 on all earlier years, so nothing is re-tuned. The bootstrap stage draws 30 districts "
      "with replacement 2,000 times and recomputes the RMSE of two models on the rows of the drawn "
      "districts. Keeping whole districts together respects the fact that rows of the same district are "
      "related."),

    H3("Stage 7: panel regression"),
    P("The regression is written with the statsmodels formula interface. District and year-season "
      "effects are added as categorical terms, and standard errors are clustered by district:"),
    CODE("terms = variables + [\"C(district)\", \"C(year_season)\"]\n"
         "model = smf.ols(f\"{target} ~ \" + \" + \".join(terms), data).fit(\n"
         "    cov_type=\"cluster\", cov_kwds={\"groups\": data[\"district\"]})"),
    P("The same function is called for five versions: the main model, without the four outlier rows, "
      "without 2018, with the logarithm of yield, and with only one temperature variable. A joint test "
      "checks whether all climate variables together, and all practice variables together, are zero."),

    H3("Stage 8 and the pipeline runner"),
    P("The figures stage draws seven charts and maps with a consistent colour scheme: blue for Season A "
      "and for models without last year's yield, orange for Season B and for models with it, and grey "
      "for baselines. The district maps use the GADM boundaries."),
    P("The runner lists the stages in order and runs them from a chosen starting point:"),
    CODE("STAGES = {\n"
         "    \"verify\": raw_manifest.main,      \"sas\": sas_cleaning.main,\n"
         "    \"climate\": climate_cleaning.main, \"features\": build_features.main,\n"
         "    \"models\": train_models.main,      \"rolling\": rolling_check.main,\n"
         "    \"compare\": compare_models.main,   \"panel\": panel_regression.main,\n"
         "    \"charts\": make_charts.main,\n"
         "}"),

    H3("Optional Stage 0a: climate extraction"),
    P("The climate extraction module records, as code, how the daily district climate files are made. "
      "It loads the 30 district polygons, selects the CHIRPS and ERA5-Land collections, and for every "
      "day computes the mean of each band over each district with Earth Engine's region reducer. The "
      "result is exported to Google Drive as one CSV file per source and period. Because the grids are "
      "coarse and some districts in Kigali are smaller than one ERA5-Land cell, the mean is computed at a "
      "fine scale of 1 km, which makes it an area-weighted average of the cells a district overlaps. A "
      "compare option measures the difference between a new export and the archived files."),

    H3("Challenges encountered during development"),
    B([
        "**Changing survey layouts.** The tables moved every year and used four layouts. The solution was "
        "to record each table's location once in the code, write one reader per layout, and log every "
        "table read with its match statistics.",
        "**Inconsistent district names.** Names appeared in capitals, with footnote marks such as "
        "\"Huye(1)\", or mixed with province totals. A single standardisation function, a list of rows to "
        "ignore and a saved mapping file solved this and made it checkable.",
        "**Missing district data for 2015 to 2017.** These workbooks report maize only by province or "
        "stratum. The study period was therefore set to 2018 to 2025, and the gap is logged.",
        "**Units and labels.** ERA5-Land temperatures were stored in Kelvin under column names ending in "
        "\"_c\". The values (around 297) revealed the problem during exploration; the conversion is now "
        "explicit in the code.",
        "**Changes in survey definitions.** The 2018 fertilizer tables report plots, not farmers. "
        "Fertilizer by plots is published for every year, so it replaced the farmer measure; the panel "
        "regression is re-estimated without 2025, when inorganic use by plots jumps.",
        "**Models losing to a simple average.** The first models did not know which district a row "
        "belonged to and lost to the district average. Adding district indicators fixed this, and the "
        "change is reported as a post-hoc decision.",
        "**Long run time.** Tuning 21 model configurations takes about 16 minutes. The runner's start "
        "option lets later stages be rerun without repeating the model stage.",
    ]),
]
