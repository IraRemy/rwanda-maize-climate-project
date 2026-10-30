"""Chapter 1 (Introduction) and Chapter 2 (Literature review). See build_thesis.py for the markup."""

from .blocks import H1, H2, H3, H4, P, B, T

CH1 = [
    H1("INTRODUCTION"),

    H2("Overview and Background"),
    P("Agriculture is central to Rwanda's economy. It employs most of the working population, supplies "
      "most of the food consumed in the country and remains a priority sector in national development "
      "planning [@minagri_psta]. Among the crops promoted by the government, maize has a special place. It "
      "is a priority crop of the Crop Intensification Program (CIP), it is grown in all 30 districts, and it "
      "serves both as a staple food and as a source of cash income for smallholder farmers [@nisr_sas2025]. "
      "In the 2023 agricultural year, for example, maize was cultivated on about 227,000 hectares in Season A "
      "alone, with an average yield of about 1.7 tonnes per hectare [@nisr_sas2023]."),
    P("Maize yields in Rwanda vary considerably between districts and between seasons. The country has two "
      "main cropping seasons: Season A, from September to February, and Season B, from March to June. Yield "
      "in a given district and season depends on the weather, on soils and altitude, and on farming "
      "practices such as the use of improved seed, organic and inorganic fertilizer and irrigation. Climate "
      "research has shown that rainfall and temperature during the growing season, and around flowering in "
      "particular, strongly affect maize yields in sub-Saharan Africa [@schlenker2010; @lobell2011; "
      "@cairns2013]. Reliable estimates of district yield are therefore valuable for food-security "
      "planning, for the distribution of inputs and for the evaluation of agricultural policy."),
    P("At the same time, the open data relevant to this question have grown rapidly. The National Institute "
      "of Statistics of Rwanda (NISR) publishes the Seasonal Agricultural Survey (SAS) every year, with "
      "district-level tables of maize yield, harvested area and the use of farming inputs [@nisr_sas2025]. "
      "Satellite-based rainfall estimates, such as the Climate Hazards Group InfraRed Precipitation with "
      "Station data (CHIRPS) [@funk2015], and reanalysis temperature data, such as ERA5-Land [@munoz2021], "
      "are freely available for every day and for the whole country. Cloud platforms such as Google Earth "
      "Engine make it possible to summarise these grids over administrative boundaries [@gorelick2017]."),
    P("Machine learning (ML) has become a widely used tool for crop yield estimation. A systematic review "
      "of 50 studies found that ML models are commonly used to predict yields from weather, soil and "
      "management data [@vanklompenburg2020], and tree-based methods such as Random Forest often outperform "
      "traditional regression [@jeong2016]. However, an ML estimate can be no better than the data it is "
      "built on. Before a single model can be trained, survey tables and climate grids must be located, "
      "cleaned, converted to common units, matched to the same districts and seasons, and joined into one "
      "table. In many studies this preparation is carried out by hand, often in spreadsheets, and is not "
      "described in enough detail to be repeated [@paudel2021]. As a result, the findings are difficult to "
      "verify, update or extend."),
    P("This thesis addresses that gap. It presents the implementation of a reproducible data integration "
      "pipeline that turns the NISR SAS workbooks, daily CHIRPS rainfall and daily ERA5-Land temperature "
      "into one validated, analysis-ready dataset covering Rwanda's 30 districts. The dataset is then used "
      "to train and evaluate machine-learning models of district maize yield, both for future seasons and "
      "for districts the models have never seen, and to measure how climate and farming practices are "
      "associated with yield. In the last part of the project, the validated data and the best evaluated "
      "model are put to use in a decision-support dashboard, so that government and agricultural officers, "
      "and farmers themselves, can explore the results and estimate the yield of a coming season. The work "
      "lies at the intersection of data engineering, applied machine learning and agricultural statistics."),

    H2("Problem statement"),
    P("District maize yield data and climate data for Rwanda exist, but they are not ready to be used "
      "together. The SAS results are published as yearly Excel workbooks whose table numbers, layouts and "
      "district spellings change from one year to the next. The maize yield table is Table 13 in one year, "
      "Table 19 in another and an appendix in 2018. Some values are written as text, such as \"-\" or "
      "\"N/A\", and some tables report the same practice both as a percentage of farmers and as a "
      "percentage of plots, with definitions that change over time. The climate data, by contrast, arrive "
      "as daily grids or daily district averages in different units; ERA5-Land temperature, for example, is "
      "delivered in Kelvin. Combining these sources by hand is slow and error-prone, and the result cannot "
      "be checked or repeated by anyone else."),
    P("Consequently, a simple but important question is difficult to answer: **given the public data that "
      "exist, how well can district maize yield in Rwanda be estimated with machine learning, and which "
      "climate factors and farming practices are associated with it?** Without a reproducible and validated "
      "way of building the dataset, any answer to this question cannot be verified, updated when NISR "
      "publishes a new survey, or reused by other researchers."),
    P("The scope of the project is limited to maize, to the 30 districts of Rwanda, to the two main seasons "
      "(A and B) and to the years 2018 to 2025, for which district-level maize tables are available in the "
      "SAS. Climate is described by daily rainfall and daily maximum and minimum temperature averaged over "
      "each district. The project does not collect new field data. Its outcomes are a tested pipeline, a "
      "validated integrated dataset, a transparent evaluation of what models built on that dataset can and "
      "cannot achieve, and a working prototype dashboard that delivers these results to users. The dashboard "
      "is a student prototype that runs on a laptop; it is not an operational government service, and it has "
      "not yet been evaluated with farmers or officers."),

    H2("Motivation"),
    P("**Aim:** to implement a reproducible pipeline that integrates agricultural survey and climate data "
      "for Rwanda, and to use it for machine-learning-based estimation of district maize yield."),

    H3("Aims and Objective"),
    P("The aim is broken down into six objectives. Each objective corresponds to a chapter or deliverable "
      "and is revisited in Chapter 6."),
    B([
        "**Objective 1:** To review the literature on crop yield estimation with machine learning, climate "
        "data sources and reproducible data pipelines, and to identify the gap this project fills "
        "(Chapter 2).",
        "**Objective 2:** To design and implement a data integration pipeline that combines the NISR "
        "Seasonal Agricultural Survey, CHIRPS rainfall and ERA5-Land temperature into one table with one row "
        "per district, year and season, and that validates the result before any model is trained "
        "(Chapters 3 and 4).",
        "**Objective 3:** To make the pipeline reproducible, so that anyone with the raw files obtains the "
        "same dataset and results, through a single command, recorded checksums, pinned package versions, "
        "fixed random seeds, transformation logs and automatic tests (Chapter 4).",
        "**Objective 4:** To train machine-learning models (Ridge regression, Random Forest and Gradient "
        "Boosting) on the integrated data and evaluate them against simple baselines on unseen years and "
        "unseen districts (Chapter 5).",
        "**Objective 5:** To interpret the results, measure the association of climate and farming practices "
        "with yield, and recommend future work (Chapters 5 and 6).",
        "**Objective 6:** To design and implement a decision-support dashboard that uses the validated data and "
        "the evaluated model, with separate views for government and agricultural officers and for farmers, "
        "and that shows every estimate with its uncertainty (Chapters 4 and 5).",
    ]),

    H3("Research Questions / Hypotheses"),
    P("The project answers four research questions:"),
    B([
        "**RQ1:** Can the public SAS, CHIRPS and ERA5-Land data be integrated into a complete, validated "
        "district-season dataset by a pipeline that reproduces the same result on every run?",
        "**RQ2:** How accurately can machine-learning models estimate district maize yield for years and for "
        "districts they have not seen, and do they outperform simple baselines such as \"same as last "
        "year\"?",
        "**RQ3:** How much do seasonal climate variables add to the estimate, compared with farming practices "
        "and knowledge of the district?",
        "**RQ4:** Within districts, which climate variables and farming practices are associated with higher "
        "or lower maize yield?",
    ]),
    P("For RQ2 and RQ3, the working hypothesis was that models using climate and practice variables would "
      "outperform all baselines, and that climate variables would improve accuracy. As Chapter 5 shows, the "
      "evidence supports these hypotheses only in part, which is itself an important finding."),

    H2("Contributions / Significance of the Study"),
    P("The study makes the following contributions:"),
    B([
        "**A reusable, tested and validated pipeline.** The code turns eight years of differently formatted "
        "SAS workbooks and 164,370 district-days of climate records into one dataset of 480 district-seasons "
        "with a single command. A dedicated validation stage runs 23 named checks before any model is "
        "trained. When NISR publishes a new survey, the dataset can be extended by recording the new table "
        "locations instead of repeating the work by hand.",
        "**Reproducibility and traceability by design.** Every raw file is recorded with a SHA-256 checksum "
        "and verified before each run, every table read and every repaired value is logged, the climate "
        "extraction is written as code, and a complete rerun reproduces the result tables.",
        "**A transparent benchmark for yield estimation in Rwanda.** The models are tested on future years "
        "and on held-out districts, compared with simple baselines, and checked with a rolling evaluation "
        "over six years and a bootstrap test. This gives a realistic picture of what district-level public "
        "data can achieve.",
        "**Evidence for policy discussion.** The panel regression shows how, within districts, inorganic "
        "fertilizer use and flowering-stage temperature are associated with maize yield, and the integrated "
        "data expose an unexplained national rise in Season A yields in 2024.",
        "**A dashboard that puts the results to work.** Rwanda Maize Intelligence offers an open portal for "
        "farmers in Kinyarwanda, English and French and a signed-in portal for officers. Its predictor uses "
        "the saved model, which is checked against the evaluated test predictions, and it never shows an "
        "estimate without the model's measured error range and an explanation.",
    ]),
    P("The work benefits several groups. Students and researchers obtain a documented starting point for "
      "agricultural data science in Rwanda. Analysts at institutions such as NISR or the Ministry of "
      "Agriculture and Animal Resources (MINAGRI) can see how survey tables can be processed automatically "
      "and checked. More broadly, the project shows how software-engineering practices, such as testing, "
      "validation and version control, can be applied to a data analysis problem."),

    H2("Structure of the Thesis"),
    P("The remainder of this thesis is organised as follows. Chapter 2 reviews the background on maize and "
      "climate in Rwanda, data integration, reproducible research and machine learning for yield "
      "estimation, and compares five closely related studies. Chapter 3 presents the methodology, based on "
      "the CRISP-DM process, together with the requirements, data sources, experimental design, tools and "
      "evaluation plan. Chapter 4 describes the design and implementation of the pipeline stage by stage, "
      "and then of the dashboard. Chapter 5 presents the testing and validation strategy and the results of "
      "the pipeline, the models, the panel regression and the dashboard, and discusses them in the light of "
      "the research questions and the literature. Chapter 6 concludes the thesis, revisits each objective "
      "and recommends the work planned for the remaining months of my studies and beyond."),
]


