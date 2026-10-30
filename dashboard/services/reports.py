"""
Downloadable reports (PDF) and data exports (CSV, Excel).

Every PDF has the same parts: title, selected filters, key indicators, charts,
interpretation, data sources, method notes and the date it was generated. Charts are
drawn with Matplotlib (already used by the pipeline) so no browser is needed.
"""

import io
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
import pandas as pd                                   # noqa: E402
from fpdf import FPDF                                 # noqa: E402

from dashboard.config import APP_NAME                 # noqa: E402
from dashboard.services import analytics as an        # noqa: E402

GREEN, GOLD, GREY, INK = "#1e4d2b", "#d4a017", "#9a9a92", "#22272b"
SOURCES = ("NISR Seasonal Agricultural Survey 2018-2025 (district maize yield, area and farming "
           "practices); CHIRPS daily rainfall; ERA5-Land daily temperature; GADM 4.1 district "
           "boundaries. Integrated and validated by the project pipeline (23 automatic checks).")
METHOD = ("District averages per season (Season A: Sep-Feb, Season B: Mar-Jun; Season C not "
          "covered). Production = yield x harvested area. Correlations and group comparisons are "
          "associations in observational data, not proof of cause.")
DISCLAIMER = (f"{APP_NAME} is an independent academic project and is not affiliated with "
              "MINAGRI, NISR or RAB.")
TEXT_FIXES = {"→": "->", "≥": ">=", "≤": "<=", "–": "-", "—": "-", "’": "'", "‘": "'",
              "“": '"', "”": '"', "×": "x", "…": "..."}


def _text(value):
    """PDF core fonts use Latin-1: replace the few symbols outside it."""
    text = str(value)
    for old, new in TEXT_FIXES.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


