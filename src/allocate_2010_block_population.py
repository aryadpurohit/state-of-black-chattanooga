
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

CROSSWALK_FILE = (
    PROJECT_DIR / "data" / "processed" / "acs_2019"
    / "block_to_tract_crosswalk_2010_2020.csv"
)

POPULATION_FILE = (
    PROJECT_DIR / "data" / "raw" / "acs_2010"
    / "hamilton_2010_block_population.csv"
)

OUTPUT_FOLDER = PROJECT_DIR / "data" / "processed" / "acs_2019"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = (
    OUTPUT_FOLDER / "population_2010_block_allocated_to_2020_tracts.csv"
)

AUDIT_FILE = (
    OUTPUT_FOLDER / "population_2010_block_allocation_audit.csv"
)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading block crosswalk and population data...")

crosswalk = pd.read_csv(
    CROSSWALK_FILE,
    dtype={"GEOID_2010": str, "GEOID_2020": str}
)

population = pd.read_csv(
    POPULATION_FILE,
    dtype={"GEOID": str}
)

required_columns = [
    "GEOID",
    "Total Population",
    "White Population",
    "Black Population"
]

for column in required_columns:
    if column not in population.columns:
        raise ValueError(f"Missing population column: {column}")

if crosswalk["GEOID_2010"].isna().any():
    raise ValueError("Missing 2010 block GEOIDs.")

if crosswalk["GEOID_2020"].isna().any():
    raise ValueError("Missing 2020 tract GEOIDs.")


# --------------------------------------------------
# 3. MATCH POPULATION TO CENSUS BLOCKS
# --------------------------------------------------

print("Matching population to 2010 census blocks...")

merged = crosswalk.merge(
    population,
    left_on="GEOID_2010",
    right_on="GEOID",
    how="left",
    validate="many_to_one",
    indicator=True
)

unmatched = merged[merged["_merge"] != "both"]

if not unmatched.empty:
    raise ValueError(
        f"{len(unmatched)} crosswalk records did not match population data."
    )

merged = merged.drop(columns=["GEOID", "_merge"])


# --------------------------------------------------
# 4. ALLOCATE POPULATION TO 2020 TRACTS
# --------------------------------------------------

print("Allocating population to 2020 census tracts...")

for group in ["Total", "White", "Black"]:
    merged[f"Allocated {group} Population"] = (
        merged[f"{group} Population"]
        * merged["ALLOCATION_WEIGHT"]
    )


# --------------------------------------------------
# 5. AGGREGATE POPULATION BY 2020 TRACT
# --------------------------------------------------

allocated = (
    merged.groupby("GEOID_2020", as_index=False)[
        [
            "Allocated Total Population",
            "Allocated White Population",
            "Allocated Black Population"
        ]
    ].sum()
)

allocated = allocated.rename(
    columns={"GEOID_2020": "GEOID"}
)


# --------------------------------------------------
# 6. CALCULATE BLOCK-LEVEL ALLOCATION WEIGHTS
# --------------------------------------------------

print("Calculating unallocated population...")

block_weights = (
    crosswalk.groupby("GEOID_2010", as_index=False)
    ["ALLOCATION_WEIGHT"]
    .sum()
)

block_audit = population.merge(
    block_weights,
    left_on="GEOID",
    right_on="GEOID_2010",
    how="left",
    validate="one_to_one"
)

block_audit["ALLOCATION_WEIGHT"] = (
    block_audit["ALLOCATION_WEIGHT"].fillna(0)
)

# Prevent tiny floating-point differences from producing
# negative unallocated population.
block_audit["UNALLOCATED_WEIGHT"] = (
    1 - block_audit["ALLOCATION_WEIGHT"]
).clip(lower=0)

for group in ["Total", "White", "Black"]:
    block_audit[f"Unallocated {group} Population"] = (
        block_audit[f"{group} Population"]
        * block_audit["UNALLOCATED_WEIGHT"]
    )


# --------------------------------------------------
# 7. VALIDATE POPULATION TOTALS
# --------------------------------------------------

print("\nPOPULATION ALLOCATION VALIDATION")
print("=" * 55)

for group in ["Total", "White", "Black"]:

    original = population[f"{group} Population"].sum()

    allocated_total = (
        allocated[f"Allocated {group} Population"].sum()
    )

    unallocated = (
        block_audit[f"Unallocated {group} Population"].sum()
    )

    difference = original - allocated_total - unallocated

    print(f"\n{group} population:")
    print(f"Original:    {original:,.2f}")
    print(f"Allocated:   {allocated_total:,.2f}")
    print(f"Unallocated: {unallocated:,.2f}")
    print(f"Difference:  {difference:,.8f}")


# --------------------------------------------------
# 8. CHECK INCOMPLETE BLOCK ALLOCATIONS
# --------------------------------------------------

incomplete = block_audit[
    block_audit["ALLOCATION_WEIGHT"] < 0.9999
]

print("\nINCOMPLETE BLOCK ALLOCATION SUMMARY")
print("=" * 55)

print("Total blocks:", len(block_audit))
print("Blocks with incomplete allocation:", len(incomplete))

print("\nLargest unallocated population amounts:")

print(
    incomplete[
        [
            "GEOID",
            "ALLOCATION_WEIGHT",
            "Total Population",
            "Unallocated Total Population"
        ]
    ]
    .sort_values(
        "Unallocated Total Population",
        ascending=False
    )
    .head(15)
    .to_string(index=False)
)


# --------------------------------------------------
# 9. INVESTIGATE LOW-POPULATION TRACTS
# --------------------------------------------------

print("\nLOW-POPULATION TRACT INVESTIGATION")
print("=" * 55)

tracts_to_check = [
    "47065980200",
    "47065980100"
]

print(
    allocated[
        allocated["GEOID"].isin(tracts_to_check)
    ].to_string(index=False)
)


# --------------------------------------------------
# 10. SAVE RESULTS
# --------------------------------------------------

allocated.to_csv(OUTPUT_FILE, index=False)
block_audit.to_csv(AUDIT_FILE, index=False)

print("\nALLOCATION COMPLETED")
print("=" * 55)

print("Number of 2020 census tracts:", len(allocated))
print("Saved population data:", OUTPUT_FILE)
print("Saved allocation audit:", AUDIT_FILE)

print("\nAllocated population preview:")

print(
    allocated.head().to_string(index=False)
)
