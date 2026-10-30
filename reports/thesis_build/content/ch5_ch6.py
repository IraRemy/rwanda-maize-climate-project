"""Chapter 5 (Results and discussion) and Chapter 6 (Conclusion). Numbers come from outputs/tables/
and outputs/dataset/."""

from .blocks import H1, H2, H3, P, B, T, F

FIGS = "outputs/figures/"

CH5 = [
    H1("RESULT AND DISCUSSION"),

    H2("Implementation"),
    P("This chapter presents what the implemented pipeline produced and what was measured, first objectively "
      "and then with interpretation. Section 5.1.1 describes how the pipeline was tested and validated. "
      "Section 5.2 reports the results in the order of the research questions: the integrated dataset and its "
      "reproducibility (RQ1), the accuracy of the models on unseen years and unseen districts (RQ2), the "
      "contribution of climate (RQ3) and the panel regression (RQ4), followed by the dashboard (Objective 6). "
      "Section 5.3 discusses the results in the light of the objectives and the literature, and Section 5.4 "
      "sets out the limitations of the findings."),

    H3("Testing and Validation Strategy"),
    P("Quality was assured at four levels. **Unit tests** check individual cleaning functions on small, "
      "hand-made inputs whose correct answer is known. **Data tests** check the datasets produced by the "
      "pipeline against rules that must always hold. **Assertions inside the pipeline** stop a run as soon as "
      "an assumption is broken, for example a duplicated key, a conflicting duplicate or a SAS row without "
      "climate. Finally, the **validation stage** runs 23 named checks on the integrated dataset and stops the "
      "pipeline before modelling if any of them fails. The unit and data tests are written with pytest and "
      "run with one command. The dashboard has its own tests, which open every page with Streamlit's testing "
      "tool and check the model and analysis services directly. Table 5.1 lists all the tests, with the "
      "dashboard tests grouped by purpose."),
    T("Automatic tests and what each one checks",
      ["Test", "Type", "What it checks"],
      [
          ["District names are standardised", "Unit", "\"Huye(1)\" becomes Huye, \"NYAGATARE\" becomes Nyagatare, provinces are rejected"],
          ["Text numbers are converted", "Unit", "\"1,234\" becomes 1234; \"-\" and \"N/A\" become missing, not 0"],
          ["Longest dry spell", "Unit", "Counts the longest run of days below 1 mm correctly"],
          ["Missing rain is not a dry day", "Unit", "A day without data breaks a dry spell instead of extending it"],
          ["Yes/No repair rule", "Unit", "\"-\" next to No = 100 becomes 0; a blank Yes becomes 100 - No; other cells untouched"],
          ["Manifest detects a changed file", "Unit", "Verification passes for an unchanged file and fails for a changed or deleted one"],
          ["Master has every district-year-season once", "Data", "480 rows, 30 districts, years 2018-2025, seasons A and B, no duplicates"],
          ["Master values are realistic", "Data", "Yield 300-5,000 kg/ha, area > 0, percentages 0-100, rain ≥ 0, Tmin < Tmax"],
          ["Missing values only in the 2018 lag", "Data", "The model-ready table has no other missing values"],
          ["Lag is the previous year of the same district and season", "Data", "Spot checks for Bugesera 2020 A and Musanze 2025 B"],
          ["Raw files match the manifest", "Data", "All 18 raw files have their recorded checksum"],
          ["Saved model reproduces Stage 5", "Dashboard", "All 120 test predictions match; metrics equal the Stage 5 tables"],
          ["Explanations and input checks", "Dashboard", "Contributions add up to the estimate; impossible values refused, unusual ones flagged"],
          ["Analysis, reports and uploads", "Dashboard", "Indicators equal the data; risk flags add up; every report is a PDF; bad uploads rejected"],
          ["Pages, languages and filters", "Dashboard", "Every page opens, public pages in 3 languages; narrowest filters give a message, not an error"],
          ["Sign-in and text", "Dashboard", "Officer pages need sign-in; passwords checked; every text exists with the same placeholders"],
      ],
      widths=[2900, 1100, 5350]),
    P("All 78 tests pass: 11 for the pipeline and 67 for the dashboard. All 23 validation checks pass; the "
      "full list of checks is given in Appendix D. In addition, reproducibility was tested end to end: the "
      "complete pipeline was rerun from the raw files, and the regenerated dataset, result tables and figures "
      "were compared with the stored versions. Because automatic tests cannot see how a page looks, the "
      "dashboard was also checked on screenshots taken in a headless browser at laptop width and at the "
      "width of a phone."),

    H2("Results"),

    H3("The integrated dataset (RQ1)"),
    P("The pipeline produced a complete dataset of 480 district-seasons, one for each of the 30 districts in "
      "Seasons A and B of 2018 to 2025. The extraction log records 116 table reads: all 110 tables for 2018 to "
      "2025 were read with status OK, and the six entries for 2015 to 2017 record why those years have no "
      "district-level maize table. Every table matched all 30 districts; the 13 raw labels that did not match "
      "were all totals, regions or titles. No yield, harvested-area or model practice value is missing. The "
      "seven 2019 practice values that first appeared to be missing were recovered from the source: six are "
      "genuine zeros and one equals 100 minus its \"No\" value (13 cells in total, including the matching plot "
      "columns). No invalid value, duplicate row or duplicate climate day was found. The climate side contains "
      "164,370 district-days from 2011 to 2025 with no missing day, and every one of the 480 district-seasons "
      "has a complete climate season. Table 5.2 summarises the main variables."),
    T("Summary of the integrated dataset (480 district-seasons)",
      ["Variable", "Mean", "Std. dev.", "Min", "Max"],
      [
          ["Maize yield (kg/ha)", "1,384", "392", "497", "3,054"],
          ["   Season A yield", "1,588", "359", "676", "3,054"],
          ["   Season B yield", "1,181", "309", "497", "2,329"],
          ["Organic fertilizer (% plots)", "60.6", "17.9", "15.9", "91.3"],
          ["Inorganic fertilizer (% plots)", "29.6", "15.5", "1.7", "73.7"],
          ["Irrigation (% farmers)", "8.2", "6.6", "0.0", "40.2"],
          ["Rainy days per season", "73.8", "22.6", "34", "127"],
          ["Longest dry spell (days)", "14.5", "8.0", "4", "51"],
          ["Mean max. temperature (°C)", "23.4", "2.0", "19.4", "26.9"],
          ["Rain at flowering (mm)", "176.5", "73.9", "39.3", "469.4"],
      ],
      widths=[3750, 1400, 1400, 1400, 1400]),
    P("The comparison of definitions confirmed why plot-based fertilizer was chosen. From 2019 to 2022, the "
      "farmer and plot measures move together almost perfectly (correlation of 0.97 or higher). In 2023, the "
      "farmer measure jumps (organic from 61 to 86 percent, inorganic from 33 to 55 percent) while the plot "
      "measure barely changes, which suggests a change in how farmers were counted rather than a change on "
      "farms. In 2025, conversely, the plot measure for inorganic fertilizer jumps from 29 to 54 percent. Both "
      "shifts are flagged in the dataset and treated in the robustness checks."),
    P("Figure 5.1 shows the average yield of the 30 districts in each season. Season A yields are consistently "
      "higher than Season B yields, by about 400 kg/ha on average. Season A was stable at around 1,500 kg/ha "
      "from 2020 to 2023 and then rose to 1,846 kg/ha in 2024. Season B peaked in 2020 and has remained flat at "
      "about 1,150 kg/ha since 2023."),
    F(FIGS + "fig1_yield_by_year.png", "Average maize yield of the 30 districts by season, 2018-2025. The "
      "shaded years are the test years.", 14.0),

    H3("Reproducibility of the pipeline (RQ1)"),
    P("The raw-file check confirmed that all 18 raw files matched their recorded SHA-256 checksums. The "
      "complete pipeline was then rerun from the raw files with one command. The run took about 10 minutes, "
      "most of which was spent tuning the models. A file-by-file comparison showed no difference in any of the "
      "delivered dataset files, the 15 result tables or the 7 figures. Every number in this chapter can "
      "therefore be regenerated exactly from the original files. This answers RQ1 positively: the public data "
      "can be integrated into a complete, validated dataset by a pipeline that reproduces the same result on "
      "every run."),

    H3("Model accuracy on unseen years (RQ2)"),
    P("Table 5.3 and Figure 5.2 compare the baselines with the best models on the 120 test rows of 2024 and "
      "2025. The complete table of all 33 runs is given in Appendix E."),
    T("Accuracy on the test years 2024-2025 (sorted by RMSE)",
      ["Model and feature set", "RMSE (kg/ha)", "MAE (kg/ha)", "MAPE (%)", "R²"],
      [
          ["Baseline: same as last year", "210", "143", "9.0", "0.78"],
          ["Ridge, set A, separate seasons", "223", "160", "10.5", "0.75"],
          ["Gradient Boosting, set A, separate seasons", "243", "184", "11.6", "0.71"],
          ["Random Forest, set A", "249", "177", "11.0", "0.69"],
          ["Random Forest, set F, separate seasons", "253", "204", "13.5", "0.68"],
          ["Random Forest, set F", "257", "206", "13.7", "0.67"],
          ["Random Forest, set E, separate seasons", "287", "223", "14.6", "0.59"],
          ["Random Forest, set C (no district, no climate)", "304", "230", "15.6", "0.54"],
          ["Baseline: district-season average", "313", "230", "14.6", "0.51"],
          ["Random Forest, set B (no district, no history)", "334", "257", "17.4", "0.44"],
          ["Baseline: season average", "367", "267", "17.2", "0.32"],
          ["Ridge, set D (climate only)", "368", "278", "19.3", "0.32"],
      ],
      widths=[4150, 1300, 1300, 1300, 1300]),
    F(FIGS + "fig2_model_comparison.png", "Test error (RMSE) of the baselines (grey) and the best model of "
      "each feature set. Orange: model using last year's yield.", 15.5),
    P("Four results stand out. First, the simple rule \"same as last year\" has the lowest error of all, "
      "210 kg/ha, with an R² of 0.78. Maize yield in a district is highly persistent: the correlation between "
      "a district's yield and its yield in the same season a year earlier is 0.72. Second, the best model, a "
      "Ridge regression with all features trained separately for each season, comes close at 223 kg/ha, and "
      "several tree models reach 243 to 257 kg/ha. Third, all of these models clearly beat the district-season "
      "average (313 kg/ha) and the season average (367 kg/ha). Fourth, models that know neither the district "
      "nor last year's yield perform poorly: the best of them (Random Forest, set C) reaches 304 kg/ha, close "
      "to the district average, while the climate-only models are no better than the season average."),
    P("Figure 5.3 plots predicted against actual yields for the best model with last year's yield and the "
      "best model without it but with district identity. Predictions follow the actual values well up to about "
      "2,000 kg/ha; above that, they flatten. Tree models cannot predict values higher than those seen in "
      "training, and the highest Season A yields of 2024 exceeded anything observed from 2018 to 2023."),
    F(FIGS + "fig3_predicted_vs_actual.png", "Predicted against actual yield on the test years for the best "
      "model with last year's yield (left) and the best model without it but with district identity (right).",
      15.5),

    H3("Are the differences real?"),
    P("With only 120 test rows, a difference in RMSE could arise by chance. Table 5.4 reports the bootstrap "
      "over districts with 2,000 repetitions."),
    T("Bootstrap comparison of models (2,000 repetitions over districts)",
      ["Question", "RMSE difference", "95% interval", "Conclusion"],
      [
          ["Does adding climate change the error? (RF set E minus set F)", "+37", "+4 to +84", "Real: climate makes it worse"],
          ["Does the model beat the district average? (RF set F minus baseline)", "-57", "-105 to -10", "Real: model is better"],
          ["Does the model beat \"same as last year\"? (RF set A minus baseline)", "+39", "-19 to +109", "Could be chance"],
          ["Do separate season models help? (RF set E)", "-6", "-16 to +2", "Could be chance"],
      ],
      widths=[4350, 1500, 1600, 1900]),
    P("The model without climate is better than the district average in a way that is unlikely to be chance: "
      "its error is lower in 99.3 percent of the bootstrap samples. The gap between the Random Forest with "
      "last year's yield and \"same as last year\" lies within the range of chance. The most surprising result "
      "is that adding the six climate variables to the Random Forest made it worse by 37 kg/ha, and this "
      "difference is real."),

    H3("Rolling check over six test years (RQ3)"),
    P("Two test years, one of them unusual, may not be representative. Table 5.5 therefore repeats the "
      "comparison for every test year from 2020 to 2025, each time training on all earlier years."),
    T("Rolling check: RMSE (kg/ha) by test year",
      ["Test year", "District-season average", "RF with climate (E)", "RF without climate (F)", "RF climate only (G)"],
      [
          ["2020", "384", "321", "328", "339"],
          ["2021", "229", "210", "203", "213"],
          ["2022", "238", "236", "228", "239"],
          ["2023", "312", "312", "307", "322"],
          ["2024", "321", "288", "247", "346"],
          ["2025", "263", "233", "188", "250"],
          ["Average", "291", "266", "250", "285"],
      ],
      widths=[1350, 2100, 1950, 2050, 1900]),
    P("The model without climate has a lower error than the model with climate in five of the six years and "
      "the lowest average error, 250 kg/ha; the exception is 2020, where the two differ by only 7 kg/ha. It "
      "also beats the district average in all six years, although only narrowly in 2022 and 2023. The "
      "conclusion of the main test is therefore not an artefact of the two test years. This answers RQ3: once "
      "the district is known, seasonal climate summaries at district level do not improve the estimate and "
      "slightly worsen it."),

    H3("Results by season and by district"),
    P("Errors differ markedly between the seasons (Table 5.6). Season B is easy to estimate: \"same as last "
      "year\" has an error of only 72 kg/ha and an R² of 0.94. Season A is much harder: even the best model has "
      "an error of 244 kg/ha, mainly because of the 2024 rise."),
    T("Test error by season (RMSE in kg/ha, R² in brackets)",
      ["Model", "Season A", "Season B"],
      [
          ["Baseline: same as last year", "289 (0.14)", "72 (0.94)"],
          ["Baseline: district-season average", "392 (-0.58)", "207 (0.46)"],
          ["Ridge, set A, separate seasons", "244 (0.39)", "199 (0.49)"],
          ["Random Forest, set F, separate seasons", "315 (-0.02)", "169 (0.64)"],
      ],
      widths=[4750, 2300, 2300]),
    P("Figure 5.4 shows which variables the Random Forest with district identity (set E) relied on. Shuffling "
      "the number of rainy days or the harvested area increased the error the most, by about 59 kg/ha each, "
      "followed by the season indicator (43 kg/ha). Inorganic fertilizer and the remaining climate variables "
      "had little importance, and some had none. When last year's yield is available (set A), it dominates all "
      "other variables, with an importance of about 192 kg/ha."),
    F(FIGS + "fig4_feature_importance.png", "Permutation importance of each variable for the Random Forest with "
      "district identity (set E). Blue: climate variables. Grey: other variables.", 15.0),
    P("Errors are also unevenly distributed across districts (Figures 5.5 and 5.6). The largest errors occur in "
      "the eastern districts of Nyagatare and Kirehe and in Muhanga, which are among the highest-yielding or "
      "most variable districts. Errors are smallest in western and northern districts such as Gicumbi, Karongi "
      "and Nyamasheke."),
    F(FIGS + "fig5_error_by_district.png", "Mean absolute error on the test years by district (Random Forest, "
      "set E).", 12.5),
    F(FIGS + "fig7_district_maps.png", "District maps of average maize yield 2018-2025 (left), share of plots "
      "with inorganic fertilizer (centre) and model error 2024-2025 (right).", 16.0),

    H3("Model accuracy on unseen districts (RQ2)"),
    P("Table 5.7 reports the grouped test, in which each district is estimated by models that never saw any of "
      "its rows. Scores are pooled over all 480 rows; the last column gives the spread of the RMSE across the "
      "five folds."),
    T("Accuracy on unseen districts (five folds of six districts, 480 rows)",
      ["Model or baseline", "RMSE (kg/ha)", "MAE (kg/ha)", "R²", "Fold SD"],
      [
          ["Random Forest, set B", "321", "239", "0.33", "34"],
          ["Gradient Boosting, set B", "325", "243", "0.31", "29"],
          ["Baseline: same year-season average", "326", "244", "0.31", "37"],
          ["Ridge, set B", "336", "255", "0.27", "31"],
          ["Baseline: season average", "340", "256", "0.25", "47"],
          ["Baseline: same year-season province average", "345", "264", "0.23", "28"],
      ],
      widths=[4350, 1350, 1350, 1100, 1200]),
    P("For an unseen district, the task is much harder. The best model, a Random Forest, has an error of "
      "321 kg/ha, only 5 kg/ha lower than the national average of the same year and season, a difference far "
      "smaller than the variation between folds. Contrary to expectation, the province average is the weakest "
      "rule: districts in the same province differ too much for their neighbours' yields to be a good guide. "
      "The answer to the second half of RQ2 is therefore that, without district history, the available "
      "variables add almost nothing to the national average of the season."),

    H3("Association of climate and practices with yield (RQ4)"),
    P("Table 5.8 and Figure 5.7 report the panel regression with district and year-season effects. Each "
      "coefficient is the change in yield, in kg/ha, for an increase of one standard deviation in the "
      "variable, within the same district and after removing national shocks."),
    T("Panel regression: change in yield (kg/ha) per standard deviation",
      ["Variable", "Coefficient", "95% interval", "p-value"],
      [
          ["Max. temperature at flowering", "+539", "+237 to +841", "< 0.001"],
          ["Inorganic fertilizer (% plots)", "+125", "+54 to +197", "0.001"],
          ["Rain at flowering", "+18", "-50 to +87", "0.598"],
          ["Rainy days", "+8", "-201 to +217", "0.943"],
          ["Organic fertilizer (% plots)", "+7", "-80 to +94", "0.877"],
          ["Dry spell at flowering", "-19", "-57 to +18", "0.314"],
          ["Longest dry spell", "-24", "-79 to +32", "0.405"],
          ["Irrigation (% farmers)", "-32", "-66 to +1", "0.059"],
          ["Log harvested area", "-39", "-178 to +100", "0.583"],
          ["Mean max. temperature (season)", "-329", "-1,030 to +372", "0.357"],
      ],
      widths=[3750, 1700, 2200, 1700]),
    F(FIGS + "fig6_panel_coefficients.png", "Panel regression coefficients with 95 percent intervals. Blue: "
      "significant at the 5 percent level.", 15.0),
    P("Two variables are significant at the 5 percent level. A one-standard-deviation increase in the share of "
      "plots receiving inorganic fertilizer, about 15 percentage points, is associated with a yield 125 kg/ha "
      "higher, or about 9 percent. Warmer weather at flowering is also associated with higher yield; because "
      "most districts are cool highlands, this suggests that cold, rather than heat, limits maize there. "
      "Irrigation has a small negative coefficient that falls just short of significance and is discussed "
      "below. Organic fertilizer and the rainfall variables are not significant."),
    P("Table 5.9 shows how much each group of variables explains. The district and year-season effects alone "
      "explain 57 percent of the variation. Climate and practices are each jointly significant (p = 0.029 and "
      "p = 0.002), but each adds only about 2 percentage points of R²."),
    T("Explained variation (R²) of the panel regression",
      ["Model", "R²", "Adjusted R²"],
      [
          ["District and year-season effects only", "0.574", "0.531"],
          ["+ climate", "0.593", "0.546"],
          ["+ farming practices and area", "0.590", "0.545"],
          ["+ climate + practices and area", "0.607", "0.557"],
      ],
      widths=[5350, 2000, 2000]),
    P("The inorganic fertilizer result is the most robust. It keeps its sign and remains significant "
      "(p ≤ 0.002) in all five versions of the model: without the four outlier rows, without 2025, with the "
      "logarithm of yield (+8.9 percent per standard deviation) and with only one temperature variable. Its "
      "size ranges from +120 to +197 kg/ha, the largest value being obtained without 2025, when the plot "
      "measure shifts. The flowering temperature coefficient remains positive in all versions and significant "
      "in four of the five (p = 0.054 with only one temperature variable). Irrigation is negative in every "
      "version but significant in only three. Organic fertilizer is never significant."),

    H3("The decision-support dashboard (Objective 6)"),
    P("The dashboard was implemented with 19 pages in two portals (Appendix F). Figure 5.8 shows the home "
      "page with its two entry points, and Figure 5.9 the National Overview for officers. All of its "
      "indicators are computed from the integrated dataset; for the full period they show an average yield "
      "of 1,384 kg/ha, about 3.97 million tonnes of maize over the 16 seasons, and Nyagatare and Nyarugenge "
      "as the highest- and lowest-yielding districts."),
    F("reports/thesis_build/figures/dash_home.png", "Home page of the dashboard, with the entry points for "
      "farmers and citizens and for government and agricultural officers.", 15.0),
    F("reports/thesis_build/figures/dash_national.png", "National Overview: headline indicators, the district "
      "yield map (red = lower, green = higher) and the history of the selected district.", 15.0),
    P("**The saved model is the evaluated model.** The rebuilt Ridge model reproduced all 120 Stage 5 test "
      "predictions with a largest difference of 0.05 kg/ha, which is only the rounding of the stored table. "
      "Its test metrics are therefore those of Table 5.3: RMSE 223 kg/ha, MAE 160 kg/ha, MAPE 10.5 percent "
      "and R² 0.75. Its errors on the test rows set the error range shown to users. In Season A, the actual "
      "yield was between 136 kg/ha below and 429 kg/ha above the estimate in 8 of 10 test rows; in Season B, "
      "between 169 kg/ha below and 176 kg/ha above. The Season A range is lopsided because the model "
      "underestimated the 2024 rise."),
    P("**A worked example.** Figure 5.10 shows the predictor for Bugesera in Season A 2027, with the "
      "district's 2025 survey values and its usual weather. The model estimates 2,028 kg/ha (2.03 t/ha), "
      "likely between 1,892 and 2,457 kg/ha, which is above Bugesera's Season A average of 1,437 kg/ha. The "
      "explanation shows why: compared with an average training season (1,514 kg/ha), the year trend adds "
      "325 kg/ha and the share of plots with mineral fertilizer 83 kg/ha. Because 2027 is after the last "
      "tested year, the page warns that the trend is being extended. Choosing a drier or a wetter season "
      "changes the estimate by at most about 60 kg/ha, far less than the error range, which matches the "
      "finding of Section 5.2 that seasonal weather adds little to the estimate. Figure 5.11 shows the same "
      "result on a phone."),
    F("reports/thesis_build/figures/dash_predictor.png", "Maize Yield Predictor: inputs filled from the "
      "district's latest survey (left) and the estimate with its error range, comparisons and the "
      "warning about the year (right).", 14.0),
    F("reports/thesis_build/figures/dash_phone.png", "The predictor's result on a phone-sized screen.", 6.5),
    P("**Scenarios and risk.** In the What-if Simulator, raising the share of plots with mineral fertilizer by "
      "10 points in every district raises the model's average estimate for Season A 2027 by 27 kg/ha, about "
      "6,500 tonnes of maize at the latest harvested areas, with the largest gain in Nyagatare. This is "
      "smaller than the +125 kg/ha per 15.5 points found by the panel regression, because the prediction "
      "model also uses last year's yield and is shrunk by its penalty; the two numbers answer different "
      "questions. On the Risk & Decision Support page (Figure 5.12), one district is in the High category "
      "(Nyarugenge), 13 are Moderate and 16 Low."),
    F("reports/thesis_build/figures/dash_risk.png", "Risk & Decision Support: categories by district and the "
      "flags behind them.", 15.0),
    P("**A finding from the dashboard analysis.** Comparing each district's poor seasons (lowest quarter of "
      "its own yields) with its other seasons showed that poor seasons were on average 24 mm wetter, not "
      "drier (p = 0.012). Within districts, the strongest climate association with yield was a warmer "
      "minimum temperature (r = +0.21). Together with the panel regression, this suggests that in Rwanda's "
      "cool highlands, cold and wet seasons, rather than drought, are the more common problem for maize at "
      "district level."),

    H2("Discussion"),
    P("**Did the project meet its objectives?** The pipeline integrates the three sources into a complete, "
      "validated dataset and reproduces every result exactly from the raw files. This is the main contribution, "
      "and it fully meets Objectives 2 and 3. The models were trained and evaluated as planned, on unseen years "
      "and unseen districts (Objective 4), and the results were interpreted with a panel regression "
      "(Objective 5). The dashboard (Objective 6) works and is tested, but its usefulness has not yet been "
      "judged by the people it is meant for."),
    P("**What did validation change?** Validating the pipeline against the source files was not a formality. "
      "It showed that seven values previously treated as missing, and filled with a district average, were in "
      "fact genuine zeros or could be read from the source. It also showed that the farmer-based fertilizer "
      "measure changes definition in 2023. Correcting both changed the panel results: the inorganic "
      "fertilizer coefficient fell from about +155 to +125 kg/ha, and the irrigation coefficient lost "
      "significance in the main model. The main conclusions survived, but their size and certainty did not. "
      "This illustrates why the integration step deserves as much attention as the model."),
    P("**What do the model results mean?** The initial hypothesis was that models using climate and practices "
      "would beat all baselines. This was only partly true. The models clearly beat the average rules, but not "
      "the persistence rule \"same as last year\", although that difference may be due to chance. This is not "
      "a failure of the pipeline; it is what the pipeline revealed about the data. District yields in Rwanda "
      "are highly persistent, and much of what makes a district's yield high or low is constant over time: "
      "soil, altitude, market access and farming culture. Once these are captured, by district indicators or by "
      "last year's yield, little variation remains for other variables to explain. The unseen-district test "
      "confirms this from the other side: when district history is removed, the climate and practice variables "
      "alone barely improve on the national average of the season."),
    P("**Why does climate not help?** This contrasts with studies in which climate was among the most important "
      "predictors [@jeong2016; @muthoni2021]. Several explanations are likely. Those studies covered large "
      "climatic gradients across countries or used plot-level data, whereas this study examines year-to-year "
      "changes within Rwandan districts. District averages of rainfall over a whole season are coarse: a "
      "district can contain both highlands and valleys, and the average hides local dry spells and planting "
      "dates. Finally, with only 360 training rows, six extra climate columns give the model more opportunity "
      "to fit noise. The panel regression confirms that climate carries some signal, since it is jointly "
      "significant, but the signal is too weak to improve prediction."),
    P("**How do the results compare with other work?** The best error of about 223 kg/ha, or 16 percent of the "
      "mean yield (a MAPE of 10.5 percent), is slightly above the range reported by Jeong et al. for Random "
      "Forest (6 to 14 percent of the mean) [@jeong2016], although their evaluation used random splits, which "
      "are easier than a test on future years. It is far lower than the 700 kg/ha reported by Fankhauser et al. for Rwanda [@fankhauser2025], "
      "but the two are not directly comparable: they estimated yields for individual fields at 10 m "
      "resolution, while this study estimates district averages, which are much smoother. The finding that a "
      "careful baseline is hard to beat supports the call of Paudel et al. for strict, reusable evaluation "
      "workflows [@paudel2021]."),
    P("**What do the associations mean in practice?** The inorganic fertilizer result is consistent with "
      "Rwanda's policy of promoting fertilizer under the Crop Intensification Program [@minagri_psta]: within "
      "the same district, seasons in which a larger share of plots received inorganic fertilizer had higher "
      "yields. The negative irrigation coefficient should not be read as irrigation reducing yield. The SAS "
      "measures irrigation by farmers for any crop, not specifically for maize, and irrigation tends to be more "
      "common where conditions are difficult. All coefficients are associations; districts that use more "
      "fertilizer may also differ in other ways that were not measured."),
    P("**The 2024 Season A rise.** The average Season A yield rose from 1,537 kg/ha in 2023 to 1,846 kg/ha in "
      "2024, and 27 of the 30 districts rose. The integrated data make it possible to rule out several "
      "explanations. It was not the weather: Season A 2024 was the second driest of 14 seasons in the CHIRPS "
      "record. It was not fertilizer: the share of plots with inorganic fertilizer barely changed (28 to 29 "
      "percent), and the farmer measure had already risen in 2023, when yield stayed flat. It was not a change "
      "in sample size, since the 2023 and 2024 surveys both used 1,200 segments. A change in how yield was "
      "measured, or a factor the data do not capture, such as seed, prices or policy, cannot be ruled out. "
      "Most of the Season A prediction error stems from this rise. It is a good example of the value of an "
      "integrated dataset: it turns an anomaly into specific questions that can be put to the data provider."),
    P("**What did building the dashboard teach?** Putting the model in front of users forced questions that "
      "the evaluation alone had not raised. The first was which model to show: because no model had been "
      "saved, it would have been easy to train a new one, but its accuracy would have been unknown. "
      "Rebuilding and checking the evaluated model keeps the promise made in Chapter 3 that every number "
      "shown can be traced to a tested result. The second was how to be honest about uncertainty. The "
      "measured error range is wide, especially in Season A, and the dashboard shows it next to every "
      "estimate rather than a single confident number. This follows the advice of Rose et al. that "
      "decision-support tools should show their limits [@rose2016]. The third was that the model's response "
      "to weather is small. Rather than hide this, the predictor states it, because a farmer who expects the "
      "weather setting to change the estimate a lot deserves to know why it does not. Finally, the "
      "dashboard's explanations show that, for a year such as 2027, much of the estimate comes from extending "
      "the trend of 2019 to 2023. This is the model's weakest assumption, and the dashboard flags it."),

    H2("Limitation of the Findings"),
    B([
        "**Small dataset.** With 480 rows, 30 districts and 8 years, the test set has 120 rows, and some "
        "differences between models cannot be distinguished from chance.",
        "**District averages.** Climate is averaged over each district and season, which hides local weather "
        "and differences in planting dates.",
        "**Assumed growth stages.** Flowering months are based on the SAS crop calendar, not on observed "
        "planting dates.",
        "**Changes in survey definitions.** Fertilizer by farmers jumps in 2023 (organic from 61 to 86 percent, "
        "inorganic from 33 to 55 percent), and inorganic fertilizer by plots, used here, jumps in 2025 (29 to "
        "54 percent). Irrigation by farmers rises from 3 to 9 percent between 2019 and 2020, when the source "
        "table changes. These shifts may reflect changes in definition rather than real changes on farms.",
        "**Survey estimates.** SAS yields are estimates from a sample and carry their own sampling error.",
        "**Tree models cannot extrapolate.** Random Forest and Gradient Boosting cannot predict yields above "
        "those seen in training, which limits them when yields jump.",
        "**Post-hoc feature sets.** Feature sets E to G were added after seeing the first results. This is "
        "reported openly, and the rolling check and the unseen-district test, which does not use them, reduce "
        "the risk that the conclusions depend on that choice.",
        "**Association, not causation.** The panel regression controls for many confounders but cannot prove "
        "that a practice causes higher yield.",
        "**Dashboard not yet tested with users.** The dashboard has passed its automatic and visual tests, but "
        "no farmer or officer has used it yet, so its usefulness and clarity are not proven.",
        "**District, not field, estimates.** The predictor estimates a district average. The farming inputs "
        "are district shares, not one farmer's choices, and the harvest shown for a field is that average "
        "multiplied by the field's area.",
        "**Translations and hosting.** The Kinyarwanda and French text was written for this prototype and still "
        "needs review by agricultural extension staff. The government analysis pages are in English only. "
        "The dashboard runs on a laptop and has not been hosted for public use.",
    ]),
]


