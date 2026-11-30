
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/acs_2019/"
    "population_2010_block_allocation_audit.csv"
)

OUTPUT_DIR = Path("data/processed/acs_2019")

OUTPUT_FILE = OUTPUT_DIR / "unallocated_population_analysis.csv"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE, dtype={"GEOID_2010": str})

numeric_columns = [
    "ALLOCATION_WEIGHT",
    "UNALLOCATED_WEIGHT",
    "Total Population",
    "White Population",
    "Black Population",
    "Unallocated Total Population",
    "Unallocated White Population",
    "Unallocated Black Population"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

# --------------------------------------------------
# IDENTIFY SIGNIFICANT SHORTFALLS
# --------------------------------------------------

# More than 1% of the source block area is unallocated.
df["Shortfall Category"] = "Minor or negligible"

df.loc[
    df["UNALLOCATED_WEIGHT"] > 0.01,
    "Shortfall Category"
] = "Significant"

df.loc[
    df["UNALLOCATED_WEIGHT"] > 0.10,
    "Shortfall Category"
] = "Major"

# Keep blocks with more than 1% unallocated area.
review = df[
    df["UNALLOCATED_WEIGHT"] > 0.01
].copy()

review = review.sort_values(
    "Unallocated Total Population",
    ascending=False
)


# --------------------------------------------------
# SUMMARIZE POPULATION IMPACT
# --------------------------------------------------

summary = pd.DataFrame([
    {
        "Population Group": "Total",
        "Original Population in Reviewed Blocks":
            review["Total Population"].sum(),
        "Unallocated Population":
            review["Unallocated Total Population"].sum()
    },
    {
        "Population Group": "White",
        "Original Population in Reviewed Blocks":
            review["White Population"].sum(),
        "Unallocated Population":
            review["Unallocated White Population"].sum()
    },
    {
        "Population Group": "Black",
        "Original Population in Reviewed Blocks":
            review["Black Population"].sum(),
        "Unallocated Population":
            review["Unallocated Black Population"].sum()
    }
])

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\nUNALLOCATED POPULATION ANALYSIS")
print("=" * 65)

print(f"Total source blocks: {len(df)}")
print(f"Blocks requiring review: {len(review)}")

print("\nSHORTFALL CATEGORIES:")
print(
    df["Shortfall Category"].value_counts().to_string()
)

print("\nPOPULATION IMPACT:")
print(summary.to_string(index=False))

print("\nBLOCKS WITH THE LARGEST UNALLOCATED POPULATION:")

display_columns = [
    "GEOID_2010",
    "ALLOCATION_WEIGHT",
    "UNALLOCATED_WEIGHT",
    "Total Population",
    "Unallocated Total Population",
    "White Population",
    "Unallocated White Population",
    "Black Population",
    "Unallocated Black Population",
    "Shortfall Category"
]

print(
    review[display_columns]
    .sort_values(
        "Unallocated Total Population",
        ascending=False
    )
    .to_string(index=False)
)

# --------------------------------------------------
# SAVE REPORT
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

review[display_columns].to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nReport saved to:")
print(OUTPUT_FILE)
