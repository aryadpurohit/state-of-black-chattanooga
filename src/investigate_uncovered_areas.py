
import geopandas as gpd
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

BLOCK_FILE = (
    PROJECT_DIR / "data/processed/acs_2019/"
    "hamilton_2010_block_boundaries.geojson"
)

TRACT_FILE = (
    PROJECT_DIR / "data/processed/acs_2019/"
    "hamilton_2020_tract_boundaries.geojson"
)

CROSSWALK_FILE = (
    PROJECT_DIR / "data/processed/acs_2019/"
    "block_to_tract_crosswalk_2010_2020.csv"
)

OUTPUT_DIR = PROJECT_DIR / "data/processed/acs_2019"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading geographic boundaries...")

blocks = gpd.read_file(BLOCK_FILE).to_crs(epsg=26916)
tracts = gpd.read_file(TRACT_FILE).to_crs(epsg=26916)

crosswalk = pd.read_csv(
    CROSSWALK_FILE,
    dtype={"GEOID_2010": str, "GEOID_2020": str}
)

# Calculate allocation totals
weights = (
    crosswalk.groupby("GEOID_2010")
    .agg(
        ALLOCATION_WEIGHT=("ALLOCATION_WEIGHT", "sum"),
        INTERSECTION_AREA=("INTERSECTION_AREA", "sum")
    )
    .reset_index()
)

# Identify incomplete blocks
incomplete = weights[
    weights["ALLOCATION_WEIGHT"] < 0.9999
].copy()

blocks["GEOID10"] = (
    blocks["GEOID10"].astype(str).str.zfill(15)
)

# Keep incomplete block geometries
incomplete_blocks = blocks.merge(
    incomplete,
    left_on="GEOID10",
    right_on="GEOID_2010",
    how="inner"
)

# Union all 2020 tract boundaries
print("Creating 2020 tract coverage area...")

tract_coverage = tracts.geometry.union_all()

# Find portions of blocks outside 2020 tract coverage
print("Calculating uncovered areas...")

incomplete_blocks["UNCOVERED_GEOMETRY"] = (
    incomplete_blocks.geometry.apply(
        lambda geom: geom.difference(tract_coverage)
    )
)

incomplete_blocks["UNCOVERED_AREA"] = (
    incomplete_blocks["UNCOVERED_GEOMETRY"].area
)

# Save uncovered geometries
uncovered = incomplete_blocks[
    ["GEOID10", "ALLOCATION_WEIGHT",
     "UNCOVERED_AREA", "UNCOVERED_GEOMETRY"]
].copy()

uncovered = uncovered.set_geometry("UNCOVERED_GEOMETRY")
uncovered = uncovered.rename_geometry("geometry")

uncovered = uncovered[
    uncovered.geometry.notna() &
    ~uncovered.geometry.is_empty
]

uncovered.to_file(
    OUTPUT_DIR / "uncovered_block_areas.geojson",
    driver="GeoJSON"
)

# Save a diagnostic table
report = incomplete_blocks[
    [
        "GEOID10",
        "ALLOCATION_WEIGHT",
        "INTERSECTION_AREA",
        "UNCOVERED_AREA"
    ]
].copy()

report.to_csv(
    OUTPUT_DIR / "uncovered_block_report.csv",
    index=False
)

print("\nUNCOVERED AREA INVESTIGATION COMPLETE")
print("Incomplete blocks:", len(incomplete_blocks))
print("Saved uncovered geometries to:")
print(OUTPUT_DIR / "uncovered_block_areas.geojson")

print("\nLargest uncovered areas:")
print(
    report.sort_values(
        "UNCOVERED_AREA",
        ascending=False
    ).head(15).to_string(index=False)
)
