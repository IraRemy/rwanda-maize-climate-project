"""Chapter 3 (Methodology) and Chapter 4 (System design and implementation)."""

from .blocks import H1, H2, H3, P, B, T, F, CODE, EQ

DIAGRAMS = "reports/thesis_build/figures/"

CH3 = [
    H1("RESEARCH METHODOLOGY"),

    H2("Introduction"),
    P("This chapter explains how the project was carried out, in enough detail for another student to "
      "repeat it. Section 3.2 presents the overall methodology, an adapted version of the CRISP-DM process. "
      "Section 3.3 sets out the requirements of the pipeline and of the dashboard. Section 3.4 "
      "describes the study area, data sources, data-handling rules, variables and experimental design. "
      "Section 3.5 lists the tools used and the reasons for choosing them. Section 3.6 defines how success "
      "is measured, and Section 3.7 discusses ethical considerations."),

    H2("Research / Development Methodology"),
    P("The project follows the Cross-Industry Standard Process for Data Mining (CRISP-DM) [@chapman2000], "
      "adapted to place more weight on data preparation, validation and reproducibility. CRISP-DM was "
      "preferred to a classic Waterfall or Scrum process because it was designed for data projects: it "
      "accepts that the data are not fully understood at the outset, and that modelling results often send "
      "the analyst back to prepare the data differently. Figure 3.1 shows the six phases as they were "
      "applied."),
    F(DIAGRAMS + "methodology.png", "CRISP-DM-based methodology used in this project. The data preparation "
      "phase (orange) is the core of the work; the dashed arrow shows the feedback loop from evaluation back "
      "to feature design.", 13.0),
    B([
        "**Problem understanding.** The title and research questions were agreed with the supervisor. The "
        "central question was how well district maize yield can be estimated from public data, and how to "
        "make that answer reproducible.",
        "**Data understanding.** The SAS workbooks for 2015 to 2025 were inspected table by table, and the "
        "daily climate files were explored in a Jupyter notebook. This phase revealed that 2015 to 2017 have "
        "no district-level maize table, that table numbers change every year, that some practices are "
        "reported both by farmers and by plots, and that ERA5-Land temperatures are stored in Kelvin.",
        "**Data preparation.** The cleaning, integration and validation steps were written as pipeline "
        "stages 0 to 4 (Chapter 4), each with automatic checks.",
        "**Modelling.** Baselines and three model families were trained on seven feature sets, and a panel "
        "regression was estimated.",
        "**Evaluation.** Models were tested on future years and on unseen districts, compared with a "
        "bootstrap and checked with a rolling evaluation over 2020 to 2025.",
        "**Deployment.** Deployment has two parts in this project. For researchers, it means a one-command "
        "run, a documented dataset with its data dictionary and logs, and this thesis. For the people the "
        "data concern, it means a decision-support dashboard that uses the validated data and the evaluated "
        "model (Section 4.4).",
    ]),
    P("The feedback loop was used in practice three times. First, the initial model runs showed that models which "
      "did not know which district a row belonged to performed worse than the simple district average. This "
      "led back to the preparation phase, where district indicator columns were added and three new feature "
      "sets (E, F and G) were defined. Because this change was made after seeing results, it is reported "
      "openly in Chapter 5. Second, a review of the pipeline with the supervisor led to a stricter treatment "
      "of missing values, to plot-based fertilizer measures that are comparable across all years, and to a "
      "dedicated validation stage before modelling. Third, building the dashboard showed that the modelling "
      "stage had evaluated the models but never saved them. Rather than train a new model for the "
      "dashboard, a stage was added that rebuilds the evaluated model exactly and checks it against the "
      "stored test predictions before saving it."),

    H2("Requirements Gathering and Analysis"),
    P("The project has no external client, so the requirements were derived from three sources: the research "
      "questions; the reproducibility rules of Sandve et al. [@sandve2013] and the FAIR principles "
      "[@wilkinson2016]; and the problems found during data understanding and the supervisor's review. "
      "Table 3.1 lists the functional requirements, that is, what the pipeline must do. Table 3.2 lists the "
      "non-functional requirements, that is, the qualities it must have."),
    T("Functional requirements of the pipeline",
      ["ID", "Requirement", "Implemented in"],
      [
          ["FR1", "Read the maize yield, harvested area and farming-practice tables from every SAS workbook, "
                  "whatever its layout", "Stage 1, sas_cleaning.py"],
          ["FR2", "Map every district spelling to one of the 30 official district names and log the mapping", "Stage 1"],
          ["FR3", "Keep missing values, genuine zeros and values repaired from the source apart; never write "
                  "a missing value as 0", "Stage 1"],
          ["FR4", "Convert daily climate to SAS seasons, keep only complete seasons and compute seasonal summaries",
           "Stage 2, climate_cleaning.py"],
          ["FR5", "Join survey and climate data one-to-one on district, year and season", "Stage 2"],
          ["FR6", "Build model features: lagged yield, flowering-stage climate, log area, trend", "Stage 3, build_features.py"],
          ["FR7", "Validate the integrated dataset and stop before modelling if any check fails",
           "Stage 4, validate_dataset.py"],
          ["FR8", "Train and evaluate models against baselines on unseen years and unseen districts", "Stages 5-8"],
          ["FR9", "Estimate associations with a fixed-effects panel regression", "Stage 9"],
          ["FR10", "Produce the dataset, result tables and figures for the thesis", "Stages 4-10"],
          ["FR11", "Run every stage in order with one command, or from any stage onwards", "main.py"],
      ],
      widths=[800, 6050, 2500]),
    T("Non-functional requirements of the pipeline",
      ["ID", "Requirement", "How it is met"],
      [
          ["NFR1", "Reproducibility: the same inputs give the same outputs", "Fixed seeds, pinned packages, rerun compared with stored results"],
          ["NFR2", "Input integrity: detect missing or changed raw files", "SHA-256 manifest verified in Stage 0"],
          ["NFR3", "Correctness: every join and dataset is checked", "Assertions in each stage, 23 validation checks, pytest tests"],
          ["NFR4", "Traceability: every value can be traced to its source table", "Extraction log, value-repair log, name-mapping file"],
          ["NFR5", "No leakage: test data never influence training", "Imputer, scaler and tuning fitted inside training folds only"],
          ["NFR6", "Maintainability: code is readable and modular", "One script per stage, settings at the top of each file"],
          ["NFR7", "Portability: runs on a normal laptop", "Pure Python, about 10 minutes on a laptop"],
          ["NFR8", "Transparency: decisions are documented", "Comments, data dictionary, README, validation report"],
      ],
      widths=[900, 4000, 4450]),
    P("The requirements of the dashboard came from the wireframes drawn for four user groups (policy makers, "
      "district officers, data teams and researchers), from the supervisor's request for separate access for "
      "citizens and government officials, and from the decision-support literature [@rose2016; @few2006]. "
      "Table 3.3 lists them."),
    T("Requirements of the decision-support dashboard",
      ["ID", "Requirement", "How it is met"],
      [
          ["DR1", "Separate portals: open for farmers, signed-in for officers", "Pages registered only after sign-in; salted PBKDF2 password hashes"],
          ["DR2", "Use the evaluated model, never a new one", "Saved model checked against the 120 Stage 5 test predictions"],
          ["DR3", "Ask for exactly the model's inputs", "13 inputs in training order; district only fills defaults"],
          ["DR4", "Refuse impossible inputs, flag unusual ones", "Hard limits; warning outside the 2019-2025 range"],
          ["DR5", "Show uncertainty and reasons with every estimate", "Measured error range; exact input contributions"],
          ["DR6", "Compute every figure from the data", "Analytics service; no number typed into a page"],
          ["DR7", "Kinyarwanda, English and French; usable on a phone", "Translation module; one-column layout on narrow screens"],
          ["DR8", "Reports and downloads", "Six PDF reports; CSV and Excel exports"],
          ["DR9", "Association never presented as cause", "Caveats on every analysis page and report"],
      ],
      widths=[900, 4000, 4450]),

    H2("System / Experimental Design"),

    H3("Study area and unit of analysis"),
    P("The study covers all 30 districts of Rwanda. The unit of analysis is the district-season: one district "
      "in Season A or Season B of one year. Following the SAS definitions, Season A of year Y runs from "
      "September of year Y-1 to February of year Y, and Season B from March to June of year Y. July and "
      "August fall between the main seasons, and the minor Season C is outside the scope of the study. With "
      "30 districts, 8 years (2018 to 2025) and 2 seasons, the integrated dataset has 480 rows."),

    H3("Data sources"),
    P("Table 3.4 lists the data sources, all of which are public. The raw files are not stored in the code "
      "repository because of their size and licences, but each one is listed with its size and checksum in "
      "the raw data manifest."),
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
    P("CHIRPS combines satellite infrared observations with rain-gauge data and is widely used for drought "
      "monitoring in Africa [@funk2015]. ERA5-Land is a reanalysis that reconstructs land-surface conditions "
      "from a weather model constrained by observations [@munoz2021]. Both were averaged over each district "
      "polygon on Google Earth Engine [@gorelick2017], giving one value per district and day. Climate data "
      "from 2011 onwards were retained so that long-term district normals could be computed for description."),

    H3("Data-handling rules"),
    P("Before any code was written for integration, a set of rules was fixed for the problems that recur in "
      "the sources. They are applied automatically, and every instance is counted and logged:"),
    B([
        "**Missing, zero and repaired values are kept apart.** A cell marked \"-\", \"N/A\" or left blank "
        "becomes missing, never zero. A value is repaired only when the true value can be read from the same "
        "table, for example from the complementary \"No\" column of a Yes/No table.",
        "**Invalid values are set to missing and counted.** Percentages outside 0 to 100, yields or areas at "
        "or below zero, negative rainfall and minimum temperatures above the maximum are never replaced by "
        "another value.",
        "**Duplicates are tolerated only when identical.** An identical repeated row is dropped and counted; "
        "two different values for the same district, or for the same district and day, stop the run.",
        "**Incomplete climate seasons are not used.** A season is kept only if every day is present, so a "
        "missing rain day is never counted as a dry day.",
        "**Definitions must be comparable over time.** Where a practice is published both by farmers and by "
        "plots, the measure published with the same wording in every year is used, and changes in definition "
        "are flagged.",
        "**Yield is never imputed.** The target must be present for every row, because an imputed target "
        "would be scored against itself.",
    ]),

    H3("Variables"),
    P("Table 3.5 lists the target and the 13 features used by the models. They were chosen during "
      "exploratory analysis so that each adds information that the others do not. For example, average "
      "temperature was dropped because it correlated at 0.95 with maximum temperature, and the number of hot "
      "days above 30 °C was dropped because it was zero in 440 of 480 rows. Neither decision used yield. "
      "Fertilizer use is measured as the percentage of plots, the only definition published with the same "
      "wording in every year from 2018 to 2025; irrigation is measured as the percentage of farmers, because "
      "the plot measure is published only for 2019."),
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
    P("**Unseen years (main test).** Models are trained on 2018 to 2023 and tested once on 2024 and 2025, "
      "which gives 120 test rows. This mirrors the real task of estimating seasons that have not yet been "
      "observed. A random split was rejected because rows of the same district in neighbouring years are very "
      "similar, which would make the scores over-optimistic [@roberts2017]."),
    P("**Walk-forward tuning.** Each model has a small grid of settings. The best setting is selected with "
      "three validation folds inside the training years: train on years before 2021 and validate on 2021, then "
      "before 2022 and validate on 2022, then before 2023 and validate on 2023. The test years are never used "
      "for tuning."),
    P("**Baselines.** Three simple rules provide a fair comparison: the average yield of the season over the "
      "training years, the average yield of the same district and season, and \"same as last year\", which "
      "predicts last year's yield for the same district and season."),
    P("**Feature sets.** Seven feature sets each answer one question (Table 3.6). Comparing them shows what "
      "last year's yield, district identity, climate and farming practices each contribute. Sets A, E and F "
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
    P("**Unseen districts (grouped test).** A second test asks how well yield can be estimated for a district "
      "with no data at all. The 30 districts are split into five groups of six (GroupKFold), and each group is "
      "held out once with all its years, so that no row of a test district is used for training, tuning or "
      "preprocessing [@roberts2017]. Settings are tuned with an inner GroupKFold on the training districts "
      "only. The models use feature set B, since an unseen district has neither a district indicator nor "
      "necessarily a yield history. The baselines use only the training districts: the season average, the "
      "average of the same year and season, and the average of the same province in the same year and season. "
      "The province baseline was expected to be the hardest to beat, because neighbouring districts share "
      "weather and markets."),
    P("**Robustness of the evaluation.** Two further checks guard against conclusions that depend on chance. A "
      "rolling check retrains the Random Forest for each test year from 2020 to 2025 using all earlier years. "
      "A bootstrap over districts, with 2,000 repetitions, gives a 95 percent interval for the difference in "
      "error between two models [@efron1993]."),
    P("**Preventing leakage.** Every model is a scikit-learn pipeline that begins with a median imputer and, "
      "for Ridge, a standard scaler, so that both are fitted on the training fold only and never on validation "
      "or test rows [@kaufman2012]. The current model-ready data contain no missing predictors, so the imputer "
      "changes nothing, but the safeguard remains in place if new data introduce gaps. There is no automatic, "
      "data-driven feature selection: the feature lists are fixed in advance."),
    P("**Panel regression.** To answer RQ4, yield is regressed on the six climate variables, three practice "
      "variables and log area, with district and year-season effects and standard errors clustered by "
      "district [@wooldridge2010; @cameron2015]. All variables are standardised, so each coefficient is the "
      "change in yield, in kg/ha, for a one-standard-deviation increase. The model is re-estimated in four "
      "alternative versions to test robustness."),

    H2("Tools and Technologies"),
    P("Table 3.7 lists the tools used. Python was chosen because it offers mature, free libraries for every "
      "step, from reading Excel files to machine learning and statistics, and because it runs identically on "
      "Windows, macOS and Linux. Exact package versions are pinned in the requirements file."),
    T("Tools and technologies",
      ["Tool", "Version", "Use and reason"],
      [
          ["Python [@vanrossum2009]", "3.14", "Main language; free, portable, rich ecosystem"],
          ["pandas [@mckinney2010]", "3.0.5", "Reading Excel and CSV, cleaning, joining tables"],
          ["NumPy [@harris2020]", "2.5.2", "Numerical arrays and calculations"],
          ["scikit-learn [@pedregosa2011]", "1.9.0", "Ridge, Random Forest, Gradient Boosting, pipelines, tuning, metrics"],
          ["statsmodels [@seabold2010]", "0.15.0", "Panel regression with clustered standard errors"],
          ["Matplotlib [@hunter2007]", "3.11.1", "Figures and district maps"],
          ["openpyxl / xlrd", "3.1.5 / 2.0.2", "Reading .xlsx and older .xls workbooks"],
          ["pytest [@pytest]", "9.1.1", "Automatic tests of functions and datasets"],
          ["Jupyter [@kluyver2016]", "1.1.1", "Exploratory data analysis notebook"],
          ["Google Earth Engine [@gorelick2017]", "earthengine-api", "Averaging climate grids over districts"],
          ["Streamlit [@streamlit]", "1.66.1", "Dashboard pages, sign-in, widgets and caching, in plain Python"],
          ["Plotly [@plotly]", "7.1.0", "Interactive dashboard charts and district maps"],
          ["fpdf2 / joblib", "2.9.0 / -", "PDF reports; saving and loading the evaluated model"],
          ["Git", "-", "Version control of all code and results"],
      ],
      widths=[2900, 1650, 4800]),
    P("Streamlit was chosen for the dashboard because the whole project is written in Python: the dashboard "
      "can call the same model pipeline and analysis functions as the thesis results, without a separate web "
      "server or a second programming language, which matters for a one-person student project. All work "
      "was carried out on an ordinary Windows 11 laptop. No graphics card or cloud computing was needed, apart "
      "from the optional climate extraction on Google Earth Engine."),

    H2("Evaluation Plan"),
    P("Success is assessed at three levels: the pipeline, the models and the dashboard."),
    P("**Pipeline evaluation.** The pipeline is successful if (1) every raw file matches its recorded "
      "checksum; (2) all 23 validation checks pass, so that the integrated dataset has exactly 480 rows, one "
      "per district, year and season, with no duplicates, no invalid values and no unexpected missing values; "
      "(3) all automatic tests pass; and (4) a complete rerun from the raw files reproduces the stored result "
      "tables."),
    P("**Model evaluation.** Models are compared on the test rows with four metrics, where y is the actual "
      "yield, ŷ the predicted yield, ȳ the mean actual yield and n the number of rows:"),
    EQ("RMSE = √[ (1/n) Σ (yᵢ − ŷᵢ)² ]"),
    EQ("MAE = (1/n) Σ |yᵢ − ŷᵢ|"),
    EQ("MAPE = (100/n) Σ |yᵢ − ŷᵢ| / yᵢ"),
    EQ("R² = 1 − Σ (yᵢ − ŷᵢ)² / Σ (yᵢ − ȳ)²"),
    P("The root mean squared error (RMSE) is the main metric because it is expressed in kg/ha, like yield, and "
      "penalises large errors. The mean absolute error (MAE) gives the average error, the mean absolute "
      "percentage error (MAPE) expresses it relative to yield, and R² compares the model with predicting the "
      "mean. A model is considered useful only if its RMSE is lower than that of the best baseline, and a "
      "difference is considered real only if its bootstrap 95 percent interval excludes zero."),
    P("**Dashboard evaluation.** The dashboard is successful if (1) its saved model reproduces the evaluated "
      "test predictions; (2) every page opens without error in all three languages, also when the filters "
      "leave very little data; (3) impossible inputs are refused and unusual ones flagged; (4) the "
      "explanation of each estimate adds up exactly to the estimate; and (5) government pages cannot be "
      "opened without signing in. These are checked by automatic tests. Whether the dashboard is useful to "
      "farmers and officers can only be judged by them; that evaluation is planned for the spring semester "
      "of 2027 (Chapter 6)."),

    H2("Ethical Considerations"),
    P("The project uses only public, aggregated data. The SAS tables report district-level averages and "
      "percentages, so no individual farmer, household or plot can be identified. The climate data and "
      "boundaries are open datasets. No human participants were involved and no questionnaire or interview "
      "was conducted; consequently, neither informed consent nor ethics committee approval was required."),
    P("Two ethical points were nevertheless considered. First, the data providers are acknowledged and cited, "
      "and the raw files are not redistributed, in line with their terms of use. Second, results are reported "
      "honestly, including those that did not support the initial hypotheses, and the panel regression is "
      "presented as association rather than causation, so that it is not used to justify policy claims it "
      "cannot support."),
    P("The dashboard raised further points, because people may act on what it shows. Every estimate is shown "
      "with the model's real error range, and estimates for years beyond the tested ones are flagged. Advice "
      "for farmers is limited to general good practice, kept apart from the research findings, and gives no "
      "fertilizer rates, planting dates or seed varieties; farmers are referred to their extension services. "
      "Nothing a user enters is stored on a server, officer passwords are stored only as salted hashes, and "
      "the dashboard states that it is an independent student project, not affiliated with MINAGRI, NISR or "
      "RAB. The GADM boundaries are read locally and not redistributed with the code."),
]


CH4 = [
    H1("SYSTEM DESIGN AND IMPLEMENTATION"),

    H2("Introduction"),
    P("This chapter describes what was built and how. Section 4.2 presents the architecture of the pipeline. "
      "Section 4.3 describes the data design, that is, the tables the pipeline creates, the keys that link "
      "them and the delivered dataset, together with the user interfaces: a command line for the pipeline "
      "and a dashboard for officers and farmers. Section 4.4 explains the implementation of each stage with "
      "short code excerpts, then the dashboard, and closes with the challenges met during development. The "
      "pipeline runner is listed in Appendix C and the dashboard pages in Appendix F."),

    H2("System Architecture"),
    P("The system is a batch data pipeline organised in three layers (Figure 4.1). The source layer holds the "
      "raw files. The integration layer verifies, cleans, joins and validates them into one dataset. The "
      "analysis layer trains and evaluates the models, estimates the regression and draws the figures. Each "
      "stage is a separate Python module with one main function, and a runner script calls these functions "
      "in order, so the whole pipeline runs with one command."),
    F(DIAGRAMS + "pipeline_architecture.png", "Architecture of the reproducible data integration pipeline. "
      "Grey: raw data sources. Orange: integrity and validation gates. Blue: processing and analysis stages.",
      15.5),
    P("The components and their interactions are as follows:"),
    B([
        "**Stage 0a, climate extraction (optional).** Averages daily CHIRPS rainfall and ERA5-Land temperature "
        "over the 30 GADM district polygons on Google Earth Engine and exports one CSV file per source and "
        "five-year period. It is not run by default because it requires an Earth Engine account.",
        "**Stage 0, verify.** Recomputes the SHA-256 checksum of every raw file and compares it with the "
        "manifest stored in the repository. The pipeline stops if a file is missing or has changed.",
        "**Stage 1, SAS cleaning.** Locates the maize and practice tables in each workbook, standardises "
        "district names, converts values to numbers, repairs Yes/No cells from the source and writes one clean "
        "table, a data-quality report, an extraction log and a value-repair log.",
        "**Stage 2, climate cleaning and merge.** Converts temperatures to °C, assigns each day to a season, "
        "keeps complete seasons, computes seasonal summaries and joins them to the SAS table.",
        "**Stage 3, feature building.** Flags problem values and builds the model features; nothing is "
        "imputed.",
        "**Stage 4, validation.** Runs 23 named checks on the integrated data, exports the delivered dataset "
        "with its data dictionary, coverage tables and logs, and stops the pipeline if any check fails.",
        "**Stages 5 to 8, model evaluation.** Train and test the models on unseen years, run the rolling "
        "check and the bootstrap, and test on unseen districts.",
        "**Stage 9, panel regression.** Estimates the associations and their robustness.",
        "**Stage 10, figures.** Draws all charts and maps used in this thesis.",
        "**Saving the evaluated model (part of Stage 5).** Rebuilds the best model of Stage 5 exactly, checks "
        "it against the stored test predictions and saves it with its metadata for the dashboard.",
    ]),
    P("Stages communicate only through files in the processed-data and output folders. This loose coupling "
      "means that any stage can be rerun on its own and that every intermediate result can be inspected. The "
      "dashboard is a fourth, presentation layer on top of the pipeline. It only reads the output files, so "
      "rerunning the pipeline refreshes it (Section 4.4)."),

    H2("Database / Data Design"),
    P("The pipeline does not use a database server; it stores each intermediate table as a CSV file. This "
      "keeps the project simple and allows any tool, including Excel, to open the results. The design "
      "nevertheless follows database principles: every table has a primary key, and joins are declared as "
      "one-to-one or many-to-one and checked by the code. Figure 4.2 shows the main tables and how they are "
      "linked, and Table 4.1 lists the files."),
    F(DIAGRAMS + "data_model.png", "Data design: main tables, primary keys (PK) and the joins between them.",
      15.5),
    T("Main datasets produced by the pipeline",
      ["File", "Rows", "Key", "Content"],
      [
          ["rwanda_sas_agricultural_clean.csv", "480", "district, year, season", "Yield, area and practices from SAS"],
          ["climate_daily_clean.csv", "164,370", "district, date", "Daily rain, Tmax, Tmin, Tavg in °C"],
          ["climate_seasonal_clean.csv", "870", "district, year, season", "Seasonal climate summaries 2011-2025"],
          ["rwanda_maize_climate_final.csv", "480", "district, year, season", "Master dataset: SAS + seasonal climate"],
          ["rwanda_maize_features_full.csv", "480", "district, year, season", "All cleaned columns, flags and features"],
          ["rwanda_maize_model_ready.csv", "480", "district, year, season", "Target and 13 model features"],
          ["sas_extraction_log.csv", "116", "year, season, variable", "One row per table read, with source and status"],
          ["sas_value_repairs.csv", "13", "year, season, variable, district", "Every repaired cell with its original values"],
          ["validation_checks.csv", "23", "check", "Result of each validation check"],
      ],
      widths=[3300, 950, 2200, 2900]),
    P("Several supporting files make the integration traceable. The extraction log records, for every table "
      "read, the source file and sheet, the number of districts matched, unmatched raw rows, missing values, "
      "repaired values and duplicates. The district name mapping lists every raw spelling found in the "
      "workbooks and the official name it was mapped to. The value-repair log lists each repaired cell with "
      "its original Yes and No values. A reader can therefore trace any value in the final dataset back to "
      "the exact table it came from."),
    P("The validation stage also exports the delivered dataset to a separate folder: the integrated dataset "
      "(480 rows), the model-ready columns, a data dictionary giving the meaning, unit, source, missing count "
      "and range of every column, coverage tables by variable, year, season and district, a comparison of "
      "the farmer and plot definitions by year, and copies of all logs. Delivered copies are rounded to two "
      "decimal places, while the processed folder keeps full precision for the models."),

    H3("User Interface Design"),
    P("The project has two interfaces for two kinds of users. The pipeline is intended for analysts and "
      "researchers, so it has a command-line interface. The dashboard is intended for government and "
      "agricultural officers and for farmers, so it is a web application opened in a browser."),
    P("**Command line.** The interface was designed to require as few commands as possible:"),
    CODE("python main.py                    # run every stage, raw data -> figures\n"
         "python main.py --start features   # rerun from a later stage\n"
         "python -m pytest                  # run the automatic tests\n"
         "python -m src.data.raw_manifest --write   # record new raw files"),
    P("While running, the pipeline prints the name of each stage, its main results and the time it took, so "
      "that the user can follow progress. The outputs serve two audiences: CSV tables for further analysis, "
      "and PNG figures sized for a thesis or a slide. A Jupyter notebook provides an interactive view of the "
      "exploratory analysis."),
    P("**Dashboard.** The dashboard design started from wireframes drawn for four user groups, each with one "
      "question: policy makers (where are yields rising or falling?), district officers (how is my district "
      "doing?), data teams (can I trust this table?) and researchers (how good are the estimates?). After "
      "discussion with the supervisor, the users were regrouped into two portals. The Farmers & Citizens "
      "portal is open to everyone and uses simple words, large buttons and a one-column layout that works "
      "on an inexpensive phone. The Government & Officers portal requires an account and contains the "
      "detailed analysis. A home page explains the platform and offers both entry points, and users can "
      "move between the portals."),
    P("Following Few's guidance [@few2006], each page answers one question with a few charts, and every "
      "colour keeps one meaning on every page: forest green for Season A, maize gold for Season B and grey "
      "for comparisons, while yield maps run from red (lower) through yellow to green (higher). Headings use "
      "the Fraunces typeface and text uses Nunito Sans, which cover every letter used in Kinyarwanda, English "
      "and French. The language can be switched on every page. The farmer pages, the predictor, the "
      "navigation and the home page are translated into all three languages. The government analysis pages "
      "are in English in this version."),

    H2("Implementation Details"),

    H3("Stage 0: verifying the raw data"),
    P("Because the raw data cannot be stored in the repository, the project stores their fingerprints instead. "
      "The manifest module computes the SHA-256 checksum of each file in chunks, so that large files do not "
      "fill the memory, and compares the result with the recorded manifest. The core of the check is:"),
    CODE("merged = expected.merge(current, on=\"file\", how=\"outer\", indicator=True)\n"
         "missing = merged.loc[merged[\"_merge\"] == \"left_only\", \"file\"].tolist()\n"
         "both = merged[merged[\"_merge\"] == \"both\"]\n"
         "changed = both.loc[both[\"sha256_expected\"] != both[\"sha256_found\"], \"file\"].tolist()\n"
         "problems = [f\"missing: {n}\" for n in missing] + [f\"changed: {n}\" for n in changed]\n"
         "assert not problems, \"Raw data differ from data/raw_manifest.csv ...\""),
    P("If a user holds a different version of a SAS workbook or a re-downloaded climate file, the pipeline "
      "stops before any result is produced and names the file. The manifest is updated only deliberately, "
      "with an explicit command, when new raw data are added."),

    H3("Stage 1: cleaning the survey workbooks"),
    P("This stage solves the hardest integration problem: the table holding each variable moves between "
      "years. For maize yield it is Table 13 in 2019, Table 14 in 2020, Table 17 in 2021 and 2022, Table 16 in "
      "2023 and 2024, Table 19 in 2025, and Appendices 9 and 10 in 2018. The location of every table was "
      "checked by hand once and recorded in one map per variable at the top of the module, so nothing is "
      "guessed at run time and adding a new year means adding one line:"),
    CODE("YIELD_TABLES = {\n"
         "    2019: {\"A\": \"Table 13\", \"B\": \"Table 14\"},\n"
         "    2020: {\"A\": \"Table 14\", \"B\": \"Table 15\"},\n"
         "    ...\n"
         "    2025: {\"A\": \"Table 19\", \"B\": \"Table 20\"},\n"
         "}"),
    P("Four table layouts were found, and the module has one reader for each: a table with one header row; a "
      "table with a merged group label above sub-columns such as \"Overall\"; a three-level header with "
      "\"Yes\" and \"No\" columns (2019 only); and a wide table with districts as columns (2018 yield and "
      "area). The readers locate header cells by their text rather than by fixed positions, so a table that "
      "has shifted by a row or a column is still read correctly, and a table that no longer matches is "
      "reported as failed instead of silently returning wrong numbers. District names, which appear in 43 "
      "different spellings, are matched to the 30 official names after removing extra spaces, footnote marks "
      "and case differences, and rows that are totals, provinces or notes are removed:"),
    CODE("def standardize_district(name):\n"
         "    \"\"\"Match a name to one of the 30 official districts, or return None.\"\"\"\n"
         "    low = name.lower()\n"
         "    low_no_footnote = re.sub(r\"[0-9*()]\", \"\", low).strip()  # \"Huye(1)\" -> \"huye\"\n"
         "    standard = DISTRICT_LOOKUP.get(low) or DISTRICT_LOOKUP.get(low_no_footnote)\n"
         "    NAME_PAIRS.append((name, standard))\n"
         "    return standard"),
    P("Values are converted to numbers by a function that removes thousands separators and treats \"-\", "
      "\"N/A\" and blank cells as missing rather than zero; treating them as zero would have created false "
      "zero yields. The 2019 practice tables required special care. They give a \"Yes\" and a \"No\" column "
      "that sum to 100, and in seven cases the \"Yes\" cell was \"-\" or blank. Inspection of the workbooks "
      "showed that six of these sit next to a \"No\" value of 100, meaning that no farmer used the practice "
      "(a genuine zero), and that the seventh equals 100 minus its \"No\" value. The module therefore repairs "
      "such cells from the \"No\" column, checks that Yes and No sum to about 100 in every other row, and "
      "records each repair, together with the original cells, in the value-repair log. Identical duplicate "
      "rows are dropped and counted, whereas conflicting duplicates stop the run. After extraction, the "
      "variables are merged on (district, year, season), and the code asserts that no key is duplicated. In "
      "total, 110 tables for 2018 to 2025 were read with status OK. The 2015 to 2017 workbooks report maize "
      "yield only by province or stratum; the pipeline checks that they are present and logs the reason for "
      "excluding each year."),

    H3("Stage 2: cleaning climate and assigning seasons"),
    P("The six climate files (two sources, three five-year periods) are stacked, identical duplicate days are "
      "removed and counted, and conflicting duplicates stop the run. ERA5-Land values are converted from "
      "Kelvin to degrees Celsius, and physically impossible values, such as negative rain or a minimum "
      "temperature above the maximum, are set to missing and counted. Each day is then assigned to its SAS "
      "season:"),
    CODE("daily.loc[month.isin([9, 10, 11, 12]), \"season\"] = \"A\"\n"
         "daily.loc[month.isin([1, 2]), \"season\"] = \"A\"\n"
         "daily.loc[month.isin([3, 4, 5, 6]), \"season\"] = \"B\"\n"
         "# Sep-Dec belongs to the next year's Season A\n"
         "daily[\"year\"] = year + month.isin([9, 10, 11, 12]).astype(int)"),
    P("For each district and season, the stage computes total rainfall, the number of rainy days (at least "
      "1 mm), the heaviest daily rainfall, mean maximum, minimum and average temperatures, and the longest dry "
      "spell. A season is kept only if every day is present and has a value: 181 or 182 days for Season A, "
      "depending on leap years, and 122 days for Season B. If a day were missing, the season's rainfall "
      "values would be left missing rather than computed from incomplete data. In practice, no day is "
      "missing; the only incomplete seasons are 2011 A and 2026 A, which lie outside the study period. The "
      "seasonal table is then joined to the SAS table with a declared one-to-one join, and the run stops if "
      "any SAS row fails to find a complete climate season."),

    H3("Stage 3: building features"),
    P("Nothing is imputed at this stage. Yields more than 2.5 standard deviations from their district's mean "
      "are flagged as outliers but retained, because they may be real. Two redundant climate columns are "
      "removed. Flags mark the 2018 irrigation table, whose unit is not stated, and the 2025 jump in inorganic "
      "fertilizer by plots. The new features are then built. Harvested area, which ranges from 113 to "
      "32,000 hectares, is replaced by its logarithm. Last year's yield is added, but only when the previous "
      "row really is the previous year:"),
    CODE("data = data.sort_values([\"district\", \"season\", \"year\"])\n"
         "data[\"yield_last_year\"] = data.groupby([\"district\", \"season\"])[TARGET].shift(1)\n"
         "previous_year = data.groupby([\"district\", \"season\"])[\"year\"].shift(1)\n"
         "data.loc[data[\"year\"] - previous_year != 1, \"yield_last_year\"] = np.nan"),
    P("Flowering-stage climate is computed from the daily data. Based on the SAS crop calendar, flowering is "
      "placed in December and January for Season A and in May for Season B. The stage ends with assertions: "
      "exactly 480 rows, no duplicated keys, and missing values only in last year's yield for 2018, for which "
      "no 2017 district yield exists."),

    H3("Stage 4: validating the dataset before modelling"),
    P("The validation stage is the gate between data integration and analysis. It reads the integrated and "
      "model-ready tables together with the logs, and runs 23 named checks, each recorded as PASS or FAIL "
      "with a short detail:"),
    CODE("def check(name, passed, detail=\"\"):\n"
         "    CHECKS.append({\"check\": name, \"result\": \"PASS\" if passed else \"FAIL\", \"detail\": detail})\n"
         "\n"
         "check(\"one row per district, year and season\",\n"
         "      not master.duplicated(KEYS).any() and len(master) == 480, f\"{len(master)} rows\")\n"
         "check(\"yield present for every row (never imputed)\", master[\"maize_yield_kg_ha\"].notna().all())\n"
         "...\n"
         "assert failed.empty, f\"{len(failed)} validation check(s) failed - fix the data before modelling\""),
    P("The checks cover the raw files (checksums unchanged), the extraction (all 110 tables read, unmatched "
      "labels only totals, regions or titles), the structure (one row per key, all 30 districts, all years "
      "and both seasons), the values (yield present and between 300 and 5,000 kg/ha, harvested area above "
      "zero, every percentage between 0 and 100, model practice variables complete, Yes/No repairs logged), "
      "the climate (no missing or duplicate days, every season of the correct length, every SAS row matched, "
      "minimum below maximum temperature), and the model-ready table (missing values only in last year's "
      "yield for 2018). The stage then writes the delivered dataset described in Section 4.3. If any check "
      "fails, no model is trained."),

    H3("Stages 5 to 7: training and evaluating the models on unseen years"),
    P("Each model is wrapped in a scikit-learn pipeline together with its tuning grid. Every pipeline starts "
      "with a median imputer; Ridge also includes a standard scaler, because its penalty depends on the scale "
      "of the features. Random Forest uses 300 trees and Gradient Boosting a subsample of 0.8, both with a "
      "fixed random seed of 42. The grids are deliberately small because there are only 300 to 360 training "
      "rows. Walk-forward validation folds are built from the years:"),
    CODE("def validation_folds(train):\n"
         "    folds = []\n"
         "    for year in [2021, 2022, 2023]:\n"
         "        train_index = np.where(train[\"year\"] < year)[0]\n"
         "        valid_index = np.where(train[\"year\"] == year)[0]\n"
         "        folds.append((train_index, valid_index))\n"
         "    return folds"),
    P("These folds are passed to scikit-learn's grid search, which selects the setting with the lowest "
      "validation RMSE, refits on all training years and predicts the test years. District identity is added "
      "as 30 indicator columns for sets E to G. For every model, permutation importance is computed on the "
      "test years with 30 repetitions, and the Ridge coefficients are saved."),
    P("The rolling check reuses the best settings and retrains the Random Forest for each test year from 2020 "
      "to 2025 on all earlier years, so nothing is re-tuned. The bootstrap stage draws 30 districts with "
      "replacement 2,000 times and recomputes the RMSE of two models on the rows of the drawn districts. "
      "Keeping whole districts together respects the fact that rows of the same district are related."),

    H3("Stage 8: testing on unseen districts"),
    P("The grouped test uses two nested levels of GroupKFold, both grouped by district. The outer level holds "
      "out six districts at a time; the inner level tunes the settings on the remaining 24 districts only. "
      "Because imputation and scaling are part of each pipeline, they are also fitted on the training "
      "districts only. The code asserts that no district appears on both sides of a split:"),
    CODE("for fold, (train_index, test_index) in enumerate(\n"
         "        GroupKFold(n_splits=5).split(data, groups=data[\"district\"]), start=1):\n"
         "    train, test = data.iloc[train_index], data.iloc[test_index]\n"
         "    assert not set(train[\"district\"]) & set(test[\"district\"]), \"District in both train and test\"\n"
         "    search = GridSearchCV(estimator, grid, scoring=\"neg_root_mean_squared_error\",\n"
         "        cv=GroupKFold(n_splits=5).split(train, groups=train[\"district\"]))"),
    P("The province baseline averages the training districts of the same province in the same year and "
      "season. Kigali City has only three districts, so a fold can hold all of them out; in that case the "
      "national average of the same year and season is used. The stage reports the pooled score over all 480 "
      "rows, the score of each fold and every individual prediction."),

    H3("Stage 9: panel regression"),
    P("The regression is written with the statsmodels formula interface. District and year-season effects are "
      "added as categorical terms, and standard errors are clustered by district:"),
    CODE("terms = variables + [\"C(district)\", \"C(year_season)\"]\n"
         "model = smf.ols(f\"{target} ~ \" + \" + \".join(terms), data).fit(\n"
         "    cov_type=\"cluster\", cov_kwds={\"groups\": data[\"district\"]})"),
    P("The same function is called for five versions: the main model, without the four outlier rows, without "
      "2025 (when the inorganic plot measure shifts), with the logarithm of yield, and with only one "
      "temperature variable. A joint test checks whether all climate variables together, and all practice "
      "variables together, are zero."),

    H3("Stage 10 and the pipeline runner"),
    P("The figures stage draws seven charts and maps with a consistent colour scheme: blue for Season A and "
      "for models without last year's yield, orange for Season B and for models with it, and grey for "
      "baselines. The district maps use the GADM boundaries. The runner lists the stages in order and runs "
      "them from a chosen starting point:"),
    CODE("STAGES = {\n"
         "    \"verify\": raw_manifest.main,      \"sas\": sas_cleaning.main,\n"
         "    \"climate\": climate_cleaning.main, \"features\": build_features.main,\n"
         "    \"validate\": validate_dataset.main, \"models\": train_models.main,\n"
         "    \"final\": final_model.main,        \"rolling\": rolling_check.main,\n"
         "    \"compare\": compare_models.main,\n"
         "    \"holdout\": district_holdout.main, \"panel\": panel_regression.main,\n"
         "    \"charts\": make_charts.main,\n"
         "}"),

    H3("Optional Stage 0a: climate extraction"),
    P("The climate extraction module records, as code, how the daily district climate files are produced. It "
      "loads the 30 district polygons, selects the CHIRPS and ERA5-Land collections and, for every day, "
      "computes the mean of each band over each district with Earth Engine's region reducer. The result is "
      "exported to Google Drive as one CSV file per source and period. Because the grids are coarse and some "
      "districts in Kigali are smaller than one ERA5-Land cell, the mean is computed at a fine scale of 1 km, "
      "which makes it an area-weighted average of the cells a district overlaps. A compare option measures "
      "the difference between a new export and the archived files."),

    H3("Saving the evaluated model"),
    P("Stage 5 trains and tests every model but, like many research scripts, it only saves the result "
      "tables, not the models. When the dashboard was built, no trained model existed on disk. Training a "
      "new model for the dashboard would have meant showing users a model whose accuracy had never been "
      "measured. Instead, a small step rebuilds the best model of Stage 5 (Ridge regression, feature set A, "
      "one model per season) with the same Stage 5 functions and the same training years, 2018 to 2023. "
      "Before saving, it checks that the rebuilt model gives the same predictions as Stage 5 for all 120 "
      "test rows:"),
    CODE("merged = test_rows.merge(saved[[\"district\", \"year\", \"season\", TEST_COLUMN]],\n"
         "                         on=[\"district\", \"year\", \"season\"], validate=\"one_to_one\")\n"
         "gap = (merged[\"predicted\"] - merged[TEST_COLUMN]).abs().max()\n"
         "assert len(merged) == len(saved) and gap <= TOLERANCE, \\\n"
         "    f\"Rebuilt model differs from Stage 5 by {gap:.2f} kg/ha; rerun Stage 5 first\""),
    P("The model is saved with its metadata: the 13 inputs in training order, the training and test years, "
      "the Stage 5 test metrics, the range of every input in the 2019 to 2025 data, and the model's errors on "
      "the test rows, from which its error range is taken. A short fingerprint of the coefficients serves as "
      "the model version. Because the file is small (5 KB), it is kept in the repository, so the dashboard "
      "works on a new computer without retraining."),

    H3("The decision-support dashboard"),
    P("The dashboard, named Rwanda Maize Intelligence, is a Streamlit application [@streamlit] of about "
      "4,900 lines of Python, organised in layers (Figure 4.3). A settings module holds the paths, which can "
      "be changed with environment variables. Services load the data and the model and do all computation: "
      "data loading with caching, model inference, analytics, reports and sign-in. Components hold the "
      "colours, chart builders and shared controls. Each page is one module in the views folder. Pages never "
      "compute results themselves; they call the services and draw the answer."),
    F(DIAGRAMS + "dashboard_architecture.png", "Layers and portals of the dashboard. It reads only the files "
      "written by the pipeline (grey) and the saved evaluated model (orange).", 15.5),
    P("**The predictor.** The model's 13 inputs are exactly the features of Table 3.5. The district is not "
      "one of them: it fills every input with the district's latest survey values and its usual weather, and "
      "it is used for the comparisons. The user changes what they want to test, using plain labels such as "
      "\"maize fields in the district given mineral fertilizer\". For the weather, the user can choose "
      "drier, usual or wetter, which takes the district's own 20th, 50th or 80th percentile season, or enter "
      "every value. When the user presses Estimate, the inputs are checked. Impossible values, such as a "
      "share above 100 percent or more rainy days than days in the season, are refused. Values outside the "
      "range seen in 2019 to 2025 are accepted but flagged as extrapolation. The estimate then comes from the "
      "saved pipeline: imputer, scaler and Ridge, as in training."),
    P("No confidence percentage is shown, because a Ridge model does not produce one. Instead, the result "
      "shows the model's real errors on the test seasons: in 8 of every 10 test rows, the actual yield "
      "differed from the estimate by between the 10th and 90th percentile of those errors. The explanation "
      "is exact because the model is linear on standardised inputs. With βⱼ the coefficient, xⱼ the input, "
      "and μⱼ and σⱼ its training mean and standard deviation:"),
    EQ("ŷ = b + Σⱼ βⱼ (xⱼ − μⱼ) / σⱼ"),
    P("Here b is the estimate for an average training season, and each term of the sum is the contribution "
      "of one input. For a linear model these contributions are its SHAP values [@lundberg2017]. A test "
      "checks that they add up to the estimate. Each prediction is kept in the user's session and can be "
      "downloaded as CSV, Excel or a PDF report; nothing is stored on a server."),
    P("**Analysis pages.** The officer pages compute every number from the integrated dataset when they "
      "open, for the period, seasons and districts the user selects. Relationships between climate or "
      "practices and yield are shown in two ways, across all district-seasons and within districts, and "
      "always as associations. The risk page gives each district five flags, each a simple rule on its own "
      "record (Table 4.2), and a category that counts them: Low (0 or 1 flag), Moderate (2) or High (3 or "
      "more). The rules are shown on the page, and the categories are presented as indicators for further "
      "investigation, not as confirmed risks."),
    T("Rules for the district risk flags",
      ["Flag", "Rule (on the district's 2018-2025 record)"],
      [
          ["Low yield", "Average yield of both seasons in the lowest third of the 30 districts"],
          ["Declining", "Yield trend below -20 kg/ha per year (average of the Season A and B trends)"],
          ["Highly variable", "Coefficient of variation of yield in the highest third of the 30 districts"],
          ["Low yield in dry seasons", "Yield below its own median in more than half of its driest seasons"],
          ["Little irrigation", "Share of farmers irrigating in the lowest third of the 30 districts"],
      ],
      widths=[2600, 6750]),
    P("**Access, languages and reports.** Officer accounts are created with a command and stored as salted "
      "PBKDF2 hashes in a settings file that is not part of the repository. After five wrong passwords, "
      "sign-in pauses for 30 seconds. The government pages are only registered after sign-in, so their links "
      "do not open for anyone else. All text goes through a small translation module with English, "
      "Kinyarwanda and French versions; a missing translation falls back to English. Six PDF reports "
      "(national, district, climate, farming practices, district comparison and prediction) contain the "
      "filters, key indicators, charts, an interpretation, the data sources, method notes and the date."),

    H3("Challenges encountered during development"),
    B([
        "**Changing survey layouts.** The tables moved every year and used four layouts. The solution was to "
        "record each table's location once in the code, to write one reader per layout that finds headers by "
        "their text, and to log every table read with its match statistics.",
        "**Inconsistent district names.** Names appeared in 43 spellings, in capitals, with footnote marks such "
        "as \"Huye(1)\", or mixed with province totals. A single standardisation function, a list of rows to "
        "ignore and a saved mapping file solved this and made it verifiable.",
        "**Values that looked missing.** Seven 2019 practice values first appeared to be missing and were "
        "initially filled with a district average. Returning to the workbooks showed that they were genuine "
        "zeros or could be computed from the \"No\" column; they are now repaired from the source and logged, "
        "and the averaging was removed.",
        "**Changes in survey definitions.** Fertilizer is reported by farmers from 2019 and by plots in every "
        "year, and the farmer measure jumps in 2023. Plot-based fertilizer replaced the farmer measure, the "
        "definitions are compared year by year, and the panel regression is re-estimated without 2025, when "
        "the inorganic plot measure jumps.",
        "**Missing district data for 2015 to 2017.** These workbooks report maize yield only by province or "
        "stratum. The study period was therefore set to 2018 to 2025, and the reason is logged.",
        "**Units and labels.** ERA5-Land temperatures were stored in Kelvin under column names ending in "
        "\"_c\". The values (around 297) revealed the problem during exploration, and the conversion is now "
        "explicit in the code.",
        "**Models losing to a simple average.** The first models did not know which district a row belonged "
        "to and lost to the district average. Adding district indicators fixed this, and the change is "
        "reported as a post-hoc decision; the unseen-district test does not use them.",
        "**Long run time.** Tuning 21 model configurations takes about 9 minutes. The runner's start option "
        "allows later stages to be rerun without repeating the model stage.",
        "**No saved model.** The dashboard needed a trained model, but Stage 5 had saved none. The evaluated "
        "model was rebuilt with the Stage 5 code and checked against its test predictions instead of training "
        "a new one (Section 4.4).",
        "**Problems that tests did not see.** The automatic tests confirmed that every page opened, but "
        "screenshots taken in a headless browser showed text overlapping: icon names printed over button "
        "labels, chart titles on top of legends, and numbers broken in the middle. These were fixed and "
        "checked again on screenshots at laptop and phone width.",
        "**Filters that leave too little data.** Selecting a single year left nothing to compare within "
        "districts and crashed two pages. The analysis functions now return an empty result with a message, "
        "and tests open every analysis page with the narrowest filters.",
    ]),
]
