"""
Chart helpers for the dashboard (Plotly).

Colors follow src/visualization/make_charts.py, so each color has the same meaning in the
thesis figures and on the dashboard: blue = Season A or a model, orange = Season B,
grey = a baseline or the national average.
"""

import plotly.graph_objects as go
import streamlit as st

BLUE = "#2a78d6"
BLUE_LIGHT = "#a9c7ee"
ORANGE = "#eb6834"
GREY = "#8a8984"
GREY_LIGHT = "#cfcfca"
INK = "#0b0b0b"
INK_SOFT = "#52514e"
GRID = "#e4e3df"
RED_TEXT = "#a3361a"
SEASON_COLORS = {"A": BLUE, "B": ORANGE}

# Light blue (low yield) to dark blue (high yield), as in the wireframe legend.
YIELD_SCALE = [[0, "#dbe8f8"], [0.5, BLUE], [1, "#0d3b78"]]


def style(fig, height=320, legend=True):
    """Common layout: no chart junk, thin grid, readable on a phone."""
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Arial, sans-serif", size=13, color=INK),
        showlegend=legend, bargap=0.25,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_size=13),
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
    note_html = (f'<div class="kpi-note" style="color:{note_color}">{note}</div>'
                 if note_color else f'<div class="kpi-note">{note}</div>')
    flag_html = f'<div class="flag">{flag}</div>' if flag else ""
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div>{note_html}{flag_html}</div>',
                unsafe_allow_html=True)


def note(text, kind="flag"):
    """A highlighted note: 'flag' (yellow, compare with care), 'ok' (green) or 'info' (blue)."""
    st.markdown(f'<div class="{kind}">{text}</div>', unsafe_allow_html=True)


CSS = f"""
<style>
.block-container {{padding-top: 1.6rem; max-width: 1280px;}}
.kpi {{background:#fff; border:1px solid {GRID}; border-radius:12px; padding:14px 16px;
      height:100%; margin-bottom:8px;}}
.kpi-label {{color:{INK_SOFT}; font-size:0.85rem;}}
.kpi-value {{font-size:1.75rem; font-weight:700; line-height:1.25; margin:2px 0;}}
.kpi-note {{color:{INK_SOFT}; font-size:0.85rem;}}
.flag {{background:#fdf3d4; border:1px solid #f0dc9c; border-radius:8px; padding:8px 12px;
       font-size:0.88rem; margin-top:8px;}}
.ok {{background:#e8f4ec; border:1px solid #b8dcc4; border-radius:8px; padding:10px 14px;}}
.info {{background:#edf3fb; border:1px solid #cfe0f5; border-radius:8px; padding:10px 14px;}}
.chip {{display:inline-block; background:#fff; border:1px solid {GRID}; border-radius:8px;
       padding:2px 10px; margin:2px 4px 2px 0; font-size:0.85rem;}}
.muted {{color:{INK_SOFT}; font-size:0.88rem;}}
.big-number {{font-size:2.6rem; font-weight:700; line-height:1.1;}}
.season-now {{background:#1b1c20; color:#f5f5f3; border-radius:10px; padding:10px 12px;
             font-size:0.85rem;}}
.season-now b {{color:#fff;}}
@media (max-width: 640px) {{
  .kpi-value {{font-size:1.45rem;}}
  .big-number {{font-size:2.1rem;}}
}}
</style>
"""
