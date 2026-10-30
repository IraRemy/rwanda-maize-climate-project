"""
Insights & guidance (farmers).

Two clearly separated parts:
  1. What this project's data shows: findings computed from the dataset, in simple words.
  2. General advice: widely accepted good practice, NOT a result of this research, with no
     specific rates, dates or varieties; farmers are sent to extension services for advice
     that fits their land.
"""

import streamlit as st

from dashboard.components import charts
from dashboard.components.controls import fmt, go_to
from dashboard.services import analytics as an
from dashboard.services import data
from dashboard.utils.i18n import tx


def render():
    df = data.integrated()
    st.title(tx("Insights & guidance", "Ibyo twize n'inama", "Constats et conseils"))

    heading = tx("What this project's data shows", "Ibyo amakuru y'umushinga agaragaza",
                 "Ce que montrent les données du projet")
    st.markdown(f'<div class="section-label">1 · {heading}</div>', unsafe_allow_html=True)
    st.caption(tx("From the NISR survey and weather data for all 30 districts, Seasons A and B, 2018-2025. "
                  "These are patterns, not proof of cause.",
                  "Bivuye mu bushakashatsi bwa NISR n'amakuru y'ikirere ku turere 30, Ibihembwe A na B, "
                  "2018-2025. Ni ibigaragara, si gihamya y'icyabiteye.",
                  "D'après l'enquête du NISR et les données météo des 30 districts, saisons A et B, 2018-2025. "
                  "Ce sont des tendances, pas des preuves de cause."))
    season_avg = df.groupby("season")["maize_yield_kg_ha"].mean()
    groups, _ = an.adoption_groups(df, "inorganic_fertilizer_pct_plots", mode="within")
    irrigation, p_irrigation = an.adoption_groups(df, "irrigation_pct_farmers")
    irrigation_clear = p_irrigation < 0.05 and irrigation["mean_yield"].iloc[-1] > irrigation["mean_yield"].iloc[0]
    fert_gap = groups["mean_yield"].iloc[-1] - groups["mean_yield"].iloc[0]
    poor, _ = an.low_yield_conditions(df, an.CLIMATE)
    rain = poor.set_index("variable").loc["rain_total_mm"]
    temp = an.correlations(df, ["tmin_mean_c", "tavg_mean_c"], "within").iloc[0]
    summary = an.district_summary(df)
    spread = summary["avg_yield"].max() - summary["avg_yield"].min()

    findings = [
        ("🧪", tx("Fertilizer", "Ifumbire", "Engrais"),
         tx("In seasons when more of a district's fields got mineral fertilizer, its maize yield was on "
            "average {g} kg/ha {w} than in its seasons with the least fertilizer.",
            "Mu bihembwe imirima myinshi y'akarere yahawe ifumbire mvaruganda, umusaruro wabaga {w2} ho "
            "{g} kg/ha ugereranyije n'ibihembwe yahawe nke.",
            "Les saisons où plus de champs d'un district ont reçu de l'engrais minéral, le rendement était "
            "en moyenne {g} kg/ha {w3}.",
            g=fmt(abs(fert_gap)), w="higher" if fert_gap > 0 else "lower",
            w2="mwinshi" if fert_gap > 0 else "muke", w3="plus élevé" if fert_gap > 0 else "plus bas"),
         tx("What you can take from it: fertilizer used well tends to go with better harvests. Ask your "
            "agronomist what your soil needs.",
            "Icyo wakuramo: ifumbire ikoreshejwe neza ijyana n'umusaruro mwiza. Baza umujyanama mu buhinzi "
            "icyo ubutaka bwawe bukeneye.",
            "À retenir : un engrais bien utilisé va souvent avec de meilleures récoltes. Demandez à votre "
            "agronome ce dont votre sol a besoin.")),
        ("🌧️", tx("Rain", "Imvura", "Pluie"),
         tx("Seasons with poor maize were not mainly the driest ones: in this data they had on average "
            "{v} mm {w} rain than the same district's other seasons.",
            "Ibihembwe byeze nabi si ibyabuze imvura gusa: muri aya makuru byagize imvura {w2} ho {v} mm "
            "ugereranyije n'ibindi bihembwe by'akarere.",
            "Les mauvaises saisons n'étaient pas surtout les plus sèches : elles ont reçu en moyenne {v} mm "
            "de pluie {w3} que les autres saisons du même district.",
            v=fmt(abs(rain["difference"])), w="more" if rain["difference"] > 0 else "less",
            w2="nyinshi" if rain["difference"] > 0 else "nke",
            w3="de plus" if rain["difference"] > 0 else "de moins"),
         tx("What you can take from it: both too little and too much water can hurt. Drainage and timely "
            "planting matter as well as rain.",
            "Icyo wakuramo: amazi make cyangwa menshi cyane byombi bishobora kwangiza. Kuyobora amazi no gutera "
            "ku gihe ni ingenzi.",
            "À retenir : trop peu ou trop d'eau peuvent nuire. Le drainage et un semis à temps comptent aussi.")),
        ("🌡️", tx("Temperature", "Ubushyuhe", "Température"),
         tx("In this data, warmer seasons in a district went with {w} yields (correlation {r}). The link "
            "is {s}.",
            "Muri aya makuru, ibihembwe bishyushye mu karere byajyanaga n'umusaruro {w2} (isano {r}). "
            "Iyi sano ni {s2}.",
            "Ici, les saisons plus chaudes d'un district allaient avec un rendement {w3} (corrélation {r}). "
            "Le lien est {s3}.", r=f"{temp['r']:+.2f}",
            w="higher" if temp["r"] > 0 else "lower", w2="mwinshi" if temp["r"] > 0 else "muke",
            w3="plus élevé" if temp["r"] > 0 else "plus bas",
            s="weak" if abs(temp["r"]) < 0.3 else "moderate", s2="nto" if abs(temp["r"]) < 0.3 else "iringaniye",
            s3="faible" if abs(temp["r"]) < 0.3 else "modéré"),
         tx("What you can take from it: in Rwanda's cooler highlands, warmth helps maize grow; this does "
            "not mean hotter is always better.",
            "Icyo wakuramo: mu misozi ikonje, ubushyuhe bufasha ibigori gukura; ntibivuze ko ubushyuhe "
            "bwinshi buhora ari bwiza.",
            "À retenir : dans les hautes terres fraîches, la chaleur aide le maïs ; plus chaud n'est pas "
            "toujours mieux.")),
        ("💧", tx("Irrigation", "Kuhira", "Irrigation"),
         tx("The survey counts farmers who irrigate any crop. Places with more irrigation {w} higher maize "
            "yields ({a} vs {b} kg/ha).",
            "Ubushakashatsi bubara abahinzi buhira igihingwa icyo ari cyo cyose. Aho buhira cyane {w2} "
            "umusaruro w'ibigori mwinshi ({a} na {b} kg/ha).",
            "L'enquête compte les agriculteurs qui irriguent toute culture. Là où l'on irrigue plus, le "
            "maïs {w3} ({a} contre {b} kg/ha).",
            a=fmt(irrigation["mean_yield"].iloc[-1]), b=fmt(irrigation["mean_yield"].iloc[0]),
            w="had clearly" if irrigation_clear else "did not have clearly",
            w2="hagaragaye" if irrigation_clear else "ntihagaragaye",
            w3="était nettement meilleur" if irrigation_clear else "n'était pas nettement meilleur"),
         tx("What you can take from it: the data cannot show the effect of watering maize itself.",
            "Icyo wakuramo: amakuru ntashobora kwerekana ingaruka zo kuhira ibigori ubwabyo.",
            "À retenir : les données ne montrent pas l'effet d'arroser le maïs lui-même.")),
        ("🗺️", tx("Districts and seasons", "Uturere n'ibihembwe", "Districts et saisons"),
         tx("Season A averaged {a} kg/ha and Season B {b} kg/ha. Between districts, the average differs by "
            "up to {s} kg/ha.",
            "Igihembwe A cyeze {a} kg/ha, B {b} kg/ha. Hagati y'uturere, impuzandengo itandukana kugeza "
            "kuri {s} kg/ha.",
            "La saison A a donné {a} kg/ha et la B {b} kg/ha. Entre districts, l'écart atteint {s} kg/ha.",
            a=fmt(season_avg["A"]), b=fmt(season_avg["B"]), s=fmt(spread)),
         tx("What you can take from it: Season A is longer and wetter. Soil, altitude and farming habits "
            "also make districts differ.",
            "Icyo wakuramo: Igihembwe A ni kirekire kandi kigira imvura nyinshi. Ubutaka, ubutumburuke "
            "n'uburyo bwo guhinga nabyo bitandukanya uturere.",
            "À retenir : la saison A est plus longue et plus humide. Sol, altitude et pratiques expliquent "
            "aussi les écarts.")),
    ]
    for icon, title, finding, lesson in findings:
        with st.container(border=True):
            st.markdown(f"**{icon} {title}**")
            st.markdown(finding)
            st.caption(lesson)

    st.markdown(f'<div class="section-label">2 · {tx("General advice", "Inama rusange", "Conseils généraux")}</div>',
                unsafe_allow_html=True)
    charts.note(tx("This is general good practice, <b>not a result of this research</b>. For advice that fits "
                   "your field, talk to your sector agronomist, a Twigire Muhinzi farmer promoter, or RAB.",
                   "Izi ni inama rusange, <b>si ibyavuye muri ubu bushakashatsi</b>. Ku nama zijyanye n'umurima "
                   "wawe, vugana n'umujyanama mu buhinzi w'umurenge, umufashamyumvire wa Twigire Muhinzi, cyangwa RAB.",
                   "Ce sont des bonnes pratiques générales, <b>pas des résultats de cette recherche</b>. Pour un "
                   "conseil adapté, voyez l'agronome de secteur, un promoteur Twigire Muhinzi ou la RAB."), "info")
    advice = [
        ("🗓️", tx("Plant on time", "Tera ku gihe", "Semer à temps"),
         tx("Planting when the rains are established gives the crop the whole season. Your extension "
            "officer knows the right window for your area.",
            "Gutera imvura imaze kugwa neza biha igihingwa igihembwe cyose. Umukozi ushinzwe ubuhinzi azi "
            "igihe gikwiye iwanyu.",
            "Semer quand les pluies sont installées donne toute la saison à la culture. Votre agent connaît "
            "la bonne période chez vous.")),
        ("🪱", tx("Care for the soil", "Ita ku butaka", "Prendre soin du sol"),
         tx("Manure and compost improve soil over time; a soil test shows what is missing. Protect slopes "
            "against erosion.",
            "Imborera n'ifumbire y'ibimera byongera ubwiza bw'ubutaka; gupima ubutaka byerekana ibibura. "
            "Rinda imisozi isuri.",
            "Fumier et compost améliorent le sol ; une analyse de sol montre ce qui manque. Protégez les "
            "pentes de l'érosion.")),
        ("🧪", tx("Use fertilizer as advised", "Koresha ifumbire nk'uko ubigiriwemo inama",
                  "Utiliser l'engrais selon les conseils"),
         tx("The right type and amount depend on your soil and seed. Ask your agronomist; this platform "
            "does not give rates.",
            "Ubwoko n'ingano bikwiye biterwa n'ubutaka n'imbuto. Baza umujyanama; uru rubuga ntirutanga "
            "ingano z'ifumbire.",
            "Le type et la dose dépendent du sol et des semences. Demandez à votre agronome ; cette "
            "plateforme ne donne pas de doses.")),
        ("💧", tx("Manage water", "Yobora amazi", "Gérer l'eau"),
         tx("Keep rainwater in the field when it is dry (mulch, trenches) and drain it away when it is too "
            "wet.",
            "Bika amazi y'imvura mu murima mu gihe cy'izuba (gusasira, imirwanyasuri) kandi uyayobore "
            "igihe ari menshi.",
            "Retenez l'eau de pluie au champ quand il fait sec (paillage, tranchées) et drainez quand c'est "
            "trop humide.")),
        ("📻", tx("Follow the weather", "Kurikira iteganyagihe", "Suivre la météo"),
         tx("Meteo Rwanda publishes seasonal forecasts before each season. Use them to prepare.",
            "Meteo Rwanda itangaza iteganyagihe ry'igihembwe mbere ya buri gihembwe. Ryifashishe witegura.",
            "Meteo Rwanda publie des prévisions saisonnières avant chaque saison. Utilisez-les pour vous "
            "préparer.")),
    ]
    cols = st.columns(2)
    for i, (icon, title, body) in enumerate(advice):
        with cols[i % 2]:
            charts.card(title, body, icon)
    if st.button(tx("🌽  Estimate my harvest", "🌽  Teganya umusaruro wanjye", "🌽  Estimer ma récolte"),
                 type="primary", width="stretch"):
        go_to("predict")

