"""
Maize Yield Predictor: the evaluated model (Ridge, one per season) estimates a district's
maize yield for a coming season from its 13 inputs.

Farmers get plain language, weather presets and the inputs that matter most; officers get
every input. Both use the same model, the same checks and the same explanations:
    1. the inputs start from the district's latest survey values and usual weather;
    2. on "Estimate", impossible values are refused and values the model never saw are flagged;
    3. the estimate comes from the saved sklearn pipeline (imputer -> scaler -> Ridge);
    4. the result shows the model's real error range, comparisons, and what drove it.
Predictions are kept for this session only.
"""

from datetime import datetime
from urllib.parse import quote

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import GOLD, GREEN, RED_TEXT
from dashboard.components.controls import fmt
from dashboard.services import data, model, reports
from dashboard.utils.i18n import province_name, t, tx

BAG_KG = 100
UNITS_HA = {"m2": 0.0001, "are": 0.01, "ha": 1.0}

# Plain label, unit and where to find the value, for every input the user can change.
INPUTS = {
    "inorganic_fertilizer_pct_plots": dict(
        unit="%", step=1.0,
        label=("Maize fields in the district given mineral fertilizer (NPK, DAP, urea)",
               "Imirima y'ibigori mu karere ihabwa ifumbire mvaruganda (NPK, DAP, ire)",
               "Champs de maïs du district avec engrais minéral (NPK, DAP, urée)"),
        help=("Share of maize plots, from the NISR survey. Your sector agronomist or a Twigire Muhinzi "
              "farmer promoter can tell you what is common in your area.",
              "Ijanisha ry'imirima y'ibigori, riva mu bushakashatsi bwa NISR. Umujyanama mu buhinzi "
              "w'umurenge cyangwa umufashamyumvire wa Twigire Muhinzi bashobora kukubwira ibimenyerewe iwanyu.",
              "Part des parcelles de maïs (enquête du NISR). L'agronome de secteur ou un promoteur "
              "Twigire Muhinzi peut vous dire ce qui est courant chez vous.")),
    "organic_fertilizer_pct_plots": dict(
        unit="%", step=1.0,
        label=("Maize fields given manure or compost", "Imirima y'ibigori ihabwa ifumbire y'imborera",
               "Champs de maïs avec fumier ou compost"),
        help=("Share of maize plots, from the NISR survey.", "Ijanisha ry'imirima, rivuye muri NISR.",
              "Part des parcelles de maïs (NISR).")),
    "irrigation_pct_farmers": dict(
        unit="%", step=1.0,
        label=("Farmers who irrigate (any crop)", "Abahinzi buhira (igihingwa icyo ari cyo cyose)",
               "Agriculteurs qui irriguent (toute culture)"),
        help=("Share of farmers, from the NISR survey. The survey does not report irrigation of maize "
              "fields only.", "Ijanisha ry'abahinzi (NISR). Ubushakashatsi ntibugaragaza kuhira ibigori gusa.",
              "Part des agriculteurs (NISR). L'enquête ne donne pas l'irrigation du maïs seul.")),
    "rainy_days": dict(
        unit="days", step=1.0,
        label=("Rainy days in the season (days with at least 1 mm)", "Iminsi y'imvura mu gihembwe (≥ 1 mm)",
               "Jours de pluie dans la saison (≥ 1 mm)"),
        help=("Meteo Rwanda's seasonal forecast says whether rain is expected to be above, near or below "
              "normal.", "Iteganyagihe rya Meteo Rwanda rivuga niba imvura izaba nyinshi, isanzwe cyangwa nke.",
              "La prévision saisonnière de Meteo Rwanda indique si la pluie sera au-dessus, proche ou "
              "en dessous de la normale.")),
    "max_dry_spell_days": dict(
        unit="days", step=1.0,
        label=("Longest run of days without rain", "Iminsi myinshi ikurikiranye nta mvura",
               "Plus longue période sans pluie"),
        help=("Counted over the whole season.", "Ibarwa mu gihembwe cyose.", "Sur toute la saison.")),
    "tmax_mean_c": dict(
        unit="°C", step=0.1,
        label=("Average daytime high temperature in the season", "Ubushyuhe bwo ku manywa mu gihembwe",
               "Température maximale moyenne de la saison"),
        help=("Season average of the daily maximum.", "Impuzandengo y'ubushyuhe bwo hejuru bwa buri munsi.",
              "Moyenne de la température maximale journalière.")),
    "rain_flowering_mm": dict(
        unit="mm", step=5.0,
        label=("Rain while maize flowers", "Imvura igihe ibigori birabya", "Pluie pendant la floraison"),
        help=("Flowering: December-January in Season A, May in Season B.",
              "Irabya: Ukuboza-Mutarama mu Gihembwe A, Gicurasi mu Gihembwe B.",
              "Floraison : décembre-janvier en saison A, mai en saison B.")),
    "dry_spell_flowering_days": dict(
        unit="days", step=1.0,
        label=("Longest dry run while maize flowers", "Iminsi myinshi nta mvura igihe cy'irabya",
               "Plus longue période sèche pendant la floraison"),
        help=("During the flowering months.", "Mu mezi y'irabya.", "Pendant les mois de floraison.")),
    "tmax_flowering_c": dict(
        unit="°C", step=0.1,
        label=("Daytime high temperature while maize flowers", "Ubushyuhe bwo ku manywa igihe cy'irabya",
               "Température maximale pendant la floraison"),
        help=("During the flowering months.", "Mu mezi y'irabya.", "Pendant les mois de floraison.")),
    "yield_last_year": dict(
        unit="kg/ha", step=10.0,
        label=("District yield in the same season last year", "Umusaruro w'akarere mu gihembwe nk'iki umwaka ushize",
               "Rendement du district à la même saison l'an dernier"),
        help=("The model's strongest input. Filled in from the latest NISR survey.",
              "Ni cyo modeli yitaho cyane. Byuzujwe hakoreshejwe ubushakashatsi bwa NISR buheruka.",
              "L'entrée la plus forte du modèle. Remplie avec la dernière enquête du NISR.")),
    "harvested_area_ha": dict(
        unit="ha", step=100.0,
        label=("Maize area harvested in the district", "Ubuso bw'ibigori bwasaruwe mu karere",
               "Superficie de maïs récoltée dans le district"),
        help=("From the latest NISR survey. The model uses its logarithm.",
              "Kiva mu bushakashatsi bwa NISR buheruka.", "Dernière enquête du NISR (le modèle en prend le logarithme).")),
}
FARMER_INPUTS = ["inorganic_fertilizer_pct_plots", "organic_fertilizer_pct_plots", "irrigation_pct_farmers"]
WEATHER_INPUTS = model.WEATHER
MORE_INPUTS = ["yield_last_year", "harvested_area_ha"]


