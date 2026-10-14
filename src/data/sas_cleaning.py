"""
Stage 2: Clean the Rwanda SAS agricultural data.

Reads the raw NISR Seasonal Agricultural Survey (SAS) Excel workbooks and builds
one clean table with one row per district, year and season (A and B), containing:
    - maize yield (kg/ha)
    - maize harvested area (ha)
    - % of plots with organic / inorganic fertilizer (same definition in every year)
    - % of farmers using organic / inorganic fertilizer (2019-2025 only)
    - % of farmers using irrigation

Run from the project root:
    python -m src.data.sas_cleaning
"""

import re
from functools import lru_cache, reduce
from pathlib import Path
import numpy as np
import pandas as pd


# =============================================================================
# 1. FILE PATHS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "agricultural"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

# One workbook per year. .xls files need the "xlrd" engine, .xlsx need "openpyxl".
FILES = {
    2015: ("2015_Tables _ABC.xls", "xlrd"),
    2016: ("SAS-2016 Final Report.xlsx", "openpyxl"),
    2017: ("USAS 2017 Tables.xls", "xlrd"),
    2018: ("2018 Annual Tables_Final (1).xlsx", "openpyxl"),
    2019: ("SAS 2019 _Annual report _Tables.xlsx", "openpyxl"),
    2020: ("USAS 2020 _Final_Tables (2).xlsx", "openpyxl"),
    2021: ("SAS 2021_Tables.xlsx", "openpyxl"),
    2022: ("SAS 2022_Tables.xlsx", "openpyxl"),
    2023: ("SAS 2023_Annual Tables (3).xlsx", "openpyxl"),
    2024: ("SAS 2024_Annual Tables.xlsx", "openpyxl"),
    2025: ("SAS 2025_Annual Tables.xlsx", "openpyxl"),
}


# =============================================================================
# 2. WHERE EACH VARIABLE IS FOUND IN THE WORKBOOKS
# =============================================================================
# Table numbers change from year to year, so each year was checked by hand.
# 2015-2017 have no district-level maize yield table (only by stratum/province).

YIELD_TABLES = {
    2019: {"A": "Table 13", "B": "Table 14"},
    2020: {"A": "Table 14", "B": "Table 15"},
    2021: {"A": "Table 17", "B": "Table 18"},
    2022: {"A": "Table 17", "B": "Table 18"},
    2023: {"A": "Table 16", "B": "Table 17"},
    2024: {"A": "Table 16", "B": "Table 17"},
    2025: {"A": "Table 19", "B": "Table 20"},
}
YIELD_TABLES_2018 = {2018: {"A": "Appendix 9", "B": "Appendix 10"}}

ORGANIC_TABLES = {
    2020: {"A": "Table 35", "B": "Table 36"},
    2021: {"A": "Table 39", "B": "Table 40"},
    2022: {"A": "Table 38", "B": "Table 39"},
    2023: {"A": "Table 41", "B": "Table 42"},
    2024: {"A": "Table 40", "B": "Table 41"},
    2025: {"A": "Table 43", "B": "Table 44"},
}

INORGANIC_TABLES = {
    2020: {"A": "Table 38", "B": "Table 39"},
    2021: {"A": "Table 42", "B": "Table 43"},
    2022: {"A": "Table 41", "B": "Table 42"},
    2023: {"A": "Table 44", "B": "Table 45"},
    2024: {"A": "Table 43", "B": "Table 44"},
    2025: {"A": "Table 46", "B": "Table 47"},
}

IRRIGATION_TABLES = {
    2020: {"A": "Table 52", "B": "Table 53"},
    2021: {"A": "Table 56", "B": "Table 57"},
    2022: {"A": "Table 55", "B": "Table 56"},
    2023: {"A": "Table 62", "B": "Table 63"},
    2024: {"A": "Table 61", "B": "Table 62"},
    2025: {"A": "Table 64", "B": "Table 65"},
}
IRRIGATION_TABLES_2019 = {2019: {"A": "Table 48", "B": "Table 49"}}

