"""
District profile (district agronomists and extension staff; phone in the field).

"How is my district doing this season, compared with last year and with its neighbours?"

Besides the wireframe, this view adds three things for use in the field: the bordering
districts side by side, a harvest calculator for one field (in m², ares or hectares, and
100 kg bags) and a short summary to share by WhatsApp or SMS. The district is kept in the
page link (?district=...), so a link to one district can be shared.
"""

from urllib.parse import quote

import plotly.graph_objects as go
import streamlit as st

from dashboard import charts, data, geo
from dashboard.charts import GREY_LIGHT, RED_TEXT, SEASON_COLORS
from dashboard.i18n import province_name, t
from dashboard.views.common import change_note, fmt, season_picker, year_picker

TARGET = "maize_yield_kg_ha"
BAG_KG = 100                                    # a standard sack of maize grain
UNITS_HA = {"m2": 0.0001, "are": 0.01, "ha": 1.0}
MEASURE_JUMP = 15                               # national plot share change (points) to flag


def pick_district(districts):
    """District from the page link, else the last one opened, else the first."""
    linked = st.query_params.get("district")
    current = st.session_state.get("district_choice") or (linked if linked in districts else None)
    current = current if current in districts else districts[0]
    choice = st.selectbox(t("district"), districts, index=districts.index(current),
                          format_func=lambda d: f"{d} · {province_name(data.DISTRICT_PROVINCE[d])}")
    st.session_state["district_choice"] = choice
    st.query_params["district"] = choice
    return choice


def measure_jumps():
    """Years where the national share of plots with inorganic fertilizer jumps (definition check)."""
    check = data.read_dataset("definition_check.csv")
    plots = check[check["practice"] == "inorganic_fertilizer"].set_index("year")["mean_pct_plots"]
    return {year: (plots[year - 1], plots[year]) for year in plots.index[1:]
            if abs(plots[year] - plots[year - 1]) >= MEASURE_JUMP}


def render():
    df = data.integrated()
    districts = sorted(df["district"].unique())

    title, controls = st.columns([2, 3], vertical_alignment="bottom")
    with controls:
        c1, c2, c3 = st.columns([3, 3, 2])
        with c1:
            district = pick_district(districts)
        with c2:
            season = season_picker()
        with c3:
            year = year_picker(df["year"].unique())
    with title:
        st.caption(province_name(data.DISTRICT_PROVINCE[district]))
        st.title(district)

    rows = df[(df["district"] == district) & (df["season"] == season)].set_index("year")
    row = rows.loc[year]
    nat = data.national_by_season(df)[season]
    previous = rows[TARGET].get(year - 1)

    # --- stat tiles ----------------------------------------------------------
    tiles = st.columns(4)
    with tiles[0]:
        charts.kpi(t("kpi_yield", season=season, year=year), f"{fmt(row[TARGET])} kg/ha",
                   change_note(row[TARGET], previous, year - 1) + " · "
                   + t("national_avg_is", value=fmt(nat[year])))
    with tiles[1]:
        charts.kpi(t("kpi_area"), f"{fmt(row['maize_harvested_area_ha'])} ha",
                   t("kpi_area_note", season=season, year=year))
    with tiles[2]:
        jump = measure_jumps().get(year)
        charts.kpi(t("kpi_fert"), f"{fmt(row['inorganic_fertilizer_pct_plots'])}%",
                   t("kpi_fert_note", organic=fmt(row["organic_fertilizer_pct_plots"])),
                   flag=t("measure_flag", year=year, before=fmt(jump[0]), now=fmt(jump[1]))
                   if jump else None)
    with tiles[3]:
        charts.kpi(t("kpi_irrigation"), f"{fmt(row['irrigation_pct_farmers'])}%",
                   t("kpi_irrigation_note"))

    # --- history and weather -------------------------------------------------
    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.subheader(t("history_title", season=season))
        charts.show(history_chart(rows[TARGET], nat, district, season, year))
        above = int((rows[TARGET] > nat.reindex(rows.index)).sum())
        prov = df[(df["province"] == row["province"]) & (df["season"] == season)
                  & (df["year"] == year)][TARGET].mean()
        st.markdown(t("history_text", district=district, above=above, n=len(rows),
                      province=province_name(row["province"]), season=season, year=year,
                      prov=fmt(prov)))

    with right, st.container(border=True):
        st.subheader(t("weather_title"))
        st.caption(t("weather_sub", season=season, year=year))
        weather_rows(df, district, season, row)
        st.caption(t("weather_source"))

    # --- estimate next to the simple rule ------------------------------------
    with st.container(border=True):
        estimate_panel(district, season, year)

    # --- neighbours, field calculator, sharing -------------------------------
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.subheader(t("neighbours_title"))
        st.caption(t("neighbours_sub", season=season, year=year))
        names = [district] + geo.NEIGHBOURS[district]
        sel = df[(df["year"] == year) & (df["season"] == season)].set_index("district")
        values = sel.loc[names, TARGET].sort_values(ascending=False)
        charts.show(charts.hbar(list(values.index), list(values.values),
                                [SEASON_COLORS[season] if d == district else GREY_LIGHT
                                 for d in values.index]))
        rank = list(values.index).index(district) + 1
        st.markdown(t("neighbours_text", district=district, rank=rank, n=len(values)))

    with right, st.container(border=True):
        field_calculator(rows[TARGET], district, season, year)

    with st.container(border=True):
        share_box(district, season, year, row, previous, nat[year], df)


