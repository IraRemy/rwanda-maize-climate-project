"""
Analysis behind the dashboard pages: indicators, rankings, trends, correlations, practice
comparisons, risk flags and automatic insights.

Everything is computed from the integrated dataset (480 district-seasons, 2018-2025), at
the time the page is opened; no observation is invented. Survey practices are district
shares (% of plots or farmers), not farmer-level records, so comparisons are between
district-seasons with more or less adoption, never between individual farmers.
"""

import numpy as np
import pandas as pd
from scipy import stats

TARGET = "maize_yield_kg_ha"
CLIMATE = ["rain_total_mm", "rainy_days", "rain_max_day_mm", "max_dry_spell_days",
           "tmax_mean_c", "tmin_mean_c", "tavg_mean_c", "hot_days",
           "rain_flowering_mm", "dry_spell_flowering_days", "tmax_flowering_c"]
PRACTICES = ["inorganic_fertilizer_pct_plots", "organic_fertilizer_pct_plots",
             "irrigation_pct_farmers"]

# Risk flags: each is a transparent rule on the district's own 2018-2025 record.
RISK_RULES = {
    "low_yield": "Average yield (both seasons) in the lowest third of the 30 districts",
    "declining": "Yield trend below -20 kg/ha per year (average of the Season A and B trends)",
    "variable": "Year-to-year variation (coefficient of variation, average of A and B) in the "
                "highest third of the 30 districts",
    "dry_sensitive": "In more than half of its driest seasons (lowest quarter of its own rainfall), "
                     "yield was below its own median",
    "low_irrigation": "Average share of farmers irrigating in the lowest third of the 30 districts",
}
RISK_LEVELS = [(0, 1, "Low"), (2, 2, "Moderate"), (3, 5, "High")]   # number of flags


def with_production(df):
    """Production (t) = yield (kg/ha) x harvested area (ha) / 1000, derived per row."""
    return df.assign(production_t=df[TARGET] * df["maize_harvested_area_ha"] / 1000)


def filtered(df, years=None, seasons=None, districts=None):
    if years:
        df = df[df["year"].between(*years)]
    if seasons:
        df = df[df["season"].isin(seasons)]
    if districts:
        df = df[df["district"].isin(districts)]
    return df


# =============================================================================
# 1. INDICATORS AND RANKINGS
# =============================================================================

def indicators(df):
    """Headline numbers for a filtered table. Production is summed per season, so a total
    over several years is the sum of those seasons."""
    df = with_production(df)
    by_district = df.groupby("district")[TARGET].mean()
    return {
        "avg_yield": df[TARGET].mean(),
        "production_t": df["production_t"].sum(),
        "area_ha": df["maize_harvested_area_ha"].sum(),
        "seasons": df[["year", "season"]].drop_duplicates().shape[0],
        "best": (by_district.idxmax(), by_district.max()) if len(by_district) else None,
        "worst": (by_district.idxmin(), by_district.min()) if len(by_district) else None,
        "avg_rain": df["rain_total_mm"].mean(),
        "avg_temp": df["tavg_mean_c"].mean(),
        "districts": df["district"].nunique(),
        "years": (int(df["year"].min()), int(df["year"].max())) if len(df) else None,
        "rows": len(df),
    }


def trend_slope(years, values):
    """Least-squares slope (units per year); NaN with fewer than 3 points."""
    ok = ~np.isnan(values)
    if ok.sum() < 3:
        return np.nan
    return float(np.polyfit(np.asarray(years)[ok], np.asarray(values)[ok], 1)[0])


