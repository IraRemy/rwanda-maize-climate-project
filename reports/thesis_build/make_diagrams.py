"""
Draw the five explanatory diagrams used in the thesis (not data charts):
    figures/pipeline_architecture.png   Chapter 4, system architecture
    figures/methodology.png             Chapter 3, CRISP-DM-based methodology
    figures/data_model.png              Chapter 4, data design (tables and keys)
    figures/dashboard_architecture.png  Chapter 4, layers and portals of the dashboard
    figures/gantt.png                   Appendix B, project timeline

Colours match src/visualization/make_charts.py so the thesis looks consistent.

Run from the project root:
    python reports/thesis_build/make_diagrams.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

BLUE = "#2a78d6"
BLUE_LIGHT = "#dbe8f8"
ORANGE = "#eb6834"
ORANGE_LIGHT = "#fbe1d6"
GREY = "#8a8984"
GREY_LIGHT = "#efeeea"
INK = "#0b0b0b"
INK_SOFT = "#52514e"

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 10.5})


def box(ax, x, y, w, h, title, lines=(), face=BLUE_LIGHT, edge=BLUE, title_size=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                linewidth=1.4, edgecolor=edge, facecolor=face))
    ax.text(x + w / 2, y + h - 0.17, title, ha="center", va="top", fontsize=title_size,
            fontweight="bold", color=INK)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.52 - i * 0.27, line, ha="center", va="top",
                fontsize=8.6, color=INK_SOFT)


def arrow(ax, start, end, color=INK_SOFT, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=14,
                                 linewidth=1.4, color=color, linestyle=ls))


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


# -----------------------------------------------------------------------------
# 1. Pipeline architecture
# -----------------------------------------------------------------------------
def pipeline_architecture():
    fig, ax = plt.subplots(figsize=(11, 7.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.9)
    ax.axis("off")

    # layer labels
    for y, label in [(6.55, "SOURCES"), (3.95, "INTEGRATION LAYER"),
                     (1.15, "ANALYSIS"), (0.2, "OUT")]:
        ax.text(0.05, y, label, rotation=90, ha="left", va="center", fontsize=8.5,
                color=GREY, fontweight="bold")

    # sources
    box(ax, 0.5, 5.9, 2.4, 1.3, "NISR SAS workbooks", ["11 Excel files (2015-2025)", "district data 2018-2025"],
        GREY_LIGHT, GREY)
    box(ax, 3.2, 5.9, 2.4, 1.3, "CHIRPS rainfall", ["daily grid, ~5.5 km", "2011-2025"], GREY_LIGHT, GREY)
    box(ax, 5.9, 5.9, 2.4, 1.3, "ERA5-Land", ["daily Tmax / Tmin", "~11 km, Kelvin"], GREY_LIGHT, GREY)
    box(ax, 8.6, 5.9, 2.2, 1.3, "GADM 4.1", ["30 district", "boundaries"], GREY_LIGHT, GREY)

    # stage 0a + 0
    box(ax, 4.4, 4.75, 3.4, 0.85, "0a. Climate extraction (GEE)", ["district means per day (optional)"],
        "white", BLUE, 9.5)
    box(ax, 0.5, 3.75, 10.3, 0.65, "0. Verify raw files against SHA-256 manifest",
        [], ORANGE_LIGHT, ORANGE, 9.5)

    # integration stages
    box(ax, 0.5, 2.35, 2.35, 1.15, "1. SAS cleaning", ["table map, 4 readers,", "names, Yes/No repair"], title_size=10)
    box(ax, 3.15, 2.35, 2.35, 1.15, "2. Climate + merge", ["Kelvin -> °C, seasons,", "one-to-one join"], title_size=10)
    box(ax, 5.8, 2.35, 2.35, 1.15, "3. Features", ["lag yield, flowering", "climate, log area"], title_size=10)
    box(ax, 8.45, 2.35, 2.35, 1.15, "4. Validate", ["23 checks; stops the", "run if any fails"], ORANGE_LIGHT, ORANGE, 10)

    # analysis
    box(ax, 0.5, 0.6, 3.1, 1.1, "5-8. ML evaluation", ["unseen years, rolling check,", "bootstrap, unseen districts"],
        BLUE_LIGHT, BLUE, 10)
    box(ax, 3.9, 0.6, 3.3, 1.1, "9. Panel regression", ["district + year-season", "effects, clustered SE"],
        BLUE_LIGHT, BLUE, 10)
    box(ax, 7.5, 0.6, 3.3, 1.1, "10. Figures and maps", ["7 figures for the thesis"], BLUE_LIGHT, BLUE, 10)

    ax.text(5.65, 0.2, "outputs/dataset/  ·  outputs/tables/  ·  outputs/figures/  ·  data/processed/",
            ha="center", fontsize=9.5, color=INK_SOFT)

    # arrows: sources
    arrow(ax, (1.7, 5.9), (1.7, 4.4))
    for x in (4.4, 7.1):
        arrow(ax, (x, 5.9), (x + 0.6 if x < 5 else x - 0.4, 5.6))
    arrow(ax, (9.7, 5.9), (7.8, 5.35))
    arrow(ax, (6.1, 4.75), (6.1, 4.4))
    # verify -> stages
    arrow(ax, (1.675, 3.75), (1.675, 3.5))
    arrow(ax, (4.325, 3.75), (4.325, 3.5))
    # stage chain
    for x in (2.85, 5.5, 8.15):
        arrow(ax, (x, 2.92), (x + 0.3, 2.92))
    # validate -> analysis
    ax.plot([9.625, 9.625], [2.35, 2.0], color=INK_SOFT, lw=1.4)
    ax.plot([2.05, 9.625], [2.0, 2.0], color=INK_SOFT, lw=1.4)
    for x in (2.05, 5.55, 9.15):
        arrow(ax, (x, 2.0), (x, 1.7))

    ax.text(5.65, 7.85, "One command:  python main.py", ha="center", va="top", fontsize=11,
            fontweight="bold", color=BLUE)
    save(fig, "pipeline_architecture.png")


# -----------------------------------------------------------------------------
# 2. Methodology (CRISP-DM adapted)
# -----------------------------------------------------------------------------
def methodology():
    import numpy as np
    fig, ax = plt.subplots(figsize=(8.5, 7))
    ax.set_xlim(-4.6, 4.6)
    ax.set_ylim(-4.0, 4.2)
    ax.axis("off")
    phases = [
        ("1. Problem\nunderstanding", "title, aim,\nresearch questions"),
        ("2. Data\nunderstanding", "SAS tables, CHIRPS,\nERA5-Land, EDA"),
        ("3. Data\npreparation", "pipeline stages 0-3,\ntests, manifest"),
        ("4. Modelling", "baselines, Ridge,\nRF, GB, panel"),
        ("5. Evaluation", "temporal test, rolling,\nbootstrap"),
        ("6. Deployment", "one-command run,\ndocs, thesis"),
    ]
    radius = 2.85
    angles = np.linspace(90, 90 - 360, len(phases), endpoint=False)
    centers = []
    for (title, sub), angle in zip(phases, angles):
        x, y = radius * np.cos(np.radians(angle)), radius * np.sin(np.radians(angle))
        centers.append((x, y))
        face, edge = (ORANGE_LIGHT, ORANGE) if title.startswith("3") else (BLUE_LIGHT, BLUE)
        ax.add_patch(FancyBboxPatch((x - 1.3, y - 0.62), 2.6, 1.24,
                                    boxstyle="round,pad=0.02,rounding_size=0.15",
                                    edgecolor=edge, facecolor=face, linewidth=1.4))
        ax.text(x, y + 0.3, title, ha="center", va="center", fontsize=9.5, fontweight="bold")
        ax.text(x, y - 0.33, sub, ha="center", va="center", fontsize=8, color=INK_SOFT)
    for i in range(len(centers)):
        (x1, y1), (x2, y2) = centers[i], centers[(i + 1) % len(centers)]
        start = (x1 + (x2 - x1) * 0.33, y1 + (y2 - y1) * 0.33)
        end = (x1 + (x2 - x1) * 0.67, y1 + (y2 - y1) * 0.67)
        arrow(ax, start, end)
    # feedback loop: evaluation -> preparation
    ax.add_patch(FancyArrowPatch(centers[4], centers[2], connectionstyle="arc3,rad=-0.45",
                                 arrowstyle="-|>", mutation_scale=14, linestyle="--",
                                 color=ORANGE, linewidth=1.3, shrinkA=40, shrinkB=40))
    ax.text(0, 1.05, "Integrated\ndataset", ha="center", va="center", fontsize=11,
            fontweight="bold", color=INK)
    ax.text(0, 0.35, "480 district-seasons", ha="center", va="center", fontsize=9, color=INK_SOFT)
    ax.text(0, -3.95, "dashed arrow: results led back to new features (district effects, sets E-G)",
            ha="center", fontsize=8.5, color=ORANGE)
    save(fig, "methodology.png")


# -----------------------------------------------------------------------------
# 3. Data model
# -----------------------------------------------------------------------------
def data_model():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    def table(x, y, w, name, rows, face=BLUE_LIGHT, edge=BLUE):
        h = 0.45 + 0.3 * len(rows)
        ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.01,rounding_size=0.05",
                                    edgecolor=edge, facecolor="white", linewidth=1.3))
        ax.add_patch(FancyBboxPatch((x, y - 0.42), w, 0.42, boxstyle="round,pad=0.01,rounding_size=0.05",
                                    edgecolor=edge, facecolor=face, linewidth=1.3))
        ax.text(x + w / 2, y - 0.21, name, ha="center", va="center", fontsize=9.5, fontweight="bold")
        for i, row in enumerate(rows):
            key = row.startswith("PK") or row.startswith("FK")
            ax.text(x + 0.12, y - 0.66 - i * 0.3, row, ha="left", va="center", fontsize=8.3,
                    color=INK if key else INK_SOFT, fontweight="bold" if key else "normal")
        return h

    table(0.3, 6.2, 3.2, "SAS clean (480 rows)",
          ["PK district, year, season", "maize_yield_kg_ha", "maize_harvested_area_ha",
           "organic_fertilizer_pct_plots", "inorganic_fertilizer_pct_plots", "irrigation_pct_farmers"])
    table(0.3, 3.1, 3.2, "Climate daily (164,370 rows)",
          ["PK district, date", "rain_mm", "tmax_c, tmin_c, tavg_c"], GREY_LIGHT, GREY)
    table(3.9, 3.1, 3.2, "Climate seasonal (per season)",
          ["PK district, year, season", "rain_total_mm, rainy_days", "max_dry_spell_days",
           "tmax_mean_c, tmin_mean_c"], GREY_LIGHT, GREY)
    table(3.9, 6.2, 3.2, "Master dataset (480 rows)",
          ["PK district, year, season", "all SAS columns", "all seasonal climate columns"], ORANGE_LIGHT, ORANGE)
    table(7.5, 6.2, 3.2, "Model-ready (480 x 17)",
          ["PK district, year, season", "target: maize_yield_kg_ha", "13 features:",
           "  practices, log area,", "  climate (season + flowering),", "  season, trend, last-year yield"],
          ORANGE_LIGHT, ORANGE)
    table(7.5, 2.6, 3.2, "Outputs",
          ["dataset/ + logs, 23 checks", "model_comparison.csv", "district_holdout.csv", "panel_*.csv, figures"], BLUE_LIGHT, BLUE)

    arrow(ax, (3.5, 3.1 - 1.36), (3.9, 3.1 - 1.36))
    pass
    arrow(ax, (3.5, 5.0), (3.9, 5.0))
    arrow(ax, (5.5, 3.1), (5.5, 4.85))
    ax.text(5.6, 3.95, "1:1 join on\ndistrict, year, season", ha="left", fontsize=8, color=INK_SOFT)
    arrow(ax, (7.1, 5.0), (7.5, 5.0))
    arrow(ax, (9.1, 6.2 - 2.3), (9.1, 2.6))
    ax.plot([1.9, 1.9, 7.3, 7.3], [1.75, 0.55, 0.55, 4.4], color=INK_SOFT, lw=1.4, ls="--")
    arrow(ax, (7.3, 4.4), (7.5, 4.4))
    ax.text(4.6, 0.62, "flowering-stage climate from the daily data", ha="center", va="bottom",
            fontsize=8, color=INK_SOFT)
    save(fig, "data_model.png")


# -----------------------------------------------------------------------------
# 4. Dashboard architecture
# -----------------------------------------------------------------------------
def dashboard_architecture():
    fig, ax = plt.subplots(figsize=(11, 7.2))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    for y, label in [(6.35, "FILES"), (4.6, "SERVICES"), (2.3, "PAGES"), (0.35, "USERS")]:
        ax.text(0.05, y, label, rotation=90, ha="left", va="center", fontsize=8.5,
                color=GREY, fontweight="bold")

    # files written by the pipeline
    box(ax, 0.5, 5.75, 3.2, 1.2, "outputs/dataset/", ["integrated dataset, dictionary,", "checks and logs"],
        GREY_LIGHT, GREY, 10)
    box(ax, 3.95, 5.75, 3.2, 1.2, "outputs/tables/", ["model results, panel", "regression, test predictions"],
        GREY_LIGHT, GREY, 10)
    box(ax, 7.4, 5.75, 3.4, 1.2, "outputs/models/", ["evaluated Ridge model,", "checked against Stage 5"],
        ORANGE_LIGHT, ORANGE, 10)

    # services
    services = [("data", ["cached loading"]), ("model", ["checks, estimate,", "error range, why"]),
                ("analytics", ["indicators, risk,", "insights"]), ("reports", ["PDF, CSV, Excel"]),
                ("auth", ["PBKDF2 sign-in"])]
    width = 10.3 / len(services) - 0.15
    for i, (name, detail) in enumerate(services):
        box(ax, 0.5 + i * (width + 0.15), 4.0, width, 1.2, name, detail, title_size=10)

    # portals
    box(ax, 0.5, 1.15, 3.3, 2.3, "Farmers & Citizens (open)",
        ["Farmer home", "Maize Yield Predictor", "My district", "Insights & guidance"],
        "#fdf3d3", "#d4a017", 10)
    box(ax, 4.05, 1.15, 4.1, 2.3, "Government & Officers (sign-in)",
        ["National Overview, Yield Analysis", "Climate, Farming Practices", "Risk & Decision Support",
         "District Intelligence, Simulator", "Full predictor, Reports"], BLUE_LIGHT, BLUE, 10)
    box(ax, 8.4, 1.15, 2.4, 2.3, "Administration", ["Data Explorer", "Data Quality &", "Model Monitoring"],
        BLUE_LIGHT, BLUE, 10)
    ax.text(5.65, 0.78, "Home (two entry points) and About the Project are shared; "
                        "text in Kinyarwanda, English and French", ha="center", fontsize=9, color=INK_SOFT)

    # users
    ax.text(2.15, 0.3, "farmers and cooperatives (phone)", ha="center", fontsize=9.5, color=INK)
    ax.text(7.4, 0.3, "MINAGRI, RAB, NISR and district staff (laptop)", ha="center", fontsize=9.5, color=INK)

    for x in (2.1, 5.55, 9.1):
        arrow(ax, (x, 5.75), (x, 5.2))
    for x in (2.15, 6.1, 9.6):
        arrow(ax, (x, 4.0), (x, 3.45))
    ax.text(5.65, 7.35, "streamlit run dashboard/app.py   (reads files only; rerunning the pipeline refreshes it)",
            ha="center", va="top", fontsize=10.5, fontweight="bold", color=BLUE)
    save(fig, "dashboard_architecture.png")


# -----------------------------------------------------------------------------
# 5. Gantt chart
# -----------------------------------------------------------------------------
def gantt():
    import datetime as dt
    import matplotlib.dates as mdates
    today = dt.date(2026, 10, 30)           # work after this date is planned, drawn hatched
    tasks = [
        ("Proposal and title approval", "2026-03-02", "2026-03-27"),
        ("Literature review", "2026-03-16", "2026-05-08"),
        ("Data collection (SAS, CHIRPS, ERA5-Land)", "2026-04-06", "2026-05-22"),
        ("SAS and climate cleaning scripts", "2026-05-04", "2026-07-03"),
        ("Exploratory analysis and features", "2026-06-15", "2026-07-31"),
        ("Model training and evaluation", "2026-07-20", "2026-09-11"),
        ("Panel regression and robustness", "2026-08-24", "2026-09-18"),
        ("Pipeline runner, tests, reproducibility", "2026-09-07", "2026-10-09"),
        ("Validation stage, unseen-district test", "2026-10-05", "2026-10-16"),
        ("Dashboard wireframes", "2026-10-12", "2026-10-16"),
        ("Dashboard development and testing", "2026-10-26", "2026-11-20"),
        ("Feedback from farmers and officers", "2027-01-11", "2027-03-12"),
        ("Thesis writing", "2026-09-21", "2027-04-16"),
        ("Supervisor review and revision", "2027-04-05", "2027-05-21"),
        ("Submission and defence", "2027-05-24", "2027-06-25"),
    ]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for i, (name, start, end) in enumerate(tasks):
        s, e = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
        writing = any(w in name.lower() for w in ("thesis", "submission", "revision"))
        color = ORANGE if writing else BLUE
        if s < today:
            ax.barh(i, (min(e, today) - s).days, left=mdates.date2num(s), height=0.55, color=color)
        if e > today:
            planned = max(s, today)
            ax.barh(i, (e - planned).days, left=mdates.date2num(planned), height=0.55,
                    color="white", edgecolor=color, hatch="////", linewidth=1.0)
    graduation = dt.date(2027, 8, 20)
    ax.axvline(mdates.date2num(today), color=INK_SOFT, lw=1, ls="--")
    ax.plot(mdates.date2num(graduation), len(tasks) - 1, marker="*", markersize=14, color=ORANGE)
    ax.text(mdates.date2num(graduation), len(tasks) - 1.7, "graduation", ha="center", fontsize=8.5,
            color=INK_SOFT)
    ax.set_yticks(range(len(tasks)), [t[0] for t in tasks], fontsize=9)
    ax.invert_yaxis()
    ax.xaxis_date()
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_xlim(mdates.date2num(dt.date(2026, 2, 15)), mdates.date2num(dt.date(2027, 9, 15)))
    ax.grid(axis="x", color="#e4e3df")
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="x", labelsize=8.5, colors=INK_SOFT)
    ax.set_title("Project timeline (blue: development and analysis, orange: writing; hatched: planned "
                 "after October 2026)", loc="left", fontsize=10.5)
    save(fig, "gantt.png")


if __name__ == "__main__":
    pipeline_architecture()
    methodology()
    data_model()
    dashboard_architecture()
    gantt()
