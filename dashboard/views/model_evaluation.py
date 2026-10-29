"""
Model evaluation (supervisor, examiners, researchers).

"How good are the estimates, and is the difference from a baseline real?"
"""

import plotly.graph_objects as go
import streamlit as st

from dashboard import charts, data
from dashboard.charts import BLUE, GREY, GRID
from dashboard.i18n import model_name, t, variable_name

OFF_AXIS = ["tmax_mean_c"]      # interval too wide to share the axis; reported in the note


def render():
    title, toggle = st.columns([3, 2], vertical_alignment="bottom")
    with title:
        st.title(t("nav_models"))
        st.caption(t("models_sub"))
    with toggle:
        test = st.segmented_control(t("test"), ["years", "districts"], default="years",
                                    format_func=lambda k: t("unseen_" + k),
                                    label_visibility="collapsed") or "years"

    with st.container(border=True):
        if test == "years":
            unseen_years()
        else:
            unseen_districts()

    left, right = st.columns(2)
    with left, st.container(border=True):
        bootstrap()
    with right, st.container(border=True):
        panel()

    with st.container(border=True):
        rolling()


def is_baseline(name):
    return name.startswith("Baseline")


def unseen_years():
    results = data.read_table("model_comparison.csv")
    n_rows = len(data.read_table("test_predictions.csv"))
    st.subheader(t("years_title", n=n_rows))
    # Every baseline, the best version of each model type, and the model used on the dashboard.
    models = results[~results["model"].map(is_baseline)]
    best = models.loc[models.groupby("model")["RMSE"].idxmin()]
    shown = results[results["model"].map(is_baseline)]
    names = [f"{r.model} | {r.feature_set}" + (" | separate seasons" if r.seasons == "separate" else "")
             for r in best.itertuples()]
    rows = [(model_name(r.model), r.RMSE) for r in shown.itertuples()]
    rows += [(model_name(n), r.RMSE) for n, r in zip(names, best.itertuples())]
    dash_model, dash_set = data.BEST_MODEL.split(" | ")
    dash = results[(results["model"] == dash_model) & (results["feature_set"] == dash_set)
                   & (results["seasons"] == "pooled")]
    if data.BEST_MODEL not in names:
        rows.append((model_name(data.BEST_MODEL) + " ★", float(dash["RMSE"].iloc[0])))
    rows.sort(key=lambda r: r[1])
    baselines = {model_name(m) for m in shown["model"]}
    charts.show(charts.hbar([r[0] for r in rows], [r[1] for r in rows],
                            [GREY if r[0] in baselines else BLUE for r in rows]))
    st.caption(t("legend_baseline_model"))

    rule = float(shown.loc[shown["model"] == data.SIMPLE_RULE, "RMSE"].iloc[0])
    best_model = min(r[1] for r in rows if r[0] not in baselines)
    st.markdown(t("years_text_beaten" if best_model < rule else "years_text_not_beaten"))


def unseen_districts():
    holdout = data.read_table("district_holdout.csv").sort_values("RMSE")
    folds = data.read_table("district_holdout_by_fold.csv")
    n_folds = folds["fold"].nunique()
    per_fold = folds["held_out_districts"].iloc[0].count(",") + 1
    st.subheader(t("districts_title"))
    st.caption(t("districts_sub", folds=n_folds, per=per_fold,
                 rows=len(data.read_table("district_holdout_predictions.csv"))))
    labels = [model_name(m) for m in holdout["model"]]
    charts.show(charts.hbar(labels, list(holdout["RMSE"]),
                            [GREY if is_baseline(m) else BLUE for m in holdout["model"]]))
    best = holdout[~holdout["model"].map(is_baseline)].iloc[0]
    base = holdout[holdout["model"].str.contains("same year-season average")].iloc[0]
    st.markdown(t("districts_text", gap=f"{base['RMSE'] - best['RMSE']:.0f}"))