class Report(FPDF):
    def __init__(self, title):
        super().__init__(format="A4")
        self.title_text = title
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(16, 16, 16)
        self.add_page()

    def header(self):
        self.set_fill_color(30, 77, 43)
        self.rect(0, 0, 210, 12, "F")
        self.set_xy(16, 3)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 9)
        self.cell(0, 6, _text(APP_NAME.upper()))
        self.set_text_color(34, 39, 43)
        self.set_y(18)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(110, 110, 105)
        self.cell(0, 4, _text(DISCLAIMER), new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 4, _text(f"Generated {datetime.now():%d %b %Y %H:%M} - page {self.page_no()}"))

    # --- building blocks -----------------------------------------------------
    def heading(self, text, size=16):
        self.set_font("Helvetica", "B", size)
        self.multi_cell(0, size * 0.5, _text(text), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def paragraph(self, text, size=9.5):
        self.set_font("Helvetica", "", size)
        self.multi_cell(0, 4.8, _text(text), new_x="LMARGIN", new_y="NEXT")
        self.ln(1.5)

    def filters(self, items):
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(90, 90, 85)
        self.multi_cell(0, 4.5, _text("Filters: " + "; ".join(f"{k}: {v}" for k, v in items.items())),
                        new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(34, 39, 43)
        self.ln(2)

    def indicators(self, items):
        """A row of boxes: (label, value)."""
        width = (210 - 32 - 3 * (len(items) - 1)) / len(items)
        y, x = self.get_y(), 16
        for label, value in items:
            self.set_fill_color(243, 246, 240)
            self.rect(x, y, width, 17, "F")
            self.set_xy(x + 2, y + 2)
            self.set_font("Helvetica", "", 7.5)
            self.multi_cell(width - 4, 3.5, _text(label))
            self.set_xy(x + 2, y + 9.5)
            self.set_font("Helvetica", "B", 11)
            self.cell(width - 4, 5, _text(value))
            x += width + 3
        self.set_y(y + 20)

    def table(self, df, widths=None, max_rows=40):
        df = df.head(max_rows)
        widths = widths or [(210 - 32) / len(df.columns)] * len(df.columns)
        self.set_font("Helvetica", "B", 8)
        self.set_fill_color(30, 77, 43)
        self.set_text_color(255, 255, 255)
        for column, w in zip(df.columns, widths):
            self.cell(w, 6, _text(column), border=0, fill=True)
        self.ln()
        self.set_text_color(34, 39, 43)
        self.set_font("Helvetica", "", 8)
        for i, row in enumerate(df.itertuples(index=False)):
            self.set_fill_color(*(246, 247, 244) if i % 2 else (255, 255, 255))
            for value, w in zip(row, widths):
                text = f"{value:,.1f}" if isinstance(value, float) else str(value)
                self.cell(w, 5.5, _text(text), fill=True)
            self.ln()
        self.ln(3)

    def chart(self, fig, height=70):
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=160, bbox_inches="tight")
        plt.close(fig)
        buffer.seek(0)
        if self.get_y() + height > 275:
            self.add_page()
        self.image(buffer, x=16, w=178, h=height)
        self.ln(3)

    def closing(self, interpretation):
        self.heading("Interpretation", 11)
        for line in interpretation:
            self.paragraph("- " + line)
        self.heading("Data sources", 11)
        self.paragraph(SOURCES, 8.5)
        self.heading("Method notes", 11)
        self.paragraph(METHOD, 8.5)

    def bytes(self):
        return bytes(self.output())


def _figure(width=8, height=3.4):
    fig, ax = plt.subplots(figsize=(width, height))
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", color="#e6e6e0")
    ax.set_axisbelow(True)
    return fig, ax


def _filters_text(years, seasons, districts):
    return {"Years": f"{years[0]}-{years[1]}" if years else "all",
            "Seasons": ", ".join(seasons) if seasons else "A, B",
            "Districts": ", ".join(districts) if districts else "all 30"}


# =============================================================================
# REPORTS
# =============================================================================

def national_report(df, years=None, seasons=None):
    data = an.filtered(df, years, seasons)
    k = an.indicators(data)
    r = Report("National maize production report")
    r.heading("National maize production report")
    r.filters(_filters_text(years, seasons, None))
    r.indicators([("Average yield", f"{k['avg_yield']:,.0f} kg/ha"),
                  ("Production (sum of seasons)", f"{k['production_t']:,.0f} t"),
                  ("Harvested area (sum)", f"{k['area_ha']:,.0f} ha"),
                  ("Districts", str(k["districts"]))])
    trend = an.with_production(data).groupby(["year", "season"]).agg(
        yield_kg_ha=(an.TARGET, "mean"), production_t=("production_t", "sum")).reset_index()
    fig, ax = _figure()
    for season, color in [("A", GREEN), ("B", GOLD)]:
        part = trend[trend["season"] == season]
        ax.plot(part["year"], part["yield_kg_ha"], marker="o", color=color, label=f"Season {season}")
    ax.set_ylabel("Average yield (kg/ha)")
    ax.set_title("National average maize yield by season")
    ax.legend(frameon=False)
    r.chart(fig)
    summary = an.district_summary(data)
    r.heading("Districts ranked by average yield", 11)
    r.table(summary[["district", "province", "avg_yield", "avg_A", "avg_B", "trend_kg_ha_per_year"]]
            .rename(columns={"avg_yield": "kg/ha", "avg_A": "Season A", "avg_B": "Season B",
                             "trend_kg_ha_per_year": "trend kg/ha/yr"}).round(1),
            widths=[32, 30, 26, 28, 28, 34], max_rows=30)
    r.closing([
        f"Average yield was {k['avg_yield']:,.0f} kg/ha over the selected seasons.",
        f"Highest district: {k['best'][0]} ({k['best'][1]:,.0f} kg/ha); lowest: "
        f"{k['worst'][0]} ({k['worst'][1]:,.0f} kg/ha).",
        "Production is derived as yield x harvested area for each district and season.",
    ])
    return r.bytes()


def district_report(df, district):
    data = df[df["district"] == district]
    k = an.indicators(data)
    nat = df.groupby(["year", "season"])[an.TARGET].mean().unstack()
    r = Report(f"District report: {district}")
    r.heading(f"District maize yield report: {district}")
    r.filters({"District": district, "Province": data["province"].iloc[0],
               "Years": f"{k['years'][0]}-{k['years'][1]}"})
    r.indicators([("Average yield", f"{k['avg_yield']:,.0f} kg/ha"),
                  ("Season A average", f"{data[data.season == 'A'][an.TARGET].mean():,.0f} kg/ha"),
                  ("Season B average", f"{data[data.season == 'B'][an.TARGET].mean():,.0f} kg/ha"),
                  ("Average rainfall", f"{k['avg_rain']:,.0f} mm/season")])
    fig, ax = _figure()
    for season, color in [("A", GREEN), ("B", GOLD)]:
        part = data[data["season"] == season].sort_values("year")
        ax.plot(part["year"], part[an.TARGET], marker="o", color=color, label=f"{district}, Season {season}")
        ax.plot(nat.index, nat[season], linestyle="--", color=color, alpha=0.5,
                label=f"National average, Season {season}")
    ax.set_ylabel("Yield (kg/ha)")
    ax.set_title(f"{district}: maize yield by season")
    ax.legend(frameon=False, fontsize=7, ncol=2)
    r.chart(fig)
    cols = ["year", "season", an.TARGET, "maize_harvested_area_ha", "rain_total_mm", "tavg_mean_c",
            "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"]
    r.table(data[cols].sort_values(["year", "season"]).rename(columns={
        an.TARGET: "kg/ha", "maize_harvested_area_ha": "area ha", "rain_total_mm": "rain mm",
        "tavg_mean_c": "temp C", "inorganic_fertilizer_pct_plots": "fert. %",
        "irrigation_pct_farmers": "irrig. %"}), widths=[16, 16, 24, 26, 24, 22, 24, 26])
    slope = an.trend_slope(data["year"], data[an.TARGET].values)
    r.closing([f"{district}'s yield changed by about {slope:+,.0f} kg/ha per year over the period "
               "(least-squares trend, both seasons together).",
               "Rainfall and temperature are district averages from satellite and reanalysis data."])
    return r.bytes()


def climate_report(df, years=None, seasons=None):
    data = an.filtered(df, years, seasons)
    corr = an.correlations(data, an.CLIMATE, "within")
    r = Report("Climate and maize yield report")
    r.heading("Climate and maize yield report")
    r.filters(_filters_text(years, seasons, None))
    trend = data.groupby(["year", "season"])[["rain_total_mm", "tavg_mean_c"]].mean().reset_index()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2))
    for season, color in [("A", GREEN), ("B", GOLD)]:
        part = trend[trend["season"] == season]
        a1.plot(part["year"], part["rain_total_mm"], marker="o", color=color, label=f"Season {season}")
        a2.plot(part["year"], part["tavg_mean_c"], marker="o", color=color, label=f"Season {season}")
    a1.set_title("Season rainfall (mm)")
    a2.set_title("Mean temperature (C)")
    a1.legend(frameon=False, fontsize=7)
    r.chart(fig)
    r.heading("Correlation with yield, within districts", 11)
    if corr.empty:
        r.paragraph("Not enough data for within-district correlations with these filters (at least "
                    "two years are needed).")
        strongest = "No within-district correlation could be computed for these filters."
    else:
        r.table(corr.round(3), widths=[70, 36, 36, 36], max_rows=12)
        top = corr.iloc[0]
        strongest = (f"The strongest within-district association is {top['variable']} "
                     f"(r = {top['r']:+.2f}, p = {top['p_value']:.3f}).")
    r.closing([strongest,
               "Within-district correlations compare each season with the same district's other "
               "seasons, so differences between districts do not drive them.",
               "Correlation is not causation; weather explained little of the yield changes in the "
               "project's models."])
    return r.bytes()


