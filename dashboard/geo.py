"""
District geography for the dashboard: boundaries, centroids and neighbours.

The GADM 4.1 boundaries are read from data/raw/boundaries/ (not in the repository; see
README, "Data sources"). Without them the maps fall back to one dot per district at the
centroids below, so the dashboard still works on a machine that only has outputs/.
"""

import json

import streamlit as st

from dashboard.data import PROJECT_ROOT

BOUNDARY_FILE = PROJECT_ROOT / "data" / "raw" / "boundaries" / "gadm41_RWA_2.json"

# (latitude, longitude) of each district polygon, computed once from the GADM file.
CENTROIDS = {
    "Bugesera": (-2.240, 30.150), "Burera": (-1.466, 29.826), "Gakenke": (-1.698, 29.784),
    "Gasabo": (-1.891, 30.142), "Gatsibo": (-1.619, 30.445), "Gicumbi": (-1.622, 30.114),
    "Gisagara": (-2.617, 29.844), "Huye": (-2.525, 29.709), "Kamonyi": (-2.010, 29.902),
    "Karongi": (-2.141, 29.394), "Kayonza": (-1.845, 30.642), "Kicukiro": (-2.009, 30.144),
    "Kirehe": (-2.234, 30.710), "Muhanga": (-1.955, 29.723), "Musanze": (-1.500, 29.609),
    "Ngoma": (-2.183, 30.457), "Ngororero": (-1.878, 29.569), "Nyabihu": (-1.647, 29.511),
    "Nyagatare": (-1.339, 30.383), "Nyamagabe": (-2.411, 29.470), "Nyamasheke": (-2.354, 29.156),
    "Nyanza": (-2.336, 29.793), "Nyarugenge": (-1.992, 30.029), "Nyaruguru": (-2.694, 29.517),
    "Rubavu": (-1.668, 29.330), "Ruhango": (-2.194, 29.772), "Rulindo": (-1.739, 29.987),
    "Rusizi": (-2.559, 29.079), "Rutsiro": (-1.909, 29.325), "Rwamagana": (-1.975, 30.355),
}

# Districts that share a border, computed once from the GADM file (shared polygon vertices).
NEIGHBOURS = {
    "Bugesera": ["Kamonyi", "Kicukiro", "Ngoma", "Nyanza", "Nyarugenge", "Ruhango", "Rwamagana"],
    "Burera": ["Gakenke", "Gicumbi", "Musanze", "Rulindo"],
    "Gakenke": ["Burera", "Kamonyi", "Muhanga", "Musanze", "Ngororero", "Nyabihu", "Rulindo"],
    "Gasabo": ["Gicumbi", "Kicukiro", "Nyarugenge", "Rulindo", "Rwamagana"],
    "Gatsibo": ["Gicumbi", "Kayonza", "Nyagatare", "Rwamagana"],
    "Gicumbi": ["Burera", "Gasabo", "Gatsibo", "Nyagatare", "Rulindo", "Rwamagana"],
    "Gisagara": ["Huye", "Nyanza", "Nyaruguru"],
    "Huye": ["Gisagara", "Nyamagabe", "Nyanza", "Nyaruguru"],
    "Kamonyi": ["Bugesera", "Gakenke", "Muhanga", "Nyarugenge", "Ruhango", "Rulindo"],
    "Karongi": ["Muhanga", "Ngororero", "Nyamagabe", "Nyamasheke", "Ruhango", "Rutsiro"],
    "Kayonza": ["Gatsibo", "Kirehe", "Ngoma", "Rwamagana"],
    "Kicukiro": ["Bugesera", "Gasabo", "Nyarugenge", "Rwamagana"],
    "Kirehe": ["Kayonza", "Ngoma"],
    "Muhanga": ["Gakenke", "Kamonyi", "Karongi", "Ngororero", "Ruhango"],
    "Musanze": ["Burera", "Gakenke", "Nyabihu"],
    "Ngoma": ["Bugesera", "Kayonza", "Kirehe", "Rwamagana"],
    "Ngororero": ["Gakenke", "Karongi", "Muhanga", "Nyabihu", "Rutsiro"],
    "Nyabihu": ["Gakenke", "Musanze", "Ngororero", "Rubavu", "Rutsiro"],
    "Nyagatare": ["Gatsibo", "Gicumbi"],
    "Nyamagabe": ["Huye", "Karongi", "Nyamasheke", "Nyanza", "Nyaruguru", "Ruhango", "Rusizi"],
    "Nyamasheke": ["Karongi", "Nyamagabe", "Rusizi"],
    "Nyanza": ["Bugesera", "Gisagara", "Huye", "Nyamagabe", "Ruhango"],
    "Nyarugenge": ["Bugesera", "Gasabo", "Kamonyi", "Kicukiro", "Rulindo"],
    "Nyaruguru": ["Gisagara", "Huye", "Nyamagabe", "Rusizi"],
    "Rubavu": ["Nyabihu", "Rutsiro"],
    "Ruhango": ["Bugesera", "Kamonyi", "Karongi", "Muhanga", "Nyamagabe", "Nyanza"],
    "Rulindo": ["Burera", "Gakenke", "Gasabo", "Gicumbi", "Kamonyi", "Nyarugenge"],
    "Rusizi": ["Nyamagabe", "Nyamasheke", "Nyaruguru"],
    "Rutsiro": ["Karongi", "Ngororero", "Nyabihu", "Rubavu"],
    "Rwamagana": ["Bugesera", "Gasabo", "Gatsibo", "Gicumbi", "Kayonza", "Kicukiro", "Ngoma"],
}


@st.cache_data(show_spinner=False)
def boundaries():
    """The district polygons as GeoJSON (coordinates rounded to keep the page light on a
    phone connection), or None if the boundary file is not available."""
    if not BOUNDARY_FILE.exists():
        return None
    geojson = json.loads(BOUNDARY_FILE.read_text(encoding="utf-8"))

    def round_coords(value):
        if isinstance(value, (int, float)):
            return round(value, 3)
        return [round_coords(v) for v in value]

    for feature in geojson["features"]:
        feature["geometry"]["coordinates"] = round_coords(feature["geometry"]["coordinates"])
        feature["properties"] = {"district": feature["properties"]["NAME_2"]}
    return geojson