def district_summary(df):
    """One row per district: averages, season averages, variation and trend."""
    rows = []
    for district, part in df.groupby("district"):
        seasons = {s: p.sort_values("year") for s, p in part.groupby("season")}
        slopes = [trend_slope(p["year"], p[TARGET].values) for p in seasons.values()]
        cvs = [p[TARGET].std() / p[TARGET].mean() for p in seasons.values() if len(p) > 1]
        rows.append({
            "district": district, "province": part["province"].iloc[0],
            "avg_yield": part[TARGET].mean(),
            "avg_A": seasons["A"][TARGET].mean() if "A" in seasons else np.nan,
            "avg_B": seasons["B"][TARGET].mean() if "B" in seasons else np.nan,
            "trend_kg_ha_per_year": np.nanmean(slopes) if slopes else np.nan,
            "cv": np.mean(cvs) if cvs else np.nan,
            "avg_rain_mm": part["rain_total_mm"].mean(),
            "avg_temp_c": part["tavg_mean_c"].mean(),
            "avg_inorganic_pct": part["inorganic_fertilizer_pct_plots"].mean(),
            "avg_irrigation_pct": part["irrigation_pct_farmers"].mean(),
            "seasons": len(part),
        })
    return pd.DataFrame(rows).sort_values("avg_yield", ascending=False).reset_index(drop=True)


# =============================================================================
# 2. CLIMATE AND PRACTICES
# =============================================================================

def within(df, columns):
    """Values minus the district-season average: removes each district's normal level,
    so only the ups and downs from season to season remain."""
    group = df.groupby(["district", "season"])[columns]
    return df[columns] - group.transform("mean")


def correlations(df, variables, mode="pooled"):
    """Pearson correlation of each variable with yield, with p-value and number of rows.
    mode='within' uses deviations from each district-season average. Returns an empty table
    when the filters leave too few rows or no variation (e.g. a single year with 'within',
    where every district-season has one row and all deviations are zero)."""
    data = within(df, variables + [TARGET]) if mode == "within" else df[variables + [TARGET]]
    rows = []
    for v in variables:
        pair = data[[v, TARGET]].dropna()
        if len(pair) < 10 or pair[v].std() == 0:
            continue
        r, p = stats.pearsonr(pair[v], pair[TARGET])
        rows.append({"variable": v, "r": r, "p_value": p, "n": len(pair)})
    table = pd.DataFrame(rows, columns=["variable", "r", "p_value", "n"])
    return table.sort_values("r", key=np.abs, ascending=False).reset_index(drop=True)


def correlation_matrix(df, variables, mode="pooled"):
    data = within(df, variables) if mode == "within" else df[variables]
    return data.corr()


def low_yield_conditions(df, variables):
    """Climate in a district's poor seasons (yield in the lowest quarter of its own record for
    that season) compared with its other seasons: mean difference of the deviations."""
    q = df.groupby(["district", "season"])[TARGET].transform(lambda s: s.quantile(0.25))
    poor = df[TARGET] <= q
    dev = within(df, variables)
    out = pd.DataFrame({"poor_seasons": dev[poor].mean(), "other_seasons": dev[~poor].mean()})
    out["difference"] = out["poor_seasons"] - out["other_seasons"]
    out["p_value"] = [stats.ttest_ind(dev.loc[poor, v].dropna(), dev.loc[~poor, v].dropna(),
                                      equal_var=False).pvalue for v in variables]
    return out.reset_index(names="variable"), int(poor.sum())


def adoption_groups(df, practice, mode="pooled"):
    """Yield of district-seasons with low, middle and high adoption of a practice (thirds of
    the observed values). mode='within' ranks adoption within each district instead.
    Returns an empty table (and p = NaN) with fewer than 6 rows: too few for three groups."""
    if len(df) < 6:
        empty = pd.DataFrame(columns=["group", "n", "practice_min", "practice_max", "mean_yield", "sd_yield"])
        return empty, np.nan
    if mode == "within":
        key = df.groupby("district")[practice].rank(pct=True)
        value = within(df, [TARGET])[TARGET]
    else:
        key, value = df[practice], df[TARGET]
    groups = pd.qcut(key.rank(method="first"), 3, labels=["Low", "Middle", "High"])
    table = pd.DataFrame({"group": groups, "practice": df[practice], "yield": value})
    summary = table.groupby("group", observed=True).agg(
        n=("yield", "size"), practice_min=("practice", "min"), practice_max=("practice", "max"),
        mean_yield=("yield", "mean"), sd_yield=("yield", "std")).reset_index()
    low, high = table[table["group"] == "Low"]["yield"], table[table["group"] == "High"]["yield"]
    test = stats.mannwhitneyu(high, low) if len(low) and len(high) else None
    return summary, (float(test.pvalue) if test else np.nan)


