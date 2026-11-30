
"""
Author: Arya Purohit
Purpose: Clean and validate the final neighborhood research dataset.
"""

from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "final_neighborhood_research_dataset.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "final_neighborhood_research_dataset_clean.csv"
)

QUALITY_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "final_neighborhood_research_cleaning_report.csv"
)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

original_rows = len(df)
original_columns = len(df.columns)

print("\nORIGINAL DATASET")
print("=" * 65)
print(f"Rows: {original_rows}")
print(f"Columns: {original_columns}")

# --------------------------------------------------
# 3. IDENTIFY REDUNDANT COLUMNS
# --------------------------------------------------

redundant_columns = [
    "White Poverty Rate (%)_reliability",
    "White Poverty Rate MOE_reliability",
    "Black Poverty Rate (%)_reliability",
    "Black Poverty Rate MOE_reliability",
    "Poverty Gap (pp)_reliability",
    "Poverty Gap MOE_reliability",
    "Poverty Gap Assessment_reliability",
    "White Homeownership Rate (%)_reliability",
    "White Homeownership Rate MOE_reliability",
    "Black Homeownership Rate (%)_reliability",
    "Black Homeownership Rate MOE_reliability",
    "Homeownership Gap (pp)_reliability",
    "Homeownership Gap MOE_reliability",
    "Homeownership Gap Assessment_reliability",
]

# Confirm duplicate columns contain the same information
comparison_pairs = {
    "White Poverty Rate (%)_reliability":
        "White Poverty Rate (%)",

    "White Poverty Rate MOE_reliability":
        "White Poverty Rate MOE",

    "Black Poverty Rate (%)_reliability":
        "Black Poverty Rate (%)",

    "Black Poverty Rate MOE_reliability":
        "Black Poverty Rate MOE",

    "Poverty Gap (pp)_reliability":
        "Poverty Gap (pp)",

    "Poverty Gap MOE_reliability":
        "Poverty Gap MOE",

    "Poverty Gap Assessment_reliability":
        "Poverty Gap Assessment",

    "White Homeownership Rate (%)_reliability":
        "White Homeownership Rate (%)",

    "White Homeownership Rate MOE_reliability":
        "White Homeownership Rate MOE",

    "Black Homeownership Rate (%)_reliability":
        "Black Homeownership Rate (%)",

    "Black Homeownership Rate MOE_reliability":
        "Black Homeownership Rate MOE",

    "Homeownership Gap (pp)_reliability":
        "Homeownership Gap (pp)",

    "Homeownership Gap MOE_reliability":
        "Homeownership Gap MOE",

    "Homeownership Gap Assessment_reliability":
        "Homeownership Gap Assessment",
}

print("\nCHECKING REDUNDANT COLUMNS")
print("=" * 65)

for duplicate, original in comparison_pairs.items():

    if duplicate not in df.columns or original not in df.columns:
        raise ValueError(
            f"Missing expected column: {duplicate} or {original}"
        )

    same_values = (
        df[duplicate].eq(df[original])
        | (df[duplicate].isna() & df[original].isna())
    ).all()

    if not same_values:
        raise ValueError(
            f"Values do not match between {duplicate} and {original}. "
            "Review before removing this column."
        )

    print(f"Verified: {duplicate}")

# --------------------------------------------------
# 4. REMOVE REDUNDANT COLUMNS
# --------------------------------------------------

df = df.drop(columns=redundant_columns)

print("\nREDUNDANT COLUMNS REMOVED")
print(f"Columns removed: {len(redundant_columns)}")

# --------------------------------------------------
# 5. CLEAN RESEARCH CAUTION NOTES
# --------------------------------------------------

missing_notes_before = df["Research Caution Notes"].isna().sum()

df["Research Caution Notes"] = (
    df["Research Caution Notes"]
    .fillna("No specific caution flagged")
)

missing_notes_after = df["Research Caution Notes"].isna().sum()

print("\nRESEARCH CAUTION NOTES")
print(f"Missing notes before cleaning: {missing_notes_before}")
print(f"Missing notes after cleaning: {missing_notes_after}")

# --------------------------------------------------
# 6. VALIDATE FINAL DATASET
# --------------------------------------------------

checks = []

checks.append({
    "Validation": "Expected record count",
    "Result": len(df),
    "Status": "Pass" if len(df) == 18 else "Review"
})

checks.append({
    "Validation": "Unique neighborhoods",
    "Result": df["Neighborhood"].nunique(),
    "Status": "Pass" if df["Neighborhood"].nunique() == 6 else "Review"
})

checks.append({
    "Validation": "Unique neighborhood-period records",
    "Result": df[["GEOID", "ACS Period"]].drop_duplicates().shape[0],
    "Status": (
        "Pass"
        if not df.duplicated(["GEOID", "ACS Period"]).any()
        and len(df) == 18
        else "Review"
    )
})

checks.append({
    "Validation": "Missing priority categories",
    "Result": df["Priority Category"].isna().sum(),
    "Status": "Pass" if df["Priority Category"].notna().all() else "Review"
})

checks.append({
    "Validation": "Missing reliability classifications",
    "Result": (
        df[
            [
                "White Poverty Reliability",
                "Black Poverty Reliability",
                "White Homeownership Reliability",
                "Black Homeownership Reliability",
            ]
        ].isna().sum().sum()
    ),
    "Status": (
        "Pass"
        if df[
            [
                "White Poverty Reliability",
                "Black Poverty Reliability",
                "White Homeownership Reliability",
                "Black Homeownership Reliability",
            ]
        ].notna().all().all()
        else "Review"
    )
})

checks.append({
    "Validation": "Missing research caution notes",
    "Result": missing_notes_after,
    "Status": "Pass" if missing_notes_after == 0 else "Review"
})

checks.append({
    "Validation": "Housing counts reconcile",
    "Result": int((df["Housing Counts Reconcile"] != True).sum()),
    "Status": (
        "Pass"
        if df["Housing Counts Reconcile"].eq(True).all()
        else "Review"
    )
})

quality_report = pd.DataFrame(checks)

# --------------------------------------------------
# 7. SAVE FILES
# --------------------------------------------------

df.to_csv(OUTPUT_FILE, index=False)
quality_report.to_csv(QUALITY_FILE, index=False)

# --------------------------------------------------
# 8. DISPLAY RESULTS
# --------------------------------------------------

print("\nCLEANED DATASET")
print("=" * 65)
print(f"Rows: {len(df)}")
print(f"Original columns: {original_columns}")
print(f"Cleaned columns: {len(df.columns)}")

print("\nQUALITY REPORT")
print("=" * 65)
print(quality_report.to_string(index=False))

print("\nFILES CREATED")
print("=" * 65)
print(f"Clean dataset: {OUTPUT_FILE}")
print(f"Quality report: {QUALITY_FILE}")

print("\nCLEANING COMPLETE")