def label(feature):
    if feature == "log_harvested_area":
        feature = "harvested_area_ha"
    if feature == "year_trend":
        return tx("Year (trend)", "Umwaka (icyerekezo)", "Année (tendance)")
    if feature == "is_season_B":
        return tx("Season", "Igihembwe", "Saison")
    info = INPUTS[feature]
    return f"{tx(*info['label'])} ({info['unit']})"


def render_farmer():
    predictor(full=False)


def render_official():
    predictor(full=True)


# =============================================================================
# 1. INPUTS
# =============================================================================

def slider_range(feature, season, value):
    """Slider limits: physically possible values, wide enough to go beyond the data."""
    if feature in model.PRACTICES:
        return 0.0, 100.0
    low, high = model.bundle()["input_ranges"]["log_harvested_area" if feature == "harvested_area_ha"
                                               else feature]
    if feature == "harvested_area_ha":
        low, high = np.exp(low), np.exp(high)
    span = high - low
    low, high = max(low - 0.5 * span, 0.0), high + 0.5 * span
    if feature in ("rainy_days", "max_dry_spell_days", "dry_spell_flowering_days"):
        high = min(high, model.SEASON_DAYS[season])
    low, high = min(low, value), max(high, value)
    step = INPUTS[feature]["step"]
    return float(np.floor(low / step) * step), float(np.ceil(high / step) * step)


