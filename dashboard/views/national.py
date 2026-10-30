"""
National overview (policy makers: MINAGRI, NISR management).

"Where are maize yields rising or falling, and what goes with higher yield?"
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.services import data, geo
from dashboard.components.charts import GREEN, GREY, GOLD, SEASON_COLORS, YIELD_SCALE
from dashboard.utils.i18n import province_name, t, variable_name
from dashboard.components.controls import change_note, fmt, open_district, season_picker, year_picker

TARGET = "maize_yield_kg_ha"
JUMP = 15        # a national change of 15% or more between two years is flagged


# =============================================================================
# 1. NUMBERS
# =============================================================================

def jumps(df, season):
    """Years where the national average of a season changed by JUMP% or more, with the share
    of districts that moved in the same direction and the context the data can rule out."""
    nat = data.national_by_season(df)[season]
    found = []
    for year in nat.index[1:]:
        pct = 100 * (nat[year] - nat[year - 1]) / nat[year - 1]
        if abs(pct) < JUMP:
            continue
        rows = df[df["season"] == season].pivot(index="district", columns="year", values=TARGET)
        moved = int(((rows[year] - rows[year - 1]) * pct > 0).sum())
        rain = df[df["season"] == season].groupby("year")["rain_total_mm"].mean()
        fert = df[df["season"] == season].groupby("year")["inorganic_fertilizer_pct_plots"].mean()
        found.append(dict(year=year, value=nat[year], pct=pct, moved=moved,
                          rain_rank=int(rain.rank()[year]), n_years=len(rain),
                          fert_before=fert[year - 1], fert_now=fert[year]))
    return found


def associations():
    """Panel-regression results in plain words: variables whose 95% interval excludes zero,
    with the size of one SD and how many robustness versions keep the result."""
    coefs = data.read_table("panel_coefficients.csv")
    robust = data.read_table("panel_robustness.csv")
    model_ready = data.read_dataset(data.MODEL_READY_FILE.name)
    clear, unclear = [], []
    for row in coefs.itertuples():
        if row.ci_low > 0 or row.ci_high < 0:
            versions = robust[robust["variable"] == row.variable]
            holds = ((versions["effect"] * row.coef_kg_ha_per_SD > 0)
                     & (versions["p_value"] < 0.05)).sum()
            clear.append(dict(variable=row.variable, effect=row.coef_kg_ha_per_SD,
                              sd=model_ready[row.variable].std(), holds=int(holds),
                              versions=versions["version"].nunique()))
        else:
            unclear.append(row.variable)
    return clear, unclear


def briefing_html(df, season, year):
    """A one-page briefing that prints cleanly to PDF from the browser."""
    sel = df[(df["year"] == year) & (df["season"] == season)].sort_values(TARGET, ascending=False)
    nat = data.national_by_season(df)
    top = ", ".join(f"{r.district} ({fmt(r.maize_yield_kg_ha)})" for r in sel.head(5).itertuples())
    low = ", ".join(f"{r.district} ({fmt(r.maize_yield_kg_ha)})" for r in sel.tail(5).itertuples())
    lines = [
        f"<h1>{t('briefing_title', season=season, year=year)}</h1>",
        f"<p>{t('kpi_avg', season=season, year=year)}: <b>{fmt(nat.loc[year, season])} kg/ha</b> "
        f"({change_note(nat.loc[year, season], nat[season].get(year - 1), year - 1)})</p>",
        f"<p>{t('kpi_range', season=season, year=year)}: "
        f"<b>{fmt(sel[TARGET].min())}-{fmt(sel[TARGET].max())} kg/ha</b></p>",
        f"<p>{t('briefing_top')}: {top}</p><p>{t('briefing_low')}: {low}</p>",
    ]
    for j in jumps(df, season):
        lines.append(f"<p><b>{t('jump_title', season=season, **j_text(j))}</b> {t('jump_body', **j_text(j))}</p>")
    lines.append(f"<p style='color:#555'>{t('sources')}. {t('assoc_caveat')}</p>")
    return ("<html><head><meta charset='utf-8'><title>Maize briefing</title>"
            "<style>body{font-family:Arial,sans-serif;max-width:720px;margin:40px auto;"
            "line-height:1.5}</style></head><body>" + "".join(lines) + "</body></html>")


def j_text(j):
    return dict(year=j["year"], value=fmt(j["value"]), pct=f"{j['pct']:+.0f}", moved=j["moved"],
                rain_rank=j["rain_rank"], n_years=j["n_years"],
                fert_before=f"{j['fert_before']:.0f}", fert_now=f"{j['fert_now']:.0f}")


# =============================================================================
# 2. PAGE
# =============================================================================

def render():
    df = data.integrated()
    nat = data.national_by_season(df)

    title, controls = st.columns([3, 2], vertical_alignment="bottom")
    with title:
        st.title(t("nav_national"))
        st.caption(t("national_sub"))
    with controls:
        c1, c2 = st.columns([3, 2])
        with c1:
            season = season_picker()
        with c2:
            year = year_picker(df["year"].unique())
    sel = df[(df["year"] == year) & (df["season"] == season)]

    # --- stat tiles ----------------------------------------------------------
    checks = data.read_dataset("validation_checks.csv")
    passed = int((checks["result"] == "PASS").sum())
    tiles = st.columns(4)
    for col, s in zip(tiles[:2], ["A", "B"]):
        with col:
            charts.kpi(t("kpi_avg", season=s, year=year), f"{fmt(nat.loc[year, s])} kg/ha",
                       change_note(nat.loc[year, s], nat[s].get(year - 1), year - 1))
    with tiles[2]:
        charts.kpi(t("kpi_range", season=season, year=year),
                   f"{fmt(sel[TARGET].min())}-{fmt(sel[TARGET].max())}", t("kpi_range_note"))
    with tiles[3]:
        charts.kpi(t("kpi_checks"), t("checks_passed", passed=passed, total=len(checks)),
                   t("checks_note"), flag=None if passed == len(checks) else t("checks_failed"))

    # --- map and ranking -----------------------------------------------------
    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.subheader(t("map_title", season=season, year=year))
        st.caption(t("map_sub"))
        event = charts.show(district_map(sel), key=f"map_{season}_{year}",
                            on_select="rerun", selection_mode="points")
        picked = [p.get("location") or p.get("customdata") for p in event.selection.points] \
            if event and event.selection else []
        if picked and picked[0]:
            open_district(picked[0] if isinstance(picked[0], str) else picked[0][0])
        choice = st.selectbox(t("open_profile"), [""] + sorted(df["district"].unique()),
                              format_func=lambda d: d or t("choose_district"))
        if choice:
            open_district(choice)

    with right, st.container(border=True):
        st.subheader(t("rank_title"))
        st.caption(t("rank_sub"))
        avg = df.groupby("district")[TARGET].mean().sort_values(ascending=False)
        ends = avg.iloc[[0, 1, 2, -3, -2, -1]]
        charts.show(charts.hbar(list(ends.index), list(ends.values), [GREEN] * 3 + [GREY] * 3))
        with st.expander(t("see_all", n=len(avg))):
            charts.show(charts.hbar(list(avg.index), list(avg.values), [GREEN] * len(avg)))

        st.markdown(f"**{t('prov_title', season=season, year=year)}**")
        prov = sel.groupby("province")[TARGET].mean().sort_values(ascending=False)
        charts.show(charts.hbar([province_name(p) for p in prov.index], list(prov.values),
                                [SEASON_COLORS[season]] * len(prov)))

    # --- national trend and associations -------------------------------------
    left, right = st.columns([3, 2])
    with left, st.container(border=True):
        st.subheader(t("trend_title"))
        charts.show(trend_chart(nat, season))
        for j in jumps(df, season):
            charts.note(f"<b>{t('jump_title', season=season, **j_text(j))}</b> "
                        f"{t('jump_body', **j_text(j))}")

    with right, st.container(border=True):
        st.subheader(t("assoc_title"))
        st.caption(t("assoc_sub"))
        clear, unclear = associations()
        for a in sorted(clear, key=lambda a: -abs(a["effect"])):
            per_sd = t("assoc_per_sd", sd=f"{a['sd']:.1f}", unit=t("unit_" + a["variable"]))
            holds = t("assoc_holds", holds=a["holds"], versions=a["versions"])
            st.markdown(
                f'<div class="info" style="margin-bottom:8px"><div>{variable_name(a["variable"])}</div>'
                f'<div class="big-number" style="font-size:1.8rem">{a["effect"]:+,.0f} kg/ha</div>'
                f'<div class="muted">{per_sd} {holds}</div></div>', unsafe_allow_html=True)
        if unclear:
            st.markdown(f'<div class="kpi"><div class="kpi-label">'
                        f'{", ".join(variable_name(v) for v in unclear)}</div>'
                        f'<b>{t("no_clear")}</b></div>', unsafe_allow_html=True)
        st.caption(t("assoc_caveat"))

    st.download_button(t("export_briefing"), briefing_html(df, season, year),
                       file_name=f"maize_briefing_season{season}_{year}.html", mime="text/html",
                       help=t("export_help"))


# =============================================================================
# 3. CHARTS
# =============================================================================

def district_map(sel):
    """Choropleth of the 30 districts; dots at the centroids if the boundaries are missing."""
    names, values = list(sel["district"]), list(sel[TARGET])
    hover = "<b>%{customdata}</b><br>%{z:,.0f} kg/ha<extra></extra>"
    boundaries = geo.boundaries()
    if boundaries:
        fig = go.Figure(go.Choropleth(
            geojson=boundaries, featureidkey="properties.district", locations=names, z=values,
            customdata=names, colorscale=YIELD_SCALE, marker_line_color="white",
            marker_line_width=1, hovertemplate=hover,
            colorbar=dict(orientation="h", thickness=10, len=0.9, y=-0.05, title="kg/ha")))
        fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    else:
        fig = go.Figure(go.Scattergeo(
            lat=[geo.CENTROIDS[d][0] for d in names], lon=[geo.CENTROIDS[d][1] for d in names],
            text=names, customdata=names, mode="markers+text", textposition="top center",
            marker=dict(size=18, color=values, colorscale=YIELD_SCALE, showscale=True,
                        colorbar=dict(orientation="h", thickness=10, y=-0.05, title="kg/ha")),
            hovertemplate="<b>%{customdata}</b><br>%{marker.color:,.0f} kg/ha<extra></extra>"))
        fig.update_geos(fitbounds="locations", visible=False, showcountries=True)
    return charts.style(fig, height=430, legend=False)


def trend_chart(nat, season):
    """National average by year, Season A and B side by side; the chosen season stays bright."""
    fig = go.Figure()
    for s, color in [("A", GREEN), ("B", GOLD)]:
        fig.add_bar(x=nat.index.astype(str), y=nat[s], name=t("season_x", season=s),
                    marker_color=color, opacity=1 if s == season else 0.45,
                    hovertemplate="%{x}: %{y:,.0f} kg/ha<extra>" + t("season_x", season=s) + "</extra>")
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="kg/ha")
    return charts.style(fig, height=320)
