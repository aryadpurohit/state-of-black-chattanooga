
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

RELATIONSHIP_FILE = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "census_boundaries"
    / "tab2010_tab2020_st47_tn.txt"
)

OUTPUT_FOLDER = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD 2010-2020 CENSUS RELATIONSHIP FILE
# --------------------------------------------------

print("Loading census relationship file...")

crosswalk = pd.read_csv(
    RELATIONSHIP_FILE,
    sep="|",
    dtype=str
)

crosswalk.columns = crosswalk.columns.str.strip()


# --------------------------------------------------
# 3. FILTER HAMILTON COUNTY USING 2020 GEOGRAPHY
# --------------------------------------------------

crosswalk = crosswalk[
    (crosswalk["STATE_2020"] == "47") &
    (crosswalk["COUNTY_2020"] == "065")
].copy()


# --------------------------------------------------
# 4. CLEAN LAND AREA VALUES
# --------------------------------------------------

crosswalk["AREALAND_INT"] = pd.to_numeric(
    crosswalk["AREALAND_INT"],
    errors="coerce"
)

# Remove records with zero or missing land area
crosswalk = crosswalk[
    crosswalk["AREALAND_INT"].notna() &
    (crosswalk["AREALAND_INT"] > 0)
].copy()


# --------------------------------------------------
# 5. CALCULATE LAND-AREA ALLOCATION WEIGHTS
# --------------------------------------------------

# Total intersecting land area for each 2010 tract
crosswalk["2010_TOTAL_AREA"] = (
    crosswalk.groupby("TRACT_2010")["AREALAND_INT"]
    .transform("sum")
)

# Proportion of each 2010 tract allocated to each 2020 tract
crosswalk["ALLOCATION_WEIGHT"] = (
    crosswalk["AREALAND_INT"] /
    crosswalk["2010_TOTAL_AREA"]
)


# --------------------------------------------------
# 6. CREATE TRACT GEOIDS
# --------------------------------------------------

crosswalk["GEOID_2010"] = (
    crosswalk["STATE_2010"] +
    crosswalk["COUNTY_2010"] +
    crosswalk["TRACT_2010"]
)

crosswalk["GEOID_2020"] = (
    crosswalk["STATE_2020"] +
    crosswalk["COUNTY_2020"] +
    crosswalk["TRACT_2020"]
)


# --------------------------------------------------
# 7. KEEP RELEVANT COLUMNS
# --------------------------------------------------

crosswalk = crosswalk[
    [
        "GEOID_2010",
        "GEOID_2020",
        "AREALAND_INT",
        "2010_TOTAL_AREA",
        "ALLOCATION_WEIGHT"
    ]
]


# --------------------------------------------------
# 8. SAVE CROSSWALK
# --------------------------------------------------

output_file = OUTPUT_FOLDER / "tract_crosswalk_2010_2020.csv"

crosswalk.to_csv(output_file, index=False)


# --------------------------------------------------
# 9. VALIDATE RESULTS
# --------------------------------------------------

print("\nCrosswalk created successfully!")

print("Number of relationship records:", len(crosswalk))

print(
    "Unique 2010 tracts:",
    crosswalk["GEOID_2010"].nunique()
)

print(
    "Unique 2020 tracts:",
    crosswalk["GEOID_2020"].nunique()
)

print("\nAllocation weight summary:")
print(crosswalk["ALLOCATION_WEIGHT"].describe())

print("\nSample records:")
print(crosswalk.head().to_string(index=False))

print("\nSaved to:")
print(output_file)