# =============================================================================
# 3. RISK FLAGS AND INSIGHTS
# =============================================================================

def dry_sensitivity(df):
    """Per district: share of its driest seasons (lowest quarter of its own rainfall, per
    season) in which yield was below its own median for that season."""
    group = df.groupby(["district", "season"])
    dry = df["rain_total_mm"] <= group["rain_total_mm"].transform(lambda s: s.quantile(0.25))
    low = df[TARGET] < group[TARGET].transform("median")
    table = pd.DataFrame({"district": df["district"], "dry": dry, "low_in_dry": dry & low})
    out = table.groupby("district")[["dry", "low_in_dry"]].sum()
    out["share"] = out["low_in_dry"] / out["dry"].replace(0, np.nan)
    return out


def risk_table(df):
    """One row per district: each risk flag, the evidence behind it, and the category."""
    summary = district_summary(df).set_index("district")
    dry = dry_sensitivity(df)
    third = lambda s, q: s.quantile(q)
    flags = pd.DataFrame(index=summary.index)
    flags["low_yield"] = summary["avg_yield"] <= third(summary["avg_yield"], 1 / 3)
    flags["declining"] = summary["trend_kg_ha_per_year"] < -20
    flags["variable"] = summary["cv"] >= third(summary["cv"], 2 / 3)
    flags["dry_sensitive"] = dry["share"].reindex(flags.index) > 0.5
    flags["low_irrigation"] = summary["avg_irrigation_pct"] <= third(summary["avg_irrigation_pct"], 1 / 3)
    flags["flags"] = flags[list(RISK_RULES)].sum(axis=1)
    flags["category"] = flags["flags"].map(
        lambda n: next(label for low, high, label in RISK_LEVELS if low <= n <= high))
    evidence = summary[["province", "avg_yield", "trend_kg_ha_per_year", "cv", "avg_irrigation_pct"]]
    evidence = evidence.assign(dry_seasons=dry["dry"], low_in_dry=dry["low_in_dry"])
    return flags.join(evidence).reset_index().sort_values(["flags", "avg_yield"],
                                                          ascending=[False, True])


def insights(df):
    """Patterns found in the data, each with the number behind it."""
    summary = district_summary(df)
    season_avg = df.groupby("season")[TARGET].mean()
    corr = correlations(df, CLIMATE, mode="within")
    strongest = corr.iloc[0] if len(corr) else None
    first, last = int(df["year"].min()), int(df["year"].max())
    change = (df[df["year"] == last].groupby("district")[TARGET].mean()
              - df[df["year"] == first].groupby("district")[TARGET].mean()).dropna()
    out = []
    if len(change):
        out.append({"key": "largest_increase", "district": change.idxmax(), "value": change.max(),
                    "evidence": f"Average of Seasons A and B, {last} minus {first} (kg/ha)"})
        out.append({"key": "largest_decline", "district": change.idxmin(), "value": change.min(),
                    "evidence": f"Average of Seasons A and B, {last} minus {first} (kg/ha)"})
    if len(season_avg) == 2:
        better = season_avg.idxmax()
        out.append({"key": "better_season", "season": better, "value": season_avg[better],
                    "other": season_avg.drop(better).iloc[0],
                    "evidence": "Average yield of all districts and years (kg/ha)"})
    if strongest is not None:
        out.append({"key": "strongest_climate", "variable": strongest["variable"],
                    "value": strongest["r"], "p_value": strongest["p_value"],
                    "evidence": "Correlation with yield after removing each district-season's "
                                "average (within-district), all seasons"})
    variable = summary.sort_values("cv", ascending=False).iloc[0]
    out.append({"key": "most_variable", "district": variable["district"], "value": variable["cv"],
                "evidence": "Coefficient of variation of yield, average of Seasons A and B"})
    trend = summary.sort_values("trend_kg_ha_per_year", ascending=False)
    out.append({"key": "best_trend", "district": trend.iloc[0]["district"],
                "value": trend.iloc[0]["trend_kg_ha_per_year"],
                "evidence": "Least-squares trend over the years, average of Seasons A and B"})
    return out
