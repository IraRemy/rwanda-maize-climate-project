"""
District Intelligence (government): one district in depth, and several districts compared.

Profile: "How is this district doing, compared with last year and with its neighbours, and
what should we expect next season?" The next-season outlook uses the evaluated model
(dashboard/services/model.py). The district is kept in the page link (?district=...).

Compare: two or more districts side by side: yield, seasons, rainfall, temperature and
farming practices.
"""

from urllib.parse import quote

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.services import data, geo, model
from dashboard.components.charts import GREY_LIGHT, RED_TEXT, SEASON_COLORS, SEASON_LIGHT
from dashboard.utils.i18n import province_name, t
from dashboard.components.controls import change_note, fmt, season_picker, year_picker
from dashboard.components.controls import data_download
from dashboard.services import analytics as an

TARGET = "maize_yield_kg_ha"
MEASURE_JUMP = 15                             # national plot share change (points) to flag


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
    profile_tab, compare_tab = st.tabs(["District profile", "Compare districts"])
    with profile_tab:
        profile()
    with compare_tab:
        compare()


def compare():
    """Two or more districts side by side."""
    df = data.integrated()
    districts = sorted(df["district"].unique())
    first = st.session_state.get("district_choice") or districts[0]
    chosen = st.multiselect("Districts (2 to 8)", districts, max_selections=8,
                            default=[first] + [d for d in geo.NEIGHBOURS.get(first, [])][:2])
    if len(chosen) < 2:
        st.info("Choose at least two districts.")
        return
    part = df[df["district"].isin(chosen)]
    summary = an.district_summary(part)
    st.dataframe(summary[["district", "province", "avg_yield", "avg_A", "avg_B", "trend_kg_ha_per_year",
                          "cv", "avg_rain_mm", "avg_temp_c", "avg_inorganic_pct", "avg_irrigation_pct"]].round(2),
                 hide_index=True, width="stretch", column_config={
                     "avg_yield": st.column_config.NumberColumn("Average yield (kg/ha)", format="%.0f"),
                     "avg_A": st.column_config.NumberColumn("Season A", format="%.0f"),
                     "avg_B": st.column_config.NumberColumn("Season B", format="%.0f"),
                     "trend_kg_ha_per_year": st.column_config.NumberColumn("Trend (kg/ha/yr)", format="%+.0f"),
                     "cv": st.column_config.NumberColumn("Variation (CV)", format="%.2f"),
                     "avg_rain_mm": st.column_config.NumberColumn("Rain (mm/season)", format="%.0f"),
                     "avg_temp_c": st.column_config.NumberColumn("Temp (°C)", format="%.1f"),
                     "avg_inorganic_pct": st.column_config.NumberColumn("Mineral fert. (% plots)", format="%.1f"),
                     "avg_irrigation_pct": st.column_config.NumberColumn("Irrigation (% farmers)", format="%.1f")})
    metric = st.radio("Show over time", [TARGET, "rain_total_mm", "tavg_mean_c",
                                         "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"],
                      horizontal=True, format_func=lambda c: {
                          TARGET: "Yield (kg/ha)", "rain_total_mm": "Rainfall (mm)",
                          "tavg_mean_c": "Temperature (°C)", "inorganic_fertilizer_pct_plots": "Mineral fertilizer (%)",
                          "irrigation_pct_farmers": "Irrigation (%)"}[c])
    left, right = st.columns(2)
    for col, season in zip([left, right], ["A", "B"]):
        fig = go.Figure()
        for district in chosen:
            rows = part[(part["district"] == district) & (part["season"] == season)].sort_values("year")
            fig.add_scatter(x=rows["year"], y=rows[metric], mode="lines+markers", name=district)
        fig.update_layout(title=f"Season {season}")
        fig.update_xaxes(dtick=1)
        with col:
            charts.show(charts.style(fig, height=340))
    data_download(part[["district", "year", "season", TARGET, "rain_total_mm", "tavg_mean_c",
                        "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"]], "district_comparison")


def profile():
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
        outlook_panel(district, season)

    # --- neighbours and sharing ----------------------------------------------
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
        share_box(district, season, year, row, previous, nat[year], df)


def history_chart(series, nat, district, season, year):
    fig = go.Figure()
    fig.add_bar(x=series.index.astype(str), y=series.values, name=district,
                marker_color=[SEASON_COLORS[season] if y == year else SEASON_LIGHT[season]
                              for y in series.index],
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


def outlook_panel(district, season):
    """The trained model's estimate for the district's next season of this type, under a dry,
    normal and wet season, with production in tonnes at the latest harvested area."""
    year = max(y for s, y in model.target_seasons()[0] if s == season)
    inputs, last_year = model.defaults(district, season, year)
    error = model.typical_error(season)
    area = float(np.exp(inputs["log_harvested_area"]))
    head, side = st.columns([3, 2])
    head.subheader(t("outlook_title", season=season, year=year))
    side.caption(t("outlook_basis", year=last_year, error=fmt(error)))
    cols = st.columns(3)
    for col, kind in zip(cols, ["dry", "normal", "wet"]):
        value = model.estimate(season, {**inputs, **model.outlook(district, season, kind)})
        with col:
            charts.kpi(t("outlook_" + kind), f"{fmt(value)} kg/ha",
                       t("outlook_production", tonnes=fmt(value * area / 1000), area=fmt(area)))
    st.caption(t("outlook_note"))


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
