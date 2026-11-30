
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BLOCK_FILE = Path(
    "data/raw/acs_2010/hamilton_2010_block_population.csv"
)

CROSSWALK_FILE = Path(
    "data/processed/acs_2019/block_to_tract_crosswalk_2010_2020.csv"
)

ALLOCATED_FILE = Path(
    "data/processed/acs_2019/"
    "population_2010_block_allocated_to_2020_tracts.csv"
)

OUTPUT_DIR = Path("data/processed/acs_2019")

SUMMARY_FILE = OUTPUT_DIR / "population_2010_allocation_validation.csv"
TRACT_FILE = OUTPUT_DIR / "population_2010_allocation_tract_validation.csv"


# --------------------------------------------------
# HELPER: FIND COLUMN NAMES
# --------------------------------------------------

def find_column(df, candidates, description):
    for candidate in candidates:
        if candidate in df.columns:
            return candidate

    raise ValueError(
        f"Could not find {description}.\n"
        f"Available columns: {list(df.columns)}"
    )


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading population allocation files...")

blocks = pd.read_csv(BLOCK_FILE, dtype={"GEOID": str})
crosswalk = pd.read_csv(CROSSWALK_FILE, dtype=str)
allocated = pd.read_csv(ALLOCATED_FILE, dtype={"GEOID": str})

# Identify crosswalk GEOID columns
block_id = find_column(
    crosswalk,
    ["GEOID_1", "GEOID_2010", "BLOCK_GEOID", "GEOID_BLOCK"],
    "2010 block GEOID in crosswalk"
)

tract_id = find_column(
    crosswalk,
    ["GEOID_2", "GEOID_2020", "TRACT_GEOID", "GEOID_TRACT"],
    "2020 tract GEOID in crosswalk"
)

weight_column = find_column(
    crosswalk,
    ["ALLOCATION_WEIGHT", "allocation_weight"],
    "allocation weight"
)

# Confirm population columns
population_columns = {
    "Total": "Total Population",
    "White": "White Population",
    "Black": "Black Population"
}

allocated_columns = {
    "Total": "Allocated Total Population",
    "White": "Allocated White Population",
    "Black": "Allocated Black Population"
}

for column in population_columns.values():
    if column not in blocks.columns:
        raise ValueError(f"Missing block population column: {column}")

for column in allocated_columns.values():
    if column not in allocated.columns:
        raise ValueError(f"Missing allocated population column: {column}")


# --------------------------------------------------
# PREPARE DATA
# --------------------------------------------------

crosswalk[weight_column] = pd.to_numeric(
    crosswalk[weight_column], errors="coerce"
)

for column in population_columns.values():
    blocks[column] = pd.to_numeric(
        blocks[column], errors="coerce"
    )

for column in allocated_columns.values():
    allocated[column] = pd.to_numeric(
        allocated[column], errors="coerce"
    )

crosswalk[block_id] = crosswalk[block_id].astype(str)
crosswalk[tract_id] = crosswalk[tract_id].astype(str)

# Merge original block population with crosswalk
merged = crosswalk.merge(
    blocks[["GEOID"] + list(population_columns.values())],
    left_on=block_id,
    right_on="GEOID",
    how="left",
    validate="many_to_one"
)

if merged[list(population_columns.values())].isna().any().any():
    raise ValueError(
        "Some crosswalk blocks do not have matching population data."
    )


# --------------------------------------------------
# CHECK CROSSWALK WEIGHTS
# --------------------------------------------------

block_weights = (
    crosswalk.groupby(block_id)[weight_column]
    .sum()
    .reset_index(name="Total Allocation Weight")
)

block_weights["Weight Status"] = block_weights[
    "Total Allocation Weight"
].apply(
    lambda x: (
        "Overallocated" if x > 1.000001
        else "Incomplete" if x < 0.999999
        else "Complete"
    )
)

overallocated_blocks = (
    block_weights["Weight Status"] == "Overallocated"
).sum()

incomplete_blocks = (
    block_weights["Weight Status"] == "Incomplete"
).sum()


# --------------------------------------------------
# CALCULATE ALLOCATION BY TRACT
# --------------------------------------------------

for group, source_column in population_columns.items():
    merged[f"Allocated {group}"] = (
        merged[source_column] * merged[weight_column]
    )

tract_recalculated = (
    merged.groupby(tract_id)[
        ["Allocated Total", "Allocated White", "Allocated Black"]
    ]
    .sum()
    .reset_index()
)

tract_recalculated = tract_recalculated.rename(
    columns={tract_id: "GEOID"}
)

# Compare recalculated totals with saved allocated data
tract_validation = allocated[
    ["GEOID"] + list(allocated_columns.values())
].merge(
    tract_recalculated,
    on="GEOID",
    how="outer",
    indicator=True
)

for group, saved_column in allocated_columns.items():
    recalculated_column = f"Allocated {group}"

    tract_validation[f"{group} Difference"] = (
        tract_validation[saved_column]
        - tract_validation[recalculated_column]
    )


# --------------------------------------------------
# COUNTY-WIDE POPULATION CONSERVATION
# --------------------------------------------------

# Count each original block only once.
# Its unallocated population is based on its total
# crosswalk weight, not the number of crosswalk rows.

unique_blocks = blocks.copy()

unique_blocks = unique_blocks.merge(
    block_weights[
        [block_id, "Total Allocation Weight"]
    ],
    left_on="GEOID",
    right_on=block_id,
    how="left"
)

unique_blocks["Total Allocation Weight"] = (
    unique_blocks["Total Allocation Weight"].fillna(0)
)

unique_blocks["Unallocated Weight"] = (
    1 - unique_blocks["Total Allocation Weight"]
).clip(lower=0)

summary_rows = []

for group, source_column in population_columns.items():

    original_total = unique_blocks[source_column].sum()

    allocated_total = (
        unique_blocks[source_column]
        * unique_blocks["Total Allocation Weight"]
    ).sum()

    unallocated_total = (
        unique_blocks[source_column]
        * unique_blocks["Unallocated Weight"]
    ).sum()

    difference = (
        original_total - allocated_total - unallocated_total
    )

    summary_rows.append({
        "Population Group": group,
        "Original 2010 Population": original_total,
        "Allocated Population": allocated_total,
        "Unallocated Population": unallocated_total,
        "Conservation Difference": difference,
        "Allocation Percentage": (
            allocated_total / original_total * 100
            if original_total else None
        )
    })

summary = pd.DataFrame(summary_rows)


# --------------------------------------------------
# SAVE REPORTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

summary.to_csv(SUMMARY_FILE, index=False)
tract_validation.to_csv(TRACT_FILE, index=False)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\n2010 POPULATION ALLOCATION VALIDATION")
print("=" * 60)

print("\nCROSSWALK QUALITY")
print(f"Unique source blocks: {len(block_weights)}")
print(f"Overallocated blocks: {overallocated_blocks}")
print(f"Incomplete blocks: {incomplete_blocks}")

print("\nCOUNTY-WIDE POPULATION CONSERVATION")
print(summary.to_string(index=False))

print("\nTRACT-LEVEL VALIDATION")

print(
    "Tracts compared:",
    len(tract_validation)
)

print(
    "Tracts missing from either file:",
    (tract_validation["_merge"] != "both").sum()
)

for group in population_columns:
    difference_column = f"{group} Difference"

    max_difference = tract_validation[
        difference_column
    ].abs().max()

    print(
        f"Maximum {group.lower()} difference: "
        f"{max_difference:.10f}"
    )

print("\nSAVED REPORTS")
print(SUMMARY_FILE)
print(TRACT_FILE)
