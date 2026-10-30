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
    "tagline": ("Data-Driven Insights for Better Maize Production in Rwanda",
                "Amakuru ashingiye ku mibare yo kongera umusaruro w'ibigori mu Rwanda",
                "Des données pour une meilleure production de maïs au Rwanda"),
    "not_affiliated": ("Independent academic project; not affiliated with MINAGRI, NISR or RAB.",
                       "Umushinga w'ubushakashatsi bwigenga; ntushamikiye kuri MINAGRI, NISR cyangwa RAB.",
                       "Projet académique indépendant ; sans lien officiel avec le MINAGRI, le NISR ou la RAB."),
    "nav_national": ("National overview", "Igihugu cyose", "Vue nationale"),
    "nav_district": ("District profile", "Umwirondoro w'akarere", "Profil du district"),
    "nav_quality": ("Data quality", "Ubuziranenge bw'amakuru", "Qualité des données"),
    "nav_predict": ("Yield estimator", "Teganya umusaruro", "Estimer le rendement"),
    "role_citizen": ("citizen", "umuturage", "citoyen"),
    "role_official": ("government official", "umukozi wa Leta", "agent de l'État"),
    "signed_in_as": ("Signed in as", "Winjiye nka", "Connecté en tant que"),
    "sign_out": ("Sign out", "Sohoka", "Se déconnecter"),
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
    "period": ("Period", "Igihe", "Période"),
    "all_districts": ("All districts", "Uturere twose", "Tous les districts"),
    "download_chart_data": ("Download the data (CSV)", "Kuramo amakuru (CSV)", "Télécharger les données (CSV)"),
    "evidence": ("Evidence", "Ibimenyetso", "Éléments"),
    "season": ("Season", "Igihembwe", "Saison"),
    "season_x": ("Season {season}", "Igihembwe {season}", "Saison {season}"),
    "year": ("Year", "Umwaka", "Année"),
    "district": ("District", "Akarere", "District"),
    "no_previous": ("first year in the data", "umwaka wa mbere mu makuru", "première année des données"),
    "same_as": ("same as {year}", "kimwe na {year}", "comme en {year}"),
    "vs_year": ("{pct}% vs {year} ({value})", "{pct}% ugereranyije na {year} ({value})",
                "{pct} % par rapport à {year} ({value})"),
    "national_average": ("National average", "Impuzandengo y'igihugu", "Moyenne nationale"),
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
    "assoc_caveat": ("These are associations from the panel regression, not proof of cause.",
                     "Aya ni amasano yavuye mu isesengura (panel regression), si gihamya y'icyateye.",
                     "Ce sont des associations (régression de panel), pas des preuves de cause."),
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
    "neighbours_title": ("Compared with neighbouring districts", "Ugereranyije n'uturere duturanye",
                         "Comparé aux districts voisins"),
    "neighbours_sub": ("Districts sharing a border, Season {season} {year} (kg/ha)",
                       "Uturere dufatanye imbibi, Igihembwe {season} {year} (kg/ha)",
                       "Districts limitrophes, Saison {season} {year} (kg/ha)"),
    "neighbours_text": ("{district} ranks {rank} of {n} among its neighbours.",
                        "{district} iri ku mwanya wa {rank} kuri {n} mu turere duturanye.",
                        "{district} se classe {rank} sur {n} parmi ses voisins."),
    "field_size": ("Field size", "Ubuso bw'umurima", "Taille du champ"),
    "field_unit": ("Unit", "Igipimo", "Unité"),
    "unit_m2": ("m² (square metres)", "m² (metero kare)", "m² (mètres carrés)"),
    "unit_are": ("ares (100 m²)", "ari (100 m²)", "ares (100 m²)"),
    "unit_ha": ("hectares", "hegitari", "hectares"),
    "bags": ("{bags} bags of 100 kg", "imifuka {bags} y'ibiro 100", "{bags} sacs de 100 kg"),
    "share_title": ("Share a summary (WhatsApp / SMS)", "Sangiza incamake (WhatsApp / SMS)",
                    "Partager un résumé (WhatsApp / SMS)"),
    "share_text": ("Maize {district} {season}{year}: {value} kg/ha ({change}), national {national}. "
                   "Rainy days {days} (normal {normal}). Fertilized plots {fert}%. NISR SAS",
                   "Ibigori {district} {season}{year}: {value} kg/ha ({change}), igihugu {national}. "
                   "Iminsi y'imvura {days} (bisanzwe {normal}). Imirima ifumbiye {fert}%. NISR SAS",
                   "Maïs {district} {season}{year} : {value} kg/ha ({change}), national {national}. "
                   "Jours de pluie {days} (normale {normal}). Parcelles fertilisées {fert} %. NISR SAS"),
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


    # --- sign-in -------------------------------------------------------------
    "login_tagline": ("Estimate the maize harvest of your district and your field, built on NISR survey "
                      "data and satellite weather for 2018-2025.",
                      "Teganya umusaruro w'ibigori mu karere kawe no mu murima wawe, hifashishijwe amakuru "
                      "y'ubushakashatsi bwa NISR n'ikirere cyafashwe n'ibyogajuru (2018-2025).",
                      "Estimez la récolte de maïs de votre district et de votre champ, à partir des "
                      "enquêtes du NISR et de la météo par satellite 2018-2025."),
    "citizen_title": ("Farmer or citizen", "Umuhinzi cyangwa umuturage", "Agriculteur ou citoyen"),
    "citizen_desc": ("Estimate the yield of a coming season and the harvest of your field. No account needed.",
                     "Teganya umusaruro w'igihembwe kizaza n'uw'umurima wawe. Nta konti ikenewe.",
                     "Estimez le rendement d'une saison à venir et la récolte de votre champ. Sans compte."),
    "your_name_optional": ("Your name (optional)", "Izina ryawe (si ngombwa)", "Votre nom (facultatif)"),
    "continue": ("Continue", "Komeza", "Continuer"),
    "official_title": ("Government official", "Umukozi wa Leta", "Agent de l'État"),
    "official_desc": ("MINAGRI, RAB, NISR and district staff: national and district views, policy "
                      "scenarios and data quality.",
                      "Abakozi ba MINAGRI, RAB, NISR n'uturere: igihugu cyose, uturere, igenamigambi "
                      "n'ubuziranenge bw'amakuru.",
                      "Personnel du MINAGRI, RAB, NISR et des districts : vues nationale et par district, "
                      "scénarios et qualité des données."),
    "no_accounts": ("No official account exists yet. Create one with: python -m dashboard.services.auth add USERNAME \"Name\"",
                    "Nta konti y'umukozi irabaho. Yikore ukoresheje: python -m dashboard.services.auth add USERNAME \"Izina\"",
                    "Aucun compte agent. Créez-en un : python -m dashboard.services.auth add USERNAME \"Nom\""),
    "username": ("Username", "Izina ukoresha", "Identifiant"),
    "password": ("Password", "Ijambo ry'ibanga", "Mot de passe"),
    "sign_in": ("Sign in", "Injira", "Se connecter"),
    "wrong_login": ("Wrong username or password.", "Izina cyangwa ijambo ry'ibanga si byo.",
                    "Identifiant ou mot de passe incorrect."),
    "paused": ("Too many attempts. Wait {seconds} seconds and try again.",
               "Wagerageje inshuro nyinshi. Tegereza amasegonda {seconds} wongere ugerageze.",
               "Trop d'essais. Attendez {seconds} secondes puis réessayez."),
    "privacy_note": ("Nothing you enter is stored.", "Nta na kimwe wanditse kibikwa.",
                     "Rien de ce que vous saisissez n'est enregistré."),

    # --- yield estimator -----------------------------------------------------
    "tab_single": ("One district", "Akarere kamwe", "Un district"),
    "tab_scenario": ("Policy scenario, all districts", "Igenamigambi, uturere twose",
                     "Scénario politique, tous les districts"),
    "predict_title": ("Estimate your maize harvest", "Teganya umusaruro w'ibigori byawe",
                      "Estimez votre récolte de maïs"),
    "predict_sub": ("Choose your district and season, change what you want to test, and read the "
                    "estimate on the right.",
                    "Hitamo akarere n'igihembwe, uhindure ibyo ushaka kugerageza, hanyuma urebe "
                    "igereranya iburyo.",
                    "Choisissez district et saison, modifiez ce que vous voulez tester, et lisez "
                    "l'estimation à droite."),
    "predict_sub_named": ("Muraho {name}! Choose your district and season, change what you want to test, "
                          "and read the estimate.",
                          "Muraho {name}! Hitamo akarere n'igihembwe, uhindure ibyo ushaka kugerageza, "
                          "hanyuma urebe igereranya.",
                          "Muraho {name} ! Choisissez district et saison, modifiez ce que vous voulez "
                          "tester, et lisez l'estimation."),
    "step_where": ("Where and when", "Hehe kandi ryari", "Où et quand"),
    "season_to_estimate": ("Season to estimate", "Igihembwe giteganywa", "Saison à estimer"),
    "season_months_A": ("Season A: planting September-October, harvest January-February.",
                        "Igihembwe A: gutera Nzeri-Ukwakira, gusarura Mutarama-Gashyantare.",
                        "Saison A : semis septembre-octobre, récolte janvier-février."),
    "season_months_B": ("Season B: planting March, harvest June.",
                        "Igihembwe B: gutera Werurwe, gusarura Kamena.",
                        "Saison B : semis en mars, récolte en juin."),
    "step_field": ("Your field", "Umurima wawe", "Votre champ"),
    "step_practices": ("Farming in your district", "Ubuhinzi mu karere kawe", "Pratiques dans votre district"),
    "practices_help": ("Filled in from {district}'s latest survey (Season {season} {year}). Move a slider "
                       "to test \"what if\".",
                       "Byuzujwe hakoreshejwe ubushakashatsi buheruka bwa {district} (Igihembwe {season} "
                       "{year}). Imura akabari ugerageze \"bigenze bite niba\".",
                       "Rempli avec la dernière enquête de {district} (Saison {season} {year}). Déplacez "
                       "un curseur pour tester « et si »."),
    "in_inorganic_fertilizer_pct_plots": ("Maize plots with mineral fertilizer (NPK, DAP, urea)",
                                          "Imirima y'ibigori ifumbiye ifumbire mvaruganda (NPK, DAP, ire)",
                                          "Parcelles de maïs avec engrais minéral (NPK, DAP, urée)"),
    "in_organic_fertilizer_pct_plots": ("Maize plots with organic manure or compost",
                                        "Imirima y'ibigori ifumbiye imborera cyangwa ifumbire y'ibimera",
                                        "Parcelles de maïs avec fumier ou compost"),
    "in_irrigation_pct_farmers": ("Farmers who irrigate (any crop)", "Abahinzi buhira (igihingwa icyo ari cyo cyose)",
                                  "Agriculteurs qui irriguent (toute culture)"),
    "step_weather": ("Weather you expect", "Ikirere witeze", "Météo attendue"),
    "weather_outlook": ("Weather outlook", "Uko ikirere kizaba", "Perspective météo"),
    "outlook_dry": ("Drier than usual", "Izuba ryinshi", "Plus sec"),
    "outlook_normal": ("Usual", "Bisanzwe", "Habituel"),
    "outlook_wet": ("Wetter than usual", "Imvura nyinshi", "Plus humide"),
    "outlook_custom": ("Set my own", "Nihitiramo", "Personnalisé"),
    "weather_help": ("Drier and wetter use {district}'s own Season {season} weather from 2018-2025 "
                     "(its drier and wetter seasons). Check Meteo Rwanda's seasonal forecast.",
                     "Izuba ryinshi n'imvura nyinshi bishingiye ku kirere cya {district} mu Gihembwe "
                     "{season} cya 2018-2025. Reba iteganyagihe rya Meteo Rwanda.",
                     "Plus sec et plus humide reprennent la météo de {district} en Saison {season} "
                     "2018-2025. Consultez la prévision saisonnière de Meteo Rwanda."),
    "advanced": ("More inputs", "Ibindi byinjizwa", "Autres données"),
    "in_yield_last_year": ("District yield last Season {season} (kg/ha, {year} survey)",
                           "Umusaruro w'akarere mu Gihembwe {season} gishize (kg/ha, {year})",
                           "Rendement du district la Saison {season} précédente (kg/ha, enquête {year})"),
    "in_area": ("Maize area harvested in the district (ha)", "Ubuso bw'ibigori bwasaruwe mu karere (ha)",
                "Superficie de maïs récoltée dans le district (ha)"),
    "advanced_help": ("Filled in from the {year} survey. The model also uses the year, to follow the trend.",
                      "Byuzujwe hakoreshejwe ubushakashatsi bwa {year}. Modeli ikoresha n'umwaka.",
                      "Rempli avec l'enquête {year}. Le modèle utilise aussi l'année (tendance)."),
    "result_title": ("Expected yield, {district}, Season {season} {year}",
                     "Umusaruro witezwe, {district}, Igihembwe {season} {year}",
                     "Rendement attendu, {district}, Saison {season} {year}"),
    "result_range": ("Usually between {low} and {high} kg/ha", "Akenshi hagati ya {low} na {high} kg/ha",
                     "En général entre {low} et {high} kg/ha"),
    "your_field": ("Your field", "Umurima wawe", "Votre champ"),
    "field_range": ("between {low} and {high} kg on {ha} ha", "hagati ya {low} na {high} kg kuri {ha} ha",
                    "entre {low} et {high} kg sur {ha} ha"),
    "bar_estimate": ("Estimate", "Igereranya", "Estimation"),
    "bar_last": ("Season {season} {year}", "Igihembwe {season} {year}", "Saison {season} {year}"),
    "bar_typical": ("Usual (2018-2025)", "Bisanzwe (2018-2025)", "Habituel (2018-2025)"),
    "what_moved": ("What changed the estimate", "Icyahinduye igereranya", "Ce qui a changé l'estimation"),
    "nothing_moved": ("Using {district}'s latest survey values and usual weather. Change an input on the "
                      "left to see its effect here.",
                      "Hakoreshejwe amakuru aheruka ya {district} n'ikirere gisanzwe. Hindura ikintu "
                      "ibumoso urebe ingaruka zacyo hano.",
                      "Valeurs de la dernière enquête de {district} et météo habituelle. Modifiez une "
                      "donnée à gauche pour voir son effet ici."),
    "weather_spread": ("Weather moves this estimate by {spread} kg/ha at most, less than the usual error "
                       "(±{error}). In 2018-2025, a district's past yield and farming told more than the weather.",
                       "Ikirere gihindura iri gereranya ku kigero cya {spread} kg/ha gusa, munsi y'ikosa "
                       "risanzwe (±{error}). Muri 2018-2025, umusaruro wabanje n'uburyo bwo guhinga "
                       "byasobanuraga byinshi kurusha ikirere.",
                       "La météo change cette estimation de {spread} kg/ha au plus, moins que l'erreur "
                       "habituelle (±{error}). En 2018-2025, le passé du district et les pratiques en "
                       "disaient plus que la météo."),
    "estimate_note": ("Model: Ridge regression, one per season, trained on {years} district seasons. On "
                      "seasons it had not seen, it was usually within ±{error} kg/ha. It estimates the "
                      "district average: your own field also depends on seed, soil, spacing and care.",
                      "Modeli: Ridge regression, imwe kuri buri gihembwe, yatojwe ku bihembwe bya {years}. "
                      "Ku bihembwe itari yarabonye, akenshi yibeshyaga munsi ya ±{error} kg/ha. Iteganya "
                      "impuzandengo y'akarere: umurima wawe uterwa kandi n'imbuto, ubutaka, intera "
                      "n'uko uwitaho.",
                      "Modèle : régression Ridge, une par saison, entraînée sur les saisons {years}. Sur "
                      "des saisons non vues, l'erreur était en général de ±{error} kg/ha. Il estime la "
                      "moyenne du district : votre champ dépend aussi des semences, du sol, de "
                      "l'espacement et de l'entretien."),
    "predict_share": ("Maize {district} {season}{year}: about {value} kg/ha ({low}-{high}). My field: "
                      "about {kg} kg. Maize Yield Rwanda",
                      "Ibigori {district} {season}{year}: hafi {value} kg/ha ({low}-{high}). Umurima wanjye: "
                      "hafi {kg} kg. Maize Yield Rwanda",
                      "Maïs {district} {season}{year} : environ {value} kg/ha ({low}-{high}). Mon champ : "
                      "environ {kg} kg. Maize Yield Rwanda"),
    "scenario_title": ("What if every district changed its practices?",
                       "Byagenda bite uturere twose duhinduye uburyo bwo guhinga?",
                       "Et si tous les districts changeaient leurs pratiques ?"),
    "scenario_sub": ("The trained model applied to all 30 districts. Production = estimated yield × the "
                     "latest maize area harvested in each district.",
                     "Modeli ikoreshwa ku turere 30. Umusaruro wose = igereranya × ubuso bw'ibigori "
                     "buheruka gusarurwa muri buri karere.",
                     "Le modèle appliqué aux 30 districts. Production = rendement estimé × dernière "
                     "superficie de maïs récoltée de chaque district."),
    "scenario_fert": ("Change in plots with mineral fertilizer (points)",
                      "Impinduka mu mirima ifumbiye ifumbire mvaruganda (amanota)",
                      "Variation des parcelles avec engrais minéral (points)"),
    "scenario_irrigation": ("Change in farmers who irrigate (points)", "Impinduka mu bahinzi buhira (amanota)",
                            "Variation des agriculteurs qui irriguent (points)"),
    "scen_avg": ("Average estimated yield", "Impuzandengo y'umusaruro uteganyijwe", "Rendement moyen estimé"),
    "scen_vs_base": ("{value} vs no change", "{value} ugereranyije no kudahindura", "{value} par rapport à sans changement"),
    "scen_production": ("Estimated maize production", "Umusaruro w'ibigori uteganyijwe", "Production de maïs estimée"),
    "scen_most_gain": ("Largest gain", "Akarere kunguka cyane", "Plus grand gain"),
    "scen_error": ("Usual error per district", "Ikosa risanzwe ku karere", "Erreur habituelle par district"),
    "scen_error_note": ("Single district estimates are rough; totals are steadier.",
                        "Igereranya ry'akarere kamwe si ntakemwa; igiteranyo kirizewe kurushaho.",
                        "Les estimations par district sont approximatives ; les totaux sont plus stables."),
    "scen_map": ("Estimated yield, Season {season} {year} (kg/ha)",
                 "Umusaruro uteganyijwe, Igihembwe {season} {year} (kg/ha)",
                 "Rendement estimé, Saison {season} {year} (kg/ha)"),
    "scen_gain_title": ("Extra maize by district (tonnes)", "Inyongera y'ibigori ku karere (toni)",
                        "Maïs supplémentaire par district (tonnes)"),
    "scen_area_note": ("Large maize areas gain the most tonnes for the same change in practice.",
                       "Uturere dufite ubuso bunini bw'ibigori tunguka toni nyinshi ku mpinduka imwe.",
                       "Les grandes surfaces de maïs gagnent le plus de tonnes pour un même changement."),
    "scen_download": ("Download the scenario (CSV)", "Kuramo igenamigambi (CSV)", "Télécharger le scénario (CSV)"),
    "scen_caveat": ("The model learned from 2019-2025 district averages, so changes far outside what "
                    "districts have done are uncertain. Use it to compare options, not as a promise.",
                    "Modeli yize ku mpuzandengo z'uturere za 2019-2025, bityo impinduka zirenze cyane "
                    "ibyo uturere twakoze ntizizewe. Yikoreshe mu kugereranya amahitamo, si nk'isezerano.",
                    "Le modèle a appris des moyennes 2019-2025 des districts : des changements très "
                    "au-delà de l'existant sont incertains. Pour comparer des options, pas une promesse."),
    "outlook_title": ("Outlook for Season {season} {year}", "Icyerekezo cy'Igihembwe {season} {year}",
                      "Perspective pour la Saison {season} {year}"),
    "outlook_basis": ("Trained model, {year} farming practices; usual error ±{error} kg/ha",
                      "Modeli yatojwe, uburyo bwo guhinga bwa {year}; ikosa risanzwe ±{error} kg/ha",
                      "Modèle entraîné, pratiques {year} ; erreur habituelle ±{error} kg/ha"),
    "outlook_production": ("about {tonnes} t on {area} ha", "hafi toni {tonnes} kuri ha {area}",
                           "environ {tonnes} t sur {area} ha"),
    "outlook_note": ("Try other practices and weather in the Maize Yield Predictor or the What-if Simulator.",
                     "Gerageza ubundi buryo n'ikirere muri Teganya umusaruro w'ibigori.",
                     "Essayez d'autres pratiques et météos dans le Prédicteur ou le Simulateur."),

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

}


def lang():
    return st.session_state.get("lang", "en")


def t(key, default=None, **values):
    """The text of `key` in the chosen language, with placeholders filled. A missing
    translation falls back to English."""
    entry = STRINGS.get(key)
    if entry is None:
        return default if default is not None else key
    index = _INDEX[lang()]
    text = entry[index] if index < len(entry) and entry[index] else entry[0]
    return text.format(**values) if values else text


def tx(en, rw=None, fr=None, **values):
    """Inline text for one page: English, with Kinyarwanda and French when given."""
    text = {"en": en, "rw": rw, "fr": fr}.get(lang()) or en
    return text.format(**values) if values else text


def province_name(province):
    return t("prov_" + province, default=province)


def variable_name(column):
    return t("var_" + column, default=column)


def month_year(moment):
    """'15 Oct 2026' in the chosen language."""
    return f"{moment.day} {MONTHS[lang()][moment.month - 1]} {moment.year}"
