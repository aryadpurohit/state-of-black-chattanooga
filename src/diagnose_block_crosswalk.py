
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

# Calculate total allocation weight for each block
weights = (
    crosswalk.groupby("GEOID_2010")["ALLOCATION_WEIGHT"]
    .sum()
    .reset_index()
)

# Identify blocks missing from the crosswalk
matched_ids = set(weights["GEOID_2010"])
all_ids = set(blocks["GEOID10"].astype(str))

missing_ids = sorted(all_ids - matched_ids)

# Identify blocks with incomplete allocation weights
incomplete = weights[
    weights["ALLOCATION_WEIGHT"] < 0.9999
].sort_values("ALLOCATION_WEIGHT")

print("BLOCK CROSSWALK DIAGNOSTICS")
print("--------------------------")

print("Original blocks:", len(blocks))
print("Matched blocks:", len(matched_ids))
print("Missing blocks:", len(missing_ids))
print("Incomplete blocks:", len(incomplete))

print("\nMissing block GEOIDs:")
print(missing_ids)

print("\n10 blocks with the lowest allocation weights:")
print(incomplete.head(10).to_string(index=False))

# Save the incomplete block list for further inspection
incomplete.to_csv(
    PROJECT_DIR / "data" / "processed" / "acs_2019"
    / "incomplete_block_weights.csv",
    index=False
)

print("\nSaved incomplete block report.")
