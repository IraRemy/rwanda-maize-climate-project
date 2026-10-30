"""
Look of the dashboard: colors, fonts, page styles and chart builders (Plotly).

Identity: dark forest green (primary), light green (secondary), maize gold (accent) and
charcoal text on white and very light grey. Each color keeps one meaning in every chart:
forest green = Season A (and the main action), gold = Season B, grey = a comparison.
Yield maps run from red (lower) through yellow to green (higher).

Fonts: Fraunces for headings and Nunito Sans for text and numbers (both cover every
letter used in Kinyarwanda, English and French).
"""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

GREEN = "#1e4d2b"          # forest green
GREEN_MID = "#3f7f4a"
GREEN_LIGHT = "#8bbf7a"
GOLD = "#d4a017"           # maize gold
GOLD_LIGHT = "#f0d68a"
GREY = "#8d918c"
GREY_LIGHT = "#d9dcd6"
INK = "#22272b"            # charcoal
INK_SOFT = "#5c6460"
GRID = "#e7e9e4"
RED_TEXT = "#b2302b"
SEASON_COLORS = {"A": GREEN, "B": GOLD}
SEASON_LIGHT = {"A": GREEN_LIGHT, "B": GOLD_LIGHT}
RISK_COLORS = {"Low": "#3f7f4a", "Moderate": "#e0a526", "High": "#b2302b"}

# Lower yield red, middle yellow, higher green.
YIELD_SCALE = [[0, "#b2302b"], [0.3, "#e8743b"], [0.55, "#f2d35c"], [0.8, "#7fb069"], [1, "#1e6b35"]]
CORR_SCALE = [[0, "#b2302b"], [0.5, "#f7f7f2"], [1, "#1e6b35"]]

HEADING_FONT = "Fraunces, Georgia, serif"
BODY_FONT = "'Nunito Sans', Arial, sans-serif"


def style(fig, height=320, legend=True):
    """Common layout: no chart junk, thin grid, readable on a phone. The title, the legend
    and the plot each get their own band at the top, so they never overlap."""
    titled = bool(fig.layout.title.text)
    entries = sum(1 for trace in fig.data
                  if getattr(trace, "showlegend", False) is not False and getattr(trace, "name", None))
    legend_rows = max(1, -(-entries // 4))          # about 4 entries fit on one row
    top = (34 if titled else 0) + (8 + 22 * legend_rows if legend else 0) + 8
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=top, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=BODY_FONT, size=13, color=INK),
        title=dict(font=dict(family=BODY_FONT, size=15, color=INK), x=0, xanchor="left",
                   xref="paper", y=1, yref="container", yanchor="top", pad=dict(t=6)),
        showlegend=legend, bargap=0.25,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=None,
                    font=dict(size=12)),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family=BODY_FONT),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=INK_SOFT))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK_SOFT))
    return fig


def show(fig, key=None, **kwargs):
    """Draw a figure without the Plotly toolbar (less clutter on small screens)."""
    return st.plotly_chart(fig, width="stretch", key=key,
                           config={"displayModeBar": False, "scrollZoom": False}, **kwargs)


def hbar(labels, values, colors, height=None, number_format=",.0f", title=None):
    """Horizontal bars with the value printed at the end, sorted top to bottom as given."""
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h", marker_color=colors,
        text=[f"{v:{number_format}}" for v in values], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}: %{x:" + number_format + "}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    top = max(max(values), 0) if len(values) else 1
    low = min(min(values), 0) if len(values) else 0
    fig.update_xaxes(showticklabels=False, showgrid=False, range=[low * 1.25, top * 1.18 or 1])
    if title:
        fig.update_layout(title=title)
    return style(fig, height=height or 50 + 30 * len(labels), legend=False)