def history_chart(series, nat, district, season, year):
    fig = go.Figure()
    fig.add_bar(x=series.index.astype(str), y=series.values, name=district,
                marker_color=[SEASON_COLORS[season] if y == year else charts.BLUE_LIGHT
                              if season == "A" else "#f4b59a" for y in series.index],
                hovertemplate="%{x}: %{y:,.0f} kg/ha<extra>" + district + "</extra>")
    fig.add_bar(x=nat.index.astype(str), y=nat.values, name=t("national_average"),
                marker_color=GREY_LIGHT,
                hovertemplate="%{x}: %{y:,.0f} kg/ha<extra>" + t("national_average") + "</extra>")
    fig.update_layout(barmode="group")
    return charts.style(fig, height=300)


def weather_rows(df, district, season, row):
    """This season against the district's 2018-2025 normal for the same season."""
    items = [  # column, digits, unit, 'worse' direction (-1 = less is worse, +1 = more is worse)
        ("rain_total_mm", 0, "mm", -1),
        ("rainy_days", 0, "", -1),
        ("max_dry_spell_days", 0, t("days"), +1),
        ("tmax_flowering_c", 1, "°C", 0),
    ]
    for column, digits, unit, worse in items:
        value = row[column]
        normal = data.district_normal(df, district, season, column)
        diff = value - normal
        if column == "rain_total_mm":
            change = f"{100 * diff / normal:+.0f}%"
        else:
            change = f"{diff:+.{digits}f} {unit or t('days')}"
        bad = worse != 0 and diff * worse > 0 and abs(diff) >= (0.05 * normal if digits == 0 else 0.5)
        color = RED_TEXT if bad else charts.INK_SOFT
        a, b = st.columns([3, 2])
        a.markdown(f"{t('w_' + column)}<br><span class='muted'>{t('normal')} "
                   f"{fmt(normal, digits)} {unit}</span>", unsafe_allow_html=True)
        b.markdown(f"<div style='text-align:right'><b style='font-size:1.3rem'>{fmt(value, digits)} "
                   f"{unit}</b><br><span style='color:{color};font-size:0.85rem'>{change}</span></div>",
                   unsafe_allow_html=True)


def estimate_panel(district, season, year):
    est = data.estimates(district, year, season)
    rule_error = data.typical_error(data.SIMPLE_RULE)
    model, feature_set = data.BEST_MODEL.split(" | ")
    model_error = data.typical_error(model, feature_set)
    head, err = st.columns([3, 2])
    head.subheader(t("estimate_title", season=season, year=year))
    err.caption(t("estimate_error", rule=fmt(rule_error), model=fmt(model_error)))
    if est is None:
        st.info(t("estimate_none"))
        return

    def off(value):
        gap = value - est["actual"]
        return t("too_high" if gap > 0 else "too_low", gap=fmt(abs(gap)))

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="info"><div class="kpi-label">{t("actual_sas", year=year)}</div>'
                    f'<div class="kpi-value">{fmt(est["actual"])}</div>'
                    f'<div class="kpi-note">{t("actual_note")}</div></div>', unsafe_allow_html=True)
    with c2:
        charts.kpi(t("same_as_last_year"), fmt(est["rule"]), off(est["rule"]))
    with c3:
        charts.kpi(t("model_label"), fmt(est["model"]), off(est["model"]))
    closer = "rule" if abs(est["rule"] - est["actual"]) < abs(est["model"] - est["actual"]) else "model"
    st.markdown(t("estimate_text_" + closer, district=district))


def field_calculator(history, district, season, year):
    """Expected harvest of one field from the district's past yields for the season."""
    st.subheader(t("field_title"))
    st.caption(t("field_sub", district=district, season=season))
    a, b = st.columns([3, 2])
    size = a.number_input(t("field_size"), min_value=0.0, value=10.0, step=1.0)
    unit = b.selectbox(t("field_unit"), list(UNITS_HA), index=1, format_func=lambda u: t("unit_" + u))
    hectares = size * UNITS_HA[unit]
    cases = [("field_low", history.min()), ("field_typical", history.median()),
             ("field_good", history.max()), ("field_last", history.get(year))]
    cols = st.columns(4)
    for col, (label, yld) in zip(cols, cases):
        kg = yld * hectares
        with col:
            charts.kpi(t(label, year=year), f"{fmt(kg)} kg",
                       t("bags", bags=f"{kg / BAG_KG:,.1f}") + f" · {fmt(yld)} kg/ha")
    st.caption(t("field_note", ha=f"{hectares:,.2f}"))


def share_box(district, season, year, row, previous, national, df):
    """A short plain-text summary to paste into WhatsApp or an SMS."""
    st.subheader(t("share_title"))
    normal_days = data.district_normal(df, district, season, "rainy_days")
    change = (f"{100 * (row[TARGET] - previous) / previous:+.0f}% vs {year - 1}"
              if previous == previous and previous is not None else "-")
    text = t("share_text", district=district, season=season, year=year,
             value=fmt(row[TARGET]), change=change,
             national=fmt(national), days=fmt(row["rainy_days"]), normal=fmt(normal_days),
             fert=fmt(row["inorganic_fertilizer_pct_plots"]))
    st.code(text, language=None, wrap_lines=True)
    a, b = st.columns([1, 3], vertical_alignment="center")
    a.link_button(t("share_whatsapp"), "https://wa.me/?text=" + quote(text))
    b.caption(t("share_length", n=len(text)))