# Harvested area (ha) by crop and district; the maize column is used.
# 2018 Appendix 5 is titled "Harvested area by crop type" with no season, but its
# maize values are below Appendix 4 (Season A) and it follows the Appendix 1-3 pattern
# (A, B, annual), so it is treated as Season B.
HARVESTED_AREA_TABLES = {
    2019: {"A": "Table 10", "B": "Table 11"},
    2020: {"A": "Table 11", "B": "Table 12"},
    2021: {"A": "Table 14", "B": "Table 15"},
    2022: {"A": "Table 14", "B": "Table 15"},
    2023: {"A": "Table 13", "B": "Table 14"},
    2024: {"A": "Table 13", "B": "Table 14"},
    2025: {"A": "Table 16", "B": "Table 17"},
}
HARVESTED_AREA_TABLES_2018 = {2018: {"A": "Appendix 4", "B": "Appendix 5"}}

# 2019 tables have three header rows (plots / farmers / land -> Overall, SSF, LSF -> Yes, No).
ORGANIC_TABLES_2019 = {2019: {"A": "Table 34", "B": "Table 35"}}
INORGANIC_TABLES_2019 = {2019: {"A": "Table 37", "B": "Table 38"}}

# 2018 puts Season A and B in the same sheet.
# 2018 fertilizer tables report % of PLOTS only ("Percentage of plots with ... use"), so they
# go into the *_pct_plots columns and the 2018 *_pct_farmers values stay missing.
# 2018 irrigation (Table 16.1) does not state its unit. It is kept in irrigation_pct_farmers
# and flagged; 2019, the only year with both, is used to check how close plots and farmers
# are (outputs/dataset/definition_check.csv).
ORGANIC_TABLES_2018 = {2018: {"A": "Table 14.1", "B": "Table 14.1"}}
INORGANIC_TABLES_2018 = {2018: {"A": "Table 14.2", "B": "Table 14.2"}}
IRRIGATION_TABLES_2018 = {2018: {"A": "Table 16.1", "B": "Table 16.1"}}

# Fertilizer as % of PLOTS is published with the same definition in every year 2018-2025
# (and 2017), so it is the comparable measure used by the models. Irrigation by plots is
# only published for 2019, so irrigation stays as % of farmers. From 2020 the plot columns
# sit in the same sheets as the farmer columns (ORGANIC_TABLES, INORGANIC_TABLES).


# =============================================================================
# 3. DISTRICT NAMES
# =============================================================================

DISTRICTS = [
    "Nyarugenge", "Gasabo", "Kicukiro",
    "Nyanza", "Gisagara", "Nyaruguru", "Huye", "Nyamagabe", "Ruhango", "Muhanga", "Kamonyi",
    "Karongi", "Rutsiro", "Rubavu", "Nyabihu", "Ngororero", "Rusizi", "Nyamasheke",
    "Rulindo", "Gakenke", "Musanze", "Burera", "Gicumbi",
    "Rwamagana", "Nyagatare", "Gatsibo", "Kayonza", "Kirehe", "Ngoma", "Bugesera",
]
DISTRICT_LOOKUP = {d.lower(): d for d in DISTRICTS}

# Rows in the tables that are totals, provinces or notes, not districts
NOT_DISTRICTS = {
    "national", "rwanda", "ssf", "lsf", "total", "overall", "all rwanda", "kigali city",
    "southern province", "western province", "northern province", "eastern province",
    "small scale farmer", "large scale farmer", "small scale farmers", "large scale farmers",
    "source", "source:", "note", "notes", "crop/district", "district", "",
}

NAME_PAIRS = []  # every (raw name, standard name) seen, saved to district_name_mapping.csv


def clean_name(raw):
    """Remove extra spaces and footnote symbols from a name."""
    if pd.isna(raw):
        return None
    name = re.sub(r"\s+", " ", str(raw)).strip()
    return name.strip("*†‡ ").strip()


def is_district(name):
    """False for empty cells, totals, provinces, sources and notes."""
    if not name:
        return False
    low = name.lower()
    return low not in NOT_DISTRICTS and not low.startswith(("source", "note"))


def standardize_district(name):
    """Match a name to one of the 30 official districts, or return None."""
    low = name.lower()
    low_no_footnote = re.sub(r"[0-9*()]", "", low).strip()   # e.g. "Huye(1)" -> "huye"
    standard = DISTRICT_LOOKUP.get(low) or DISTRICT_LOOKUP.get(low_no_footnote)
    NAME_PAIRS.append((name, standard))
    return standard


# =============================================================================
# 4. HELPER FUNCTIONS
# =============================================================================