def number(feature, season, value, key):
    low, high = slider_range(feature, season, value)
    info = INPUTS[feature]
    return float(st.slider(label(feature), low, high, float(round(value / info["step"]) * info["step"]),
                           step=info["step"], format="%d" if info["step"] >= 1 else "%.1f",
                           help=tx(*info["help"]), key=key))


def collect_inputs(full):
    """Draw the input form; returns (district, season, year, inputs, reference, hectares)."""
    st.markdown(f"#### 1 · {tx('Where and when', 'Hehe kandi ryari', 'Où et quand')}")
    districts = sorted(data.DISTRICT_PROVINCE)
    current = st.session_state.get("district_choice")
    a, b = st.columns(2)
    district = a.selectbox(t("district"), districts,
                           index=districts.index(current) if current in districts else 0,
                           format_func=lambda d: f"{d} · {province_name(data.DISTRICT_PROVINCE[d])}")
    st.session_state["district_choice"] = district
    choices, default = model.target_seasons()
    season, year = b.selectbox(tx("Season to estimate", "Igihembwe giteganywa", "Saison à estimer"), choices,
                               index=choices.index(default),
                               format_func=lambda c: t("season_x", season=c[0]) + f" {c[1]}")
    st.caption(t("season_months_" + season) + " " +
               tx("The district itself is not a model input: it fills in the inputs below with the "
                  "district's own values and gives the comparisons.",
                  "Akarere ubwako si kimwe mu byo modeli ikoresha: kuzuza ibiri hepfo hakoreshejwe "
                  "amakuru y'akarere no gutanga igereranya.",
                  "Le district n'est pas une entrée du modèle : il remplit les valeurs ci-dessous et "
                  "sert aux comparaisons."))
    reference, last_year = model.defaults(district, season, year)
    # Round the defaults as the inputs show them, so an untouched input changes nothing.
    for feature in model.PRACTICES:
        reference[feature] = float(round(reference[feature]))
    reference["yield_last_year"] = float(round(reference["yield_last_year"] / 10) * 10)
    reference["log_harvested_area"] = float(np.log(round(np.exp(reference["log_harvested_area"]) / 100) * 100))
    inputs = dict(reference)
    key = f"{district}_{season}_{year}"

    st.markdown(f"#### 2 · {tx('Farming in the district', 'Ubuhinzi mu karere', 'Pratiques dans le district')}")
    st.caption(tx("Filled in from {district}'s latest survey (Season {season} {year}). Move a slider to "
                  "test \"what if\".",
                  "Byuzujwe hakoreshejwe ubushakashatsi buheruka bwa {district} (Igihembwe {season} {year}). "
                  "Imura akabari ugerageze.",
                  "Rempli avec la dernière enquête de {district} (Saison {season} {year}). Déplacez un curseur.",
                  district=district, season=season, year=last_year))
    for feature in FARMER_INPUTS:
        inputs[feature] = number(feature, season, reference[feature], f"{feature}_{key}")

    st.markdown(f"#### 3 · {tx('Expected weather', 'Ikirere witeze', 'Météo attendue')}")
    # a horizontal radio wraps onto a second line on a phone, so every choice stays visible
    kind = st.radio(tx("Weather outlook", "Uko ikirere kizaba", "Perspective météo"),
                    ["dry", "normal", "wet", "custom"], index=1, horizontal=True,
                    key=f"outlook_{key}", format_func=lambda k: t("outlook_" + k))
    if kind != "custom":
        inputs.update(model.outlook(district, season, kind))
    st.caption(t("weather_help", district=district, season=season))
    if kind == "custom" or full:
        with st.container(border=True):
            for feature in WEATHER_INPUTS:
                inputs[feature] = number(feature, season, inputs[feature], f"{feature}_{kind}_{key}")

    with st.expander(tx("4 · Other model inputs", "4 · Ibindi modeli ikoresha", "4 · Autres entrées du modèle"),
                     expanded=full):
        inputs["yield_last_year"] = number("yield_last_year", season, reference["yield_last_year"], f"lag_{key}")
        area = number("harvested_area_ha", season, float(np.exp(reference["log_harvested_area"])), f"area_{key}")
        inputs["log_harvested_area"] = float(np.log(max(area, 1.0)))
        st.caption(tx("Year {year} sets the model's trend input; Season {season} chooses the Season {season} "
                      "model.", "Umwaka {year} ugena icyerekezo; Igihembwe {season} gihitamo modeli yacyo.",
                      "L'année {year} fixe la tendance ; la saison {season} choisit son modèle.",
                      year=year, season=season))

    st.markdown(f"#### {tx('Optional: your field', 'Si ngombwa: umurima wawe', 'Facultatif : votre champ')}")
    a, b = st.columns([3, 2])
    size = a.number_input(t("field_size"), min_value=0.0, max_value=1_000_000.0, value=10.0, step=1.0,
                          help=tx("Not used by the model: only to turn kg/ha into kg for your field.",
                                  "Modeli ntiyikoresha: ni uguhindura kg/ha mo kg z'umurima wawe.",
                                  "Non utilisé par le modèle : sert à convertir en kg pour votre champ."))
    unit = b.selectbox(t("field_unit"), list(UNITS_HA), index=1, format_func=lambda u: t("unit_" + u))
    return district, season, year, inputs, reference, size * UNITS_HA[unit]