CH2 = [
    H1("LITERATURE REVIEW / RELATED WORK"),

    H2("Introduction"),
    P("This chapter situates the project within existing knowledge. Section 2.2 explains the concepts on "
      "which the project builds: the relationship between climate and maize yield, data integration and "
      "data quality, reproducible computational research, the machine-learning methods used, and the "
      "evaluation of models on data that are ordered in time and grouped by place, and the design of "
      "decision-support dashboards that explain their estimates. Section 2.3 reviews five "
      "studies that address similar problems, compares them and identifies the research gap. Section 2.4 "
      "summarises the lessons that shaped the design of this project."),

    H2("Theoretical / Conceptual Background"),

    H3("Maize, climate and farming practices in Rwanda"),
    P("Rwanda is a small, hilly country, with altitudes ranging from about 900 m in the east to more than "
      "4,000 m in the volcanic north-west. This produces marked differences in temperature and rainfall "
      "between districts. The eastern districts, such as Nyagatare, Kirehe and Bugesera, are warmer and "
      "drier, whereas the northern and western highlands are cool and wet. Maize is grown in both main "
      "seasons. Season A (September to February) generally gives higher yields than Season B (March to "
      "June), and the SAS reports the two separately [@nisr_sas2025]."),
    P("Global studies show that crop yields respond both to average climate and to extremes. Lobell et al. "
      "found that warming trends since 1980 have reduced global maize production [@lobell2011], and "
      "Schlenker and Lobell estimated robust negative effects of climate change on African maize "
      "[@schlenker2010]. Maize is particularly sensitive to heat and drought around flowering, when "
      "pollination and kernel set take place [@cairns2013]. For this reason, the project builds climate "
      "features both for the whole season and for the flowering stage. Farming practices matter as well. "
      "Rwanda's agricultural policy has promoted inorganic fertilizer, improved seed and irrigation for more "
      "than a decade [@minagri_psta], and the SAS reports the share of farmers or plots using each of them."),

    H3("Data integration and data quality"),
    P("Data integration is the process of combining data from different sources into a unified view "
      "[@doan2012]. It involves three recurring problems. Schema matching decides which column in one source "
      "corresponds to which column in another. Entity resolution decides when two records refer to the same "
      "real-world object, for example \"NYAGATARE\" and \"Nyagatare\". Data cleaning detects and corrects "
      "errors, missing values and inconsistent units [@rahm2000]. Rahm and Do distinguish single-source "
      "problems, such as misspellings or numbers stored as text, from multi-source problems, such as "
      "different naming conventions, different definitions or different time steps. Both kinds occur in "
      "this project."),
    P("A useful target structure for integrated data is the \"tidy\" format, in which each variable is a "
      "column, each observation is a row and each type of observational unit is a table [@wickham2014]. In "
      "this project the observational unit is the district-season, identified by the key (district, year, "
      "season). Every source is reshaped to this key before it is joined, which makes the joins simple to "
      "verify: each must be one-to-one, and no key may be duplicated or missing. A related principle is that "
      "a missing value must never be silently replaced by zero, because a recorded zero and an unrecorded "
      "value mean different things."),

    H3("Reproducible computational research"),
    P("A result is reproducible when another person, given the same data and code, obtains the same result "
      "[@peng2011]. Peng argued that reproducibility is the minimum standard for computational science, "
      "because full replication with new data is often too costly. Sandve et al. proposed ten simple rules "
      "for reproducible research [@sandve2013], including keeping track of how every result was produced, "
      "avoiding manual data manipulation, recording the versions of all external programs, using version "
      "control and recording random seeds. The FAIR principles add that data should be findable, "
      "accessible, interoperable and reusable [@wilkinson2016]."),
    P("These rules translate directly into design choices. Every step from the raw files to the figures is "
      "code, run in a fixed order by one command. The exact raw files are recorded with checksums, so that a "
      "user can confirm they hold the same inputs. Package versions are pinned, random seeds are fixed, every "
      "transformation is logged, and automatic tests and a validation stage check the data. Literate tools "
      "such as Jupyter notebooks [@kluyver2016] are used for exploration, but the pipeline itself consists "
      "of plain scripts, so that it can run without manual steps."),

    H3("Machine-learning methods for yield estimation"),
    P("Yield estimation is a supervised regression problem: given a vector of features x describing a "
      "district-season, predict the yield y in kilograms per hectare. This project uses three model "
      "families of increasing flexibility."),
    P("**Ridge regression** is linear regression with a penalty on the size of the coefficients "
      "[@hoerl1970]. The penalty, controlled by a parameter alpha, shrinks the coefficients towards zero, "
      "which stabilises the model when features are correlated, as climate variables often are. Ridge "
      "models are fast, easy to interpret and able to follow linear trends."),
    P("**Random Forest** builds many decision trees on bootstrap samples of the data and averages their "
      "predictions [@breiman2001]. Each split considers only a random subset of features, which makes the "
      "trees differ from one another and reduces variance. Random forests capture non-linear effects and "
      "interactions without the analyst having to specify them, and they are among the most frequently "
      "used methods in yield prediction [@jeong2016; @vanklompenburg2020]."),
    P("**Gradient Boosting** builds trees sequentially, with each new tree fitting the errors of the current "
      "model [@friedman2001]. With a small learning rate and shallow trees it is often the most accurate "
      "method on small tabular datasets, but it is also more prone to overfitting when data are scarce "
      "[@hastie2009]. In the US Corn Belt, boosted trees and their ensembles were among the most accurate "
      "maize yield models, especially when combined with crop-model outputs [@shahhosseini2021]."),
    P("To understand which features a model relies on, the project uses permutation importance: the values "
      "of one feature are shuffled in the test data and the resulting increase in error is measured "
      "[@breiman2001; @fisher2019]. A large increase indicates that the model depends on that feature. The "
      "method works with any model and is easy to explain to non-specialists."),

    H3("Evaluating models on data ordered in time and grouped by place"),
    P("The usual way to evaluate a model is random cross-validation, in which rows are assigned at random to "
      "training and test sets. For data that are ordered in time and grouped by location, this is "
      "misleading. A random split could place Bugesera 2023 in the training set and Bugesera 2024 in the "
      "test set. Because yields are persistent, the model would already have seen almost the same "
      "information it is asked to predict, and its score would be over-optimistic [@roberts2017; "
      "@kaufman2012]. Bergmeir and Benítez discuss when cross-validation is valid for time series and "
      "recommend schemes that respect the time order [@bergmeir2012]."),
    P("Two evaluation designs follow from this. To estimate future seasons, the model is trained on past "
      "years and tested on later years, and tuned with walk-forward validation, in which each validation "
      "year is predicted from earlier years only. To estimate places without data, whole locations are held "
      "out together, a design known as grouped or blocked cross-validation [@roberts2017]. In both designs, "
      "every data-dependent step, including imputation, scaling and tuning, must be fitted on the training "
      "part only; otherwise information leaks from the test data into the model [@kaufman2012]. A model is "
      "also only useful if it beats simple rules. Forecasting practice recommends naive benchmarks such as "
      "\"the next value equals the last value\" [@hyndman2021], and this project uses several such "
      "baselines. Finally, because the test sets are small, differences between models are tested with the "
      "bootstrap [@efron1993], resampling whole districts to respect the grouping."),

    H3("Panel data and fixed effects"),
    P("The integrated dataset is a panel: the same 30 districts are observed over many seasons. Panel "
      "regression with fixed effects estimates how yield changes when a variable changes within the same "
      "district, after removing everything that is constant for that district, such as soil or altitude "
      "[@wooldridge2010]. Adding year-season effects also removes shocks that affect the whole country in a "
      "given season, such as a national price change or a change in survey method. Because observations of "
      "the same district are not independent, standard errors are clustered by district [@cameron2015]. The "
      "coefficients of such a model are associations, not proof of cause and effect, but they are far more "
      "credible than a simple correlation across districts."),

    H3("Decision-support dashboards and explained estimates"),
    P("A model only helps decisions if people can use and trust its results. Rose et al. reviewed why many "
      "decision-support tools for agriculture are built but little used, and found that tools succeed when "
      "they fit the user's own questions and way of working, are easy to use, show where their information "
      "comes from and admit their limits [@rose2016]. Different users need different views: a ministry "
      "planner asks where yields are rising or falling, while a farmer asks what to expect from one field."),
    P("Few describes a dashboard as the most important information needed to reach a goal, arranged on one "
      "screen so it can be understood at a glance [@few2006]. His design rules, such as showing few charts, "
      "removing decoration, keeping one meaning per colour and always giving context for a number, guided "
      "the design of the dashboard in this project. Python libraries such as Streamlit [@streamlit] and "
      "Plotly [@plotly] make it possible for a data scientist to build such an interactive application "
      "directly on top of the analysis code."),
    P("Users also need to know why a model gives a particular estimate. SHAP values split a prediction into "
      "the contribution of each input [@lundberg2017]. For a linear model such as Ridge regression with "
      "standardised inputs, these contributions can be computed exactly: each one is the coefficient times "
      "the input's distance from its training average. This is the explanation shown by the dashboard. Such "
      "explanations describe how the model behaves; they do not prove that an input causes higher yield."),

    H2("Review of Related Work / Existing Solutions"),
    P("Five studies were selected because they address the same combination of problems as this project: "
      "machine-learning yield estimation, the use of climate data, a focus on Africa or Rwanda, and "
      "attention to data pipelines and evaluation. Each is summarised below and compared in Table 2.1."),
    P("**van Klompenburg, Kassahun and Catal (2020)** carried out a systematic literature review of crop "
      "yield prediction with machine learning [@vanklompenburg2020]. From 567 studies found in six databases, "
      "they selected 50 for detailed analysis and extracted the algorithms and features used. Temperature, "
      "rainfall and soil type were the most common features, and artificial neural networks, linear "
      "regression and Random Forest were among the most common algorithms. The review is valuable as a map "
      "of the field. It also shows, however, that studies differ widely in their data and evaluation, and "
      "that the data preparation behind the models is rarely described in a way that can be repeated."),
    P("**Jeong et al. (2016)** evaluated Random Forest for predicting wheat, maize and potato yields at "
      "global and regional scales from climate and biophysical variables, and compared it with multiple "
      "linear regression [@jeong2016]. Random Forest outperformed linear regression in every case, with "
      "errors of 6 to 14 percent of the mean yield, against 14 to 49 percent for the linear models. The study "
      "is often cited as evidence that tree ensembles suit yield data. Its data, however, were largely "
      "simulated or experimental and were split at random, so it does not show how well a model predicts a "
      "future season it has not seen."),
    P("**Paudel et al. (2021)** addressed machine learning for large-scale crop yield forecasting in Europe "
      "[@paudel2021]. They observed that most ML studies are case studies whose data and methods do not "
      "transfer to other crops and regions, and that the operational MARS Crop Yield Forecasting System of "
      "the European Commission did not use ML. They designed a generic, modular and reusable workflow, with "
      "agro-climatic indicators as features and a strict evaluation on future years, and proposed it as a "
      "baseline for others to improve. This is the study closest in spirit to the present project, although "
      "its context, European regions with long and harmonised statistics, differs greatly from Rwanda's "
      "yearly survey workbooks."),
    P("**Muthoni et al. (2021)** used a spatially explicit Random Forest to model maize grain yields from 13 "
      "years of multi-location on-farm trials in four southern African countries [@muthoni2021]. Combining "
      "field data with gridded biophysical and socio-economic variables, the model reached an out-of-bag R² "
      "of 0.63 and a root mean squared error of 1.2 t/ha. Altitude, precipitation, temperature and soil "
      "properties were the most important variables, and conservation agriculture gave yield gains of up to "
      "1 t/ha in drought seasons. The study shows that ML works on African maize data, but it relies on trial "
      "plots rather than official district statistics, and its out-of-bag evaluation is not a test on future "
      "seasons or new locations."),
    P("**Fankhauser et al. (2025)** produced high-resolution time series of seasonal maize area and yield for "
      "Rwanda over 2019 to 2023 [@fankhauser2025; @fankhauser2024]. Using gradient boosted trees on Google "
      "Earth Engine with satellite imagery, land-surface temperature and rainfall, together with tens of "
      "thousands of field labels and yield measurements, they mapped maize at 10 m resolution and estimated "
      "yields with an error of about 700 kg/ha. Their related analysis across about 15,000 villages revealed "
      "large disparities in progress towards doubling yields. This is the most advanced Rwanda-specific work. "
      "It depends, however, on large field campaigns and satellite processing that most analysts cannot "
      "reproduce, and it does not use the official SAS district statistics."),

    T("Comparison of related studies and this project",
      ["Study", "Approach used", "Strengths", "Weaknesses / gap"],
      [
          ["van Klompenburg et al. 2020 [@vanklompenburg2020]", "Systematic review of 50 ML yield studies",
           "Broad map of algorithms and features", "Data preparation rarely reproducible; no Rwanda focus"],
          ["Jeong et al. 2016 [@jeong2016]", "Random Forest vs linear regression, global and regional",
           "Clear evidence that RF beats linear models", "Random split; no test on future seasons"],
          ["Paudel et al. 2021 [@paudel2021]", "Modular ML workflow for regional forecasting in Europe",
           "Reusable workflow; strict time-based evaluation", "Built for harmonised European statistics"],
          ["Muthoni et al. 2021 [@muthoni2021]", "Spatial Random Forest on on-farm maize trials, southern Africa",
           "African maize; climate and soil drivers", "Trial plots, not official statistics; out-of-bag only"],
          ["Fankhauser et al. 2025 [@fankhauser2025]", "Gradient boosting on satellite data in Google Earth Engine, Rwanda",
           "10 m maps; Rwanda-specific", "Needs large field campaigns; SAS statistics not used"],
          ["This project", "Reproducible, validated pipeline (SAS, CHIRPS, ERA5-Land) + Ridge, RF, GB + panel "
                           "regression + dashboard",
           "One-command rebuild; checksums; 23 validation checks; unseen years and districts; bootstrap; "
           "results usable by officers and farmers",
           "District level only; 480 rows; dashboard not yet tested with users"],
      ],
      widths=[2300, 2450, 2300, 2300]),

    H3("Critical Analysis and Research Gap"),
    P("Three patterns emerge from the review. First, most studies focus on the model and treat the dataset as "
      "given. The review by van Klompenburg et al. found that features and algorithms are well reported, but "
      "the way the data were assembled usually is not [@vanklompenburg2020]. Paudel et al. make the same "
      "point and respond with a reusable workflow [@paudel2021]. Without such a workflow, a study cannot be "
      "updated when new data arrive, and its results cannot be checked."),
    P("Second, evaluation practice varies. Random splits and out-of-bag scores, as used by Jeong et al. and "
      "Muthoni et al., measure how well a model fits a set of observations, not how well it estimates a "
      "future season or a new location [@jeong2016; @muthoni2021]. Few studies compare their models with "
      "naive baselines, even though persistence is often hard to beat for yields [@hyndman2021]."),
    P("Third, the Rwanda-specific work relies on satellite imagery and large field campaigns "
      "[@fankhauser2025]. These are powerful but expensive, and they do not use the official SAS district "
      "statistics that the government publishes every year. No study was found that builds an open, "
      "reproducible and validated pipeline from the SAS workbooks and public climate data to a tested yield "
      "model for Rwanda's districts."),
    P("Finally, none of the reviewed studies delivers its estimates in a form that officers or farmers could "
      "use directly, with the uncertainty of each estimate shown. This project fills that gap. Its "
      "contribution is not a new algorithm but a complete, reproducible path from official public data to a "
      "rigorously evaluated estimate, which also reports what the data cannot explain, and a dashboard that "
      "makes the result usable."),

    H4("Conceptual and Lexical Analysis"),
    P("The main terms used in this thesis are defined as follows."),
    B([
        "**Data integration pipeline:** an ordered sequence of automated steps that reads data from several "
        "sources, cleans them, aligns them on common keys and joins them into one dataset.",
        "**Reproducibility:** the property that rerunning the same code on the same data gives the same "
        "results [@peng2011]. In this project it is checked by comparing a full rerun with the stored results.",
        "**Validation stage:** a pipeline step that checks the integrated dataset against named rules and "
        "stops the run before modelling if any rule fails.",
        "**Checksum (SHA-256):** a short fingerprint computed from the exact contents of a file; any change to "
        "the file produces a different fingerprint.",
        "**District-season:** the unit of analysis, one of the 30 districts in one season (A or B) of one year.",
        "**Baseline:** a simple rule, such as \"same as last year\", that a model must beat to be useful.",
        "**Temporal (out-of-time) test:** an evaluation in which the model is trained on earlier years and "
        "tested on later years it has never seen.",
        "**Grouped (unseen-district) test:** an evaluation in which all rows of some districts are held out, "
        "so the model is tested on districts it has never seen.",
        "**Fixed effects:** indicator variables that remove everything constant within a group (here a "
        "district or a year-season) from a regression.",
        "**Yield:** maize grain production divided by harvested area, in kilograms per hectare (kg/ha).",
    ]),

    H2("Summary"),
    P("The literature confirms that machine learning, and tree ensembles in particular, can estimate crop "
      "yields from climate and management data. It also shows that the data behind these models are rarely "
      "assembled in a reproducible way, that many evaluations do not test on future seasons, on new "
      "locations or against simple baselines, and that existing Rwandan work depends on costly satellite and "
      "field campaigns. These lessons shaped the design of this project: the pipeline is fully automated, "
      "validated and verifiable, and the models are evaluated on unseen years and unseen districts against "
      "simple baselines, with a rolling check and a bootstrap test. The literature on decision support adds "
      "that results must be presented differently for different users, with their sources and limits, which "
      "shaped the dashboard. The next chapter describes the methodology that puts this design into practice."),
]
