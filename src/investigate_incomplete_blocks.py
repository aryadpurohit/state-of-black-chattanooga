
import pandas as pd
import geopandas as gpd
from pathlib import Path

# --------------------------------------------------
# 1. SET UP FILE PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data" / "processed" / "acs_2019"

BLOCK_FILE = (
    PROJECT_DIR
    / "data" / "raw" / "census_boundaries"
    / "tennessee_block_boundaries"
    / "tl_2010_47_tabblock10.shp"
)

TRACT_FILE = DATA_DIR / "hamilton_2020_tract_boundaries.geojson"

INCOMPLETE_FILE = DATA_DIR / "incomplete_block_details.csv"
MISSING_FILE = DATA_DIR / "missing_block_details.csv"
CROSSWALK_FILE = DATA_DIR / "block_to_tract_crosswalk_2010_2020.csv"


# --------------------------------------------------
# 2. LOAD DIAGNOSTIC DATA
# --------------------------------------------------

print("Loading diagnostic files...")

incomplete = pd.read_csv(INCOMPLETE_FILE, dtype={"GEOID_2010": str})
missing = pd.read_csv(MISSING_FILE, dtype={"GEOID10": str})
crosswalk = pd.read_csv(CROSSWALK_FILE, dtype=str)

incomplete["ALLOCATION_WEIGHT"] = pd.to_numeric(
    incomplete["ALLOCATION_WEIGHT"], errors="coerce"
)

incomplete["ALAND10"] = pd.to_numeric(
    incomplete["ALAND10"], errors="coerce"
)

incomplete["AWATER10"] = pd.to_numeric(
    incomplete["AWATER10"], errors="coerce"
)


# --------------------------------------------------
# 3. ANALYZE INCOMPLETE ALLOCATION WEIGHTS
# --------------------------------------------------

print("\n" + "=" * 65)
print("INCOMPLETE BLOCK SUMMARY")
print("=" * 65)

incomplete["UNALLOCATED_SHARE"] = (
    1 - incomplete["ALLOCATION_WEIGHT"]
)

incomplete["UNALLOCATED_LAND_AREA"] = (
    incomplete["ALAND10"] *
    incomplete["UNALLOCATED_SHARE"]
)

print("Incomplete blocks:", len(incomplete))

print(
    "Blocks with zero water area:",
    (incomplete["AWATER10"] == 0).sum()
)

print(
    "Blocks with water area:",
    (incomplete["AWATER10"] > 0).sum()
)

print(
    "Total estimated unallocated land area:",
    round(incomplete["UNALLOCATED_LAND_AREA"].sum(), 2)
)

print("\nAllocation weight summary:")
print(incomplete["ALLOCATION_WEIGHT"].describe())

print("\n15 blocks with the largest allocation gaps:")

print(
    incomplete.sort_values("ALLOCATION_WEIGHT")[
        [
            "GEOID_2010",
            "ALLOCATION_WEIGHT",
            "ALAND10",
            "AWATER10",
            "UNALLOCATED_LAND_AREA"
        ]
    ].head(15).to_string(index=False)
)


# --------------------------------------------------
# 4. LOAD CENSUS BLOCK AND TRACT GEOMETRIES
# --------------------------------------------------

print("\n" + "=" * 65)
print("CHECKING MISSING BLOCK GEOMETRIES")
print("=" * 65)

blocks = gpd.read_file(BLOCK_FILE)
tracts = gpd.read_file(TRACT_FILE)

blocks["GEOID10"] = blocks["GEOID10"].astype(str)
tracts["GEOID"] = tracts["GEOID"].astype(str)

blocks = blocks.to_crs("EPSG:5070")
tracts = tracts.to_crs("EPSG:5070")

tract_union = tracts.geometry.union_all()


# --------------------------------------------------
# 5. CHECK EACH MISSING BLOCK
# --------------------------------------------------

results = []

for _, row in missing.iterrows():

    geoid = row["GEOID10"]

    selected = blocks[blocks["GEOID10"] == geoid]

    if selected.empty:
        print("\nBlock not found in original shapefile:", geoid)
        continue

    block = selected.iloc[0].geometry

    block_area = block.area

    intersection = block.intersection(tract_union)

    intersection_area = intersection.area

    coverage = (
        intersection_area / block_area * 100
        if block_area > 0 else None
    )

    overlapping_tracts = tracts[
        tracts.geometry.intersects(block)
    ]

    print("\nBlock GEOID:", geoid)
    print("Original block area:", round(block_area, 2))
    print("Intersection area:", round(intersection_area, 2))
    print("Percent covered by 2020 tracts:", round(coverage, 4))

    print(
        "Overlapping 2020 tracts:",
        overlapping_tracts["GEOID"].tolist()
    )

    results.append({
        "GEOID10": geoid,
        "BLOCK_AREA": block_area,
        "INTERSECTION_AREA": intersection_area,
        "PERCENT_COVERED": coverage
    })


# --------------------------------------------------
# 6. FINAL RESULTS
# --------------------------------------------------

print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)

if results:
    results_df = pd.DataFrame(results)

    print(results_df.to_string(index=False))

    output_file = DATA_DIR / "missing_block_overlap_analysis.csv"

    results_df.to_csv(output_file, index=False)

    print("\nSaved results to:", output_file)
