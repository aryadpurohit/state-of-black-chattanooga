
import geopandas as gpd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

UNCOVERED_FILE = (
    PROJECT_DIR / "data/processed/acs_2019/"
    "uncovered_block_areas.geojson"
)

COUNTY_FILE = (
    PROJECT_DIR / "data/raw/census_boundaries/"
    "counties_2020/tl_2020_47_county.shp"
)

OUTPUT_FILE = (
    PROJECT_DIR / "data/processed/acs_2019/"
    "uncovered_area_county_check.csv"
)

print("Loading uncovered areas...")
uncovered = gpd.read_file(UNCOVERED_FILE)

print("Loading 2020 county boundaries...")
counties = gpd.read_file(COUNTY_FILE)

# Select Hamilton County (FIPS 065)
hamilton = counties[
    counties["GEOID"] == "47065"
].copy()

if hamilton.empty:
    raise ValueError("Hamilton County was not found.")

# Project both datasets into the same coordinate system
uncovered = uncovered.to_crs(epsg=26916)
hamilton = hamilton.to_crs(epsg=26916)

# Create one Hamilton County geometry
county_geometry = hamilton.geometry.union_all()

results = []

for _, row in uncovered.iterrows():

    geometry = row.geometry

    inside = geometry.intersection(county_geometry)
    outside = geometry.difference(county_geometry)

    total_area = geometry.area

    inside_area = inside.area
    outside_area = outside.area

    results.append({
        "GEOID_2010": row["GEOID10"],
        "Uncovered Area": total_area,
        "Inside Hamilton County": inside_area,
        "Outside Hamilton County": outside_area,
        "Inside Percentage": (
            inside_area / total_area * 100
            if total_area > 0 else 0
        ),
        "Outside Percentage": (
            outside_area / total_area * 100
            if total_area > 0 else 0
        )
    })

import pandas as pd

report = pd.DataFrame(results)

report.to_csv(OUTPUT_FILE, index=False)

print("\nCOUNTY BOUNDARY INVESTIGATION COMPLETE")

print("Number of blocks:", len(report))

print("\nTotal uncovered area inside Hamilton County:")
print(report["Inside Hamilton County"].sum())

print("\nTotal uncovered area outside Hamilton County:")
print(report["Outside Hamilton County"].sum())

print("\nBlock-level results:")
print(
    report.sort_values(
        "Outside Percentage",
        ascending=False
    ).to_string(index=False)
)

print("\nSaved report to:", OUTPUT_FILE)