CH6 = [
    H1("CONCLUSION AND FUTURE WORK"),

    H2("Summary of the Project"),
    P("This thesis implemented a reproducible data integration pipeline for machine-learning-based estimation "
      "of maize yield in Rwanda. The pipeline reads the NISR Seasonal Agricultural Survey workbooks, whose "
      "layouts change every year, together with daily CHIRPS rainfall and ERA5-Land temperature. It verifies "
      "every raw file against a recorded checksum, cleans and aligns the sources under explicit rules for "
      "missing values, zeros, repairs, duplicates and definitions, and joins them into one dataset of 480 "
      "district-seasons for 2018 to 2025. A validation stage runs 23 checks before any model is trained. The "
      "whole process, from the raw files to the figures, runs with one command, and a complete rerun "
      "reproduced every result exactly."),
    P("The integrated dataset was used to train Ridge regression, Random Forest and Gradient Boosting models. "
      "Tested on 2024 and 2025, the best models estimated district yield with an error of about 223 to "
      "257 kg/ha, clearly better than the district average but not significantly different from the rule "
      "\"same as last year\". For districts the models had never seen, the best error was 321 kg/ha, almost "
      "the same as the national average of the season. Seasonal climate summaries did not improve the "
      "estimates once the district was known, a result confirmed by a bootstrap test and a rolling check over "
      "six years. A panel regression showed that, within districts, a larger share of plots receiving "
      "inorganic fertilizer is robustly associated with higher yield."),
    P("Finally, the validated data and the evaluated model were brought together in a decision-support "
      "dashboard, Rwanda Maize Intelligence. Farmers can open it without an account, in Kinyarwanda, English "
      "or French, to see their district and estimate a coming season's yield; officers sign in to explore "
      "national and district results, risks and scenarios, and to download reports. The dashboard uses the "
      "saved model only after checking it against the evaluated test predictions, and it shows every "
      "estimate with its measured error range and an exact explanation."),
    P("Working on this project in my final year taught me that most of the effort, and most of the value, "
      "lies before and after the model: in getting the data right and checkable, and in presenting the "
      "results honestly to the people who might act on them. Several of the most useful findings were "
      "things that did not work as I first expected, such as models that could not beat \"same as last "
      "year\" and climate variables that did not help. I have tried to report them as clearly as the "
      "results that did."),

    H2("Achievement and Objectives"),
    B([
        "**Objective 1 (literature review): Achieved.** Chapter 2 reviewed the background and five related "
        "studies, and identified the lack of reproducible pipelines built on official Rwandan statistics.",
        "**Objective 2 (integration pipeline): Achieved.** The pipeline combines the three sources into a "
        "complete dataset of 480 district-seasons, with checked one-to-one joins, an extraction log, a "
        "value-repair log, a data dictionary and a validation stage of 23 checks, all of which pass.",
        "**Objective 3 (reproducibility): Achieved.** One command runs every stage; raw files are verified by "
        "SHA-256 checksums; versions and seeds are fixed; 11 pipeline tests pass; and a full rerun reproduced "
        "the dataset, all result tables and all figures exactly. The climate extraction is written as code but "
        "has not yet been rerun against the archived files, so that step is documented rather than verified.",
        "**Objective 4 (models and evaluation): Achieved.** Three model families and seven feature sets were "
        "evaluated on unseen years and unseen districts against simple baselines, with a rolling check and a "
        "bootstrap test, and with all preprocessing fitted inside the training folds.",
        "**Objective 5 (interpretation and future work): Achieved.** The panel regression measured the "
        "associations and their robustness, the 2024 Season A rise was analysed, and recommendations are given "
        "below.",
        "**Objective 6 (decision-support dashboard): Achieved as a tested prototype.** The dashboard has 19 "
        "pages in two portals, uses the evaluated model, and passes 67 automatic tests. Its evaluation with "
        "farmers and officers is planned for the spring semester of 2027, before I graduate in August 2027.",
    ]),

    H2("Limitations"),
    P("The main limitations are the size of the data, the coarse district-level climate summaries, and the "
      "reliance on survey estimates whose definitions changed in some years. The climate extraction depends on "
      "Google Earth Engine and on providers that may reprocess their data, which is why the pipeline starts "
      "from archived, checksummed exports. The raw data cannot be shared in the repository, so a new user must "
      "download them, although the manifest shows whether they hold the same files. The project estimates "
      "yields from survey data; the dashboard's predictor estimates a coming season only by assuming the "
      "district's latest practices and its usual weather, and by extending the trend of the training years, "
      "so it is not yet an early forecasting system. The dashboard itself is a prototype that has not yet "
      "been used by farmers or officers."),

    H2("Recommendation for Future Work"),
    P("Some of this work is planned for the remaining months of my studies, before graduation in August "
      "2027; the rest is recommended for anyone who continues the project."),
    B([
        "**Evaluate the dashboard with its users (planned, spring 2027).** Ask a small group of farmers, a "
        "cooperative and district agronomists to use the farmer portal and the predictor, and ask officers to "
        "use the government portal, then measure whether they understand the estimates and their uncertainty, "
        "and improve the pages accordingly.",
        "**Review the translations (planned, spring 2027).** Have the Kinyarwanda and French text checked by "
        "agricultural extension staff, and translate the government analysis pages.",
        "**Add more SAS variables.** The workbooks already contain improved seed use, pesticide use, pure versus "
        "mixed cropping and area under erosion control. Because table locations are recorded in one place, "
        "these can be added with little effort.",
        "**Add static district variables.** Elevation and soil properties could help models generalise to "
        "unseen districts and explain why districts differ.",
        "**Use finer climate and vegetation data.** Satellite vegetation indices, and climate averaged only over "
        "maize-growing areas, for example using the maize maps of Fankhauser et al., could capture the signal "
        "that district averages miss.",
        "**Move towards early forecasting.** Using only data available before harvest would turn the pipeline "
        "into a forecasting tool for food-security planning.",
        "**Host the dashboard.** Deploying the dashboard on a server, with district boundaries that may be "
        "redistributed, would let users reach it without installing anything.",
        "**Verify the climate extraction.** Rerunning the Earth Engine export and comparing it with the archived "
        "files would verify the whole chain from gridded data to results.",
        "**Work with NISR.** Ask whether the yield measurement changed in SAS 2024 and whether the 2023 and 2025 "
        "fertilizer shifts reflect changes in definition, and propose publishing the survey tables in a "
        "machine-readable format with stable table identifiers.",
        "**Automate updates.** Run the tests and the pipeline automatically whenever new data are added, for "
        "example with a continuous-integration service.",
    ]),
]
