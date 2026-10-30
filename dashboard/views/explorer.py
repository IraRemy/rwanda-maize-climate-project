"""
Data Explorer (administration): the integrated, validated dataset with search, filters,
sorting, pagination, the data dictionary and downloads. District-level data only; there are
no farmer-level or personal records in the project.
"""

import math

import streamlit as st

from dashboard.components.controls import filters
from dashboard.services import analytics as an
from dashboard.services import data, reports

PAGE_SIZES = [25, 50, 100]


def render():
    st.title("Data Explorer")
    st.caption("The integrated dataset: one row per district, year and season (480 rows, 2018-2025). "
               "Values are as validated by the pipeline; missing values stay empty and are never filled.")
    table_tab, dictionary_tab = st.tabs(["Dataset", "Data dictionary"])
    with table_tab:
        dataset()
    with dictionary_tab:
        dictionary = data.read_dataset("data_dictionary.csv")
        st.dataframe(dictionary, hide_index=True, width="stretch", height=560)
        st.download_button("Download the data dictionary (CSV)", reports.to_csv(dictionary),
                           file_name="data_dictionary.csv", mime="text/csv")


def dataset():
    df = data.read_dataset(data.INTEGRATED_FILE.name).assign(
        province=lambda d: d["district"].map(data.DISTRICT_PROVINCE))
    years, seasons, districts = filters(df, "explorer")
    rows = an.filtered(df, years, seasons, districts)

    a, b, c = st.columns([3, 3, 2])
    search = a.text_input("Search (district or province)", max_chars=40, placeholder="e.g. Huye or Eastern")
    columns = b.multiselect("Columns", list(df.columns), default=list(df.columns))
    sort_by = c.selectbox("Sort by", ["district", "year", "maize_yield_kg_ha", "rain_total_mm",
                                      "inorganic_fertilizer_pct_plots"])
    descending = c.toggle("Descending", value=sort_by not in ("district", "year"))
    if search:
        term = search.strip().lower()
        rows = rows[rows["district"].str.lower().str.contains(term, regex=False)
                    | rows["province"].str.lower().str.contains(term, regex=False)]
    rows = rows.sort_values([sort_by, "year", "season"] if sort_by != "year" else ["year", "season"],
                            ascending=not descending)[columns or list(df.columns)]

    size_col, page_col, info_col = st.columns([1, 1, 3], vertical_alignment="bottom")
    size = size_col.selectbox("Rows per page", PAGE_SIZES, index=0)
    pages = max(1, math.ceil(len(rows) / size))
    page = page_col.number_input("Page", min_value=1, max_value=pages, value=1, step=1)
    info_col.caption(f"{len(rows)} rows match · page {page} of {pages}")
    st.dataframe(rows.iloc[(page - 1) * size: page * size], hide_index=True, width="stretch")

    a, b = st.columns(2)
    a.download_button("Download the filtered rows (CSV)", reports.to_csv(rows), file_name="maize_data_filtered.csv",
                      mime="text/csv", width="stretch", icon=":material/download:")
    b.download_button("Download the filtered rows (Excel)",
                      reports.to_excel({"data": rows, "dictionary": data.read_dataset("data_dictionary.csv")}),
                      file_name="maize_data_filtered.xlsx", width="stretch", icon=":material/table:")
