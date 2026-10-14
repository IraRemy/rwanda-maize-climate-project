"""Chapter 5 (Results and discussion) and Chapter 6 (Conclusion). Numbers come from outputs/tables/."""

from .blocks import H1, H2, H3, P, B, T, F

FIGS = "outputs/figures/"

CH5 = [
    H1("RESULT AND DISCUSSION"),

    H2("Implementation"),
    P("This chapter presents what the implemented pipeline produced and what was measured, first "
      "objectively and then with interpretation. Section 5.1.1 describes how the pipeline was tested. "
      "Section 5.2 reports the results in the order of the research questions: the integrated dataset and "
      "its reproducibility (RQ1), the accuracy of the models (RQ2), the contribution of climate (RQ3) and "
      "the panel regression (RQ4). Section 5.3 discusses the results against the objectives and the "
      "literature, and Section 5.4 sets out the limitations of the findings."),

    H3("Testing Strategy"),
    P("Testing was done at three levels. **Unit tests** check individual cleaning functions on small, "
      "hand-made inputs where the correct answer is known. **Data tests** check the datasets produced by "
      "the pipeline against rules that must always hold. **Assertions inside the pipeline** stop a run as "
      "soon as an assumption is broken, for example a duplicated key or an unexpected missing value. The "
      "unit and data tests are written with pytest and run with one command. Table 5.1 lists them."),
    T("Automatic tests and what each one checks",
      ["Test", "Type", "What it checks"],
      [
          ["District names are standardised", "Unit", "\"Huye(1)\" becomes Huye, \"NYAGATARE\" becomes Nyagatare, provinces are rejected"],
          ["Text numbers are converted", "Unit", "\"1,234\" becomes 1234; \"-\" and \"N/A\" become missing, not 0"],
          ["Longest dry spell", "Unit", "Counts the longest run of days below 1 mm correctly"],
          ["Manifest detects a changed file", "Unit", "Verification passes for an unchanged file and fails for a changed or deleted one"],
          ["Master has every district-year-season once", "Data", "480 rows, 30 districts, years 2018-2025, seasons A and B, no duplicates"],
          ["Master values are realistic", "Data", "Yield 300-5,000 kg/ha, area > 0, percentages 0-100, rain ≥ 0, Tmin < Tmax"],
          ["Missing values only in the 2018 lag", "Data", "The model-ready table has no other missing values"],
          ["Lag is the previous year of the same district and season", "Data", "Spot checks for Bugesera 2020 A and Musanze 2025 B"],
          ["Raw files match the manifest", "Data", "All 18 raw files have their recorded checksum"],
      ],
      widths=[2900, 900, 5550]),
    P("All nine tests pass. In addition, reproducibility was tested end to end: the complete pipeline was "
      "rerun from the raw files, and the regenerated result tables and figures were compared with the "
      "versions stored in version control."),

    H2("Results"),

    H3("The integrated dataset (RQ1)"),
    P("The pipeline produced a complete dataset of 480 district-seasons, one for each of the 30 districts "
      "in Seasons A and B of 2018 to 2025. The extraction log records 86 table reads. Every table for "
      "2018 to 2025 matched all 30 districts; a few raw rows, such as totals with unusual labels, were "
      "correctly left unmatched. Only seven farming-practice values were missing, all in 2019, and no yield "
      "or harvested-area value was missing or zero. The climate side contains 164,370 district-days from "
      "2011 to 2025, summarised into 870 complete district-seasons. Table 5.2 summarises the main "
      "variables."),
    T("Summary of the integrated dataset (480 district-seasons)",
      ["Variable", "Mean", "Std. dev.", "Min", "Max"],
      [
          ["Maize yield (kg/ha)", "1,384", "392", "497", "3,054"],
          ["   Season A yield", "1,588", "359", "676", "3,054"],
          ["   Season B yield", "1,181", "309", "497", "2,329"],
          ["Organic fertilizer (% farmers)", "66.8", "21.5", "17.1", "99.2"],
          ["Inorganic fertilizer (% farmers)", "40.1", "20.5", "1.7", "88.2"],
          ["Irrigation (% farmers)", "8.2", "6.6", "0.0", "40.2"],
          ["Rainy days per season", "73.8", "22.6", "34", "127"],
          ["Longest dry spell (days)", "14.5", "8.0", "4", "51"],
          ["Mean max. temperature (°C)", "23.4", "2.0", "19.4", "26.9"],
          ["Rain at flowering (mm)", "176.5", "73.9", "39.3", "469.4"],
      ],
      widths=[3750, 1400, 1400, 1400, 1400]),
    P("Figure 5.1 shows the average yield of the 30 districts in each season. Season A yields are "
      "consistently higher than Season B yields, by about 400 kg/ha on average. Season A was stable at "
      "around 1,500 kg/ha from 2020 to 2023 and then jumped to 1,846 kg/ha in 2024. Season B was highest in "
      "2020 and has been flat at about 1,150 kg/ha since 2023."),
    F(FIGS + "fig1_yield_by_year.png", "Average maize yield of the 30 districts by season, 2018-2025. "
      "The shaded years are the test years.", 14.0),

    H3("Reproducibility of the pipeline (RQ1)"),
    P("The raw-file check confirmed that all 18 raw files matched their recorded SHA-256 checksums. The "
      "complete pipeline was then rerun from the raw files with one command. The run took about 17 "
      "minutes, of which about 16 were spent tuning the models. After the run, version control showed no "
      "difference in any of the 12 result tables or the 7 figures. Every number in this chapter can "
      "therefore be regenerated exactly from the original files. This answers RQ1 positively: the public "
      "data can be integrated into a complete, checked dataset by a pipeline that reproduces the same "
      "result on every run."),

    H3("Model accuracy on the test years (RQ2)"),
    P("Table 5.3 and Figure 5.2 compare the baselines with the best models on the 120 test rows of 2024 and "
      "2025. The complete table with all 33 rows is given in Appendix E."),
    T("Accuracy on the test years 2024-2025 (sorted by RMSE)",
      ["Model and feature set", "RMSE (kg/ha)", "MAE (kg/ha)", "MAPE (%)", "R²"],
      [
          ["Baseline: same as last year", "210", "143", "9.0", "0.78"],
          ["Ridge, set A, separate seasons", "223", "155", "9.8", "0.75"],
          ["Gradient Boosting, set A, separate seasons", "234", "177", "11.3", "0.73"],
          ["Random Forest, set F, separate seasons", "239", "183", "11.5", "0.71"],
          ["Random Forest, set A", "245", "173", "10.8", "0.70"],
          ["Random Forest, set F", "248", "190", "12.0", "0.69"],
          ["Random Forest, set E", "286", "222", "14.8", "0.59"],
          ["Baseline: district-season average", "313", "230", "14.6", "0.51"],
          ["Ridge, set B (no district, no history)", "338", "252", "17.6", "0.43"],
          ["Baseline: season average", "367", "267", "17.2", "0.32"],
          ["Ridge, set D (climate only)", "368", "278", "19.3", "0.32"],
      ],
      widths=[4150, 1300, 1300, 1300, 1300]),
    F(FIGS + "fig2_model_comparison.png", "Test error (RMSE) of the baselines (grey) and the best model "
      "of each feature set. Orange: model using last year's yield.", 15.5),
    P("Four results stand out. First, the simple rule \"same as last year\" has the lowest error of all, "
      "210 kg/ha, with an R² of 0.78. Maize yield in a district is very persistent: the correlation "
      "between a district's yield and its yield in the same season a year earlier is 0.72. Second, the "
      "best model, a Ridge regression with all features trained separately for each season, comes close "
      "at 223 kg/ha, and several tree models reach 234 to 248 kg/ha. Third, all the best models clearly beat "
      "the district-season average (313 kg/ha) and the season average (367 kg/ha). Fourth, models that "
      "know neither the district nor last year's yield (sets B, C and D) are no better than the season "
      "average."),
    P("Figure 5.3 plots predicted against actual yields for two Random Forest models. Predictions follow "
      "the actual values well up to about 2,000 kg/ha. Above that, the predictions flatten. Tree models "
      "cannot predict values higher than those seen in training, and the highest 2024 Season A yields were "
      "above anything in 2018 to 2023."),
    F(FIGS + "fig3_predicted_vs_actual.png", "Predicted against actual yield on the test years for Random "
      "Forest with last year's yield (left) and without it but with district identity (right).", 15.5),

    H3("Are the differences real?"),
    P("With only 120 test rows, a difference in RMSE could arise by chance. Table 5.4 reports the bootstrap "
      "over districts with 2,000 repetitions."),
    T("Bootstrap comparison of models (2,000 repetitions over districts)",
      ["Question", "RMSE difference", "95% interval", "Conclusion"],
      [
          ["Does adding climate change the error? (RF set E minus set F)", "+38", "+6 to +81", "Real: climate makes it worse"],
          ["Does the best model beat the district average? (RF set F minus baseline)", "-65", "-114 to -19", "Real: model is better"],
          ["Does the best model beat \"same as last year\"? (RF set A minus baseline)", "+35", "-21 to +103", "Could be luck"],
          ["Do separate season models help? (RF set E)", "-1", "-14 to +14", "Could be luck"],
      ],
      widths=[4350, 1500, 1600, 1900]),
    P("The model without climate is better than the district average in a way that is unlikely to be "
      "luck: its error is lower in 100 percent of the bootstrap samples. The gap between the best model "
      "and \"same as last year\" is within the range of chance. The most surprising result is that adding "
      "the six climate variables to the Random Forest made it worse by 38 kg/ha, and this difference is "
      "real."),

    H3("Rolling check over six test years (RQ3)"),
    P("Two test years, one of them unusual, may not be representative. Table 5.5 repeats the comparison for "
      "every test year from 2020 to 2025, each time training on all earlier years."),
    T("Rolling check: RMSE (kg/ha) by test year",
      ["Test year", "District-season average", "RF with climate (E)", "RF without climate (F)", "RF climate only (G)"],
      [
          ["2020", "384", "325", "322", "339"],
          ["2021", "229", "218", "211", "213"],
          ["2022", "238", "231", "209", "239"],
          ["2023", "312", "329", "326", "322"],
          ["2024", "321", "273", "242", "346"],
          ["2025", "263", "228", "156", "250"],
          ["Average", "291", "267", "244", "285"],
      ],
      widths=[1350, 2100, 1950, 2050, 1900]),
    P("The model without climate has a lower error than the model with climate in every one of the six "
      "years, and the lowest average error, 244 kg/ha. It beats the district average in five of the six "
      "years; the exception is 2023. The conclusion of the main test is therefore not caused by the two "
      "test years alone. This answers RQ3: once the district is known, seasonal climate summaries at "
      "district level do not improve the estimate and slightly worsen it."),

    H3("Results by season and by district"),
    P("Errors differ strongly between the seasons (Table 5.6). Season B is easy to estimate: \"same as "
      "last year\" has an error of only 72 kg/ha and an R² of 0.94. Season A is much harder: even the best "
      "model has an error of 252 kg/ha, mainly because of the 2024 jump."),
    T("Test error by season (RMSE in kg/ha, R² in brackets)",
      ["Model", "Season A", "Season B"],
      [
          ["Baseline: same as last year", "289 (0.14)", "72 (0.94)"],
          ["Baseline: district-season average", "392 (-0.58)", "207 (0.46)"],
          ["Ridge, set A, separate seasons", "252 (0.35)", "190 (0.54)"],
          ["Random Forest, set F, separate seasons", "314 (-0.01)", "127 (0.80)"],
      ],
      widths=[4750, 2300, 2300]),
    P("Figure 5.4 shows which variables the Random Forest with district identity (set E) relied on. "
      "Shuffling the harvested area or the number of rainy days increased the error the most, by about 75 "
      "and 73 kg/ha. Season and the share of farmers using inorganic fertilizer followed. Most climate "
      "variables at flowering had almost no importance. When last year's yield is available (set A), it "
      "dominates all other variables, with an importance of about 199 kg/ha."),
    F(FIGS + "fig4_feature_importance.png", "Permutation importance of each variable for the Random Forest "
      "with district identity (set E). Blue: climate variables. Grey: other variables.", 15.0),
    P("Errors are also unevenly spread across districts (Figures 5.5 and 5.6). The largest errors occur in "
      "the eastern districts of Nyagatare and Kirehe and in Muhanga, which are among the highest-yielding "
      "or most variable districts. Errors are smallest in western and northern districts such as Gicumbi, "
      "Karongi and Ngororero."),
    F(FIGS + "fig5_error_by_district.png", "Mean absolute error on the test years by district (Random "
      "Forest, set E).", 12.5),
    F(FIGS + "fig7_district_maps.png", "District maps of average maize yield 2018-2025 (left), share of "
      "farmers using inorganic fertilizer (centre) and model error 2024-2025 (right).", 16.0),

    H3("Association of climate and practices with yield (RQ4)"),
    P("Table 5.7 and Figure 5.7 report the panel regression with district and year-season effects. Each "
      "coefficient is the change in yield, in kg/ha, for an increase of one standard deviation in the "
      "variable, within the same district and after removing national shocks."),
    T("Panel regression: change in yield (kg/ha) per standard deviation",
      ["Variable", "Coefficient", "95% interval", "p-value"],
      [
          ["Max. temperature at flowering", "+532", "+227 to +837", "0.001"],
          ["Inorganic fertilizer (% farmers)", "+155", "+52 to +259", "0.003"],
          ["Organic fertilizer (% farmers)", "+78", "-45 to +200", "0.212"],
          ["Rainy days", "+55", "-152 to +262", "0.604"],
          ["Rain at flowering", "-2", "-68 to +63", "0.941"],
          ["Longest dry spell", "-15", "-68 to +38", "0.579"],
          ["Dry spell at flowering", "-16", "-56 to +24", "0.427"],
          ["Log harvested area", "-49", "-187 to +89", "0.485"],
          ["Irrigation (% farmers)", "-51", "-85 to -16", "0.004"],
          ["Mean max. temperature (season)", "-229", "-950 to +492", "0.534"],
      ],
      widths=[3750, 1700, 2200, 1700]),
    F(FIGS + "fig6_panel_coefficients.png", "Panel regression coefficients with 95 percent intervals. "
      "Blue: significant at the 5 percent level.", 15.0),
    P("Three variables are significant. A one-standard-deviation increase in the share of farmers using "
      "inorganic fertilizer, about 20 percentage points, goes with 155 kg/ha higher yield, or about 11 "
      "percent. Warmer flowering weather goes with higher yield; because most districts are cool "
      "highlands, this suggests that cold, not heat, limits maize there. Irrigation has a small negative "
      "association, which is discussed below. Organic fertilizer and the rainfall variables are not "
      "significant."),
    P("Table 5.8 shows how much each group of variables explains. The district and year-season effects "
      "alone explain 57 percent of the variation. Climate and practices are each jointly significant "
      "(p = 0.013 and p = 0.003), but each adds only about 2 percentage points of R²."),
    T("Explained variation (R²) of the panel regression",
      ["Model", "R²", "Adjusted R²"],
      [
          ["District and year-season effects only", "0.574", "0.531"],
          ["+ climate", "0.593", "0.546"],
          ["+ farming practices and area", "0.598", "0.553"],
          ["+ climate + practices and area", "0.615", "0.566"],
      ],
      widths=[5350, 2000, 2000]),
    P("The three significant results keep their sign and remain significant in all five versions of the "
      "model: without the four outlier rows, without 2018, with the logarithm of yield, and with only one "
      "temperature variable. The inorganic fertilizer coefficient varies only between +155 and +157 kg/ha "
      "across versions. Organic fertilizer is never significant."),

    H2("Discussion"),
    P("**Did the project meet its objectives?** The pipeline integrates the three sources into a "
      "complete, tested dataset and reproduces every result exactly from the raw files. This is the main "
      "contribution, and it meets Objectives 2 and 3 fully. The models were trained and evaluated as "
      "planned (Objective 4), and the results were interpreted with a panel regression (Objective 5)."),
    P("**What do the model results mean?** The initial hypothesis was that models using climate and "
      "practices would beat all baselines. This was only partly true. The models clearly beat the average "
      "rules, but not the persistence rule \"same as last year\", although the difference may be due to "
      "chance. This is not a failure of the pipeline; it is what the pipeline revealed about the data. "
      "District yields in Rwanda are highly persistent, and much of what makes a district's yield high or "
      "low is constant over time: soil, altitude, market access and farming culture. Once these are "
      "captured, by the district indicators or by last year's yield, little variation remains for other "
      "variables to explain."),
    P("**Why does climate not help?** This contrasts with studies in which climate was among the most "
      "important predictors [@jeong2016; @muthoni2021]. Several reasons are likely. Those studies covered "
      "large climatic gradients across countries or used plot-level data, while this study looks at year-"
      "to-year changes within Rwandan districts. District averages of rainfall over a whole season are "
      "coarse: a district can contain both highlands and valleys, and the average hides local dry spells "
      "and planting dates. Finally, with only 360 training rows, six extra climate columns give the model "
      "more chances to fit noise. The panel regression confirms that climate does carry some signal, "
      "since it is jointly significant, but the signal is too small to improve prediction."),
    P("**How do the results compare with other work?** The best error of about 223 kg/ha, or 10 percent of "
      "the mean yield, is in the range reported by Jeong et al. for Random Forest (6 to 14 percent of the "
      "mean) [@jeong2016]. It is far lower than the 700 kg/ha reported by Fankhauser et al. for Rwanda "
      "[@fankhauser2025], but the two are not directly comparable: they estimated yields at 10 m "
      "resolution for individual fields, while this study estimates district averages, which are much "
      "smoother. The finding that a careful baseline is hard to beat supports the call of Paudel et al. "
      "for strict, reusable evaluation workflows [@paudel2021]."),
    P("**What do the associations mean in practice?** The inorganic fertilizer result is consistent with "
      "Rwanda's policy of promoting fertilizer under the Crop Intensification Program [@minagri_psta]: "
      "within the same district, seasons in which more farmers used inorganic fertilizer had higher "
      "yields. The negative irrigation coefficient should not be read as irrigation reducing yield. The "
      "SAS measures irrigation by farmers for any crop, not for maize, and irrigation tends to be more "
      "common where conditions are difficult. All coefficients are associations; districts that use more "
      "fertilizer may also differ in other ways that were not measured."),
    P("**The 2024 Season A jump.** The average Season A yield rose from 1,537 kg/ha in 2023 to 1,846 kg/ha "
      "in 2024, and 27 of the 30 districts rose. The integrated data make it possible to rule out several "
      "explanations. It was not the weather: Season A 2024 was the second driest of 14 seasons in the "
      "CHIRPS record. It was not fertilizer: inorganic fertilizer use rose mainly in 2023, from 38 to 59 "
      "percent, when yield stayed flat. It was not a change in sample size, since the 2023 and 2024 surveys "
      "both used 1,200 segments. A change in how yield was measured, or a factor that the data do not "
      "capture, such as seed, prices or policy, cannot be ruled out. Most of the Season A prediction error "
      "comes from this jump. This is a good example of the value of an integrated dataset: it turns an "
      "anomaly into specific questions that can be put to the data provider."),

    H2("Limitation of the Findings"),
    B([
        "**Small dataset.** With 480 rows, 30 districts and 8 years, the test set has 120 rows, and some "
        "differences between models cannot be distinguished from chance.",
        "**District averages.** Climate is averaged over each district and season, which hides local "
        "weather and differences in planting dates.",
        "**Assumed growth stages.** Flowering months are based on the SAS crop calendar, not on observed "
        "planting dates.",
        "**Survey changes.** Fertilizer by farmers jumps in 2023 (organic 61 to 86 percent) and fertilizer "
        "by plots, used here, jumps in 2025 for inorganic fertilizer (28 to 54 percent). Irrigation by "
        "farmers rises from 3 to 9 percent between 2019 and 2020, when the source table changes. These "
        "may reflect changes in definition rather than real changes on farms.",
        "**Survey estimates.** SAS yields are estimates from a sample and have their own sampling error.",
        "**Tree models cannot extrapolate.** Random Forest and Gradient Boosting cannot predict yields "
        "above those seen in training, which limits them when yields jump.",
        "**Post-hoc feature sets.** Feature sets E to G were added after seeing the first results; this is "
        "reported openly, and the rolling check reduces the risk that the conclusion depends on that choice.",
        "**Association, not cause.** The panel regression controls for many confounders but cannot prove "
        "that a practice causes higher yield.",
    ]),
]


