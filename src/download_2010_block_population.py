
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

OUTPUT_FILE = OUTPUT_FOLDER / "population_2010_block_allocated_to_2020_tracts.csv"
AUDIT_FILE = OUTPUT_FOLDER / "population_2010_block_allocation_audit.csv"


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


# --------------------------------------------------
# 3. MATCH POPULATION TO CROSSWALK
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
# 4. ALLOCATE POPULATION
# --------------------------------------------------

print("Allocating population to 2020 census tracts...")

for group in ["Total", "White", "Black"]:
    merged[f"Allocated {group} Population"] = (
        merged[f"{group} Population"] *
        merged["ALLOCATION_WEIGHT"]
    )

merged["Unallocated Total Population"] = (
    merged["Total Population"] *
    (1 - merged["ALLOCATION_WEIGHT"])
)

merged["Unallocated White Population"] = (
    merged["White Population"] *
    (1 - merged["ALLOCATION_WEIGHT"])
)

merged["Unallocated Black Population"] = (
    merged["Black Population"] *
    (1 - merged["ALLOCATION_WEIGHT"])
)


# --------------------------------------------------
# 5. AGGREGATE TO 2020 TRACTS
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
# 6. VALIDATE POPULATION TOTALS
# --------------------------------------------------

print("\nPOPULATION ALLOCATION VALIDATION")
print("=" * 55)

for group in ["Total", "White", "Black"]:
    original = population[f"{group} Population"].sum()
    allocated_total = allocated[f"Allocated {group} Population"].sum()
    unallocated = merged[f"Unallocated {group} Population"].sum()

    print(f"\n{group} population:")
    print(f"Original:    {original:,.2f}")
    print(f"Allocated:   {allocated_total:,.2f}")
    print(f"Unallocated: {unallocated:,.2f}")
    print(f"Difference:  {original - allocated_total - unallocated:,.8f}")


# --------------------------------------------------
# 7. INVESTIGATE LOW-POPULATION TRACTS
# --------------------------------------------------

print("\nLOW-POPULATION TRACT INVESTIGATION")
print("=" * 55)

tracts_to_check = ["47065980200", "47065980100"]

print(
    allocated[
        allocated["GEOID"].isin(tracts_to_check)
    ].to_string(index=False)
)


# --------------------------------------------------
# 8. SAVE ALLOCATION AUDIT
# --------------------------------------------------

audit = (
    merged.groupby("GEOID_2010", as_index=False)[
        [
            "Total Population",
            "White Population",
            "Black Population",
            "Unallocated Total Population",
            "Unallocated White Population",
            "Unallocated Black Population"
        ]
    ].first()
)

audit["ALLOCATION_WEIGHT"] = (
    merged.groupby("GEOID_2010")["ALLOCATION_WEIGHT"].sum().values
)

audit.to_csv(AUDIT_FILE, index=False)
allocated.to_csv(OUTPUT_FILE, index=False)


# --------------------------------------------------
# 9. FINISH
# --------------------------------------------------

print("\nALLOCATION COMPLETED")
print("2020 census tracts:", len(allocated))
print("Saved population data:", OUTPUT_FILE)
print("Saved allocation audit:", AUDIT_FILE)

print("\nPreview:")
print(allocated.head().to_string(index=False))
