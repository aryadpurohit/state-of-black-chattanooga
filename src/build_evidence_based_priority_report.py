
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

print("\nEVIDENCE-BASED NEIGHBORHOOD PRIORITY ANALYSIS")
print("=" * 70)

master = pd.read_csv(
    MASTER_FILE,
    dtype={"GEOID": str}
)

changes = pd.read_csv(
    CHANGES_FILE,
    dtype={"GEOID": str}
)

master["GEOID"] = master["GEOID"].str.zfill(11)
changes["GEOID"] = changes["GEOID"].str.zfill(11)

if master["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs in master dataset.")

if changes.duplicated(
    subset=["GEOID", "Earlier Period", "Later Period", "Measure"]
).any():
    raise ValueError("Duplicate tract-period-measure records found.")

if len(master) != 77:
    raise ValueError(
        f"Expected 77 tracts, found {len(master)}."
    )

print("Master dataset tracts:", len(master))
print("Change records:", len(changes))


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def numeric(column):
    return pd.to_numeric(master[column], errors="coerce")


def require_columns(data, columns, label):

    missing = [
        column for column in columns
        if column not in data.columns
    ]

    if missing:
        print(f"\nMissing columns in {label}:")
        for column in missing:
            print(" -", column)

        raise ValueError("Required columns are missing.")


# --------------------------------------------------
# 1. PERSISTENT POVERTY GAP ANALYSIS
# --------------------------------------------------

print("\n1. PERSISTENT POVERTY GAP ANALYSIS")
print("=" * 70)

periods = ["2010", "2019", "2024"]

required = []

for period in periods:
    required.extend([
        f"{period} Poverty Gap (pp)",
        f"{period} Poverty Gap MOE",
        f"{period} Poverty Gap Assessment",
        f"{period} black_poverty Total"
    ])

require_columns(master, required, "master dataset")

priority = master[["GEOID"]].copy()

for period in periods:

    priority[f"{period} Poverty Gap"] = numeric(
        f"{period} Poverty Gap (pp)"
    )

    priority[f"{period} Poverty Gap MOE"] = numeric(
        f"{period} Poverty Gap MOE"
    )

    priority[f"{period} Black Poverty Denominator"] = numeric(
        f"{period} black_poverty Total"
    )

    priority[f"{period} Positive Gap"] = (
        priority[f"{period} Poverty Gap"] > 0
    )

    priority[f"{period} Gap Distinguishable"] = (
        master[f"{period} Poverty Gap Assessment"]
        == "Positive gap distinguishable from zero"
    )

    priority[f"{period} Gap Assessment"] = (
        master[f"{period} Poverty Gap Assessment"]
    )


priority["Positive Gap Period Count"] = (
    priority[
        [f"{period} Positive Gap" for period in periods]
    ].sum(axis=1)
)

priority["Distinguishable Positive Gap Count"] = (
    priority[
        [f"{period} Gap Distinguishable" for period in periods]
    ].sum(axis=1)
)

priority["Persistent Positive Gap"] = (
    priority["Positive Gap Period Count"] == 3
)

priority["Persistent Distinguishable Gap"] = (
    priority["Persistent Positive Gap"]
    & (priority["Distinguishable Positive Gap Count"] >= 2)
)

priority["Average Poverty Gap"] = priority[
    [f"{period} Poverty Gap" for period in periods]
].mean(axis=1)

priority["Minimum Black Poverty Denominator"] = priority[
    [
        f"{period} Black Poverty Denominator"
        for period in periods
    ]
].min(axis=1)

priority["Minimum Available Gap MOE"] = priority[
    [
        f"{period} Poverty Gap MOE"
        for period in periods
    ]
].min(axis=1)


# --------------------------------------------------
# 2. EMERGING POVERTY GAP CONCERNS
# --------------------------------------------------

print("\n2. EMERGING POVERTY GAP CONCERNS")
print("=" * 70)

gap_changes = changes[
    (changes["Measure"] == "Poverty Gap (pp)")
    & (changes["Earlier Period"].astype(str) == "2019")
    & (changes["Later Period"].astype(str) == "2024")
].copy()

gap_changes["Later Value"] = pd.to_numeric(
    gap_changes["Later Value"], errors="coerce"
)

