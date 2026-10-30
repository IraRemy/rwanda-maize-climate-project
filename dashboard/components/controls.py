"""Controls and small helpers shared by the views."""

import streamlit as st

from dashboard.utils.i18n import t


def fmt(value, digits=0):
    """1786.4 -> '1,786'. Missing values show as a dash."""
    if value is None or value != value:
        return "-"
    return f"{value:,.{digits}f}"


def change_note(value, previous, previous_year):
    """'-3% vs 2024 (1,846)', or 'same as 2024' when the change is below 0.5%."""
    if previous is None or previous != previous:
        return t("no_previous")
    pct = 100 * (value - previous) / previous
    if abs(pct) < 0.5:
        return t("same_as", year=previous_year)
    return t("vs_year", pct=f"{pct:+.0f}", year=previous_year, value=fmt(previous))


def season_picker(key="season"):
    """Season A / Season B buttons; the choice is shared by all views."""
    st.session_state.setdefault("season_choice", "A")
    choice = st.segmented_control(
        t("season"), ["A", "B"], key=key, default=st.session_state["season_choice"],
        format_func=lambda s: t("season_x", season=s), label_visibility="collapsed")
    st.session_state["season_choice"] = choice or st.session_state["season_choice"]
    return st.session_state["season_choice"]


def year_picker(years, key="year"):
    """Year dropdown, latest year first; the choice is shared by all views."""
    years = sorted(years, reverse=True)
    current = st.session_state.get("year_choice", years[0])
    choice = st.selectbox(t("year"), years, index=years.index(current) if current in years else 0,
                          key=key)
    st.session_state["year_choice"] = choice
    return choice


def open_district(name):
    """Go to the District profile of one district."""
    st.session_state["district_choice"] = name
    st.switch_page(st.session_state["pages"]["district"])