# =============================================================================
# 2. PAGE
# =============================================================================

def predictor(full):
    st.title(tx("Maize Yield Predictor", "Teganya umusaruro w'ibigori", "Prédicteur du rendement du maïs"))
    st.caption(tx("Estimate the average maize yield of a district for a coming season, with the "
                  "project's tested model. It is an estimate, not a promise.",
                  "Teganya impuzandengo y'umusaruro w'ibigori mu karere mu gihembwe kizaza, hakoreshejwe "
                  "modeli y'umushinga yageragejwe. Ni igereranya, si isezerano.",
                  "Estimez le rendement moyen du maïs d'un district pour une saison à venir avec le modèle "
                  "testé du projet. C'est une estimation, pas une promesse."))
    if model.info()["source"] == "rebuilt":
        st.info("The saved model file was not found, so the evaluated model was rebuilt from the Stage 5 "
                "code and checked against its test predictions.")
    left, right = st.columns([5, 4], gap="large")
    with left:
        district, season, year, inputs, reference, hectares = collect_inputs(full)
        signature = (district, season, year, tuple(round(inputs[f], 4) for f in model.FEATURES))
        pressed = st.button(tx("Estimate yield", "Teganya umusaruro", "Estimer le rendement"), type="primary",
                            width="stretch", icon="🌽")
    with right:
        if pressed:
            run(district, season, year, inputs, reference, hectares, signature)
        result = st.session_state.get("prediction")
        if result is None:
            st.info(tx("Set the inputs, then press Estimate yield.",
                       "Shyiraho amakuru, hanyuma ukande Teganya umusaruro.",
                       "Réglez les entrées, puis appuyez sur Estimer le rendement."))
        else:
            if result["signature"] != signature:
                st.warning(tx("The inputs changed: press Estimate yield again to update.",
                              "Hari ibyahindutse: ongera ukande Teganya umusaruro.",
                              "Les entrées ont changé : appuyez de nouveau sur Estimer."))
            show_result(result, full)
    history()


def run(district, season, year, inputs, reference, hectares, signature):
    errors, warnings = model.validate(season, inputs)
    if errors:
        st.session_state.pop("prediction", None)
        for feature, problem in errors:
            st.error(f"{label(feature)}: " + tx("this value is not possible.", "aka gaciro ntigashoboka.",
                                                "cette valeur est impossible."))
        st.stop()
    value = model.estimate(season, inputs)
    low, high = model.error_range(season, value)
    df = data.integrated()
    district_avg = df[(df["district"] == district) & (df["season"] == season)]["maize_yield_kg_ha"]
    national_avg = df[df["season"] == season]["maize_yield_kg_ha"].mean()
    baseline, parts = model.explain(season, inputs)
    result = dict(
        signature=signature, time=datetime.now().strftime("%d %b %Y %H:%M"), district=district,
        season=season, year=year, estimate=value, low=low, high=high, hectares=hectares,
        district_avg=float(district_avg.mean()), district_min=float(district_avg.min()),
        district_max=float(district_avg.max()), national_avg=float(national_avg),
        comparison=model.compare(value, district_avg.mean()),
        national_comparison=model.compare(value, national_avg),
        baseline=baseline, parts=parts, raw_inputs=dict(inputs),
        warnings=warnings, moved=model.contributions(season, inputs, reference))
    st.session_state["prediction"] = result
    st.session_state.setdefault("prediction_history", []).append(result)


