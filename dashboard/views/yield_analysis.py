"""
Yield Analysis (government): district rankings, top and bottom districts, trends over time,
Season A against Season B, the spread of yields, and production and area.
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard.components import charts
from dashboard.components.charts import GOLD, GREEN, GREY_LIGHT, RED_TEXT
from dashboard.components.controls import data_download, filters, fmt
from dashboard.services import analytics as an
from dashboard.services import data

TARGET = an.TARGET


def render():
    st.title("Yield Analysis")
    st.caption("How districts compare, how yields change over time and how the two seasons differ.")
    df = data.integrated()
    years, seasons, _ = filters(df, "yield", districts=False)
    sel = an.filtered(df, years, seasons)
    summary = an.district_summary(sel)

    ranking, compare, seasons_tab, spread, production = st.tabs(
        ["Rankings", "Compare districts over time", "Season A vs B", "Distribution",
         "Production and area"])

    with ranking:
        left, right = st.columns(2)
        with left:
            top = summary.head(10)
            charts.show(charts.hbar(list(top["district"]), list(top["avg_yield"]), [GREEN] * len(top),
                                    title="Top 10 districts (average kg/ha)"))
        with right:
            bottom = summary.tail(10).iloc[::-1]
            charts.show(charts.hbar(list(bottom["district"]), list(bottom["avg_yield"]),
                                    [RED_TEXT] * len(bottom), title="Bottom 10 districts (average kg/ha)"))
        with st.expander("All 30 districts ranked", expanded=False):
            table = summary[["district", "province", "avg_yield", "avg_A", "avg_B",
                             "trend_kg_ha_per_year", "cv", "seasons"]].copy()
            table.insert(0, "rank", range(1, len(table) + 1))
            st.dataframe(table.round(2), hide_index=True, width="stretch", column_config={
                "avg_yield": st.column_config.NumberColumn("Average (kg/ha)", format="%.0f"),
                "avg_A": st.column_config.NumberColumn("Season A", format="%.0f"),
                "avg_B": st.column_config.NumberColumn("Season B", format="%.0f"),
                "trend_kg_ha_per_year": st.column_config.NumberColumn("Trend (kg/ha per year)", format="%+.0f"),
                "cv": st.column_config.NumberColumn("Variation (CV)", format="%.2f"),
            })
            data_download(table.round(2), "district_ranking")

    with compare:
        chosen = st.multiselect("Districts to compare", sorted(df["district"].unique()),
                                default=list(summary["district"].head(3)) + list(summary["district"].tail(1)),
                                max_selections=8)
        season = st.radio("Season", seasons, horizontal=True, key="cmp_season",
                          format_func=lambda s: f"Season {s}")
        part = sel[(sel["district"].isin(chosen)) & (sel["season"] == season)]
        fig = go.Figure()
        for district in chosen:
            rows = part[part["district"] == district].sort_values("year")
            fig.add_scatter(x=rows["year"], y=rows[TARGET], mode="lines+markers", name=district,
                            hovertemplate=district + " %{x}: %{y:,.0f} kg/ha<extra></extra>")
        national = sel[sel["season"] == season].groupby("year")[TARGET].mean()
        fig.add_scatter(x=national.index, y=national.values, mode="lines", name="National average",
                        line=dict(color="#888", dash="dot", width=2))
        fig.update_yaxes(title="Yield (kg/ha)", rangemode="tozero")
        fig.update_xaxes(title="Year", dtick=1)
        charts.show(charts.style(fig, height=380))
        data_download(part[["district", "year", "season", TARGET]], "district_trends")

    with seasons_tab:
        both = summary.dropna(subset=["avg_A", "avg_B"]).sort_values("avg_A")
        fig = go.Figure()
        for _, r in both.iterrows():
            fig.add_scatter(x=[r["avg_B"], r["avg_A"]], y=[r["district"]] * 2, mode="lines",
                            line=dict(color=GREY_LIGHT, width=3), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=both["avg_A"], y=both["district"], mode="markers", name="Season A",
                        marker=dict(color=GREEN, size=11), hovertemplate="%{y}: %{x:,.0f} kg/ha<extra>A</extra>")
        fig.add_scatter(x=both["avg_B"], y=both["district"], mode="markers", name="Season B",
                        marker=dict(color=GOLD, size=11), hovertemplate="%{y}: %{x:,.0f} kg/ha<extra>B</extra>")
        fig.update_xaxes(title="Average yield (kg/ha)")
        fig.update_layout(title="Season A and Season B average yield by district")
        charts.show(charts.style(fig, height=820))
        higher_a = int((both["avg_A"] > both["avg_B"]).sum())
        st.markdown(f"Season A yields more than Season B in **{higher_a} of {len(both)}** districts "
                    f"(average gap {fmt((both['avg_A'] - both['avg_B']).mean())} kg/ha).")
        data_download(both[["district", "avg_A", "avg_B"]].round(1), "season_comparison")

    with spread:
        fig = go.Figure()
        for season in seasons:
            fig.add_box(y=sel[sel["season"] == season][TARGET], name=f"Season {season}",
                        marker_color=charts.SEASON_COLORS[season], boxpoints="outliers")
        fig.update_yaxes(title="Yield (kg/ha)")
        fig.update_layout(title="Spread of district yields")
        left, right = st.columns(2)
        with left:
            charts.show(charts.style(fig, height=380))
        with right:
            by_province = go.Figure()
            for province, part in sel.groupby("province"):
                by_province.add_box(y=part[TARGET], name=province, marker_color=GREEN, showlegend=False)
            by_province.update_yaxes(title="Yield (kg/ha)")
            by_province.update_layout(title="By province")
            charts.show(charts.style(by_province, height=380))
        st.caption("Boxes show the middle half of district-season yields; the line inside is the median.")

    with production:
        prod = an.with_production(sel).groupby(["year", "season"]).agg(
            production_t=("production_t", "sum"), area_ha=("maize_harvested_area_ha", "sum")).reset_index()
        left, right = st.columns(2)
        for col, column, title, unit in [(left, "production_t", "Maize production", "tonnes"),
                                         (right, "area_ha", "Harvested maize area", "hectares")]:
            fig = go.Figure()
            for season in seasons:
                part = prod[prod["season"] == season]
                fig.add_bar(x=part["year"], y=part[column], name=f"Season {season}",
                            marker_color=charts.SEASON_COLORS[season],
                            hovertemplate="%{x}: %{y:,.0f} " + unit + "<extra></extra>")
            fig.update_layout(barmode="group", title=f"{title} ({unit}), all 30 districts")
            fig.update_yaxes(title=unit)
            fig.update_xaxes(dtick=1)
            with col:
                charts.show(charts.style(fig, height=340))
        st.caption("Production is derived for each district and season as yield x harvested area, "
                   "then summed.")
        data_download(prod.round(0), "production_area")
