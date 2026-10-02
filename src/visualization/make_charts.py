"""
Stage 6: Make the figures for the thesis from the Stage 5 and 5b result tables.

Figures (saved in outputs/figures/):
    fig1_yield_by_year.png         why the test years are hard (Season A jump in 2024)
    fig2_model_comparison.png      every model against the baselines
    fig3_predicted_vs_actual.png   how close the predictions are
    fig4_feature_importance.png    which variables the models rely on
    fig5_error_by_district.png     where the model is most wrong
    fig6_panel_coefficients.png    association of each variable with yield (Stage 5b)
    fig7_district_maps.png         maps: average yield, fertilizer use and model error

The maps need the district boundaries file (see README, "Data sources").

Run from the project root (after Stage 5):
    python -m src.visualization.make_charts
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")                      # draw to files, no window needed
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
import numpy as np
import pandas as pd

from src.features.build_features import TARGET


# =============================================================================
# 1. SETTINGS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "rwanda_maize_model_ready.csv"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"
BOUNDARY_FILE = PROJECT_ROOT / "data" / "raw" / "boundaries" / "gadm41_RWA_2.json"

# Colors: each color has ONE meaning in every figure.
BLUE = "#2a78d6"      # Season A / models that do not use last year's yield
ORANGE = "#eb6834"    # Season B / models that use last year's yield
GREY = "#8a8984"      # baselines (the simple methods to beat)
INK = "#0b0b0b"
INK_SOFT = "#52514e"
GRID = "#e4e3df"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK_SOFT,
    "xtick.color": INK_SOFT, "ytick.color": INK_SOFT, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 100, "savefig.dpi": 200,
})

SET_LABELS = {
    "A": "A. All + last year's yield", "B": "B. All, no last year's yield",
    "C": "C. No climate", "D": "D. Climate only",
    "E": "E. All + district", "F": "F. No climate + district", "G": "G. Climate only + district",
}


def save(fig, name):
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_DIR / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved", name)


def best_model_per_set(results):
    """For each feature set keep the model type with the lowest test RMSE
    (models trained on both seasons together; the separate-season models are in the tables)."""
    models = results[results["seasons"] == "pooled"].copy()
    models["set_letter"] = models["feature_set"].str[0]
    return models.loc[models.groupby("set_letter")["RMSE"].idxmin()]


# =============================================================================
# 2. FIGURES
# =============================================================================

def fig_yield_by_year(data):
    """Average yield per year. Shows the Season A jump in 2024 that no weather
    variable explains; it is the main reason the test error is large."""
    mean = data.pivot_table(index="year", columns="season", values=TARGET)
    fig, ax = plt.subplots(figsize=(7, 4))
    for season, color in [("A", BLUE), ("B", ORANGE)]:
        ax.plot(mean.index, mean[season], color=color, lw=2, marker="o", ms=6)
        ax.text(mean.index[-1] + 0.15, mean[season].iloc[-1], f"Season {season}",
                color=INK, va="center", fontsize=10)
    ax.axvspan(2023.5, 2025.5, color=GRID, alpha=0.5, lw=0)
    ax.text(2024.5, 700, "test years", ha="center", color=INK_SOFT, fontsize=9)
    ax.set_xlim(2017.7, 2026.2)
    ax.set_ylim(600, 2000)
    ax.set_ylabel("Average maize yield (kg/ha)")
    ax.set_title("Average maize yield of the 30 districts", loc="left", fontsize=12)
    save(fig, "fig1_yield_by_year.png")


def fig_model_comparison(results):
    """Test RMSE of the baselines and of the best model in each feature set."""
    baselines = results[results["feature_set"] == "-"][["model", "RMSE"]].copy()
    baselines["label"] = baselines["model"]
    baselines["color"] = GREY

    best = best_model_per_set(results).copy()
    best["label"] = best["feature_set"] + "  (" + best["model"] + ")"
    best["color"] = np.where(best["set_letter"] == "A", ORANGE, BLUE)

    table = pd.concat([baselines[["label", "RMSE", "color"]], best[["label", "RMSE", "color"]]])
    table = table.sort_values("RMSE", ascending=False)

    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.barh(table["label"], table["RMSE"], color=table["color"], height=0.65)
    for y, value in enumerate(table["RMSE"]):
        ax.text(value + 4, y, f"{value:.0f}", va="center", fontsize=9)
    ax.set_xlabel("Test error, RMSE (kg/ha). Lower is better.")
    ax.set_title("Model errors on the test years 2024-2025", loc="left", fontsize=12)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, table["RMSE"].max() * 1.12)
    save(fig, "fig2_model_comparison.png")


def fig_predicted_vs_actual(results, predictions):
    """Predicted against actual yield for the best model with and without last year's yield."""
    best = best_model_per_set(results).set_index("set_letter")
    choices = [("A", "with last year's yield"), ("E", "no last year's yield, with district")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), sharex=True, sharey=True)
    low, high = predictions["actual"].min() - 100, predictions["actual"].max() + 100

    for ax, (letter, title) in zip(axes, choices):
        row = best.loc[letter]
        column = f"{row['model']} | {row['feature_set']}"
        for season, color in [("A", BLUE), ("B", ORANGE)]:
            rows = predictions[predictions["season"] == season]
            ax.scatter(rows["actual"], rows[column], s=26, color=color, alpha=0.8,
                       edgecolor="white", linewidth=0.5, label=f"Season {season}")
        ax.plot([low, high], [low, high], color=INK_SOFT, lw=1, ls="--")
        ax.set_title(f"{row['model']}, {title}\nRMSE {row['RMSE']:.0f} kg/ha, R² {row['R2']:.2f}",
                     loc="left", fontsize=10)
        ax.set_xlabel("Actual yield (kg/ha)")
        ax.set_xlim(low, high)
        ax.set_ylim(low, high)
    axes[0].set_ylabel("Predicted yield (kg/ha)")
    axes[0].legend(frameon=False, loc="upper left")
    fig.text(0.5, -0.02, "Dashed line = perfect prediction", ha="center", color=INK_SOFT, fontsize=9)
    save(fig, "fig3_predicted_vs_actual.png")