def warning_text(warning):
    feature, level, low, high, value = warning
    if feature == "year_trend":
        first = model.first_year()
        return "⚠️ " + tx("Year {year} is after the years the model was tested on (up to {last}): it "
                          "extends the trend, so treat the estimate with extra care.",
                          "Umwaka {year} uri nyuma y'imyaka modeli yageragerejweho (kugeza {last}): "
                          "ikomeza icyerekezo, bityo witondere iri gereranya.",
                          "L'année {year} est après les années testées (jusqu'à {last}) : le modèle "
                          "prolonge la tendance, prudence.",
                          year=int(first + value), last=int(first + high))
    if feature == "log_harvested_area":
        low, high = np.exp(low), np.exp(high)
    far = level == "far"
    return (("⛔ " if far else "⚠️ ") + f"{label(feature)}: " +
            tx("outside the values seen in 2019-2025 ({low}-{high}). The estimate is an extrapolation"
               + (" and should not be relied on." if far else "."),
               "biri hanze y'ibyabonetse muri 2019-2025 ({low}-{high}). Iri gereranya ntirizewe"
               + (" na gato." if far else " cyane."),
               "hors des valeurs vues en 2019-2025 ({low}-{high}). C'est une extrapolation"
               + (" peu fiable." if far else "."),
               low=fmt(low, 1), high=fmt(high, 1)))


