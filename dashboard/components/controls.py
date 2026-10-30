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


def go_to(url_path):
    """Open another page of the dashboard (if the current user can see it)."""
    page = st.session_state.get("pages", {}).get(url_path)
    if page is not None:
        st.switch_page(page)


def filters(df, key, years=True, seasons=True, districts=True, default_seasons=("A", "B")):
    """Standard filter row: period, seasons and districts. Returns (years, seasons, districts);
    an empty district list means all districts."""
    first, last = int(df["year"].min()), int(df["year"].max())
    cols = st.columns([3, 2, 4] if districts else [3, 2], vertical_alignment="bottom")
    chosen_years = cols[0].slider(t("period"), first, last, (first, last), key=f"{key}_years") \
        if years else (first, last)
    chosen_seasons = cols[1].pills(t("season"), ["A", "B"], selection_mode="multi",
                                   default=list(default_seasons),
                                   format_func=lambda s: t("season_x", season=s),
                                   key=f"{key}_seasons") if seasons else ["A", "B"]
    chosen_districts = cols[2].multiselect(t("district"), sorted(df["district"].unique()),
                                           placeholder=t("all_districts"),
                                           key=f"{key}_districts") if districts else []
    return chosen_years, chosen_seasons or ["A", "B"], chosen_districts


def data_download(frame, name, label=None):
    """A small button to download the data behind a chart."""
    st.download_button(label or t("download_chart_data"), frame.to_csv(index=False).encode("utf-8"),
                       file_name=f"{name}.csv", mime="text/csv", key=f"dl_{name}",
                       icon=":material/download:")


def evidence(text):
    """The evidence behind a statement, in small print."""
    st.caption(f"{t('evidence')}: {text}")