def fig_feature_importance(importance):
    """Which variables the random forest of set E (all variables + district) relies on.
    Importance = how much the test RMSE grows when the variable is shuffled.
    The 30 district columns are left out so the chart shows only real variables."""
    chosen = importance[(importance["model"] == "Random Forest")
                        & (importance["feature_set"].str.startswith("E"))].copy()
    chosen = chosen[~chosen["feature"].str.startswith("district_")].sort_values("rmse_increase")
    groups = {"rainy_days": "climate", "max_dry_spell_days": "climate", "tmax_mean_c": "climate",
              "rain_flowering_mm": "climate", "dry_spell_flowering_days": "climate",
              "tmax_flowering_c": "climate"}
    colors = [BLUE if groups.get(f) == "climate" else GREY for f in chosen["feature"]]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(chosen["feature"], chosen["rmse_increase"], xerr=chosen["std"], color=colors,
            height=0.65, error_kw={"ecolor": INK_SOFT, "lw": 1})
    ax.set_xlabel("Increase in test RMSE when the variable is shuffled (kg/ha)")
    ax.set_title("Which variables matter most (Random Forest, set E)", loc="left", fontsize=12)
    ax.text(0.98, 0.08, "blue = climate variable\ngrey = other", transform=ax.transAxes,
            ha="right", color=INK_SOFT, fontsize=9)
    ax.grid(axis="y", visible=False)
    save(fig, "fig4_feature_importance.png")


def fig_panel_coefficients(coefficients):
    """Panel regression: change in yield for a 1-standard-deviation increase in each
    variable, with 95% confidence intervals. Intervals that cross zero are not significant."""
    table = coefficients.sort_values("coef_kg_ha_per_SD").reset_index(drop=True)
    significant = table["p_value"] < 0.05
    colors = np.where(significant, BLUE, GREY)

    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.hlines(table.index, table["ci_low"], table["ci_high"], color=colors, lw=2)
    ax.scatter(table["coef_kg_ha_per_SD"], table.index, color=colors, s=45, zorder=3)
    ax.axvline(0, color=INK_SOFT, lw=1)
    ax.set_yticks(table.index)
    ax.set_yticklabels(table["variable"])
    ax.set_xlabel("Change in yield (kg/ha) for +1 standard deviation, with 95% interval")
    ax.set_title("Association with yield (panel regression)", loc="left", fontsize=12)
    ax.text(0.98, 0.06, "blue = significant (p < 0.05)\ngrey = not significant",
            transform=ax.transAxes, ha="right", color=INK_SOFT, fontsize=9)
    ax.grid(axis="y", visible=False)
    save(fig, "fig6_panel_coefficients.png")