def practices_report(df, years=None, seasons=None):
    data = an.filtered(df, years, seasons)
    r = Report("Farming practices report")
    r.heading("Farming practices and maize yield report")
    r.filters(_filters_text(years, seasons, None))
    lines = []
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.0), sharey=True)
    for ax, practice in zip(axes, an.PRACTICES):
        summary, p = an.adoption_groups(data, practice)
        if summary.empty:
            ax.set_title(practice.replace("_", " ").replace("pct", "%") + " (too few rows)", fontsize=8)
            continue
        ax.bar(summary["group"].astype(str), summary["mean_yield"], color=[GREY, "#8bbf7a", GREEN])
        ax.set_title(practice.replace("_", " ").replace("pct", "%"), fontsize=8)
        lines.append(f"{practice}: average yield {summary['mean_yield'].iloc[0]:,.0f} kg/ha in "
                     f"district-seasons with low adoption vs {summary['mean_yield'].iloc[-1]:,.0f} "
                     f"with high adoption (Mann-Whitney p = {p:.3f}).")
    axes[0].set_ylabel("Average yield (kg/ha)")
    r.chart(fig, height=60)
    by_district = data.groupby("district")[an.PRACTICES].mean().round(1).reset_index()
    r.table(by_district.sort_values("inorganic_fertilizer_pct_plots", ascending=False).rename(columns={
        "inorganic_fertilizer_pct_plots": "mineral fert. % plots",
        "organic_fertilizer_pct_plots": "organic % plots",
        "irrigation_pct_farmers": "irrigation % farmers"}), widths=[40, 46, 46, 46], max_rows=30)
    r.closing(lines + ["Practices are district shares from the survey, not farmer-level records."])
    return r.bytes()


