"""
Look of the dashboard: colors, fonts and chart helpers (Plotly).

Palette taken from the crop itself: leaf green, maize gold and soil brown on a light
grain background. Each color keeps one meaning on every page: green = Season A (and the
main action), gold = Season B, grey = a comparison (national average, neighbours).

Fonts: Fraunces (a soft, organic serif, for headings) and Nunito Sans (a rounded, very
readable sans, for text and numbers).
"""

import plotly.graph_objects as go
import streamlit as st

GREEN = "#2f6b3a"          # leaf
GREEN_LIGHT = "#a9c99a"
GOLD = "#d4961c"           # ripe maize
GOLD_LIGHT = "#f0d590"
SOIL = "#7a5230"           # soil
GREY = "#8a8984"
GREY_LIGHT = "#d6d3c8"
INK = "#1d2a1f"
INK_SOFT = "#5b6152"
GRID = "#e6e1d3"
RED_TEXT = "#a3361a"
SEASON_COLORS = {"A": GREEN, "B": GOLD}
SEASON_LIGHT = {"A": GREEN_LIGHT, "B": GOLD_LIGHT}

# Pale maize (low yield) to deep leaf green (high yield).
YIELD_SCALE = [[0, "#f6e7b0"], [0.5, "#7fae5a"], [1, "#1f5a2c"]]

HEADING_FONT = "Fraunces, Georgia, serif"
BODY_FONT = "'Nunito Sans', Arial, sans-serif"


def style(fig, height=320, legend=True):
    """Common layout: no chart junk, thin grid, readable on a phone."""
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=BODY_FONT, size=13, color=INK),
        showlegend=legend, bargap=0.25,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family=BODY_FONT),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=INK_SOFT))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK_SOFT))
    return fig


def show(fig, key=None, **kwargs):
    """Draw a figure without the Plotly toolbar (less clutter on small screens)."""
    return st.plotly_chart(fig, width="stretch", key=key,
                           config={"displayModeBar": False, "scrollZoom": False}, **kwargs)


def hbar(labels, values, colors, height=None, number_format=",.0f"):
    """Horizontal bars with the value printed at the end, sorted top to bottom as given."""
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h", marker_color=colors,
        text=[f"{v:{number_format}}" for v in values], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}: %{x:" + number_format + "}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(showticklabels=False, showgrid=False, range=[0, max(values) * 1.18])
    return style(fig, height=height or 40 + 34 * len(labels), legend=False)


def kpi(label, value, note="", note_color=None, flag=None):
    """A stat tile: small label, large value, one line of context, optional yellow flag."""
    style_attr = f' style="color:{note_color}"' if note_color else ""
    flag_html = f'<div class="flag">{flag}</div>' if flag else ""
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div><div class="kpi-note"{style_attr}>{note}</div>'
                f'{flag_html}</div>', unsafe_allow_html=True)


def note(text, kind="flag"):
    """A highlighted note: 'flag' (yellow, compare with care), 'ok' (green) or 'info'."""
    st.markdown(f'<div class="{kind}">{text}</div>', unsafe_allow_html=True)


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Nunito+Sans:opsz,wght@6..12,400;6..12,600;6..12,700;6..12,800&display=swap');
html, body, [class*="st-"], .stMarkdown, p, li, label, input, button, textarea {{
  font-family: {BODY_FONT};
}}
h1, h2, h3, .brand, .kpi-value, .big-number {{
  font-family: {HEADING_FONT} !important; color: {INK}; letter-spacing: -0.01em;
}}
h1 {{font-weight: 700 !important;}}
.block-container {{padding-top: 1.6rem; max-width: 1280px;}}
.kpi {{background:#fff; border:1px solid {GRID}; border-radius:14px; padding:14px 16px;
      height:100%; margin-bottom:8px;}}
.kpi-label {{color:{INK_SOFT}; font-size:0.85rem;}}
.kpi-value {{font-size:1.75rem; font-weight:700; line-height:1.25; margin:2px 0;}}
.kpi-note {{color:{INK_SOFT}; font-size:0.85rem;}}
.flag {{background:#fbf0cf; border:1px solid #ecd793; border-radius:10px; padding:8px 12px;
       font-size:0.88rem; margin-top:8px;}}
.ok {{background:#e7f1e2; border:1px solid #bcd7b0; border-radius:10px; padding:10px 14px;}}
.info {{background:#f1f5ea; border:1px solid #d3e0c4; border-radius:10px; padding:10px 14px;}}
.chip {{display:inline-block; background:#fff; border:1px solid {GRID}; border-radius:8px;
       padding:2px 10px; margin:2px 4px 2px 0; font-size:0.85rem;}}
.muted {{color:{INK_SOFT}; font-size:0.88rem;}}
.big-number {{font-size:2.8rem; font-weight:700; line-height:1.1; color:{GREEN};}}
.season-now {{background:{GREEN}; color:#f4f1e6; border-radius:12px; padding:10px 12px;
             font-size:0.85rem;}}
.season-now b {{color:#fff;}}
.brand {{font-size:1.35rem; font-weight:700; color:{GREEN};}}
.hero {{background: linear-gradient(135deg, #2f6b3a 0%, #4f8a3e 60%, #d4961c 140%);
        color:#fbf8ee; border-radius:18px; padding:28px 28px 22px;}}
.hero h1 {{color:#fff !important; margin:0;}}
.hero p {{color:#f1ecd9; margin:6px 0 0;}}
.role-card {{background:#fff; border:1px solid {GRID}; border-radius:16px; padding:18px 18px 6px;}}
.role-card .icon {{font-size:2rem;}}
.role-card h3 {{margin:4px 0 2px;}}
@media (max-width: 640px) {{
  .kpi-value {{font-size:1.45rem;}}
  .big-number {{font-size:2.2rem;}}
  .hero {{padding:20px 18px 16px;}}
}}
</style>
"""