def to_numeric(series):
    """Convert text like "1,234" to numbers. "-", "N/A" and blanks become missing (not 0)."""
    text = series.astype(str).str.replace(",", "", regex=False).str.strip()
    text = text.replace({"-": np.nan, "N/A": np.nan, "n/a": np.nan, "": np.nan, "nan": np.nan})
    return pd.to_numeric(text, errors="coerce")


@lru_cache(maxsize=None)
def open_workbook(year):
    file_name, engine = FILES[year]
    return pd.ExcelFile(RAW_DIR / file_name, engine=engine)


def read_sheet(year, sheet_name):
    """Read a sheet with no header (sheet names may have extra spaces or different case)."""
    workbook = open_workbook(year)
    for name in workbook.sheet_names:
        if name.strip().lower() == sheet_name.strip().lower():
            return workbook.parse(name, header=None), name
    raise KeyError(f"Sheet '{sheet_name}' not found in {year} workbook")


def find_cell(df, text, max_row=14):
    """Return (row, column) of the first cell equal to `text` in the top rows."""
    text = text.strip().lower()
    for i in range(min(max_row, len(df))):
        for j, value in enumerate(df.iloc[i]):
            if pd.notna(value) and str(value).strip().lower() == text:
                return i, j
    return None, None


def cell_text(value):
    return str(value).strip().lower() if pd.notna(value) else ""


def two_columns(df, first_row, district_col, value_col):
    """Take the district and value columns from `first_row` down."""
    data = df.iloc[first_row:, [district_col, value_col]].copy()
    data.columns = ["district_raw", "value"]
    return data.dropna(subset=["district_raw"])


# =============================================================================
# 5. TABLE READERS (one for each table layout found in the workbooks)
# =============================================================================
# Each reader returns a table with columns [district_raw, value], or None.

def read_simple_table(df, value_header):
    """Layout 1 - one header row: District | Maize | Sorghum | ...
    The district column header is not always "District", so we find it
    by looking for a column that contains real district names."""
    header_row, value_col = find_cell(df, value_header)
    if header_row is None:
        return None

    district_col = value_col - 1
    for j in range(value_col - 1, -1, -1):
        sample = df.iloc[header_row + 1:header_row + 6, j]
        if sum(cell_text(v) in DISTRICT_LOOKUP for v in sample) >= 2:
            district_col = j
            break
    if district_col < 0:
        return None
    return two_columns(df, header_row + 1, district_col, value_col)


def find_group_column(group_row, sub_row, group_word, sub_word):
    """Find the column where the (merged) group header contains `group_word`
    and the header below it equals `sub_word`."""
    group_row = group_row.ffill()   # merged cells are only filled in the first column
    for j in range(len(group_row)):
        if group_word in cell_text(group_row.iloc[j]) and cell_text(sub_row.iloc[j]) == sub_word:
            return j
    return None


def read_grouped_table(df, group_word, sub_word):
    """Layout 2 - two header rows, e.g.  District | Percentage of farmers
                                                   | Overall | SSF | LSF
    The group row can be on the same row as "District" or one row above it."""
    header_row, district_col = find_cell(df, "District")
    if header_row is None:
        return None

    # Case a: group on the District row, sub-header on the next row
    if header_row + 1 < len(df):
        col = find_group_column(df.iloc[header_row], df.iloc[header_row + 1], group_word, sub_word)
        if col is not None:
            return two_columns(df, header_row + 2, district_col, col)

    # Case b: group one row above District, sub-header on the District row
    if header_row >= 1:
        col = find_group_column(df.iloc[header_row - 1], df.iloc[header_row], group_word, sub_word)
        if col is not None:
            return two_columns(df, header_row + 1, district_col, col)
    return None


def read_yes_no_table(df, group_word, sub_word="overall"):
    """Layout 3 - three header rows (2019 practice tables):
    Percentage of plots / farmers -> Overall / SSF / LSF -> Yes / No
    Returns [district_raw, value, value_no]: the "Yes" column and the "No" column next to
    it, so that a "-" in the Yes column can be checked against the No column."""
    header_row, district_col = find_cell(df, "District")
    if header_row is None or header_row + 2 >= len(df):
        return None

    top = df.iloc[header_row].ffill()
    middle = df.iloc[header_row + 1].ffill()
    leaf = df.iloc[header_row + 2]
    for j in range(len(top) - 1):
        if (group_word in cell_text(top.iloc[j])
                and cell_text(middle.iloc[j]) == sub_word
                and cell_text(leaf.iloc[j]) == "yes"
                and cell_text(leaf.iloc[j + 1]) == "no"):
            data = df.iloc[header_row + 3:, [district_col, j, j + 1]].copy()
            data.columns = ["district_raw", "value", "value_no"]
            return data.dropna(subset=["district_raw"])
    return None


