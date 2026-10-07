"""
Optional Stage (before Stage 1): Extract daily district climate from the gridded sources.

This script documents, as code, how the raw climate files in data/raw/climate/ are made:
the daily CHIRPS rainfall and ERA5-Land temperature grids are averaged over each of the
30 district polygons in data/raw/boundaries/gadm41_RWA_2.json, using Google Earth Engine.

    CHIRPS daily      UCSB-CHG/CHIRPS/DAILY          band precipitation       -> rain_mm
    ERA5-Land daily   ECMWF/ERA5_LAND/DAILY_AGGR     temperature_2m_max/min   -> tmax_c, tmin_c

Output: one CSV per source and 5-year period (chirps_2011_2015.csv, era5land_2011_2015.csv,
...) with one row per district and day, exported to Google Drive. Download them into
data/raw/climate/ and record them with: python -m src.data.raw_manifest --write

Note: ERA5-Land temperatures are exported in Kelvin, under the column names tmax_c and
tmin_c. This matches the files the results were produced from; Stage 2
(src/data/climate_cleaning.py) converts them to degrees Celsius.

This stage is NOT run by main.py, because it needs a (free) Google Earth Engine account
and takes 30-60 minutes on Google's servers. The pipeline starts from the exported files,
whose checksums are recorded in data/raw_manifest.csv.

Requirements: pip install earthengine-api, then once: earthengine authenticate

Run from the project root:
    python -m src.data.climate_extraction --project YOUR-GEE-PROJECT
    python -m src.data.climate_extraction --compare PATH/TO/DOWNLOADED/FILES
"""

import argparse
import json
from pathlib import Path

import pandas as pd


# =============================================================================
# 1. SETTINGS
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BOUNDARY_FILE = PROJECT_ROOT / "data" / "raw" / "boundaries" / "gadm41_RWA_2.json"
RAW_CLIMATE_DIR = PROJECT_ROOT / "data" / "raw" / "climate"

PERIODS = [(2011, 2015), (2016, 2020), (2021, 2025)]

# Averaging scale in metres. The native grids are coarse (CHIRPS ~5.5 km, ERA5-Land ~11 km),
# and some districts (e.g. Nyarugenge, Kicukiro) are smaller than one ERA5-Land cell. A fine
# scale makes the district mean an area-weighted average of the grid cells it overlaps,
# instead of depending on whether a cell centre happens to fall inside the district.
SCALE_M = 1000

SOURCES = {
    "chirps": {
        "collection": "UCSB-CHG/CHIRPS/DAILY",
        "bands": ["precipitation"],
        "names": ["rain_mm"],
    },
    "era5land": {
        "collection": "ECMWF/ERA5_LAND/DAILY_AGGR",
        "bands": ["temperature_2m_max", "temperature_2m_min"],
        "names": ["tmax_c", "tmin_c"],            # values stay in Kelvin, see note above
    },
}


# =============================================================================
# 2. BUILD THE EARTH ENGINE REQUESTS
# =============================================================================

def district_collection(ee):
    """The 30 GADM district polygons as an Earth Engine FeatureCollection."""
    geojson = json.loads(BOUNDARY_FILE.read_text(encoding="utf-8"))
    features = [
        ee.Feature(ee.Geometry(feature["geometry"], None, False),
                   {"district": feature["properties"]["NAME_2"]})
        for feature in geojson["features"]
    ]
    assert len(features) == 30, f"Expected 30 districts, found {len(features)}"
    return ee.FeatureCollection(features)


def daily_district_means(ee, source, start_year, end_year, districts):
    """One feature per district and day with the district mean of each band."""
    settings = SOURCES[source]
    images = (ee.ImageCollection(settings["collection"])
              .filterDate(f"{start_year}-01-01", f"{end_year + 1}-01-01")
              .select(settings["bands"], settings["names"]))

    reducer = ee.Reducer.mean()
    if len(settings["names"]) == 1:               # one band: name the output column
        reducer = reducer.setOutputs(settings["names"])

    def one_day(image):
        date = image.date().format("YYYY-MM-dd")
        stats = image.reduceRegions(collection=districts, reducer=reducer, scale=SCALE_M)
        return stats.map(lambda feature: feature.set("date", date))

    return images.map(one_day).flatten()


def start_exports(project, drive_folder):
    import ee                                     # only needed for this optional stage

    ee.Initialize(project=project)
    districts = district_collection(ee)

    for source, settings in SOURCES.items():
        for start_year, end_year in PERIODS:
            name = f"{source}_{start_year}_{end_year}"
            table = daily_district_means(ee, source, start_year, end_year, districts)
            task = ee.batch.Export.table.toDrive(
                collection=table,
                description=name,
                folder=drive_folder,
                fileNamePrefix=name,
                fileFormat="CSV",
                selectors=["district", "date"] + settings["names"],
            )
            task.start()
            print(f"Started export {name} -> Google Drive folder '{drive_folder}'")

    print("\nFollow progress at https://code.earthengine.google.com/tasks")
    print("When finished, download the 6 CSV files into data/raw/climate/.")


# =============================================================================
# 3. COMPARE A NEW EXTRACTION WITH THE FILES THE RESULTS CAME FROM
# =============================================================================

def compare_with_raw(new_dir):
    """Print how far freshly exported files are from the ones in data/raw/climate/."""
    new_dir = Path(new_dir)
    keys = ["district", "date"]
    for source, settings in SOURCES.items():
        for start_year, end_year in PERIODS:
            name = f"{source}_{start_year}_{end_year}.csv"
            if not (new_dir / name).exists():
                print(f"{name}: not found in {new_dir}")
                continue
            old = pd.read_csv(RAW_CLIMATE_DIR / name)
            new = pd.read_csv(new_dir / name)
            both = old.merge(new, on=keys, how="outer", suffixes=("_old", "_new"),
                             indicator=True)
            only_old = (both["_merge"] == "left_only").sum()
            only_new = (both["_merge"] == "right_only").sum()
            print(f"{name}: {len(old)} rows before, {len(new)} now, "
                  f"{only_old} only before, {only_new} only now")
            for column in settings["names"]:
                difference = (both[f"{column}_new"] - both[f"{column}_old"]).abs()
                print(f"    {column}: mean absolute difference {difference.mean():.4f}, "
                      f"largest {difference.max():.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract daily district climate with Google Earth Engine")
    parser.add_argument("--project", help="Google Cloud project registered for Earth Engine")
    parser.add_argument("--drive-folder", default="rwanda_maize_climate",
                        help="Google Drive folder for the exports")
    parser.add_argument("--compare", metavar="DIR",
                        help="compare downloaded exports in DIR with data/raw/climate/")
    args = parser.parse_args()

    if args.compare:
        compare_with_raw(args.compare)
    elif args.project:
        start_exports(args.project, args.drive_folder)
    else:
        parser.error("give --project to start the exports, or --compare DIR to check them")
