
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

MASTER_FILE = Path(
    "data/processed/acs_uncertainty_validation.csv"
)

CHANGES_FILE = Path(
    "data/processed/acs_changes_over_time.csv"
)

OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("\nNEIGHBORHOOD TREND AND PRIORITY ANALYSIS")
print("=" * 70)

master = pd.read_csv(MASTER_FILE, dtype={"GEOID": str})
changes = pd.read_csv(CHANGES_FILE, dtype={"GEOID": str})

master["GEOID"] = master["GEOID"].str.zfill(11)
changes["GEOID"] = changes["GEOID"].str.zfill(11)

if master["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs in master dataset.")

if len(master) != 77:
    raise ValueError(
        f"Expected 77 common tracts, found {len(master)}."
    )

print("Neighborhoods loaded:", len(master))


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def number(series):
    return pd.to_numeric(series, errors="coerce")


def weighted_rate(numerator, denominator):
    total_denominator = denominator.sum(min_count=1)

    if pd.isna(total_denominator) or total_denominator <= 0:
        return np.nan

    return numerator.sum(min_count=1) / total_denominator * 100


def make_change_table(measure, earlier="2010", later="2024"):
    subset = changes[
        (changes["Measure"] == measure)
        & (changes["Earlier Period"].astype(str) == earlier)
        & (changes["Later Period"].astype(str) == later)
    ].copy()

    return subset


# --------------------------------------------------
# 1. COUNTY-WIDE-STYLE WEIGHTED RATES
# --------------------------------------------------

print("\nWEIGHTED RATES ACROSS THE 77 COMMON TRACTS")
print("=" * 70)

weighted_rows = []

for period in ["2010", "2019", "2024"]:

    for race in ["White", "Black"]:

        # Poverty
        poverty_total = number(
            master[f"{period} {race.lower()}_poverty Total"]
        )

        below_poverty = number(
            master[f"{period} {race.lower()}_poverty Below Poverty"]
        )

        poverty_rate = weighted_rate(
            below_poverty,
            poverty_total
        )

        # Housing
        housing_total = number(
            master[f"{period} {race.lower()}_housing Total"]
        )

        owners = number(
            master[f"{period} {race.lower()}_housing Owner Occupied"]
        )

        renters = number(
            master[f"{period} {race.lower()}_housing Renter Occupied"]
        )

        homeownership_rate = weighted_rate(
            owners,
            housing_total
        )

        renter_rate = weighted_rate(
            renters,
            housing_total
        )

        weighted_rows.append({
            "Period": period,
            "Race": race,
            "Poverty Population Denominator": poverty_total.sum(),
            "Population Below Poverty": below_poverty.sum(),
            "Weighted Poverty Rate": poverty_rate,
            "Occupied Housing Units": housing_total.sum(),
            "Owner Occupied Units": owners.sum(),
            "Renter Occupied Units": renters.sum(),
            "Weighted Homeownership Rate": homeownership_rate,
            "Weighted Renter Rate": renter_rate
        })


weighted = pd.DataFrame(weighted_rows)

weighted.to_csv(
    OUTPUT_DIR / "common_tract_weighted_rates.csv",
    index=False
)

print(weighted.to_string(index=False))


# --------------------------------------------------
# 2. POVERTY RATE CHANGES BY TRACT
# --------------------------------------------------

print("\nLARGEST POVERTY RATE CHANGES: 2010–2024")
print("=" * 70)

poverty_increase = make_change_table(
    "Black Poverty Rate"
)

poverty_increase = poverty_increase.sort_values(
    "Change",
    ascending=False
)

poverty_decrease = poverty_increase.sort_values(
    "Change",
    ascending=True
)

poverty_increase.head(10).to_csv(
    OUTPUT_DIR / "top_black_poverty_rate_increases.csv",
    index=False
)

poverty_decrease.head(10).to_csv(
    OUTPUT_DIR / "top_black_poverty_rate_decreases.csv",
    index=False
)

print("\nLargest increases in Black poverty rate:")
print(
    poverty_increase[
        ["GEOID", "Earlier Value", "Later Value",
         "Change", "Change MOE", "Change Assessment"]
    ].head(10).to_string(index=False)
)

print("\nLargest decreases in Black poverty rate:")
print(
    poverty_decrease[
        ["GEOID", "Earlier Value", "Later Value",
         "Change", "Change MOE", "Change Assessment"]
    ].head(10).to_string(index=False)
)


# --------------------------------------------------
# 3. PERSISTENT BLACK-WHITE POVERTY GAPS
# --------------------------------------------------

print("\nPERSISTENT BLACK-WHITE POVERTY GAPS")
print("=" * 70)

poverty_gap_columns = [
    "2010 Poverty Gap (pp)",
    "2019 Poverty Gap (pp)",
    "2024 Poverty Gap (pp)"
]

for column in poverty_gap_columns:
    master[column] = number(master[column])

master["Average Poverty Gap 2010–2024"] = (
    master[poverty_gap_columns].mean(axis=1)
)

master["Positive Poverty Gap Periods"] = (
    master[poverty_gap_columns] > 0
).sum(axis=1)

master["Positive Poverty Gap All Periods"] = (
    master["Positive Poverty Gap Periods"] == 3
)