def read_wide_table(df, crop):
    """Layout 4 - 2018 yield: districts are COLUMNS and crops are ROWS."""
    header_row, first_col = find_cell(df, "Crop/District")
    if header_row is None:
        return None

    crop_rows = [i for i in range(header_row + 1, len(df))
                 if cell_text(df.iloc[i, first_col]) == crop.lower()]
    if not crop_rows:
        return None

    records = []
    for j in range(first_col + 1, df.shape[1]):
        district = df.iloc[header_row, j]
        if pd.notna(district) and "overall" not in cell_text(district):
            records.append({"district_raw": district, "value": df.iloc[crop_rows[0], j]})
    return pd.DataFrame(records)


# =============================================================================
# 6. CLEAN ONE EXTRACTED TABLE
# =============================================================================

LOG = []      # one row per table read, saved to sas_extraction_log.csv
REPAIRS = []  # one row per value filled from the Yes/No pair, saved to sas_value_repairs.csv


def add_log(year, season, variable, sheet, status, notes, rows=0):
    LOG.append({"year": year, "season": season, "variable": variable,
                "source_file": FILES[year][0], "source_sheet": sheet,
                "rows_extracted": rows, "status": status, "notes": notes})


def repair_from_no_column(raw, year, season, variable, sheet):
    """Rule for Yes/No tables (2019): a "-" or blank in the Yes column is not treated as
    missing when the No column is filled in, because Yes + No = 100.
        No = 100        -> Yes = 0           (nobody used the practice: a genuine zero)
        No = x (< 100)  -> Yes = 100 - x     (the Yes cell was left empty by mistake)
    If both cells are empty the value stays missing. Every change is logged."""
    value = raw["value"].copy()
    no = to_numeric(raw["value_no"])
    fixable = value.isna() & no.between(0, 100)
    for index in raw.index[fixable]:
        value[index] = round(100 - no[index], 2)
        REPAIRS.append({"year": year, "season": season, "variable": variable,
                        "district": raw.at[index, "district"], "source_file": FILES[year][0],
                        "source_sheet": sheet, "raw_yes_cell": raw.at[index, "raw_value"],
                        "raw_no_cell": raw.at[index, "value_no"], "repaired_value": value[index],
                        "rule": "genuine zero (No = 100)" if no[index] == 100 else "100 - No"})
    inconsistent = (value.notna() & no.notna() & ((value + no) - 100).abs().gt(1)).sum()
    return value, int(fixable.sum()), int(inconsistent)


def clean_table(raw, year, season, variable, sheet):
    """Keep only district rows, standardize names, convert values to numbers."""
    raw = raw.copy()
    raw["district_clean"] = raw["district_raw"].apply(clean_name)
    raw = raw[raw["district_clean"].apply(is_district)]
    raw["district"] = raw["district_clean"].apply(standardize_district)

    n_unmatched = raw["district"].isna().sum()
    raw = raw.dropna(subset=["district"])
    raw["raw_value"] = raw["value"]
    raw["value"] = to_numeric(raw["value"])

    n_repaired = n_inconsistent = 0
    if "value_no" in raw:
        raw["value"], n_repaired, n_inconsistent = repair_from_no_column(raw, year, season, variable, sheet)

    # invalid values (percentages outside 0-100, yields or areas <= 0) become missing
    valid = raw["value"].between(0, 100) if "pct" in variable else raw["value"] > 0
    n_invalid = int((raw["value"].notna() & ~valid).sum())
    raw.loc[~valid, "value"] = np.nan
    n_missing = raw["value"].isna().sum()

    # a district listed twice: identical rows are dropped; different values stop the run
    n_duplicates = raw.duplicated(subset=["district"]).sum()
    conflicts = raw.groupby("district")["value"].nunique(dropna=True).gt(1)
    assert not conflicts.any(), f"{year} {season} {variable}: conflicting duplicates {list(conflicts[conflicts].index)}"
    raw = raw.drop_duplicates(subset=["district"], keep="first")

    table = raw[["district", "value"]].rename(columns={"value": variable})
    table["year"] = year
    table["season"] = season

    add_log(year, season, variable, sheet, "OK" if len(table) else "FAILED",
            f"{len(table)} districts matched; {n_unmatched} raw rows unmatched; "
            f"{n_missing} missing values; {n_repaired} filled from Yes/No pair; "
            f"{n_inconsistent} with Yes + No not 100; {n_invalid} invalid set to missing; "
            f"{n_duplicates} duplicates dropped", len(table))
    return table[["district", "year", "season", variable]]