def fig_error_by_district(results, predictions):
    """Average absolute error per district for the best model without last year's yield."""
    best = best_model_per_set(results).set_index("set_letter").loc["E"]
    column = f"{best['model']} | {best['feature_set']}"
    error = (predictions["actual"] - predictions[column]).abs()
    by_district = error.groupby(predictions["district"]).mean().sort_values()

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.barh(by_district.index, by_district.values, color=BLUE, height=0.65)
    ax.axvline(error.mean(), color=INK_SOFT, ls="--", lw=1)
    ax.text(error.mean() + 5, 0, f"average {error.mean():.0f}", color=INK_SOFT, fontsize=9)
    ax.set_xlabel("Mean absolute error 2024-2025 (kg/ha)")
    ax.set_title(f"Error by district ({best['model']}, set E)", loc="left", fontsize=12)
    ax.grid(axis="y", visible=False)
    save(fig, "fig5_error_by_district.png")


def load_district_shapes():
    """Read the outline of each district from the GADM GeoJSON file.
    Returns {district name: [list of (lon, lat) outlines]}."""
    shapes = {}
    for feature in json.loads(BOUNDARY_FILE.read_text(encoding="utf-8"))["features"]:
        name = feature["properties"]["NAME_2"]
        shapes[name] = [polygon[0] for polygon in feature["geometry"]["coordinates"]]
    return shapes


def draw_map(fig, ax, shapes, values, title, unit):
    """Color each district by its value: light = low, dark = high (one hue only)."""
    patches, colors = [], []
    for name, outlines in shapes.items():
        for outline in outlines:
            patches.append(Polygon(outline))
            colors.append(values[name])
    districts = PatchCollection(patches, cmap="Blues", edgecolor="white", linewidth=0.6)
    districts.set_array(np.array(colors))
    ax.add_collection(districts)
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=11)
    fig.colorbar(districts, ax=ax, shrink=0.6, label=unit)


def fig_district_maps(data, results, predictions):
    """Three maps of Rwanda's 30 districts: average yield, inorganic fertilizer use,
    and the error of the best model without last year's yield (set E)."""
    if not BOUNDARY_FILE.exists():
        print("Skipped fig7_district_maps.png: boundary file not found, see README")
        return
    shapes = load_district_shapes()

    best = best_model_per_set(results).set_index("set_letter").loc["E"]
    column = f"{best['model']} | {best['feature_set']}"
    error = (predictions["actual"] - predictions[column]).abs().groupby(predictions["district"]).mean()

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    draw_map(fig, axes[0], shapes, data.groupby("district")[TARGET].mean(),
             "Average maize yield 2018-2025", "kg/ha")
    draw_map(fig, axes[1], shapes, data.groupby("district")["inorganic_fertilizer_pct_farmers"].mean(),
             "Farmers using inorganic fertilizer", "% of farmers")
    draw_map(fig, axes[2], shapes, error,
             f"Model error 2024-2025 ({best['model']}, set E)", "mean absolute error (kg/ha)")
    save(fig, "fig7_district_maps.png")


# =============================================================================
# 3. RUN
# =============================================================================

def main():
    results = pd.read_csv(TABLE_DIR / "model_comparison.csv")
    predictions = pd.read_csv(TABLE_DIR / "test_predictions.csv")
    importance = pd.read_csv(TABLE_DIR / "feature_importance.csv")
    data = pd.read_csv(DATA_FILE)
    coefficients = pd.read_csv(TABLE_DIR / "panel_coefficients.csv")

    fig_yield_by_year(data)
    fig_model_comparison(results)
    fig_predicted_vs_actual(results, predictions)
    fig_feature_importance(importance)
    fig_error_by_district(results, predictions)
    fig_panel_coefficients(coefficients)
    fig_district_maps(data, results, predictions)


if __name__ == "__main__":
    main()
