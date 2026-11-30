
import geopandas as gpd
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

BLOCK_FILE = (
    PROJECT_DIR / "data" / "processed" / "acs_2019"
    / "hamilton_2010_block_boundaries.geojson"
)

CROSSWALK_FILE = (
    PROJECT_DIR / "data" / "processed" / "acs_2019"
    / "block_to_tract_crosswalk_2010_2020.csv"
)

blocks = gpd.read_file(BLOCK_FILE)

crosswalk = pd.read_csv(
    CROSSWALK_FILE,
    dtype={"GEOID_2010": str, "GEOID_2020": str}
)

# Calculate each block's total allocation weight
weights = (
    crosswalk.groupby("GEOID_2010")["ALLOCATION_WEIGHT"]
    .sum()
    .reset_index()
)

# Identify blocks with incomplete weights
incomplete = weights[
    weights["ALLOCATION_WEIGHT"] < 0.9999
].copy()

# Identify blocks missing entirely
matched_ids = set(crosswalk["GEOID_2010"])
blocks["GEOID10"] = blocks["GEOID10"].astype(str)

missing = blocks[
    ~blocks["GEOID10"].isin(matched_ids)
].copy()

# Join incomplete blocks to their original Census attributes
incomplete = incomplete.merge(
    blocks.drop(columns="geometry"),
    left_on="GEOID_2010",
    right_on="GEOID10",
    how="left"
)

print("\nINCOMPLETE BLOCKS: LOWEST 15")
print("--------------------------------")

columns = [
    "GEOID_2010",
    "ALAND10",
    "AWATER10",
    "ALLOCATION_WEIGHT"
]

print(
    incomplete[columns]
    .sort_values("ALLOCATION_WEIGHT")
    .head(15)
    .to_string(index=False)
)

print("\nMISSING BLOCKS")
print("--------------------------------")

print(
    missing[
        ["GEOID10", "ALAND10", "AWATER10"]
    ].to_string(index=False)
)

print("\nLAND AND WATER AREA SUMMARY")
print("--------------------------------")

print(
    incomplete[["ALAND10", "AWATER10"]]
    .describe()
)

# Save detailed diagnostic reports
output_dir = PROJECT_DIR / "data" / "processed" / "acs_2019"

incomplete.to_csv(
    output_dir / "incomplete_block_details.csv",
    index=False
)

missing[
    ["GEOID10", "ALAND10", "AWATER10"]
].to_csv(
    output_dir / "missing_block_details.csv",
    index=False
)

print("\nDiagnostic files saved.")