# =============================================================================
# 7. EXTRACT EACH VARIABLE FOR ALL YEARS
# =============================================================================

def extract_variable(tables, variable, reader):
    """Read every (year, season) table with `reader` and stack the results.
    `reader(df, season)` returns [district_raw, value] or None."""
    results = []
    for year, seasons in tables.items():
        for season, sheet_name in seasons.items():
            try:
                df, sheet = read_sheet(year, sheet_name)
                raw = reader(df, season)
                if raw is None or len(raw) == 0:
                    add_log(year, season, variable, sheet, "FAILED", "table layout not recognised")
                else:
                    results.append(clean_table(raw, year, season, variable, sheet))
            except Exception as error:
                add_log(year, season, variable, sheet_name, "ERROR", str(error))
    return pd.concat(results, ignore_index=True)


def extract_maize_yield():
    variable = "maize_yield_kg_ha"
    yield_2019_on = extract_variable(YIELD_TABLES, variable,
                                     lambda df, season: read_simple_table(df, "Maize"))
    yield_2018 = extract_variable(YIELD_TABLES_2018, variable,
                                  lambda df, season: read_wide_table(df, "Maize"))

    for year in [2015, 2016, 2017]:
        for season in ["A", "B"]:
            add_log(year, season, variable, "N/A", "NOT AVAILABLE",
                    "No district-level maize yield table: 2015-2016 report by stratum, "
                    "2017 by province (2017 Table 99 says 'by district' but its columns are provinces).")

    return pd.concat([yield_2019_on, yield_2018], ignore_index=True)


def extract_harvested_area():
    variable = "maize_harvested_area_ha"
    area_2019_on = extract_variable(HARVESTED_AREA_TABLES, variable,
                                    lambda df, season: read_simple_table(df, "Maize"))
    area_2018 = extract_variable(HARVESTED_AREA_TABLES_2018, variable,
                                 lambda df, season: read_wide_table(df, "Maize"))
    return pd.concat([area_2019_on, area_2018], ignore_index=True)


def read_2018_used(df, season):
    """2018 tables: 'Used' group with Season A / B / C columns below it."""
    return read_grouped_table(df, "used", f"season {season.lower()}")


def read_percent_overall(df, season):
    """2019+ tables: 'Percentage of farmers' group, 'Overall' column."""
    return read_grouped_table(df, "percentage of farmers", "overall")


def read_percent_plots(df, season):
    """2020+ tables: 'Percentage of plots in which ... was applied' group, 'Overall' column."""
    return read_grouped_table(df, "percentage of plots", "overall")


def yes_no(group_word):
    return lambda df, season: read_yes_no_table(df, group_word)


def extract_farming_practices():
    tables = []
    for kind, tables_2020_on, tables_2019, tables_2018 in [
        ("organic", ORGANIC_TABLES, ORGANIC_TABLES_2019, ORGANIC_TABLES_2018),
        ("inorganic", INORGANIC_TABLES, INORGANIC_TABLES_2019, INORGANIC_TABLES_2018),
    ]:
        farmers = f"{kind}_fertilizer_pct_farmers"
        plots = f"{kind}_fertilizer_pct_plots"
        tables.append(pd.concat([
            extract_variable(tables_2020_on, farmers, read_percent_overall),
            extract_variable(tables_2019, farmers, yes_no("percentage of farmers")),
        ], ignore_index=True))
        tables.append(pd.concat([
            extract_variable(tables_2020_on, plots, read_percent_plots),
            extract_variable(tables_2019, plots, yes_no("percentage of plots")),
            extract_variable(tables_2018, plots, read_2018_used),
        ], ignore_index=True))

    tables.append(pd.concat([
        extract_variable(IRRIGATION_TABLES, "irrigation_pct_farmers",
                         lambda df, season: read_grouped_table(df, "irrigation", "overall")),
        extract_variable(IRRIGATION_TABLES_2019, "irrigation_pct_farmers", yes_no("percentage of farmers")),
        extract_variable(IRRIGATION_TABLES_2018, "irrigation_pct_farmers", read_2018_used),
    ], ignore_index=True))
    # 2019 is the only year that publishes irrigation by plots; kept for the definition check
    tables.append(extract_variable(IRRIGATION_TABLES_2019, "irrigation_pct_plots", yes_no("percentage of plots")))

    keys = ["district", "year", "season"]
    practices = reduce(lambda left, right: pd.merge(left, right, on=keys, how="outer"), tables)
    return practices.sort_values(["year", "season", "district"]).reset_index(drop=True)