persistent = master[
    master["Positive Poverty Gap All Periods"]
].copy()

persistent = persistent.sort_values(
    "Average Poverty Gap 2010–2024",
    ascending=False
)

persistent_output = persistent[
    [
        "GEOID",
        *poverty_gap_columns,
        "Average Poverty Gap 2010–2024",
        "Positive Poverty Gap Periods"
    ]
]

persistent_output.to_csv(
    OUTPUT_DIR / "persistent_poverty_gap_tracts.csv",
    index=False
)

print("Tracts with a positive poverty gap in all 3 periods:",
      len(persistent_output))

print("\nLargest average positive poverty gaps:")
print(persistent_output.head(10).to_string(index=False))


# --------------------------------------------------
# 4. HOMEOWNERSHIP GAP: NARROWING OR WIDENING
# --------------------------------------------------

print("\nHOMEOWNERSHIP GAP CHANGES")
print("=" * 70)

home_columns = [
    "2010 Homeownership Gap (pp)",
    "2019 Homeownership Gap (pp)",
    "2024 Homeownership Gap (pp)"
]

for column in home_columns:
    master[column] = number(master[column])

master["Absolute Gap 2010"] = master[home_columns[0]].abs()
master["Absolute Gap 2019"] = master[home_columns[1]].abs()
master["Absolute Gap 2024"] = master[home_columns[2]].abs()

master["Change in Absolute Gap 2010–2024"] = (
    master["Absolute Gap 2024"]
    - master["Absolute Gap 2010"]
)

master["Homeownership Gap Direction"] = np.select(
    [
        master["Change in Absolute Gap 2010–2024"] < 0,
        master["Change in Absolute Gap 2010–2024"] > 0
    ],
    [
        "Gap narrowed",
        "Gap widened"
    ],
    default="No change or unavailable"
)

home_gap = master[
    [
        "GEOID",
        *home_columns,
        "Absolute Gap 2010",
        "Absolute Gap 2019",
        "Absolute Gap 2024",
        "Change in Absolute Gap 2010–2024",
        "Homeownership Gap Direction"
    ]
].copy()

home_gap.to_csv(
    OUTPUT_DIR / "homeownership_gap_tract_trends.csv",
    index=False
)

narrowing = home_gap[
    home_gap["Homeownership Gap Direction"] == "Gap narrowed"
].sort_values("Change in Absolute Gap 2010–2024")

widening = home_gap[
    home_gap["Homeownership Gap Direction"] == "Gap widened"
].sort_values(
    "Change in Absolute Gap 2010–2024",
    ascending=False
)

print("Tracts where absolute gap narrowed:", len(narrowing))
print("Tracts where absolute gap widened:", len(widening))

print("\nLargest narrowing:")
print(narrowing.head(10).to_string(index=False))

print("\nLargest widening:")
print(widening.head(10).to_string(index=False))


# --------------------------------------------------
# 5. UNAVAILABLE OR UNCERTAIN INDICATORS
# --------------------------------------------------

print("\nTRACTS REQUIRING ADDITIONAL REVIEW")
print("=" * 70)

review_columns = [
    "2010 Black Poverty Rate MOE",
    "2019 Black Poverty Rate MOE",
    "2024 Black Poverty Rate MOE",
    "2010 Black Homeownership Rate MOE",
    "2019 Black Homeownership Rate MOE",
    "2024 Black Homeownership Rate MOE"
]

review = master[["GEOID"] + review_columns].copy()

review["Unavailable MOE Count"] = (
    review[review_columns].isna().sum(axis=1)
)

review["Requires Review"] = (
    review["Unavailable MOE Count"] > 0
)

review = review.sort_values(
    "Unavailable MOE Count",
    ascending=False
)

review.to_csv(
    OUTPUT_DIR / "tract_uncertainty_review.csv",
    index=False
)

print("Tracts with at least one unavailable MOE:",
      review["Requires Review"].sum())


# --------------------------------------------------
# 6. CREATE MASTER PRIORITY SUMMARY
# --------------------------------------------------

summary = pd.DataFrame({
    "Metric": [
        "Common comparison tracts",
        "Tracts with positive poverty gap in all periods",
        "Tracts where absolute homeownership gap narrowed",
        "Tracts where absolute homeownership gap widened",
        "Tracts with at least one unavailable Black rate MOE"
    ],
    "Result": [
        len(master),
        len(persistent),
        len(narrowing),
        len(widening),
        int(review["Requires Review"].sum())
    ]
})

summary.to_csv(
    OUTPUT_DIR / "neighborhood_priority_summary.csv",
    index=False
)

print("\nPRIORITY SUMMARY")
print("=" * 70)
print(summary.to_string(index=False))


# --------------------------------------------------
# FINAL OUTPUTS
# --------------------------------------------------

print("\nNEIGHBORHOOD ANALYSIS COMPLETE")
print("=" * 70)

print("Reports saved in:", OUTPUT_DIR)

print("""
Files created:
- common_tract_weighted_rates.csv
- top_black_poverty_rate_increases.csv
- top_black_poverty_rate_decreases.csv
- persistent_poverty_gap_tracts.csv
- homeownership_gap_tract_trends.csv
- tract_uncertainty_review.csv
- neighborhood_priority_summary.csv
""")
