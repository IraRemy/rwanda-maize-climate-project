"""
Text of the dashboard in Rwanda's three official languages: English, Kinyarwanda, French.

Every string is a tuple (English, Kinyarwanda, French). A missing translation falls back to
English. Placeholders in braces are filled by t(key, name=value).
"""

import streamlit as st

LANGUAGES = {"en": "English", "rw": "Kinyarwanda", "fr": "Français"}
_INDEX = {code: i for i, code in enumerate(LANGUAGES)}

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "rw": ["Mutarama", "Gashyantare", "Werurwe", "Mata", "Gicurasi", "Kamena", "Nyakanga",
           "Kanama", "Nzeri", "Ukwakira", "Ugushyingo", "Ukuboza"],
    "fr": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.",
           "nov.", "déc."],
}

STRINGS = {
    # --- app shell -----------------------------------------------------------
    "app_title": ("Maize Yield Rwanda", "Umusaruro w'Ibigori mu Rwanda", "Rendement du maïs au Rwanda"),
    "language": ("Language", "Ururimi", "Langue"),
    "nav_national": ("National overview", "Igihugu cyose", "Vue nationale"),
    "nav_district": ("District profile", "Umwirondoro w'akarere", "Profil du district"),
    "nav_quality": ("Data quality", "Ubuziranenge bw'amakuru", "Qualité des données"),
    "nav_models": ("Model evaluation", "Isuzuma rya modeli", "Évaluation des modèles"),
    "season_now": ("Today: <b>Season {season} {year}</b> is in the field ({stage}).",
                   "Uyu munsi: <b>Igihembwe {season} {year}</b> kiri mu murima ({stage}).",
                   "Aujourd'hui : <b>Saison {season} {year}</b> est au champ ({stage})."),
    "stage_planting": ("planting", "igihe cyo gutera", "semis"),
    "stage_growing": ("crop growing", "ibihingwa birakura", "croissance"),
    "stage_harvest": ("harvest", "igihe cyo gusarura", "récolte"),
    "stage_marshland": ("marshlands only, not in this dataset", "mu bishanga gusa, ntikiri muri aya makuru",
                        "marais seulement, hors de ces données"),
    "season_latest": ("Latest survey data: Season {season} {year}.",
                      "Amakuru aheruka y'ubushakashatsi: Igihembwe {season} {year}.",
                      "Dernières données d'enquête : Saison {season} {year}."),
    "sources": ("Data: NISR SAS 2018-2025, CHIRPS, ERA5-Land",
                "Amakuru: NISR SAS 2018-2025, CHIRPS, ERA5-Land",
                "Données : NISR SAS 2018-2025, CHIRPS, ERA5-Land"),
    "last_run": ("Last pipeline run", "Byavuguruwe bwa nyuma", "Dernière exécution du pipeline"),
    "no_outputs": ("Pipeline outputs not found. Run `python main.py` from the project root first.",
                   "Amadosiye ya pipeline ntaboneka. Banza ukoreshe `python main.py`.",
                   "Résultats du pipeline introuvables. Lancez d'abord `python main.py`."),

    # --- shared --------------------------------------------------------------
    "season": ("Season", "Igihembwe", "Saison"),
    "season_x": ("Season {season}", "Igihembwe {season}", "Saison {season}"),
    "year": ("Year", "Umwaka", "Année"),
    "district": ("District", "Akarere", "District"),
    "no_previous": ("first year in the data", "umwaka wa mbere mu makuru", "première année des données"),
    "same_as": ("same as {year}", "kimwe na {year}", "comme en {year}"),
    "vs_year": ("{pct}% vs {year} ({value})", "{pct}% ugereranyije na {year} ({value})",
                "{pct} % par rapport à {year} ({value})"),
    "national_average": ("National average", "Impuzandengo y'igihugu", "Moyenne nationale"),
    "same_as_last_year": ("Same as last year", "Kimwe n'umwaka ushize", "Comme l'an dernier"),
    "average": ("Avg", "Impuzandengo", "Moy."),
    "days": ("days", "iminsi", "jours"),
    "variable": ("Variable", "Igipimo", "Variable"),
    "source": ("Source", "Inkomoko", "Source"),

    # --- national overview ---------------------------------------------------
    "national_sub": ("Maize yield across Rwanda's 30 districts",
                     "Umusaruro w'ibigori mu turere 30 tw'u Rwanda",
                     "Rendement du maïs dans les 30 districts du Rwanda"),
    "kpi_avg": ("Average yield, Season {season} {year}", "Umusaruro mpuzandengo, Igihembwe {season} {year}",
                "Rendement moyen, Saison {season} {year}"),
    "kpi_range": ("District range, Season {season} {year}",
                  "Ikinyuranyo cy'uturere, Igihembwe {season} {year}",
                  "Écart entre districts, Saison {season} {year}"),
    "kpi_range_note": ("kg/ha across 30 districts", "kg/ha mu turere 30", "kg/ha sur 30 districts"),
    "kpi_checks": ("Data checks", "Igenzura ry'amakuru", "Contrôles des données"),
    "checks_passed": ("{passed} / {total} passed", "{passed} / {total} byatsinze", "{passed} / {total} réussis"),
    "checks_note": ("Raw files match checksums", "Amadosiye y'ibanze ahuye n'ibimenyetso byayo",
                    "Les fichiers bruts correspondent aux sommes de contrôle"),
    "checks_failed": ("At least one check failed: see Data quality.",
                      "Hari igenzura ritatsinze: reba Ubuziranenge bw'amakuru.",
                      "Au moins un contrôle a échoué : voir Qualité des données."),
    "map_title": ("Average yield by district, Season {season} {year}",
                  "Umusaruro mpuzandengo ku karere, Igihembwe {season} {year}",
                  "Rendement moyen par district, Saison {season} {year}"),
    "map_sub": ("kg/ha · tap a district to open its profile",
                "kg/ha · kanda ku karere urebe umwirondoro wako",
                "kg/ha · touchez un district pour ouvrir son profil"),
    "open_profile": ("Open a district profile", "Fungura umwirondoro w'akarere", "Ouvrir le profil d'un district"),
    "choose_district": ("Choose a district", "Hitamo akarere", "Choisir un district"),
    "rank_title": ("Highest and lowest districts", "Uturere twa mbere n'utwa nyuma",
                   "Districts les plus hauts et les plus bas"),
    "rank_sub": ("Average yield 2018-2025, both seasons, kg/ha",
                 "Umusaruro mpuzandengo 2018-2025, ibihembwe byombi, kg/ha",
                 "Rendement moyen 2018-2025, deux saisons, kg/ha"),
    "see_all": ("See all {n} districts", "Reba uturere {n} twose", "Voir les {n} districts"),
    "prov_title": ("Province averages, Season {season} {year}",
                   "Impuzandengo z'intara, Igihembwe {season} {year}",
                   "Moyennes par province, Saison {season} {year}"),
    "trend_title": ("National average yield by season", "Umusaruro mpuzandengo w'igihugu ku gihembwe",
                    "Rendement moyen national par saison"),
    "jump_title": ("Season {season} {year}: {value} kg/ha ({pct}%), same direction in {moved} of 30 districts.",
                   "Igihembwe {season} {year}: {value} kg/ha ({pct}%), mu turere {moved} kuri 30.",
                   "Saison {season} {year} : {value} kg/ha ({pct} %), même sens dans {moved} districts sur 30."),
    "jump_body": ("Season rainfall ranks {rain_rank} of {n_years} (1 = driest); plots with inorganic "
                  "fertilizer {fert_before}% → {fert_now}%. If neither explains the change, ask NISR "
                  "whether the yield measurement changed.",
                  "Imvura y'igihembwe iri ku mwanya wa {rain_rank} mu {n_years} (1 = nke cyane); imirima "
                  "ifite ifumbire mvaruganda {fert_before}% → {fert_now}%. Niba ibi bitabisobanura, baza "
                  "NISR niba uburyo bwo gupima umusaruro bwarahindutse.",
                  "La pluie de la saison se classe {rain_rank} sur {n_years} (1 = la plus sèche) ; parcelles "
                  "avec engrais minéral {fert_before} % → {fert_now} %. Si rien ne l'explique, demandez au "
                  "NISR si la mesure du rendement a changé."),
    "assoc_title": ("What goes with higher yield?", "Ni iki kijyana n'umusaruro mwinshi?",
                    "Qu'est-ce qui va avec un meilleur rendement ?"),
    "assoc_sub": ("Within the same district, after removing national shocks",
                  "Mu karere kamwe, nyuma yo gukuraho impinduka z'igihugu cyose",
                  "Dans un même district, après retrait des chocs nationaux"),
    "assoc_per_sd": ("per +{sd} {unit} (one standard deviation).",
                     "kuri +{sd} {unit} (impinduka imwe isanzwe).",
                     "pour +{sd} {unit} (un écart-type)."),
    "assoc_holds": ("Holds in {holds} of {versions} robustness checks.",
                    "Bigumaho mu isuzuma {holds} kuri {versions}.",
                    "Tient dans {holds} contrôles de robustesse sur {versions}."),
    "no_clear": ("No clear association", "Nta sano rigaragara", "Pas d'association claire"),
    "assoc_caveat": ("These are associations, not proof of cause. Details on the Model evaluation page.",
                     "Aya ni amasano, si gihamya y'icyateye. Ibisobanuro biri ku Isuzuma rya modeli.",
                     "Ce sont des associations, pas des preuves de cause. Détails dans Évaluation des modèles."),
    "export_briefing": ("Download briefing (print to PDF)", "Kuramo incamake (icapwa nka PDF)",
                        "Télécharger la note (imprimer en PDF)"),
    "export_help": ("Open the file in a browser and print it as PDF.",
                    "Fungura dosiye muri mushakisha, hanyuma uyicape nka PDF.",
                    "Ouvrez le fichier dans un navigateur et imprimez-le en PDF."),
    "briefing_title": ("Maize yield briefing, Season {season} {year}",
                       "Incamake y'umusaruro w'ibigori, Igihembwe {season} {year}",
                       "Note sur le rendement du maïs, Saison {season} {year}"),
    "briefing_top": ("Highest districts", "Uturere dufite umusaruro mwinshi", "Districts les plus hauts"),
    "briefing_low": ("Lowest districts", "Uturere dufite umusaruro muke", "Districts les plus bas"),

    # --- district profile ----------------------------------------------------
    "kpi_yield": ("Yield, Season {season} {year}", "Umusaruro, Igihembwe {season} {year}",
                  "Rendement, Saison {season} {year}"),
    "national_avg_is": ("national average {value}", "impuzandengo y'igihugu {value}", "moyenne nationale {value}"),
    "kpi_area": ("Harvested area", "Ubuso bwasaruwe", "Superficie récoltée"),
    "kpi_area_note": ("Maize, Season {season} {year}", "Ibigori, Igihembwe {season} {year}",
                      "Maïs, Saison {season} {year}"),
    "kpi_fert": ("Plots with inorganic fertilizer", "Imirima ifite ifumbire mvaruganda",
                 "Parcelles avec engrais minéral"),
    "kpi_fert_note": ("Organic: {organic}% of plots", "Imborera: {organic}% by'imirima",
                      "Organique : {organic} % des parcelles"),
    "measure_flag": ("The national plot measure jumps in {year} ({before}% to {now}%): compare with care.",
                     "Ku rwego rw'igihugu iki gipimo gisimbuka muri {year} ({before}% kugera {now}%): "
                     "gereranya witonze.",
                     "La mesure nationale par parcelle saute en {year} ({before} % à {now} %) : "
                     "comparer avec prudence."),
    "kpi_irrigation": ("Farmers using irrigation", "Abahinzi buhira", "Agriculteurs qui irriguent"),
    "kpi_irrigation_note": ("Any crop, not only maize", "Igihingwa icyo ari cyo cyose, si ibigori gusa",
                            "Toute culture, pas seulement le maïs"),
    "history_title": ("Yield history, Season {season} (kg/ha)", "Amateka y'umusaruro, Igihembwe {season} (kg/ha)",
                      "Historique du rendement, Saison {season} (kg/ha)"),
    "history_text": ("{district} was above the national average in {above} of {n} years. The {province} "
                     "average for Season {season} {year} is {prov} kg/ha.",
                     "{district} yarushije impuzandengo y'igihugu mu myaka {above} kuri {n}. Impuzandengo "
                     "ya {province} mu Gihembwe {season} {year} ni {prov} kg/ha.",
                     "{district} a dépassé la moyenne nationale {above} années sur {n}. La moyenne de la "
                     "{province} pour la Saison {season} {year} est de {prov} kg/ha."),
    "weather_title": ("This season's weather vs normal", "Ikirere cy'iki gihembwe n'ibisanzwe",
                      "Météo de la saison et normale"),
    "weather_sub": ("Season {season} {year} compared with the district's 2018-2025 average for the season",
                    "Igihembwe {season} {year} ugereranyije n'impuzandengo y'akarere ya 2018-2025",
                    "Saison {season} {year} comparée à la moyenne 2018-2025 du district"),
    "weather_source": ("Source: CHIRPS rainfall and ERA5-Land temperature, averaged over the district.",
                       "Inkomoko: imvura ya CHIRPS n'ubushyuhe bwa ERA5-Land, impuzandengo ku karere.",
                       "Source : pluie CHIRPS et température ERA5-Land, moyennées sur le district."),
    "normal": ("normal", "bisanzwe", "normale"),
    "w_rain_total_mm": ("Season rainfall", "Imvura y'igihembwe", "Pluie de la saison"),
    "w_rainy_days": ("Rainy days (≥ 1 mm)", "Iminsi y'imvura (≥ 1 mm)", "Jours de pluie (≥ 1 mm)"),
    "w_max_dry_spell_days": ("Longest dry spell", "Iminsi myinshi ikurikiranye nta mvura",
                             "Plus longue période sèche"),
    "w_tmax_flowering_c": ("Max. temperature at flowering", "Ubushyuhe bwo hejuru igihe cy'irabya",
                           "Température max. à la floraison"),
    "estimate_title": ("Estimate for Season {season} {year}", "Iteganya ry'Igihembwe {season} {year}",
                       "Estimation pour la Saison {season} {year}"),
    "estimate_error": ("Typical error on unseen years: {rule} kg/ha (same as last year), {model} kg/ha (model)",
                       "Ikosa risanzwe ku myaka itarabonwe: {rule} kg/ha (nk'umwaka ushize), {model} kg/ha (modeli)",
                       "Erreur typique sur des années non vues : {rule} kg/ha (comme l'an dernier), "
                       "{model} kg/ha (modèle)"),
    "estimate_none": ("Estimates exist only for the test years 2024 and 2025 (models trained on 2018-2023). "
                      "Choose 2024 or 2025.",
                      "Iteganya riboneka gusa ku myaka y'igerageza 2024 na 2025 (modeli zatojwe kuri "
                      "2018-2023). Hitamo 2024 cyangwa 2025.",
                      "Les estimations n'existent que pour les années test 2024 et 2025 (modèles entraînés "
                      "sur 2018-2023). Choisissez 2024 ou 2025."),
    "actual_sas": ("Actual (SAS {year})", "Umusaruro nyawo (SAS {year})", "Réel (SAS {year})"),
    "actual_note": ("kg/ha, published after the season", "kg/ha, watangajwe nyuma y'igihembwe",
                    "kg/ha, publié après la saison"),
    "model_label": ("Model (Random Forest, no climate)", "Modeli (Random Forest, nta kirere)",
                    "Modèle (Random Forest, sans climat)"),
    "too_high": ("{gap} kg/ha too high", "birenzeho {gap} kg/ha", "{gap} kg/ha de trop"),
    "too_low": ("{gap} kg/ha too low", "biri munsi ho {gap} kg/ha", "{gap} kg/ha de moins"),
    "estimate_text_rule": ("For {district}, \"same as last year\" was closer than the model. Tree models "
                           "cannot estimate above the highest yields they were trained on, so they "
                           "underestimate top-yielding districts. The dashboard always shows the simple "
                           "rule next to the model.",
                           "Kuri {district}, \"kimwe n'umwaka ushize\" cyegereye ukuri kurusha modeli. "
                           "Modeli z'ibiti ntizishobora kurenza umusaruro munini zatorejweho, bityo "
                           "zigabanya uturere dufite umusaruro mwinshi. Iyi dashboard igaragaza buri gihe "
                           "uburyo bworoshye iruhande rwa modeli.",
                           "Pour {district}, « comme l'an dernier » était plus proche que le modèle. Les "
                           "modèles à arbres ne peuvent pas dépasser les rendements les plus élevés vus à "
                           "l'entraînement et sous-estiment les meilleurs districts. Le tableau de bord "
                           "montre toujours la règle simple à côté du modèle."),
    "estimate_text_model": ("For {district}, the model was closer than \"same as last year\". Nationally no "
                            "model beats that simple rule, so both are always shown.",
                            "Kuri {district}, modeli yegereye ukuri kurusha \"kimwe n'umwaka ushize\". Ku "
                            "rwego rw'igihugu nta modeli irusha ubu buryo bworoshye, niyo mpamvu byombi "
                            "bigaragazwa.",
                            "Pour {district}, le modèle était plus proche que « comme l'an dernier ». Au "
                            "niveau national aucun modèle ne bat cette règle simple : les deux sont "
                            "toujours affichés."),
    "neighbours_title": ("Compared with neighbouring districts", "Ugereranyije n'uturere duturanye",
                         "Comparé aux districts voisins"),
    "neighbours_sub": ("Districts sharing a border, Season {season} {year} (kg/ha)",
                       "Uturere dufatanye imbibi, Igihembwe {season} {year} (kg/ha)",
                       "Districts limitrophes, Saison {season} {year} (kg/ha)"),
    "neighbours_text": ("{district} ranks {rank} of {n} among its neighbours.",
                        "{district} iri ku mwanya wa {rank} kuri {n} mu turere duturanye.",
                        "{district} se classe {rank} sur {n} parmi ses voisins."),
    "field_title": ("My field: expected harvest", "Umurima wanjye: umusaruro ushobora kuboneka",
                    "Mon champ : récolte attendue"),
    "field_sub": ("Based on {district}'s Season {season} yields, 2018-2025",
                  "Bishingiye ku musaruro wa {district} mu Gihembwe {season}, 2018-2025",
                  "D'après les rendements de {district} en Saison {season}, 2018-2025"),
    "field_size": ("Field size", "Ubuso bw'umurima", "Taille du champ"),
    "field_unit": ("Unit", "Igipimo", "Unité"),
    "unit_m2": ("m² (square metres)", "m² (metero kare)", "m² (mètres carrés)"),
    "unit_are": ("ares (100 m²)", "ari (100 m²)", "ares (100 m²)"),
    "unit_ha": ("hectares", "hegitari", "hectares"),
    "field_low": ("Poor year", "Umwaka mubi", "Mauvaise année"),
    "field_typical": ("Typical year", "Umwaka usanzwe", "Année typique"),
    "field_good": ("Good year", "Umwaka mwiza", "Bonne année"),
    "field_last": ("Like {year}", "Nka {year}", "Comme {year}"),
    "bags": ("{bags} bags of 100 kg", "imifuka {bags} y'ibiro 100", "{bags} sacs de 100 kg"),
    "field_note": ("Area: {ha} ha. This is a range from the district's past averages, not a forecast "
                   "for your field: soil, seed and fertilizer change a lot.",
                   "Ubuso: {ha} ha. Iyi ni intera ishingiye ku mpuzandengo z'akarere zashize, si "
                   "iteganya ry'umurima wawe: ubutaka, imbuto n'ifumbire bihindura byinshi.",
                   "Surface : {ha} ha. Fourchette tirée des moyennes passées du district, pas une "
                   "prévision pour votre champ : sol, semences et engrais changent beaucoup."),
    "share_title": ("Share a summary (WhatsApp / SMS)", "Sangiza incamake (WhatsApp / SMS)",
                    "Partager un résumé (WhatsApp / SMS)"),
    "share_text": ("Maize {district}, Season {season} {year}: {value} kg/ha ({change}). National average "
                   "{national} kg/ha. Rainy days {days} (normal {normal}). Plots with inorganic fertilizer "
                   "{fert}%. Source: NISR SAS.",
                   "Ibigori {district}, Igihembwe {season} {year}: {value} kg/ha ({change}). Impuzandengo "
                   "y'igihugu {national} kg/ha. Iminsi y'imvura {days} (bisanzwe {normal}). Imirima ifite "
                   "ifumbire mvaruganda {fert}%. Inkomoko: NISR SAS.",
                   "Maïs {district}, Saison {season} {year} : {value} kg/ha ({change}). Moyenne nationale "
                   "{national} kg/ha. Jours de pluie {days} (normale {normal}). Parcelles avec engrais "
                   "minéral {fert} %. Source : NISR SAS."),
    "share_whatsapp": ("Send on WhatsApp", "Ohereza kuri WhatsApp", "Envoyer sur WhatsApp"),
    "share_length": ("{n} characters (one SMS holds 160)", "Inyuguti {n} (SMS imwe ifata 160)",
                     "{n} caractères (un SMS en contient 160)"),

    # --- data quality --------------------------------------------------------
    "quality_sub": ("Can this dataset be trusted, and where did each value come from?",
                    "Aya makuru yizewe, kandi buri gaciro kavuye he?",
                    "Ces données sont-elles fiables, et d'où vient chaque valeur ?"),
    "download_dataset": ("Download dataset", "Kuramo amakuru", "Télécharger les données"),
    "checks_banner": ("{passed} of {total} checks passed", "Igenzura {passed} kuri {total} ryatsinze",
                      "{passed} contrôles sur {total} réussis"),
    "checks_banner_sub": ("The pipeline stops before modelling if any check fails",
                          "Pipeline ihagarara mbere yo gutoza modeli niba hari igenzura ritatsinze",
                          "Le pipeline s'arrête avant la modélisation si un contrôle échoue"),
    "group_raw_files": ("raw files", "amadosiye y'ibanze", "fichiers bruts"),
    "group_extraction": ("extraction", "ikurwamo", "extraction"),
    "group_structure": ("structure", "imiterere", "structure"),
    "group_values": ("values", "agaciro", "valeurs"),
    "group_climate": ("climate", "ikirere", "climat"),
    "group_model_data": ("model data", "amakuru ya modeli", "données du modèle"),
    "see_checks": ("See all checks", "Reba igenzura ryose", "Voir tous les contrôles"),
    "check": ("Check", "Igenzura", "Contrôle"),
    "result": ("Result", "Igisubizo", "Résultat"),
    "detail": ("Detail", "Ibisobanuro", "Détail"),
    "coverage_title": ("Which variable exists in which survey year", "Igipimo kiri mu wuhe mwaka w'ubushakashatsi",
                       "Quelle variable existe pour quelle année d'enquête"),
    "cov_used": ("Used, complete", "Gikoreshwa, cyuzuye", "Utilisée, complète"),
    "cov_comparison": ("Kept for comparison only", "Kibitswe ku igereranya gusa", "Gardée pour comparaison"),
    "cov_absent": ("Not available by district", "Ntikiboneka ku rwego rw'akarere", "Non disponible par district"),
    "practice": ("Practice", "Igikorwa", "Pratique"),
    "practice_inorganic_fertilizer": ("inorganic fertilizer", "ifumbire mvaruganda", "engrais minéral"),
    "practice_organic_fertilizer": ("organic fertilizer", "ifumbire y'imborera", "engrais organique"),
    "practice_irrigation": ("irrigation", "kuhira", "irrigation"),
    "definition_title": ("Definition check: {practice}", "Igenzura ry'ibisobanuro: {practice}",
                         "Contrôle de définition : {practice}"),
    "definition_sub": ("National average, % of farmers vs % of plots",
                       "Impuzandengo y'igihugu, % by'abahinzi na % by'imirima",
                       "Moyenne nationale, % d'agriculteurs et % de parcelles"),
    "pct_farmers": ("% farmers", "% by'abahinzi", "% agriculteurs"),
    "pct_plots": ("% plots", "% by'imirima", "% parcelles"),
    "pct_plots_used": ("% plots (used)", "% by'imirima (gikoreshwa)", "% parcelles (utilisé)"),
    "jump_in": ("{what} jumps in {year} ({before}% → {now}%)", "{what} isimbuka muri {year} ({before}% → {now}%)",
                "{what} saute en {year} ({before} % → {now} %)"),
    "flagged": ("Both are flagged.", "Byombi byashyizweho ikimenyetso.", "Les deux sont signalés."),
    "trace_title": ("Trace a value to its source", "Kurikirana agaciro kugera ku nkomoko yako",
                    "Retrouver la source d'une valeur"),
    "trace_sub": ("Choose a district, year, season and variable.",
                  "Hitamo akarere, umwaka, igihembwe n'igipimo.",
                  "Choisissez un district, une année, une saison et une variable."),
    "missing_value": ("Missing (never written as 0)", "Ntikiboneka (ntigisimbuzwa 0)",
                      "Manquante (jamais remplacée par 0)"),
    "trace_sas": ("Source: {file}, sheet {sheet}", "Inkomoko: {file}, urupapuro {sheet}",
                  "Source : {file}, feuille {sheet}"),
    "trace_climate": ("Source: {source} daily grids, averaged over the district and season",
                      "Inkomoko: imibare ya buri munsi ya {source}, impuzandengo ku karere n'igihembwe",
                      "Source : grilles journalières {source}, moyennées sur le district et la saison"),
    "trace_repair": ("Repaired: Yes cell = {yes}, No cell = {no}, rule: {rule}",
                     "Byakosowe: Yego = {yes}, Oya = {no}, itegeko: {rule}",
                     "Réparée : Oui = {yes}, Non = {no}, règle : {rule}"),
    "repairs_title": ("Values repaired from the source (2019 Yes/No tables)",
                      "Agaciro kakosowe uhereye ku nkomoko (imbonerahamwe za Yego/Oya za 2019)",
                      "Valeurs réparées depuis la source (tableaux Oui/Non 2019)"),
    "repairs_side": ("Missing is never written as 0", "Ikibuze ntikandikwa nka 0",
                     "Une valeur manquante n'est jamais écrite 0"),
    "yes_no_cells": ("Yes / No cells", "Yego / Oya", "Cellules Oui / Non"),
    "value_now": ("Value now", "Agaciro ubu", "Valeur actuelle"),
    "downloads_title": ("Downloads and logs", "Amadosiye n'inyandiko z'igenzura", "Téléchargements et journaux"),
    "dl_integrated": ("Integrated dataset, one row per district, year and season",
                      "Amakuru yahujwe, umurongo umwe ku karere, umwaka n'igihembwe",
                      "Données intégrées, une ligne par district, année et saison"),
    "dl_dictionary": ("Meaning, unit, source and range of every column",
                      "Igisobanuro, igipimo, inkomoko n'intera bya buri nkingi",
                      "Sens, unité, source et plage de chaque colonne"),
    "dl_checks": ("The validation checks and their results", "Igenzura n'ibisubizo byaryo",
                  "Les contrôles de validation et leurs résultats"),
    "dl_extraction": ("Every table read, with workbook and sheet", "Buri mbonerahamwe yasomwe, n'igitabo n'urupapuro",
                      "Chaque tableau lu, avec classeur et feuille"),
    "dl_mapping": ("Raw district spellings and their official names",
                   "Uko amazina y'uturere yanditswe n'amazina yemewe",
                   "Orthographes brutes des districts et noms officiels"),
    "dl_manifest": ("SHA-256 checksums of the raw files", "Ibimenyetso SHA-256 by'amadosiye y'ibanze",
                    "Sommes SHA-256 des fichiers bruts"),
    "dl_repairs": ("Cells repaired from Yes/No pairs", "Agaciro kakosowe hakoreshejwe Yego/Oya",
                   "Cellules réparées à partir des paires Oui/Non"),
    "dl_coverage": ("Present, missing and genuine zeros by year and season",
                    "Ibihari, ibibura na zeru nyazo ku mwaka n'igihembwe",
                    "Présentes, manquantes et vrais zéros par année et saison"),

    # --- model evaluation ----------------------------------------------------
    "models_sub": ("How good are the estimates, and are the differences real?",
                   "Iteganya rifite ireme ringana iki, kandi itandukaniro ni nyaryo?",
                   "Quelle est la qualité des estimations, et les différences sont-elles réelles ?"),
    "test": ("Test", "Igerageza", "Test"),
    "unseen_years": ("Unseen years (2024-2025)", "Imyaka itarabonwe (2024-2025)", "Années non vues (2024-2025)"),
    "unseen_districts": ("Unseen districts", "Uturere tutarabonwe", "Districts non vus"),
    "years_title": ("Error on {n} test rows (RMSE, kg/ha, lower is better)",
                    "Ikosa ku mirongo {n} y'igerageza (RMSE, kg/ha, bike ni byiza)",
                    "Erreur sur {n} lignes de test (RMSE, kg/ha, plus bas = mieux)"),
    "legend_baseline_model": ("Grey: simple baseline. Blue: model. ★ = model used on the District profile.",
                              "Ikijuju: uburyo bworoshye. Ubururu: modeli. ★ = modeli ikoreshwa ku "
                              "mwirondoro w'akarere.",
                              "Gris : référence simple. Bleu : modèle. ★ = modèle du Profil du district."),
    "years_text_not_beaten": ("No model beats \"same as last year\". The best models clearly beat the "
                              "district and season averages.",
                              "Nta modeli irusha \"kimwe n'umwaka ushize\". Modeli nziza zirusha cyane "
                              "impuzandengo z'akarere n'iz'igihembwe.",
                              "Aucun modèle ne bat « comme l'an dernier ». Les meilleurs modèles battent "
                              "nettement les moyennes du district et de la saison."),
    "years_text_beaten": ("The best model beats \"same as last year\" on the unseen years.",
                          "Modeli nziza irusha \"kimwe n'umwaka ushize\" ku myaka itarabonwe.",
                          "Le meilleur modèle bat « comme l'an dernier » sur les années non vues."),
    "districts_title": ("Unseen districts", "Uturere tutarabonwe", "Districts non vus"),
    "districts_sub": ("{folds} folds of {per} districts, all {rows} rows",
                      "Ibice {folds} by'uturere {per}, imirongo {rows} yose",
                      "{folds} blocs de {per} districts, les {rows} lignes"),
    "districts_text": ("Without a district's own history, the best model is only {gap} kg/ha better than "
                       "the national average of the season.",
                       "Nta mateka y'akarere ubwako, modeli nziza irusha impuzandengo y'igihugu y'icyo "
                       "gihembwe ho {gap} kg/ha gusa.",
                       "Sans l'historique du district, le meilleur modèle ne fait que {gap} kg/ha de mieux "
                       "que la moyenne nationale de la saison."),
    "boot_title": ("Is the difference real? (bootstrap over districts)",
                   "Itandukaniro ni nyaryo? (bootstrap ku turere)",
                   "La différence est-elle réelle ? (bootstrap sur les districts)"),
    "boot_q0": ("Does adding climate change the error?", "Kongeramo ikirere bihindura ikosa?",
                "Ajouter le climat change-t-il l'erreur ?"),
    "boot_q1": ("Does the model beat the district average?", "Modeli irusha impuzandengo y'akarere?",
                "Le modèle bat-il la moyenne du district ?"),
    "boot_q2": ("Does it beat \"same as last year\"?", "Irusha \"kimwe n'umwaka ushize\"?",
                "Bat-il « comme l'an dernier » ?"),
    "boot_q3": ("Do separate season models help?", "Modeli zitandukanye kuri buri gihembwe zifasha?",
                "Des modèles par saison aident-ils ?"),
    "real_worse": ("Real: worse", "Nyaryo: bibi kurushaho", "Réel : pire"),
    "real_better": ("Real: better", "Nyaryo: byiza kurushaho", "Réel : mieux"),
    "could_be_chance": ("Could be chance", "Bishobora kuba amahirwe", "Peut-être le hasard"),
    "interval": ("95% interval", "intera ya 95%", "intervalle à 95 %"),
    "to": ("to", "kugeza", "à"),
    "boot_note": ("Difference = error of the first minus the second; below zero means the first is better.",
                  "Itandukaniro = ikosa rya mbere ukuyemo irya kabiri; munsi ya 0 bivuga ko irya mbere ari ryiza.",
                  "Différence = erreur du premier moins le second ; sous zéro, le premier est meilleur."),
    "panel_title": ("Association within districts (panel regression)", "Amasano mu karere (panel regression)",
                    "Association au sein des districts (régression de panel)"),
    "panel_sub": ("Change in yield per standard deviation, kg/ha, with 95% interval",
                  "Impinduka y'umusaruro kuri SD imwe, kg/ha, n'intera ya 95%",
                  "Variation du rendement par écart-type, kg/ha, avec intervalle à 95 %"),
    "per_sd_axis": ("kg/ha per SD", "kg/ha kuri SD", "kg/ha par écart-type"),
    "panel_note": ("Blue: interval excludes zero. Associations, not proof of cause.",
                   "Ubururu: intera ntirimo 0. Amasano, si gihamya y'icyateye.",
                   "Bleu : l'intervalle exclut zéro. Associations, pas preuves de cause."),
    "panel_left_out": ("{variable} ({coef}, interval {low} to {high}) is left off the axis.",
                       "{variable} ({coef}, intera {low} kugeza {high}) ntiri ku gishushanyo.",
                       "{variable} ({coef}, intervalle {low} à {high}) est hors de l'axe."),
    "rolling_title": ("Rolling check: does the conclusion hold every year?",
                      "Igenzura rya buri mwaka: umwanzuro uguma buri mwaka?",
                      "Contrôle glissant : la conclusion tient-elle chaque année ?"),
    "rolling_text": ("{model} has the lowest error in {wins} of {n} years. Bold = lowest in the column.",
                     "{model} ifite ikosa rito mu myaka {wins} kuri {n}. Inyuguti zibyibushye = rito mu nkingi.",
                     "{model} a l'erreur la plus basse {wins} années sur {n}. Gras = plus bas de la colonne."),

    # --- provinces -----------------------------------------------------------
    "prov_Kigali City": ("City of Kigali", "Umujyi wa Kigali", "Ville de Kigali"),
    "prov_Northern": ("Northern Province", "Intara y'Amajyaruguru", "Province du Nord"),
    "prov_Southern": ("Southern Province", "Intara y'Amajyepfo", "Province du Sud"),
    "prov_Eastern": ("Eastern Province", "Intara y'Iburasirazuba", "Province de l'Est"),
    "prov_Western": ("Western Province", "Intara y'Iburengerazuba", "Province de l'Ouest"),

    # --- variables -----------------------------------------------------------
    "var_maize_yield_kg_ha": ("Maize yield", "Umusaruro w'ibigori", "Rendement du maïs"),
    "var_maize_harvested_area_ha": ("Harvested area", "Ubuso bwasaruwe", "Superficie récoltée"),
    "var_organic_fertilizer_pct_farmers": ("Organic fertilizer, % farmers", "Ifumbire y'imborera, % abahinzi",
                                           "Engrais organique, % agriculteurs"),
    "var_organic_fertilizer_pct_plots": ("Organic fertilizer", "Ifumbire y'imborera", "Engrais organique"),
    "var_inorganic_fertilizer_pct_farmers": ("Inorganic fertilizer, % farmers",
                                             "Ifumbire mvaruganda, % abahinzi", "Engrais minéral, % agriculteurs"),
    "var_inorganic_fertilizer_pct_plots": ("Inorganic fertilizer", "Ifumbire mvaruganda", "Engrais minéral"),
    "var_irrigation_pct_farmers": ("Irrigation", "Kuhira", "Irrigation"),
    "var_irrigation_pct_plots": ("Irrigation, % plots", "Kuhira, % imirima", "Irrigation, % parcelles"),
    "var_rain_total_mm": ("Season rainfall", "Imvura y'igihembwe", "Pluie de la saison"),
    "var_rainy_days": ("Rainy days", "Iminsi y'imvura", "Jours de pluie"),
    "var_rain_max_day_mm": ("Wettest day", "Umunsi waguyemo imvura nyinshi", "Jour le plus pluvieux"),
    "var_tmax_mean_c": ("Season mean max. temperature", "Ubushyuhe bwo hejuru bw'igihembwe",
                        "Température max. moyenne"),
    "var_tmin_mean_c": ("Season mean min. temperature", "Ubushyuhe bwo hasi bw'igihembwe",
                        "Température min. moyenne"),
    "var_tavg_mean_c": ("Season mean temperature", "Ubushyuhe mpuzandengo", "Température moyenne"),
    "var_hot_days": ("Hot days", "Iminsi y'ubushyuhe bwinshi", "Jours chauds"),
    "var_max_dry_spell_days": ("Longest dry spell", "Iminsi myinshi nta mvura", "Plus longue période sèche"),
    "var_rain_flowering_mm": ("Rain at flowering", "Imvura igihe cy'irabya", "Pluie à la floraison"),
    "var_dry_spell_flowering_days": ("Dry spell at flowering", "Izuba igihe cy'irabya",
                                     "Période sèche à la floraison"),
    "var_tmax_flowering_c": ("Max. temp. at flowering", "Ubushyuhe bwo hejuru igihe cy'irabya",
                             "Temp. max. à la floraison"),
    "var_log_harvested_area": ("Harvested area (log)", "Ubuso bwasaruwe (log)", "Superficie récoltée (log)"),
    "var_yield_last_year": ("Last year's yield", "Umusaruro w'umwaka ushize", "Rendement de l'an dernier"),
    "unit_inorganic_fertilizer_pct_plots": ("points in the share of plots fertilized",
                                            "ku ijana ry'imirima ifumbiye", "points de parcelles fertilisées"),
    "unit_organic_fertilizer_pct_plots": ("points in the share of plots", "ku ijana ry'imirima",
                                          "points de parcelles"),
    "unit_irrigation_pct_farmers": ("points in the share of farmers", "ku ijana ry'abahinzi",
                                    "points d'agriculteurs"),
    "unit_tmax_flowering_c": ("°C at flowering", "°C igihe cy'irabya", "°C à la floraison"),
    "unit_tmax_mean_c": ("°C", "°C", "°C"),
    "unit_rain_flowering_mm": ("mm at flowering", "mm igihe cy'irabya", "mm à la floraison"),
    "unit_rainy_days": ("rainy days", "iminsi y'imvura", "jours de pluie"),
    "unit_max_dry_spell_days": ("days of dry spell", "iminsi nta mvura", "jours secs"),
    "unit_dry_spell_flowering_days": ("dry days at flowering", "iminsi nta mvura igihe cy'irabya",
                                      "jours secs à la floraison"),
    "unit_log_harvested_area": ("log ha", "log ha", "log ha"),

    # --- model names ---------------------------------------------------------
    "b_season_avg": ("Season average", "Impuzandengo y'igihembwe", "Moyenne de la saison"),
    "b_district_season_avg": ("District-season average", "Impuzandengo y'akarere ku gihembwe",
                              "Moyenne district-saison"),
    "b_year_season_avg": ("Year-season average", "Impuzandengo y'umwaka n'igihembwe",
                          "Moyenne année-saison"),
    "b_province_avg": ("Province average", "Impuzandengo y'intara", "Moyenne de la province"),
    "set_A": ("all features", "byose", "toutes variables"),
    "set_B": ("all, no last year's yield", "byose, nta musaruro w'umwaka ushize", "toutes, sans l'an dernier"),
    "set_C": ("no climate", "nta kirere", "sans climat"),
    "set_D": ("climate only", "ikirere gusa", "climat seul"),
    "set_E": ("all + district", "byose + akarere", "toutes + district"),
    "set_F": ("no climate + district", "nta kirere + akarere", "sans climat + district"),
    "set_G": ("climate only + district", "ikirere gusa + akarere", "climat seul + district"),
    "per_season": ("per season", "kuri buri gihembwe", "par saison"),
}

