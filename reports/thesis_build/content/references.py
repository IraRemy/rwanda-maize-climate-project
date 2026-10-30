"""IEEE-style reference entries, keyed by the citation keys used in the chapters.

build_thesis.py numbers them in order of first citation and lists only the cited ones.
Accessed dates for online sources follow the department guideline (IEEE with URL and access date).
"""

ACCESSED = "Oct. 7, 2026"

REFERENCES = {
    # --- Rwanda context and data providers
    "minagri_psta": "Ministry of Agriculture and Animal Resources (MINAGRI), \"Fifth Strategic Plan for "
                    "Agriculture Transformation (PSTA 5), 2024/25-2028/29,\" Government of Rwanda, Kigali, "
                    "2024. [Online]. Available: https://www.minagri.gov.rw/. [Accessed: " + ACCESSED + "].",
    "nisr_sas2025": "National Institute of Statistics of Rwanda (NISR), \"Seasonal Agricultural Survey 2025: "
                    "Annual report and tables,\" NISR, Kigali, Rwanda, 2025. [Online]. Available: "
                    "https://www.statistics.gov.rw/. [Accessed: " + ACCESSED + "].",
    "nisr_sas2023": "National Institute of Statistics of Rwanda (NISR), \"Seasonal Agricultural Survey - 2023 "
                    "Annual Report (agricultural year 2022/2023: Seasons A, B and C),\" NISR, Kigali, Rwanda, "
                    "2024. [Online]. Available: https://www.statistics.gov.rw/publication/"
                    "seasonal-agricultural-survey-2023-annual-report. [Accessed: Oct. 12, 2026].",
    "funk2015": "C. Funk et al., \"The climate hazards infrared precipitation with stations - a new "
                "environmental record for monitoring extremes,\" Scientific Data, vol. 2, Art. no. 150066, 2015.",
    "munoz2021": "J. Muñoz-Sabater et al., \"ERA5-Land: A state-of-the-art global reanalysis dataset for land "
                 "applications,\" Earth System Science Data, vol. 13, no. 9, pp. 4349-4383, 2021.",
    "gorelick2017": "N. Gorelick, M. Hancher, M. Dixon, S. Ilyushchenko, D. Thau, and R. Moore, \"Google Earth "
                    "Engine: Planetary-scale geospatial analysis for everyone,\" Remote Sensing of Environment, "
                    "vol. 202, pp. 18-27, 2017.",
    "gadm": "GADM, \"GADM database of global administrative areas, version 4.1,\" 2022. [Online]. Available: "
            "https://gadm.org/. [Accessed: " + ACCESSED + "].",

    # --- climate and crops
    "schlenker2010": "W. Schlenker and D. B. Lobell, \"Robust negative impacts of climate change on African "
                     "agriculture,\" Environmental Research Letters, vol. 5, no. 1, Art. no. 014010, 2010.",
    "lobell2011": "D. B. Lobell, W. Schlenker, and J. Costa-Roberts, \"Climate trends and global crop production "
                  "since 1980,\" Science, vol. 333, no. 6042, pp. 616-620, 2011.",
    "cairns2013": "J. E. Cairns et al., \"Adapting maize production to climate change in sub-Saharan Africa,\" "
                  "Food Security, vol. 5, no. 3, pp. 345-360, 2013.",

    # --- related work (five reviewed studies + preprint)
    "vanklompenburg2020": "T. van Klompenburg, A. Kassahun, and C. Catal, \"Crop yield prediction using machine "
                          "learning: A systematic literature review,\" Computers and Electronics in Agriculture, "
                          "vol. 177, Art. no. 105709, 2020.",
    "jeong2016": "J. H. Jeong et al., \"Random forests for global and regional crop yield predictions,\" PLoS ONE, "
                 "vol. 11, no. 6, Art. no. e0156571, 2016, doi: 10.1371/journal.pone.0156571.",
    "paudel2021": "D. Paudel, H. Boogaard, A. de Wit, S. Janssen, S. Osinga, C. Pylianidis, and I. N. Athanasiadis, "
                  "\"Machine learning for large-scale crop yield forecasting,\" Agricultural Systems, vol. 187, "
                  "Art. no. 103016, 2021, doi: 10.1016/j.agsy.2020.103016.",
    "muthoni2021": "F. K. Muthoni, C. Thierfelder, B. T. Mudereri, J. Manda, M. Bekunda, and I. Hoeschle-Zeledon, "
                   "\"Machine learning model accurately predict maize grain yields in conservation agriculture "
                   "systems in southern Africa,\" in Proc. 9th Int. Conf. Agro-Geoinformatics, Shenzhen, China, "
                   "2021, pp. 1-5.",
    "fankhauser2025": "K. Fankhauser, E. Thomas, C. Brook, A. Gatera, and Z. Mehrabi, \"High-resolution "
                      "wall-to-wall time series of seasonal maize area and yield for Rwanda over 2019-2023,\" "
                      "Environmental Research: Food Systems, vol. 2, no. 4, Art. no. 045003, 2025, "
                      "doi: 10.1088/2976-601X/ae033c.",
    "fankhauser2024": "K. Fankhauser, E. Thomas, and Z. Mehrabi, \"Satellite monitoring uncovers progress but large "
                      "disparities in doubling crop yields,\" arXiv preprint arXiv:2411.03322, 2024. [Online]. "
                      "Available: https://arxiv.org/abs/2411.03322. [Accessed: " + ACCESSED + "].",
    "shahhosseini2021": "M. Shahhosseini, G. Hu, I. Huber, and S. V. Archontoulis, \"Coupling machine learning and "
                        "crop modeling improves crop yield prediction in the US Corn Belt,\" Scientific Reports, "
                        "vol. 11, Art. no. 1606, 2021, doi: 10.1038/s41598-020-80820-1.",

    # --- data integration and reproducibility
    "doan2012": "A. Doan, A. Halevy, and Z. Ives, Principles of Data Integration. Waltham, MA, USA: Morgan "
                "Kaufmann, 2012.",
    "rahm2000": "E. Rahm and H. H. Do, \"Data cleaning: Problems and current approaches,\" IEEE Data Engineering "
                "Bulletin, vol. 23, no. 4, pp. 3-13, 2000.",
    "wickham2014": "H. Wickham, \"Tidy data,\" Journal of Statistical Software, vol. 59, no. 10, pp. 1-23, 2014.",
    "peng2011": "R. D. Peng, \"Reproducible research in computational science,\" Science, vol. 334, no. 6060, "
                "pp. 1226-1227, 2011.",
    "sandve2013": "G. K. Sandve, A. Nekrutenko, J. Taylor, and E. Hovig, \"Ten simple rules for reproducible "
                  "computational research,\" PLoS Computational Biology, vol. 9, no. 10, Art. no. e1003285, 2013.",
    "wilkinson2016": "M. D. Wilkinson et al., \"The FAIR Guiding Principles for scientific data management and "
                     "stewardship,\" Scientific Data, vol. 3, Art. no. 160018, 2016.",
    "kluyver2016": "T. Kluyver et al., \"Jupyter Notebooks - a publishing format for reproducible computational "
                   "workflows,\" in Positioning and Power in Academic Publishing: Players, Agents and Agendas, "
                   "F. Loizides and B. Schmidt, Eds. Amsterdam: IOS Press, 2016, pp. 87-90.",
    "chapman2000": "P. Chapman et al., \"CRISP-DM 1.0: Step-by-step data mining guide,\" SPSS Inc., 2000.",

    # --- methods
    "hoerl1970": "A. E. Hoerl and R. W. Kennard, \"Ridge regression: Biased estimation for nonorthogonal "
                 "problems,\" Technometrics, vol. 12, no. 1, pp. 55-67, 1970.",
    "breiman2001": "L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.",
    "friedman2001": "J. H. Friedman, \"Greedy function approximation: A gradient boosting machine,\" Annals of "
                    "Statistics, vol. 29, no. 5, pp. 1189-1232, 2001.",
    "hastie2009": "T. Hastie, R. Tibshirani, and J. Friedman, The Elements of Statistical Learning: Data Mining, "
                  "Inference, and Prediction, 2nd ed. New York, NY, USA: Springer, 2009.",
    "fisher2019": "A. Fisher, C. Rudin, and F. Dominici, \"All models are wrong, but many are useful: Learning a "
                  "variable's importance by studying an entire class of prediction models simultaneously,\" "
                  "Journal of Machine Learning Research, vol. 20, no. 177, pp. 1-81, 2019.",
    "roberts2017": "D. R. Roberts et al., \"Cross-validation strategies for data with temporal, spatial, "
                   "hierarchical, or phylogenetic structure,\" Ecography, vol. 40, no. 8, pp. 913-929, 2017.",
    "kaufman2012": "S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, \"Leakage in data mining: Formulation, "
                   "detection, and avoidance,\" ACM Transactions on Knowledge Discovery from Data, vol. 6, no. 4, "
                   "Art. no. 15, 2012.",
    "bergmeir2012": "C. Bergmeir and J. M. Benítez, \"On the use of cross-validation for time series predictor "
                    "evaluation,\" Information Sciences, vol. 191, pp. 192-213, 2012.",
    "hyndman2021": "R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. Melbourne, "
                   "Australia: OTexts, 2021. [Online]. Available: https://otexts.com/fpp3/. [Accessed: "
                   + ACCESSED + "].",
    "efron1993": "B. Efron and R. J. Tibshirani, An Introduction to the Bootstrap. New York, NY, USA: Chapman & "
                 "Hall, 1993.",
    "wooldridge2010": "J. M. Wooldridge, Econometric Analysis of Cross Section and Panel Data, 2nd ed. Cambridge, "
                      "MA, USA: MIT Press, 2010.",
    "cameron2015": "A. C. Cameron and D. L. Miller, \"A practitioner's guide to cluster-robust inference,\" "
                   "Journal of Human Resources, vol. 50, no. 2, pp. 317-372, 2015.",

    # --- software
    "vanrossum2009": "G. van Rossum and F. L. Drake, Python 3 Reference Manual. Scotts Valley, CA, USA: "
                     "CreateSpace, 2009.",
    "mckinney2010": "W. McKinney, \"Data structures for statistical computing in Python,\" in Proc. 9th Python in "
                    "Science Conf. (SciPy 2010), Austin, TX, USA, 2010, pp. 56-61.",
    "harris2020": "C. R. Harris et al., \"Array programming with NumPy,\" Nature, vol. 585, no. 7825, "
                  "pp. 357-362, 2020.",
    "pedregosa2011": "F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" Journal of Machine "
                     "Learning Research, vol. 12, pp. 2825-2830, 2011.",
    "seabold2010": "S. Seabold and J. Perktold, \"Statsmodels: Econometric and statistical modeling with Python,\" "
                   "in Proc. 9th Python in Science Conf. (SciPy 2010), Austin, TX, USA, 2010, pp. 92-96.",
    "hunter2007": "J. D. Hunter, \"Matplotlib: A 2D graphics environment,\" Computing in Science & Engineering, "
                  "vol. 9, no. 3, pp. 90-95, 2007.",
    "pytest": "H. Krekel et al., \"pytest: helps you write better programs,\" 2004-2026. [Online]. Available: "
              "https://pytest.org/. [Accessed: " + ACCESSED + "].",
    "streamlit": "Streamlit Inc., \"Streamlit: A faster way to build and share data apps,\" 2019-2026. [Online]. "
                 "Available: https://streamlit.io/. [Accessed: Oct. 30, 2026].",
    "plotly": "Plotly Technologies Inc., \"Collaborative data science,\" Montréal, QC, Canada, 2015. [Online]. "
              "Available: https://plot.ly. [Accessed: Oct. 30, 2026].",

    # --- decision support and explanation
    "few2006": "S. Few, Information Dashboard Design: The Effective Visual Communication of Data. Sebastopol, "
               "CA, USA: O'Reilly Media, 2006.",
    "rose2016": "D. C. Rose et al., \"Decision support tools for agriculture: Towards effective design and "
                "delivery,\" Agricultural Systems, vol. 149, pp. 165-174, 2016.",
    "lundberg2017": "S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in "
                    "Advances in Neural Information Processing Systems 30 (NIPS 2017), Long Beach, CA, USA, 2017, "
                    "pp. 4765-4774.",
}
