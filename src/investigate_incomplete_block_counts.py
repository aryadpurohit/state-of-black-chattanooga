
import pandas as pd
from pathlib import Path

CROSSWALK_FILE = Path(
    "data/processed/acs_2019/"
    "block_to_tract_crosswalk_2010_2020.csv"
)

AUDIT_FILE = Path(
    "data/processed/acs_2019/"
    "population_2010_block_allocation_audit.csv"
)

crosswalk = pd.read_csv(CROSSWALK_FILE, dtype=str)

# Identify columns
block_candidates = [
    "GEOID_1",
    "GEOID_2010",
    "BLOCK_GEOID",
    "GEOID_BLOCK"
]

weight_candidates = [
    "ALLOCATION_WEIGHT",
    "allocation_weight"
]

block_col = next(
    (c for c in block_candidates if c in crosswalk.columns),
    None
)

weight_col = next(
    (c for c in weight_candidates if c in crosswalk.columns),
    None
)

if block_col is None or weight_col is None:
    raise ValueError(
        f"Could not identify required columns.\n"
        f"Available columns: {list(crosswalk.columns)}"
    )

crosswalk[weight_col] = pd.to_numeric(
    crosswalk[weight_col],
    errors="coerce"
)

# Sum weights once per source block
weights = (
    crosswalk.groupby(block_col)[weight_col]
    .sum()
    .reset_index(name="TOTAL_WEIGHT")
)

print("\nINCOMPLETE BLOCK THRESHOLD INVESTIGATION")
print("=" * 60)

print(f"Unique source blocks: {len(weights)}")

# Compare different definitions of incomplete
thresholds = [
    1.0,
    0.9999999,
    0.999999,
    0.99999,
    0.9999,
    0.999,
    0.99
]

print("\nBLOCK COUNTS BY WEIGHT THRESHOLD")

for threshold in thresholds:
    count = (weights["TOTAL_WEIGHT"] < threshold).sum()
    print(
        f"Weight below {threshold}: {count} blocks"
    )

# Show the 40 blocks identified by the current validation
incomplete = weights[
    weights["TOTAL_WEIGHT"] < 0.999999
].copy()

incomplete["UNALLOCATED_WEIGHT"] = (
    1 - incomplete["TOTAL_WEIGHT"]
)

incomplete = incomplete.sort_values(
    "UNALLOCATED_WEIGHT",
    ascending=False
)

print("\nBLOCKS FLAGGED BY CURRENT VALIDATION")
print(f"Number of blocks: {len(incomplete)}")

print(
    incomplete.to_string(index=False)
)

print("\nAUDIT FILE COMPARISON")

if AUDIT_FILE.exists():
    audit = pd.read_csv(AUDIT_FILE)

    print("Audit file columns:")
    print(list(audit.columns))

    print("\nAudit file row count:")
    print(len(audit))

    print("\nFirst five audit records:")
    print(audit.head().to_string(index=False))
else:
    print("Allocation audit file was not found.")

# Save diagnostic results
output_file = Path(
    "data/processed/acs_2019/"
    "incomplete_block_diagnostic.csv"
)

incomplete.to_csv(output_file, index=False)

print("\nDiagnostic report saved to:")
print(output_file)