BASELINES = {
    "Baseline: season average": "b_season_avg",
    "Baseline: district-season average": "b_district_season_avg",
    "Baseline: same as last year": "same_as_last_year",
    "Baseline: season average (training districts)": "b_season_avg",
    "Baseline: same year-season average (training districts)": "b_year_season_avg",
    "Baseline: same year-season province average (training districts)": "b_province_avg",
}


def lang():
    return st.session_state.get("lang", "en")


def t(key, default=None, **values):
    """The text of `key` in the chosen language, with placeholders filled."""
    entry = STRINGS.get(key)
    if entry is None:
        return default if default is not None else key
    text = entry[_INDEX[lang()]] or entry[0]
    return text.format(**values) if values else text


def province_name(province):
    return t("prov_" + province, default=province)


def variable_name(column):
    return t("var_" + column, default=column)


def model_name(name):
    """'Random Forest | F. No climate + district | separate seasons'
    -> 'Random Forest, no climate + district, per season'."""
    if name in BASELINES:
        return t(BASELINES[name])
    parts = name.split(" | ")
    words = [parts[0]]
    if len(parts) > 1:
        words.append(t("set_" + parts[1][0], default=parts[1]))
    if len(parts) > 2:
        words.append(t("per_season"))
    return ", ".join(words)


def month_year(moment):
    """'15 Oct 2026' in the chosen language."""
    return f"{moment.day} {MONTHS[lang()][moment.month - 1]} {moment.year}"