def comparison_report(df, districts):
    data = df[df["district"].isin(districts)]
    r = Report("District comparison report")
    r.heading("District comparison report")
    r.filters({"Districts": ", ".join(districts)})
    fig, ax = _figure()
    for district in districts:
        part = data[data["district"] == district].groupby("year")[an.TARGET].mean()
        ax.plot(part.index, part.values, marker="o", label=district)
    ax.set_ylabel("Yield, average of A and B (kg/ha)")
    ax.legend(frameon=False, fontsize=7, ncol=3)
    r.chart(fig)
    summary = an.district_summary(data)
    r.table(summary[["district", "avg_yield", "avg_A", "avg_B", "cv", "avg_rain_mm",
                     "avg_inorganic_pct", "avg_irrigation_pct"]].round(2).rename(columns={
        "avg_yield": "kg/ha", "avg_A": "A", "avg_B": "B", "avg_rain_mm": "rain mm",
        "avg_inorganic_pct": "fert. %", "avg_irrigation_pct": "irrig. %"}),
        widths=[30, 22, 20, 20, 16, 24, 22, 24])
    best = summary.iloc[0]
    r.closing([f"Highest average yield among the selected districts: {best['district']} "
               f"({best['avg_yield']:,.0f} kg/ha)."])
    return r.bytes()


def prediction_report(record, model_info):
    r = Report("Maize yield prediction report")
    r.heading("Maize yield prediction report")
    r.filters({"Date": record["time"], "District": record["district"],
               "Season": f"{record['season']} {record['year']}"})
    r.indicators([("Estimated yield", f"{record['estimate']:,.0f} kg/ha"),
                  ("In tonnes per hectare", f"{record['estimate'] / 1000:,.2f} t/ha"),
                  ("Likely range (8 in 10)", f"{record['low']:,.0f}-{record['high']:,.0f}"),
                  ("District average", f"{record['district_avg']:,.0f} kg/ha")])
    r.heading("Input conditions", 11)
    inputs = pd.DataFrame([(k, round(v, 2)) for k, v in record["inputs"].items()],
                          columns=["input", "value"])
    r.table(inputs, widths=[110, 68])
    if record.get("warnings"):
        r.paragraph("Warnings: " + "; ".join(record["warnings"]))
    m = model_info["metrics"]
    r.closing([
        f"The model estimates {record['estimate']:,.0f} kg/ha, which is {record['comparison']} the "
        f"district's average for Season {record['season']} ({record['district_avg']:,.0f} kg/ha; "
        "close = within 10%).",
        f"Model: {model_info['name']}, version {model_info['version']}, trained on "
        f"{model_info['training_years']} and tested on {model_info['test_years']}: RMSE "
        f"{m['RMSE']:.0f} kg/ha, MAE {m['MAE']:.0f} kg/ha, R2 {m['R2']:.2f}.",
        "The range shows where 8 in 10 actual yields fell around the model's estimates on the "
        "test seasons. It is not a guarantee: the estimate is a district average, and a single "
        "field also depends on seed, soil, planting date and care.",
    ])
    return r.bytes()


# =============================================================================
# DATA EXPORTS
# =============================================================================

def to_excel(sheets):
    """{sheet name: DataFrame} -> .xlsx bytes."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
    return buffer.getvalue()


def to_csv(frame):
    return frame.to_csv(index=False).encode("utf-8")