def scatter_trend(x, y, labels, x_title, y_title, color=GREEN, title=None):
    """Scatter plot with a least-squares line and the correlation in the legend."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    fig = go.Figure(go.Scatter(x=x[ok], y=y[ok], mode="markers", text=np.asarray(labels)[ok],
                               marker=dict(color=color, opacity=0.55, size=7),
                               hovertemplate="%{text}<br>" + x_title + ": %{x:,.1f}<br>"
                               + y_title + ": %{y:,.0f}<extra></extra>", name="District-season"))
    if ok.sum() > 2:
        slope, intercept = np.polyfit(x[ok], y[ok], 1)
        grid = np.linspace(x[ok].min(), x[ok].max(), 50)
        r = np.corrcoef(x[ok], y[ok])[0, 1]
        fig.add_scatter(x=grid, y=intercept + slope * grid, mode="lines", name=f"Trend line (r = {r:+.2f})",
                        line=dict(color=GOLD, width=3), hoverinfo="skip")
    fig.update_xaxes(title=x_title)
    fig.update_yaxes(title=y_title)
    if title:
        fig.update_layout(title=title)
    return style(fig, height=360)


def heatmap(matrix, labels, title=None):
    fig = go.Figure(go.Heatmap(z=matrix.values, x=labels, y=labels, zmin=-1, zmax=1,
                               colorscale=CORR_SCALE, text=np.round(matrix.values, 2),
                               texttemplate="%{text}", textfont=dict(size=10),
                               hovertemplate="%{y} / %{x}: r = %{z:.2f}<extra></extra>",
                               colorbar=dict(title="r", thickness=10)))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    if title:
        fig.update_layout(title=title)
    return style(fig, height=110 + 34 * len(labels), legend=False)


def gauge(value, low, high, marks):
    """Yield gauge from 0 to above the highest yield in the data; marks = {label: value}.
    The explanation goes in a caption under the chart, not in the chart, so it cannot overlap."""
    top = max(high, value) * 1.1
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number=dict(suffix=" kg/ha", valueformat=",.0f",
                                                      font=dict(size=30, color=GREEN)),
        gauge=dict(axis=dict(range=[0, top], tickformat=",.0f", nticks=5),
                   bar=dict(color=GREEN, thickness=0.28),
                   steps=[dict(range=[low, high], color="#e6efdf")],
                   threshold=dict(line=dict(color=GOLD, width=4), thickness=0.85,
                                  value=list(marks.values())[0]))))
    fig = style(fig, height=230, legend=False)
    fig.update_layout(margin=dict(l=36, r=36, t=24, b=0))   # room for the end labels
    return fig


def kpi(label, value, note="", note_color=None, flag=None, help_text=None):
    """A stat tile: small label, large value, one line of context, optional yellow flag."""
    style_attr = f' style="color:{note_color}"' if note_color else ""
    flag_html = f'<div class="flag">{flag}</div>' if flag else ""
    title = f' title="{help_text}"' if help_text else ""
    st.markdown(f'<div class="kpi"{title}><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div><div class="kpi-note"{style_attr}>{note}</div>'
                f'{flag_html}</div>', unsafe_allow_html=True)


def note(text, kind="flag"):
    """A highlighted note: 'flag' (yellow, compare with care), 'ok' (green) or 'info'."""
    st.markdown(f'<div class="{kind}">{text}</div>', unsafe_allow_html=True)


def card(title, body, icon=""):
    st.markdown(f'<div class="card"><div class="card-title">{icon} {title}</div>'
                f'<div class="card-body">{body}</div></div>', unsafe_allow_html=True)


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Nunito+Sans:opsz,wght@6..12,400;6..12,600;6..12,700;6..12,800&display=swap');
/* Body text uses the theme font (config.toml). Only headings get Fraunces; icons keep
   their own font, otherwise their names show as text over the labels. */
h1, h2, h3, .brand, .hero-title {{
  font-family: {HEADING_FONT} !important; color: {INK}; letter-spacing: -0.01em;
}}
h1 {{font-weight: 700 !important;}}
.block-container {{padding-top: 1.4rem; max-width: 1320px;}}
.kpi {{background:#fff; border:1px solid {GRID}; border-radius:14px; padding:12px 14px;
      height:100%; margin-bottom:10px; box-shadow:0 1px 3px rgba(30,77,43,0.06); min-width:0;}}
.kpi-label {{color:{INK_SOFT}; font-size:0.82rem; line-height:1.3;}}
.kpi-value {{font-family:{BODY_FONT}; font-size:clamp(1.05rem, 1.55vw, 1.5rem); font-weight:800;
            line-height:1.2; margin:3px 0; color:{INK}; overflow-wrap:normal; word-break:keep-all;
            hyphens:none;}}
.kpi-note {{color:{INK_SOFT}; font-size:0.82rem; line-height:1.35;}}
.flag {{background:#fdf3d3; border:1px solid #efd98c; border-radius:10px; padding:9px 13px;
       font-size:0.9rem; margin:6px 0;}}
.ok {{background:#e9f3e5; border:1px solid #bfd9b3; border-radius:10px; padding:10px 14px; margin:6px 0;}}
.info {{background:#f2f6ee; border:1px solid #d6e3c9; border-radius:10px; padding:10px 14px; margin:6px 0;}}
.danger {{background:#fbe9e7; border:1px solid #efc2bc; border-radius:10px; padding:10px 14px; margin:6px 0;}}
.card {{background:#fff; border:1px solid {GRID}; border-radius:14px; padding:16px 18px; margin-bottom:12px;
       box-shadow:0 1px 3px rgba(30,77,43,0.06); height:100%;}}
.card-title {{font-weight:800; font-size:1.02rem; margin-bottom:4px; color:{GREEN};}}
.card-body {{color:{INK}; font-size:0.95rem;}}
.chip {{display:inline-block; background:#fff; border:1px solid {GRID}; border-radius:8px;
       padding:2px 10px; margin:2px 4px 2px 0; font-size:0.85rem;}}
.pill {{display:inline-block; border-radius:999px; padding:2px 10px; font-size:0.8rem; font-weight:700; color:#fff;}}
.muted {{color:{INK_SOFT}; font-size:0.88rem;}}
.big-number {{font-family:{BODY_FONT}; font-size:2.6rem; font-weight:800; line-height:1.15; color:{GREEN};}}
.season-now {{background:{GREEN}; color:#eef3ea; border-radius:12px; padding:10px 12px; font-size:0.85rem;}}
.season-now b {{color:#fff;}}
.brand {{font-size:1.15rem; font-weight:700; color:{GREEN}; line-height:1.15;}}
.brand-sub {{font-size:0.78rem; color:{INK_SOFT};}}
.hero {{background: linear-gradient(130deg, #163b21 0%, #1e4d2b 55%, #3f7f4a 100%);
        color:#f3f6ef; border-radius:20px; padding:34px 32px 28px; margin-bottom:18px;}}
.hero-title {{color:#fff !important; font-size:2.4rem; font-weight:700; margin:0; line-height:1.1;}}
.hero-sub {{color:{GOLD_LIGHT}; font-size:1.1rem; margin:8px 0 10px; font-style:italic;}}
.hero p {{color:#e3eadc; margin:0; max-width:760px;}}
.entry {{background:#fff; border:1px solid {GRID}; border-top:5px solid {GREEN}; border-radius:16px;
        padding:18px 20px 8px; box-shadow:0 2px 8px rgba(30,77,43,0.08);}}
.entry.gold {{border-top-color:{GOLD};}}
.entry h3 {{margin:2px 0 4px;}}
.section-label {{text-transform:uppercase; letter-spacing:0.08em; font-size:0.75rem; font-weight:800;
                color:{GREEN_MID}; margin:18px 0 4px;}}
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {{
  font-weight:700; padding:0.6rem 1.1rem; border-radius:10px;}}
@media (max-width: 640px) {{
  .kpi-value {{font-size:1.3rem;}}
  .big-number {{font-size:2.2rem;}}
  .hero {{padding:22px 18px 18px;}}
  .hero-title {{font-size:1.7rem;}}
  div.stButton > button {{min-height:3rem; font-size:1.05rem;}}
}}
</style>
"""