gap_changes["Change"] = pd.to_numeric(
    gap_changes["Change"], errors="coerce"
)

gap_changes["Change MOE"] = pd.to_numeric(
    gap_changes["Change MOE"], errors="coerce"
)

gap_changes["Gap Increased Significantly"] = (
    gap_changes["Change Assessment"]
    == "Increase distinguishable from zero"
)

gap_changes["Positive Gap in 2024"] = (
    gap_changes["Later Value"] > 0
)

gap_changes["Emerging Poverty Gap Concern"] = (
    gap_changes["Gap Increased Significantly"]
    & gap_changes["Positive Gap in 2024"]
)

gap_changes = gap_changes[
    [
        "GEOID",
        "Earlier Value",
        "Later Value",
        "Change",
        "Change MOE",
        "Change Assessment",
        "Emerging Poverty Gap Concern"
    ]
].rename(columns={
    "Earlier Value": "2019 Poverty Gap",
    "Later Value": "2024 Poverty Gap",
    "Change": "Poverty Gap Change 2019–2024",
    "Change MOE": "Poverty Gap Change MOE",
    "Change Assessment": "Poverty Gap Change Assessment"
})

# Only merge newly calculated change fields.
# The original 2019 and 2024 poverty gap columns
# are already present in priority.

gap_changes = gap_changes[
    [
        "GEOID",
        "Poverty Gap Change 2019–2024",
        "Poverty Gap Change MOE",
        "Poverty Gap Change Assessment",
        "Emerging Poverty Gap Concern"
    ]
]

priority = priority.merge(
    gap_changes,
    on="GEOID",
    how="left",
    validate="one_to_one"
)


# --------------------------------------------------
# 3. BLACK POVERTY RATE INCREASES
# --------------------------------------------------

print("\n3. BLACK POVERTY RATE INCREASES")
print("=" * 70)

black_changes = changes[
    (changes["Measure"] == "Black Poverty Rate")
    & (changes["Earlier Period"].astype(str) == "2019")
    & (changes["Later Period"].astype(str) == "2024")
].copy()

black_changes["Black Poverty Rate Increase"] = (
    black_changes["Change Assessment"]
    == "Increase distinguishable from zero"
)

black_changes = black_changes[
    [
        "GEOID",
        "Earlier Value",
        "Later Value",
        "Change",
        "Change MOE",
        "Change Assessment",
        "Black Poverty Rate Increase"
    ]
].rename(columns={
    "Earlier Value": "Black Poverty Rate 2019",
    "Later Value": "Black Poverty Rate 2024",
    "Change": "Black Poverty Rate Change 2019–2024",
    "Change MOE": "Black Poverty Rate Change MOE",
    "Change Assessment": "Black Poverty Rate Change Assessment"
})

priority = priority.merge(
    black_changes,
    on="GEOID",
    how="left",
    validate="one_to_one"
)


# --------------------------------------------------
# 4. HOMEOWNERSHIP GAP ANALYSIS
# --------------------------------------------------

print("\n4. HOMEOWNERSHIP GAP ANALYSIS")
print("=" * 70)

for period in periods:

    priority[f"{period} Homeownership Gap"] = numeric(
        f"{period} Homeownership Gap (pp)"
    )

    priority[f"{period} Homeownership Gap MOE"] = numeric(
        f"{period} Homeownership Gap MOE"
    )

priority["Absolute Homeownership Gap 2010"] = (
    priority["2010 Homeownership Gap"].abs()
)

priority["Absolute Homeownership Gap 2019"] = (
    priority["2019 Homeownership Gap"].abs()
)

priority["Absolute Homeownership Gap 2024"] = (
    priority["2024 Homeownership Gap"].abs()
)

priority["Absolute Homeownership Gap Change"] = (
    priority["Absolute Homeownership Gap 2024"]
    - priority["Absolute Homeownership Gap 2010"]
)

priority["Homeownership Gap Direction"] = np.select(
    [
        priority["Absolute Homeownership Gap Change"] < 0,
        priority["Absolute Homeownership Gap Change"] > 0
    ],
    [
        "Absolute gap narrowed",
        "Absolute gap widened"
    ],
    default="No change or unavailable"
)


