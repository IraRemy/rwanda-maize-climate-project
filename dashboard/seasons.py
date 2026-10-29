"""
Rwanda's agricultural calendar, as used by the NISR Seasonal Agricultural Survey.

Season A of agricultural year Y runs September (Y-1) to February Y, Season B runs March
to June Y, and Season C (July-August, mainly marshlands) is not in the dataset.
"""

from datetime import date

# Months of each season and what farmers are doing then (planting, growing, harvest).
STAGES = {
    "A": {9: "planting", 10: "planting", 11: "growing", 12: "growing", 1: "harvest", 2: "harvest"},
    "B": {3: "planting", 4: "growing", 5: "growing", 6: "harvest"},
    "C": {7: "marshland", 8: "marshland"},
}


def season_on(day=None):
    """(season, agricultural year, stage) for a date; today by default."""
    day = day or date.today()
    for season, months in STAGES.items():
        if day.month in months:
            year = day.year + 1 if season == "A" and day.month >= 9 else day.year
            return season, year, months[day.month]
    raise ValueError(day)