CH6 = [
    H1("CONCLUSION AND FUTURE WORK"),

    H2("Summary of the Project"),
    P("This thesis implemented a reproducible data integration pipeline for machine-learning-based "
      "estimation of maize yield in Rwanda. The pipeline reads the NISR Seasonal Agricultural Survey "
      "workbooks, whose layouts change every year, together with daily CHIRPS rainfall and ERA5-Land "
      "temperature. It verifies every raw file against a recorded checksum, cleans and aligns the sources, "
      "and joins them into one dataset of 480 district-seasons for 2018 to 2025. The whole process, from "
      "the raw files to the figures, runs with one command, and a complete rerun reproduced every result "
      "exactly."),
    P("The integrated dataset was used to train Ridge regression, Random Forest and Gradient Boosting "
      "models, which were tested on 2024 and 2025 against three baselines. The best models estimated "
      "district yield with an error of about 223 to 248 kg/ha, clearly better than the district average "
      "but not significantly different from the rule \"same as last year\". Seasonal climate summaries did "
      "not improve the estimates once the district was known, a result confirmed by a bootstrap test and a "
      "rolling check over six years. A panel regression showed that, within districts, a higher share of "
      "farmers using inorganic fertilizer is robustly associated with higher yield."),

    H2("Achievement and Objectives"),
    B([
        "**Objective 1 (literature review): Achieved.** Chapter 2 reviewed the background and five related "
        "studies, and identified the lack of reproducible pipelines built on official Rwandan statistics.",
        "**Objective 2 (integration pipeline): Achieved.** The pipeline combines the three sources into a "
        "complete dataset of 480 district-seasons, with checked one-to-one joins, an extraction log and a "
        "data-quality report.",
        "**Objective 3 (reproducibility): Achieved.** One command runs every stage; raw files are verified by "
        "SHA-256 checksums; versions and seeds are fixed; nine automatic tests pass; and a full rerun "
        "reproduced all result tables and figures exactly. The climate extraction is written as code, but "
        "it has not yet been rerun against the archived files, so that step is documented rather than "
        "verified.",
        "**Objective 4 (models and evaluation): Achieved.** Three model families and seven feature sets were "
        "evaluated on future years against three baselines, with a rolling check and a bootstrap test.",
        "**Objective 5 (interpretation and future work): Achieved.** The panel regression measured the "
        "associations, the 2024 Season A jump was analysed, and recommendations are given below.",
    ]),

    H2("Limitations"),
    P("The main limitations are the size of the data, the coarse district-level climate summaries and the "
      "reliance on survey estimates whose definitions changed in some years. The climate extraction script "
      "depends on Google Earth Engine and on providers that may reprocess their data, which is why the "
      "pipeline starts from archived, checksummed exports. The raw data cannot be shared in the repository, "
      "so a new user must download them, although the manifest shows whether they have the same files. "
      "Finally, the project estimates yields after the season using survey data; it is not yet an early "
      "forecasting system."),

    H2("Recommendation for Future Work"),
    B([
        "**Add more SAS variables.** The workbooks already contain improved seed use, pesticide use, pure "
        "versus mixed cropping and area under erosion control. Because the table locations are recorded in "
        "one place, these can be added with little effort.",
        "**Add static district variables.** Elevation and soil properties would help models generalise "
        "beyond district indicators and could explain why districts differ.",
        "**Use finer climate and vegetation data.** Satellite vegetation indices and climate averaged only "
        "over maize-growing areas, for example using the maize maps of Fankhauser et al., could capture "
        "the signal that district averages miss.",
        "**Move towards early forecasting.** Using only data available before harvest would turn the "
        "pipeline into a forecasting tool for food-security planning.",
        "**Verify the climate extraction.** Rerun the Earth Engine export and compare it with the archived "
        "files, so the whole chain from gridded data to results is verified.",
        "**Work with NISR.** Ask whether the yield measurement changed in SAS 2024, and propose publishing "
        "the survey tables in a machine-readable format with stable table identifiers.",
        "**Automate updates.** Run the tests and the pipeline automatically whenever new data are added, "
        "for example with a continuous-integration service.",
    ]),
]
