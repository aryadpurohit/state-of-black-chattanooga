
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

CROSSWALK_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
    / "tract_crosswalk_2010_2020.csv"
)

POPULATION_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
    / "population_weights_2010.csv"
)

OUTPUT_FOLDER = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
)

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading crosswalk and 2010 population data...")

crosswalk = pd.read_csv(
    CROSSWALK_FILE,
    dtype={
        "GEOID_2010": str,
        "GEOID_2020": str
    }
)

population = pd.read_csv(
    POPULATION_FILE,
    dtype={"TRACT_GEOID": str}
)


# --------------------------------------------------
# 3. CHECK REQUIRED COLUMNS
# --------------------------------------------------

required_population_columns = [
    "TRACT_GEOID",
    "White Population",
    "Black Population"
]

for column in required_population_columns:
    if column not in population.columns:
        raise ValueError(
            f"Missing population column: {column}"
        )

if crosswalk["GEOID_2010"].isna().any():
    raise ValueError("Crosswalk contains missing 2010 GEOIDs.")

if crosswalk["GEOID_2020"].isna().any():
    raise ValueError("Crosswalk contains missing 2020 GEOIDs.")


# --------------------------------------------------
# 4. MATCH 2010 POPULATION TO CROSSWALK
# --------------------------------------------------

print("Matching 2010 population to census crosswalk...")

merged = crosswalk.merge(
    population,
    left_on="GEOID_2010",
    right_on="TRACT_GEOID",
    how="left",
    validate="many_to_one",
    indicator=True
)

unmatched = merged[merged["_merge"] != "both"]

if not unmatched.empty:
    raise ValueError(
        f"{len(unmatched)} crosswalk records did not match "
        "the 2010 population data. Check the GEOIDs."
    )

merged = merged.drop(columns=["TRACT_GEOID", "_merge"])


# --------------------------------------------------
# 5. ALLOCATE POPULATION TO 2020 TRACTS
# --------------------------------------------------

print("Allocating population using land-area weights...")

merged["Allocated White Population"] = (
    merged["White Population"] *
    merged["ALLOCATION_WEIGHT"]
)

merged["Allocated Black Population"] = (
    merged["Black Population"] *
    merged["ALLOCATION_WEIGHT"]
)


# --------------------------------------------------
# 6. AGGREGATE TO 2020 CENSUS TRACTS
# --------------------------------------------------

allocated = (
    merged.groupby("GEOID_2020", as_index=False)
    [
        [
            "Allocated White Population",
            "Allocated Black Population"
        ]
    ]
    .sum()
)

allocated = allocated.rename(
    columns={"GEOID_2020": "GEOID"}
)


# --------------------------------------------------
# 7. VALIDATE POPULATION TOTALS
# --------------------------------------------------

original_white = population["White Population"].sum()
original_black = population["Black Population"].sum()

allocated_white = allocated["Allocated White Population"].sum()
allocated_black = allocated["Allocated Black Population"].sum()

print("\nPopulation allocation validation:")

print(f"Original White population: {original_white:,.2f}")
print(f"Allocated White population: {allocated_white:,.2f}")

print(f"Original Black population: {original_black:,.2f}")
print(f"Allocated Black population: {allocated_black:,.2f}")

print(
    "White population difference:",
    round(allocated_white - original_white, 8)
)

print(
    "Black population difference:",
    round(allocated_black - original_black, 8)
)


# --------------------------------------------------
# 8. SAVE RESULTS
# --------------------------------------------------

output_file = (
    OUTPUT_FOLDER
    / "population_2010_reallocated_to_2020_tracts.csv"
)

allocated.to_csv(output_file, index=False)

print("\nPopulation allocation completed!")
print("Number of 2020 tracts:", len(allocated))
print("Saved to:", output_file)

print("\nPreview:")
print(allocated.head().to_string(index=False))
