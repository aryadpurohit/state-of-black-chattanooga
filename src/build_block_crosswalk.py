
import geopandas as gpd
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. SET UP FILE PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

BLOCK_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
    / "hamilton_2010_block_boundaries.geojson"
)

# Use 2020 tract boundaries for the 2010-to-2020 crosswalk.
TRACT_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
    / "hamilton_2020_tract_boundaries.geojson"
)

OUTPUT_DIR = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "block_to_tract_crosswalk_2010_2020.csv"


# --------------------------------------------------
# 2. LOAD THE BOUNDARIES
# --------------------------------------------------

print("Loading 2010 block boundaries...")
blocks = gpd.read_file(BLOCK_FILE)

print("Loading 2020 tract boundaries...")
tracts = gpd.read_file(TRACT_FILE)

print("2010 blocks:", len(blocks))
print("2020 tracts:", len(tracts))


# --------------------------------------------------
# 3. PREPARE GEOGRAPHIC IDENTIFIERS
# --------------------------------------------------

blocks["GEOID10"] = blocks["GEOID10"].astype(str).str.zfill(15)
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)

blocks = blocks[["GEOID10", "geometry"]].copy()
tracts = tracts[["GEOID", "geometry"]].copy()

blocks = blocks.rename(columns={"GEOID10": "GEOID_2010"})
tracts = tracts.rename(columns={"GEOID": "GEOID_2020"})


# --------------------------------------------------
# 4. PROJECT BOUNDARIES FOR AREA CALCULATIONS
# --------------------------------------------------

print("\nProjecting boundaries for area calculations...")

blocks = blocks.to_crs(epsg=26916)
tracts = tracts.to_crs(epsg=26916)


# --------------------------------------------------
# 5. CALCULATE ORIGINAL BLOCK AREAS
# --------------------------------------------------

print("Calculating original block areas...")

blocks["BLOCK_AREA"] = blocks.geometry.area

blocks = blocks[
    blocks["BLOCK_AREA"] > 0
].copy()


# --------------------------------------------------
# 6. INTERSECT BLOCKS WITH 2020 TRACTS
# --------------------------------------------------

print("\nIntersecting 2010 blocks with 2020 tracts...")

crosswalk = gpd.overlay(
    blocks,
    tracts,
    how="intersection",
    keep_geom_type=True
)

print("Intersection records:", len(crosswalk))


# --------------------------------------------------
# 7. CALCULATE LAND-AREA ALLOCATION WEIGHTS
# --------------------------------------------------

print("\nCalculating allocation weights...")

crosswalk["INTERSECTION_AREA"] = crosswalk.geometry.area

crosswalk = crosswalk[
    crosswalk["INTERSECTION_AREA"] > 0
].copy()

crosswalk["ALLOCATION_WEIGHT"] = (
    crosswalk["INTERSECTION_AREA"] /
    crosswalk["BLOCK_AREA"]
)


# --------------------------------------------------
# 8. VALIDATE THE CROSSWALK
# --------------------------------------------------

print("\nValidating allocation weights...")

weight_totals = (
    crosswalk.groupby("GEOID_2010")["ALLOCATION_WEIGHT"]
    .sum()
)

print("Unique 2010 blocks:", crosswalk["GEOID_2010"].nunique())

print(
    "Blocks with weights close to 1:",
    ((weight_totals - 1).abs() < 0.0001).sum()
)

print(
    "Blocks with weights below 1:",
    (weight_totals < 0.9999).sum()
)

print(
    "Blocks with weights above 1:",
    (weight_totals > 1.0001).sum()
)

print("\nWeight total summary:")
print(weight_totals.describe())


# --------------------------------------------------
# 9. SAVE THE CROSSWALK
# --------------------------------------------------

crosswalk_output = crosswalk[
    [
        "GEOID_2010",
        "GEOID_2020",
        "BLOCK_AREA",
        "INTERSECTION_AREA",
        "ALLOCATION_WEIGHT"
    ]
].copy()

crosswalk_output.to_csv(OUTPUT_FILE, index=False)

print("\nCrosswalk created successfully!")

print("Number of crosswalk records:", len(crosswalk_output))

print(
    "Unique 2010 blocks:",
    crosswalk_output["GEOID_2010"].nunique()
)

print(
    "Unique 2020 tracts:",
    crosswalk_output["GEOID_2020"].nunique()
)

print("Saved to:", OUTPUT_FILE)

print("\nPreview:")
print(crosswalk_output.head().to_string(index=False))