def bootstrap():
    st.subheader(t("boot_title"))
    boot = data.read_table("model_difference_bootstrap.csv")
    for i, r in enumerate(boot.itertuples()):
        if r.conclusion == "real difference":
            badge, color = (t("real_worse"), "#fbe3d9") if r.difference > 0 else (t("real_better"), "#e3edfa")
        else:
            badge, color = t("could_be_chance"), "#efefec"
        a, b = st.columns([4, 1], vertical_alignment="center")
        a.markdown(f"{t('boot_q' + str(i), default=r.question)}<br><span class='muted'>"
                   f"{r.difference:+.0f} kg/ha · {t('interval')} {r.ci_low:+.0f} {t('to')} "
                   f"{r.ci_high:+.0f}</span>", unsafe_allow_html=True)
        b.markdown(f"<span style='background:{color};border-radius:12px;padding:3px 10px;"
                   f"font-size:0.85rem;white-space:nowrap'>{badge}</span>", unsafe_allow_html=True)
    st.caption(t("boot_note"))


def panel():
    st.subheader(t("panel_title"))
    st.caption(t("panel_sub"))
    coefs = data.read_table("panel_coefficients.csv")
    left_out = coefs[coefs["variable"].isin(OFF_AXIS)]
    coefs = coefs[~coefs["variable"].isin(OFF_AXIS)].sort_values("coef_kg_ha_per_SD")
    clear = (coefs["ci_low"] > 0) | (coefs["ci_high"] < 0)
    colors = [BLUE if c else GREY for c in clear]
    labels = [variable_name(v) for v in coefs["variable"]]
    fig = go.Figure(go.Scatter(
        x=coefs["coef_kg_ha_per_SD"], y=labels, mode="markers",
        marker=dict(size=11, color=colors),
        error_x=dict(type="data", symmetric=False, thickness=2, width=0,
                     array=coefs["ci_high"] - coefs["coef_kg_ha_per_SD"],
                     arrayminus=coefs["coef_kg_ha_per_SD"] - coefs["ci_low"], color=GREY),
        hovertemplate="%{y}: %{x:+,.0f} kg/ha<extra></extra>"))
    fig.add_vline(x=0, line_color=charts.INK_SOFT, line_width=1)
    fig.update_xaxes(title=t("per_sd_axis"), showgrid=True, gridcolor=GRID)
    charts.show(charts.style(fig, height=360, legend=False))
    note = t("panel_note")
    for r in left_out.itertuples():
        note += " " + t("panel_left_out", variable=variable_name(r.variable),
                        coef=f"{r.coef_kg_ha_per_SD:+,.0f}", low=f"{r.ci_low:+,.0f}",
                        high=f"{r.ci_high:+,.0f}")
    st.caption(note)


def rolling():
    st.subheader(t("rolling_title"))
    roll = data.read_table("rolling_check.csv").set_index("test_year")
    roll.index = [t("average") if str(i) == "average" else str(i) for i in roll.index]
    table = roll.T
    best = table.min()
    header = "".join(f"<th style='text-align:right'>{c}</th>" for c in table.columns)
    body = ""
    for name, row in table.iterrows():
        cells = "".join(f"<td style='text-align:right;{'font-weight:700' if v == best[c] else ''}'>"
                        f"{v:,.0f}</td>" for c, v in row.items())
        body += f"<tr><td>{model_name(name)}</td>{cells}</tr>"
    st.markdown(f"<div style='overflow-x:auto'><table style='width:100%;border-collapse:collapse'>"
                f"<tr><th style='text-align:left'>RMSE (kg/ha)</th>{header}</tr>{body}</table></div>",
                unsafe_allow_html=True)
    years = [c for c in table.columns if c != t("average")]
    winners = table[years].idxmin()
    top = winners.value_counts()
    st.markdown(t("rolling_text", model=model_name(top.index[0]), wins=int(top.iloc[0]),
                  n=len(years)))