# --------------------------------------------------
# 5. CLASSIFY TRACTS
# --------------------------------------------------

priority["Priority Category"] = (
    "Monitor / insufficient evidence"
)

priority.loc[
    priority["Persistent Positive Gap"],
    "Priority Category"
] = "Persistent poverty gap"

priority.loc[
    priority["Emerging Poverty Gap Concern"].fillna(False),
    "Priority Category"
] = "Emerging poverty gap concern"

priority.loc[
    priority["Persistent Distinguishable Gap"],
    "Priority Category"
] = "High-priority persistent disparity"


# --------------------------------------------------
# 6. SORT AND SAVE TRACT-LEVEL REPORT
# --------------------------------------------------

priority = priority.sort_values(
    [
        "Persistent Distinguishable Gap",
        "Emerging Poverty Gap Concern",
        "Average Poverty Gap"
    ],
    ascending=[False, False, False]
)

priority_file = (
    OUTPUT_DIR / "evidence_based_tract_priority_report.csv"
)

priority.to_csv(priority_file, index=False)


# --------------------------------------------------
# 7. BUILD CATEGORY SUMMARY
# --------------------------------------------------

summary = pd.DataFrame([
    {
        "Category": "High-priority persistent disparity",
        "Tracts": (
            priority["Priority Category"]
            == "High-priority persistent disparity"
        ).sum()
    },
    {
        "Category": "Emerging poverty gap concern",
        "Tracts": (
            priority["Priority Category"]
            == "Emerging poverty gap concern"
        ).sum()
    },
    {
        "Category": "Persistent poverty gap",
        "Tracts": (
            priority["Priority Category"]
            == "Persistent poverty gap"
        ).sum()
    },
    {
        "Category": "Monitor / insufficient evidence",
        "Tracts": (
            priority["Priority Category"]
            == "Monitor / insufficient evidence"
        ).sum()
    }
])

summary_file = (
    OUTPUT_DIR / "evidence_based_priority_summary.csv"
)

summary.to_csv(summary_file, index=False)


# --------------------------------------------------
# 8. DISPLAY HIGH-PRIORITY TRACTS
# --------------------------------------------------

print("\nPRIORITY CATEGORY SUMMARY")
print("=" * 70)

print(summary.to_string(index=False))

print("\nHIGH-PRIORITY TRACTS")
print("=" * 70)

high_priority = priority[
    priority["Priority Category"]
    == "High-priority persistent disparity"
]

display_columns = [
    "GEOID",
    "2010 Poverty Gap",
    "2019 Poverty Gap",
    "2024 Poverty Gap",
    "Distinguishable Positive Gap Count",
    "Minimum Black Poverty Denominator"
]

if len(high_priority) > 0:
    print(
        high_priority[display_columns].to_string(index=False)
    )
else:
    print("No tracts met the high-priority criteria.")


# --------------------------------------------------
# 9. DISPLAY EMERGING POVERTY GAP CONCERNS
# --------------------------------------------------

print("\nEMERGING POVERTY GAP CONCERNS")
print("=" * 70)

emerging = priority[
    priority["Emerging Poverty Gap Concern"].fillna(False)
]

emerging_columns = [
    "GEOID",
    "2019 Poverty Gap",
    "2024 Poverty Gap",
    "Poverty Gap Change 2019–2024",
    "Poverty Gap Change Assessment"
]

if len(emerging) > 0:
    print(
        emerging[emerging_columns].to_string(index=False)
    )
else:
    print("No emerging poverty gap concerns identified.")


# --------------------------------------------------
# 10. FINAL VALIDATION
# --------------------------------------------------

print("\nFINAL VALIDATION")
print("=" * 70)

print("Total tracts:", len(priority))
print("Unique GEOIDs:", priority["GEOID"].nunique())
print("Missing priority categories:",
      priority["Priority Category"].isna().sum())

if len(priority) != 77:
    raise ValueError("Unexpected number of tracts in final report.")

if priority["GEOID"].nunique() != 77:
    raise ValueError("Final report contains duplicate GEOIDs.")


# --------------------------------------------------
# FINAL OUTPUTS
# --------------------------------------------------

print("\nPRIORITY REPORT COMPLETE")
print("=" * 70)

print("Saved files:")
print(priority_file)
print(summary_file)
