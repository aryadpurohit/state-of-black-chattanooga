
from pathlib import Path
import pandas as pd
import geopandas as gpd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

CROSSWALK_FILE = (
    PROJECT_DIR / "data/processed/acs_2019"
    / "block_to_tract_crosswalk_2010_2020.csv"
)

POPULATION_FILE = (
    PROJECT_DIR / "data/raw/acs_2010"
    / "hamilton_2010_block_population.csv"
)

BOUNDARY_FILE = (
    PROJECT_DIR / "data/processed/acs_2019"
    / "hamilton_2020_tract_boundaries.geojson"
)

OUTPUT_FOLDER = PROJECT_DIR / "data/processed/acs_2019"

OUTPUT_FILE = (
    OUTPUT_FOLDER / "low_population_tract_investigation.csv"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

TARGET_TRACTS = ["47065980100", "47065980200"]


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading crosswalk...")
crosswalk = pd.read_csv(
    CROSSWALK_FILE,
    dtype={"GEOID_2010": str, "GEOID_2020": str}
)

print("Loading 2010 block population...")
population = pd.read_csv(
    POPULATION_FILE,
    dtype={"GEOID": str}
)

print("Loading 2020 tract boundaries...")
boundaries = gpd.read_file(BOUNDARY_FILE)

boundaries["GEOID"] = boundaries["GEOID"].astype(str)


# --------------------------------------------------
# 3. IDENTIFY BLOCKS ASSIGNED TO TARGET TRACTS
# --------------------------------------------------

print("\nIDENTIFYING 2010 BLOCKS")
print("=" * 65)

target_crosswalk = crosswalk[
    crosswalk["GEOID_2020"].isin(TARGET_TRACTS)
].copy()

details = target_crosswalk.merge(
    population,
    left_on="GEOID_2010",
    right_on="GEOID",
    how="left",
    validate="many_to_one"
)

details["Allocated Total Population"] = (
    details["Total Population"] * details["ALLOCATION_WEIGHT"]
)

details["Allocated White Population"] = (
    details["White Population"] * details["ALLOCATION_WEIGHT"]
)

details["Allocated Black Population"] = (
    details["Black Population"] * details["ALLOCATION_WEIGHT"]
)


# --------------------------------------------------
# 4. DISPLAY BLOCK-LEVEL DETAILS
# --------------------------------------------------

for tract in TARGET_TRACTS:

    print("\n2020 CENSUS TRACT:", tract)
    print("-" * 65)

    tract_blocks = details[
        details["GEOID_2020"] == tract
    ].copy()

    if tract_blocks.empty:
        print("No intersecting 2010 blocks found.")
        continue

    print("Number of intersecting 2010 blocks:", len(tract_blocks))

    print("\nPopulation allocation summary:")

    print(
        tract_blocks[
            [
                "Total Population",
                "White Population",
                "Black Population",
                "Allocated Total Population",
                "Allocated White Population",
                "Allocated Black Population"
            ]
        ].sum().to_string()
    )

    print("\nIndividual 2010 blocks:")

    print(
        tract_blocks[
            [
                "GEOID_2010",
                "BLOCK_AREA",
                "INTERSECTION_AREA",
                "ALLOCATION_WEIGHT",
                "Total Population",
                "White Population",
                "Black Population",
                "Allocated Total Population"
            ]
        ].to_string(index=False)
    )


# --------------------------------------------------
# 5. CHECK 2020 TRACT GEOGRAPHIC INFORMATION
# --------------------------------------------------

print("\n2020 TRACT GEOGRAPHIC INFORMATION")
print("=" * 65)

tract_details = boundaries[
    boundaries["GEOID"].isin(TARGET_TRACTS)
].copy()

if not tract_details.empty:
    print(
        tract_details[
            ["GEOID", "NAME", "ALAND", "AWATER"]
        ].to_string(index=False)
    )
else:
    print("Target tracts were not found in boundary file.")


# --------------------------------------------------
# 6. SAVE INVESTIGATION RESULTS
# --------------------------------------------------

details.to_csv(OUTPUT_FILE, index=False)

print("\nINVESTIGATION COMPLETED")
print("Saved results to:", OUTPUT_FILE)
