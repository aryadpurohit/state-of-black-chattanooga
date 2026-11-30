
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/acs_2019/"
    "population_2010_block_allocated_to_2020_tracts.csv"
)

OUTPUT_DIR = Path("data/processed/acs_2019")

REVIEW_FILE = OUTPUT_DIR / "population_2010_tract_quality_report.csv"
SUMMARY_FILE = OUTPUT_DIR / "population_2010_tract_quality_summary.csv"

# Preliminary screening thresholds
LOW_THRESHOLD = 100
VERY_LOW_THRESHOLD = 10


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading allocated population data...")

df = pd.read_csv(INPUT_FILE, dtype={"GEOID": str})

required_columns = [
    "GEOID",
    "Allocated Total Population",
    "Allocated White Population",
    "Allocated Black Population"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

if df["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs were found.")

population_columns = [
    "Allocated Total Population",
    "Allocated White Population",
    "Allocated Black Population"
]

for column in population_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")


# --------------------------------------------------
# CHECK EACH POPULATION DENOMINATOR
# --------------------------------------------------

def classify_population(value):
    if pd.isna(value):
        return "Missing"

    if value < 0:
        return "Invalid"

    if value == 0:
        return "Zero population"

    if value < VERY_LOW_THRESHOLD:
        return "Very low population"

    if value < LOW_THRESHOLD:
        return "Low population"

    return "Acceptable"


df["Total Population Quality"] = (
    df["Allocated Total Population"].apply(classify_population)
)

df["White Population Quality"] = (
    df["Allocated White Population"].apply(classify_population)
)

df["Black Population Quality"] = (
    df["Allocated Black Population"].apply(classify_population)
)


# --------------------------------------------------
# OVERALL TRACT QUALITY
# --------------------------------------------------

def overall_quality(row):
    statuses = [
        row["Total Population Quality"],
        row["White Population Quality"],
        row["Black Population Quality"]
    ]

    if "Invalid" in statuses:
        return "Invalid population"

    if "Missing" in statuses:
        return "Missing population data"

    if "Zero population" in statuses:
        return "Zero population denominator"

    if "Very low population" in statuses:
        return "Very low population denominator"

    if "Low population" in statuses:
        return "Low population denominator"

    return "Acceptable"


df["Overall Population Quality"] = df.apply(
    overall_quality,
    axis=1
)


# --------------------------------------------------
# FLAG RACE-SPECIFIC COMPARISONS
# --------------------------------------------------

def comparison_quality(row):
    white = row["White Population Quality"]
    black = row["Black Population Quality"]

    if white in ["Missing", "Invalid", "Zero population"]:
        return "Review White denominator"

    if black in ["Missing", "Invalid", "Zero population"]:
        return "Review Black denominator"

    if white == "Very low population" or black == "Very low population":
        return "Very low race-specific denominator"

    if white == "Low population" or black == "Low population":
        return "Low race-specific denominator"

    return "Race-specific denominators acceptable"


df["Race Comparison Quality"] = df.apply(
    comparison_quality,
    axis=1
)


# --------------------------------------------------
# CREATE REVIEW REPORT
# --------------------------------------------------

review_columns = [
    "GEOID",
    "Allocated Total Population",
    "Allocated White Population",
    "Allocated Black Population",
    "Total Population Quality",
    "White Population Quality",
    "Black Population Quality",
    "Overall Population Quality",
    "Race Comparison Quality"
]

review = df[review_columns].copy()

review = review.sort_values(
    by="Overall Population Quality"
)


# --------------------------------------------------
# CREATE SUMMARY REPORT
# --------------------------------------------------

summary_rows = []

quality_columns = [
    "Total Population Quality",
    "White Population Quality",
    "Black Population Quality",
    "Overall Population Quality",
    "Race Comparison Quality"
]

for column in quality_columns:
    counts = df[column].value_counts(dropna=False)

    for category, count in counts.items():
        summary_rows.append({
            "Quality Check": column,
            "Category": category,
            "Number of Tracts": count,
            "Percentage of Tracts": round(
                count / len(df) * 100, 2
            )
        })

summary = pd.DataFrame(summary_rows)


# --------------------------------------------------
# SAVE REPORTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

review.to_csv(REVIEW_FILE, index=False)
summary.to_csv(SUMMARY_FILE, index=False)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\nPOPULATION QUALITY REVIEW")
print("=" * 55)

print(f"Total tracts reviewed: {len(df)}")

print("\nOverall Population Quality:")
print(df["Overall Population Quality"].value_counts())

print("\nRace Comparison Quality:")
print(df["Race Comparison Quality"].value_counts())

print("\nTracts Requiring Review:")

needs_review = df[
    df["Overall Population Quality"] != "Acceptable"
]

if needs_review.empty:
    print("No tracts flagged.")
else:
    print(
        needs_review[
            [
                "GEOID",
                "Allocated Total Population",
                "Allocated White Population",
                "Allocated Black Population",
                "Overall Population Quality",
                "Race Comparison Quality"
            ]
        ].to_string(index=False)
    )

print("\nSaved reports:")
print(REVIEW_FILE)
print(SUMMARY_FILE)