# =============================================================================
# 8. MERGE AND QUALITY CHECKS
# =============================================================================

def merge_all(maize_yield, practices, harvested_area):
    keys = ["district", "year", "season"]
    data = pd.merge(maize_yield, harvested_area, on=keys, how="outer")
    data = pd.merge(data, practices, on=keys, how="outer")
    data = data.sort_values(["year", "season", "district"]).reset_index(drop=True)

    assert not data.duplicated(subset=keys).any(), "Duplicate district-year-season rows found"
    assert (data["season"] != "C").all(), "Season C rows found"
    return data


def quality_report(data):
    """Summary of maize yield and missing values for each year and season."""
    rows = []
    for (year, season), group in data.groupby(["year", "season"]):
        maize = group["maize_yield_kg_ha"]
        rows.append({
            "year": year,
            "season": season,
            "n_observations": len(group),
            "maize_yield_missing": maize.isna().sum(),
            "maize_yield_min": maize.min(),
            "maize_yield_max": maize.max(),
            "maize_yield_mean": round(maize.mean(), 1),
            "maize_yield_median": round(maize.median(), 1),
            "harvested_area_missing": group["maize_harvested_area_ha"].isna().sum(),
            "organic_fert_plots_missing": group["organic_fertilizer_pct_plots"].isna().sum(),
            "inorganic_fert_plots_missing": group["inorganic_fertilizer_pct_plots"].isna().sum(),
            "organic_fert_farmers_missing": group["organic_fertilizer_pct_farmers"].isna().sum(),
            "inorganic_fert_farmers_missing": group["inorganic_fertilizer_pct_farmers"].isna().sum(),
            "irrigation_missing": group["irrigation_pct_farmers"].isna().sum(),
            "irrigation_zero": (group["irrigation_pct_farmers"] == 0).sum(),
            "zero_or_negative_yield": (maize <= 0).sum(),
        })
    return pd.DataFrame(rows)


# =============================================================================
# 9. SAVE RESULTS
# =============================================================================

def save_outputs(maize_yield, practices, harvested_area, data, quality):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    name_mapping = (pd.DataFrame(NAME_PAIRS, columns=["raw_district_name", "standardized_district_name"])
                    .drop_duplicates()
                    .sort_values("raw_district_name")
                    .reset_index(drop=True))

    outputs = {
        "maize_yield_clean.csv": maize_yield,
        "farming_practices_clean.csv": practices,
        "maize_harvested_area_clean.csv": harvested_area,
        "rwanda_sas_agricultural_clean.csv": data,
        "sas_extraction_log.csv": pd.DataFrame(LOG),
        "sas_value_repairs.csv": pd.DataFrame(REPAIRS),
        "district_name_mapping.csv": name_mapping,
        "sas_data_quality_report.csv": quality,
    }
    for file_name, table in outputs.items():
        table.to_csv(OUTPUT_DIR / file_name, index=False)
        print(f"Saved {file_name} ({len(table)} rows)")


# =============================================================================
# 10. RUN THE WHOLE PIPELINE
# =============================================================================

def main():
    for year, (file_name, _) in FILES.items():
        assert (RAW_DIR / file_name).exists(), f"Missing file for {year}: {file_name}"

    maize_yield = extract_maize_yield()
    practices = extract_farming_practices()
    harvested_area = extract_harvested_area()
    data = merge_all(maize_yield, practices, harvested_area)
    quality = quality_report(data)
    save_outputs(maize_yield, practices, harvested_area, data, quality)

    print("\nFinal dataset:", data.shape)
    print("Years:", sorted(data["year"].unique().tolist()))
    print("Districts:", data["district"].nunique())
    print("\nMissing values per column:\n", data.isna().sum())
    return data


if __name__ == "__main__":
    main()