def show_result(r, full):
    value = r["estimate"]
    with st.container(border=True):
        st.markdown(f'<div class="muted">{tx("Estimated maize yield", "Umusaruro w'ibigori uteganyijwe", "Rendement estimé")}'
                    f' · {r["district"]}, {t("season_x", season=r["season"])} {r["year"]}</div>'
                    f'<div class="big-number">{fmt(value)} <span style="font-size:1.2rem">kg/ha</span></div>'
                    f'<div class="muted">= {value / 1000:,.2f} t/ha · '
                    + tx("likely between {low} and {high} kg/ha", "birashoboka hagati ya {low} na {high} kg/ha",
                         "probablement entre {low} et {high} kg/ha", low=fmt(r["low"]), high=fmt(r["high"]))
                    + "</div>", unsafe_allow_html=True)
        charts.show(charts.gauge(value, r["district_min"], r["district_max"],
                                 {"district average": r["district_avg"]}), key="gauge")
        st.caption(tx("Gold line: the district's average. Shaded band: its lowest to highest yield, 2018-2025.",
                      "Umurongo w'umuhondo: impuzandengo y'akarere. Igice cy'icyatsi: umusaruro wako muto "
                      "n'uwo hejuru, 2018-2025.",
                      "Ligne dorée : moyenne du district. Bande : son rendement le plus bas et le plus haut, "
                      "2018-2025."))
        words = {"below": tx("below", "munsi ya", "en dessous de"), "close": tx("close to", "hafi ya", "proche de"),
                 "above": tx("above", "hejuru ya", "au-dessus de")}
        st.markdown(tx("Based on the conditions entered, the model estimates **{value} kg per hectare**. This "
                       "is **{cmp}** {district}'s Season {season} average of {avg} kg/ha, and {ncmp} the "
                       "national Season {season} average of {nat} kg/ha.",
                       "Hashingiwe ku byo washyizemo, modeli iteganya **{value} kg kuri hegitari**. Ibi biri "
                       "**{cmp}** impuzandengo ya {district} mu Gihembwe {season} ({avg} kg/ha), kandi {ncmp} "
                       "impuzandengo y'igihugu ({nat} kg/ha).",
                       "Selon les conditions saisies, le modèle estime **{value} kg par hectare**, soit **{cmp}** "
                       "la moyenne de {district} en saison {season} ({avg} kg/ha) et {ncmp} la moyenne "
                       "nationale ({nat} kg/ha).",
                       value=fmt(value), cmp=words[r["comparison"]], district=r["district"], season=r["season"],
                       avg=fmt(r["district_avg"]), ncmp=words[r["national_comparison"]], nat=fmt(r["national_avg"])))
        st.caption(tx("\"Close to\" means within 10% of the average.", "\"Hafi ya\" bivuga mu ntera ya 10%.",
                      "« Proche de » = à moins de 10 %."))
        if r["hectares"] > 0:
            kg = value * r["hectares"]
            charts.note(f"{tx('Your field', 'Umurima wawe', 'Votre champ')} ({r['hectares']:,.2f} ha): "
                        f"<b>{fmt(kg)} kg</b> ≈ {t('bags', bags=f'{kg / BAG_KG:,.1f}')} · "
                        + tx("likely {low}-{high} kg", "birashoboka {low}-{high} kg", "probablement {low}-{high} kg",
                             low=fmt(r["low"] * r["hectares"]), high=fmt(r["high"] * r["hectares"])), "ok")
        for w in r["warnings"]:
            charts.note(warning_text(w), "danger" if w[1] == "far" else "flag")

    with st.container(border=True):
        st.markdown(f"**{tx('Why this estimate', "Impamvu y'iri gereranya", 'Pourquoi cette estimation')}**")
        explanation(r, full)

    with st.container(border=True):
        info = model.info()
        er = info["error_range"][r["season"]]
        st.markdown(f"**{tx('How sure is it?', 'Rizewe rite?', 'Quelle fiabilité ?')}**")
        st.markdown(tx("On the {n} Season {season} test cases (2024-2025, not used in training), the real yield "
                       "differed from the model's estimate by between {p10} and {p90} kg/ha in 8 cases out of 10. "
                       "Typical error (RMSE) for this season: {rmse} kg/ha. The model does not give a "
                       "confidence percentage, so none is shown.",
                       "Ku bihembwe {n} by'igerageza (2024-2025, bitakoreshejwe mu kwiga), umusaruro nyawo "
                       "wari hagati ya {p10} na {p90} kg/ha y'igereranya mu nshuro 8 kuri 10. Ikosa risanzwe: "
                       "{rmse} kg/ha.",
                       "Sur {n} cas tests de saison {season} (2024-2025, non utilisés pour l'apprentissage), le "
                       "rendement réel s'écartait de l'estimation de {p10} à {p90} kg/ha 8 fois sur 10. Erreur "
                       "typique : {rmse} kg/ha.",
                       n=er["n"], season=r["season"], p10=f"{er['p10']:+,.0f}", p90=f"{er['p90']:+,.0f}",
                       rmse=fmt(info["metrics_by_season"][r["season"]]["RMSE"])))
        st.caption(tx("It estimates a district average. One field also depends on seed, soil, planting "
                      "date, spacing, pests and care.",
                      "Riteganya impuzandengo y'akarere. Umurima umwe uterwa kandi n'imbuto, ubutaka, igihe "
                      "cyo gutera, intera, ibyonnyi n'uko witaweho.",
                      "C'est une moyenne de district. Un champ dépend aussi des semences, du sol, de la date "
                      "de semis, de l'espacement, des ravageurs et de l'entretien."))
        record = report_record(r)
        a, b = st.columns(2)
        a.download_button(tx("Download PDF report", "Kuramo raporo (PDF)", "Télécharger le rapport PDF"),
                          reports.prediction_report(record, info),
                          file_name=f"maize_prediction_{r['district']}_{r['season']}{r['year']}.pdf",
                          mime="application/pdf", width="stretch", icon=":material/picture_as_pdf:")
        text = (f"Maize {r['district']} {r['season']}{r['year']}: ~{fmt(value)} kg/ha "
                f"({fmt(r['low'])}-{fmt(r['high'])}). Rwanda Maize Intelligence")
        b.link_button(t("share_whatsapp"), "https://wa.me/?text=" + quote(text), width="stretch")


def explanation(r, full):
    parts = pd.Series(r["parts"]).drop(["is_season_B"], errors="ignore")
    if not full:
        top = parts.reindex(parts.abs().sort_values(ascending=False).index).head(4)
        st.caption(tx("Compared with an average season in the training data ({base} kg/ha), these inputs "
                      "moved the estimate most:",
                      "Ugereranyije n'igihembwe gisanzwe mu makuru modeli yigiyeho ({base} kg/ha), ibi ni "
                      "byo byahinduye igereranya cyane:",
                      "Par rapport à une saison moyenne des données d'apprentissage ({base} kg/ha), ces "
                      "entrées ont le plus pesé :", base=fmt(r["baseline"])))
        for feature, change in top.items():
            arrow, color = ("⬆️", GREEN) if change >= 0 else ("⬇️", RED_TEXT)
            st.markdown(f"{arrow} {label(feature)}: <b style='color:{color}'>{change:+,.0f} kg/ha</b>",
                        unsafe_allow_html=True)
    else:
        order = parts.reindex(parts.abs().sort_values(ascending=False).index)
        fig = go.Figure(go.Waterfall(
            orientation="h", measure=["absolute"] + ["relative"] * len(order) + ["total"],
            y=["Average training season"] + [label(f) for f in order.index] + ["Estimate"],
            x=[r["baseline"]] + list(order.values) + [0],
            increasing=dict(marker_color=GREEN), decreasing=dict(marker_color=RED_TEXT),
            totals=dict(marker_color=GOLD), connector=dict(line=dict(color="#ccc")),
            hovertemplate="%{y}: %{x:+,.0f} kg/ha<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(title="kg/ha")
        charts.show(charts.style(fig, height=110 + 30 * len(order), legend=False), key="waterfall")
        st.caption("Exact contributions of a linear model (equal to SHAP values): each bar is the input's "
                   "coefficient times its distance from the training average. They describe how the model "
                   "behaves, not what causes yield in the field.")
    if r["moved"]:
        st.markdown("**" + tx("What you changed", "Ibyo wahinduye", "Ce que vous avez changé") + "**")
        for feature, change in sorted(r["moved"].items(), key=lambda kv: -abs(kv[1])):
            st.markdown(f"{label(feature)}: **{change:+,.0f} kg/ha**")


def report_record(r):
    inputs = {label(f): (np.exp(v) if f == "log_harvested_area" else v)
              for f, v in r["raw_inputs"].items() if f not in ("is_season_B", "year_trend")}
    return dict(time=r["time"], district=r["district"], season=r["season"], year=r["year"],
                estimate=r["estimate"], low=r["low"], high=r["high"], district_avg=r["district_avg"],
                comparison={"below": "below", "close": "close to", "above": "above"}[r["comparison"]],
                inputs=inputs, warnings=[warning_text(w).lstrip("⚠️⛔ ") for w in r["warnings"]])


def history():
    rows = st.session_state.get("prediction_history", [])
    if not rows:
        return
    st.subheader(tx("Your predictions in this session", "Ibyo wateganyije muri iki gihe",
                    "Vos prédictions de cette session"))
    st.caption(tx("Kept only while this page is open; nothing is saved on the server.",
                  "Bibikwa gusa iyi paji ifunguye; nta kibikwa kuri seriveri.",
                  "Conservées seulement pendant la session ; rien n'est enregistré sur le serveur."))
    table = pd.DataFrame([{
        "date": r["time"], "district": r["district"], "season": f"{r['season']} {r['year']}",
        "estimate_kg_ha": round(r["estimate"]), "likely_low": round(r["low"]), "likely_high": round(r["high"]),
        "district_avg_kg_ha": round(r["district_avg"]), "comparison": r["comparison"],
        "warnings": len(r["warnings"]),
        **{f: round(v, 2) for f, v in r["raw_inputs"].items()}} for r in rows])
    st.dataframe(table, hide_index=True, width="stretch")
    a, b, c = st.columns(3)
    a.download_button("CSV", reports.to_csv(table), file_name="maize_predictions.csv", mime="text/csv",
                      width="stretch", icon=":material/download:")
    b.download_button("Excel", reports.to_excel({"predictions": table}), file_name="maize_predictions.xlsx",
                      width="stretch", icon=":material/table:")
    if c.button(tx("Clear history", "Siba amateka", "Effacer l'historique"), width="stretch"):
        st.session_state.pop("prediction_history", None)
        st.session_state.pop("prediction", None)
        st.rerun()
