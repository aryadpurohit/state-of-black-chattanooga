
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/acs_uncertainty_validation.csv"
)

OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / "acs_changes_over_time.csv"
SUMMARY_FILE = OUTPUT_DIR / "acs_changes_over_time_summary.csv"

PERIODS = [
    ("2010", "2019"),
    ("2019", "2024"),
    ("2010", "2024")
]


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("\nACS CHANGE OVER TIME ANALYSIS")
print("=" * 70)

df = pd.read_csv(INPUT_FILE, dtype={"GEOID": str})
df["GEOID"] = df["GEOID"].str.zfill(11)

if df["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs found.")

print("Tracts loaded:", len(df))


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def calculate_change(data, earlier, later, measure, moe_measure):

    earlier_value = pd.to_numeric(
        data[f"{earlier} {measure}"], errors="coerce"
    )

    later_value = pd.to_numeric(
        data[f"{later} {measure}"], errors="coerce"
    )

    earlier_moe = pd.to_numeric(
        data[f"{earlier} {moe_measure}"], errors="coerce"
    )

    later_moe = pd.to_numeric(
        data[f"{later} {moe_measure}"], errors="coerce"
    )

    change = later_value - earlier_value

    # Approximate MOE for a difference between non-overlapping
    # ACS 5-year estimate periods.
    change_moe = np.sqrt(
        earlier_moe ** 2 + later_moe ** 2
    )

    lower = change - change_moe
    upper = change + change_moe

    assessment = pd.Series(
        "Unavailable",
        index=data.index,
        dtype="object"
    )

    valid = (
        change.notna()
        & change_moe.notna()
        & np.isfinite(change)
        & np.isfinite(change_moe)
    )

    assessment.loc[valid & (lower > 0)] = (
        "Increase distinguishable from zero"
    )

    assessment.loc[valid & (upper < 0)] = (
        "Decrease distinguishable from zero"
    )

    assessment.loc[
        valid & (lower <= 0) & (upper >= 0)
    ] = "Change not distinguishable from zero"

    return change, change_moe, lower, upper, assessment


# --------------------------------------------------
# MEASURES TO COMPARE
# --------------------------------------------------

MEASURES = [
    ("White Poverty Rate", "White Poverty Rate MOE"),
    ("Black Poverty Rate", "Black Poverty Rate MOE"),
    ("White Homeownership Rate", "White Homeownership Rate MOE"),
    ("Black Homeownership Rate", "Black Homeownership Rate MOE"),
    ("Poverty Gap (pp)", "Poverty Gap MOE"),
    ("Homeownership Gap (pp)", "Homeownership Gap MOE"),
    ("Poverty Parity Ratio", "Poverty Parity Ratio MOE"),
    ("Homeownership Parity Ratio", "Homeownership Parity Ratio MOE")
]


# --------------------------------------------------
# CALCULATE TRACT-LEVEL CHANGES
# --------------------------------------------------

results = []

for earlier, later in PERIODS:

    print(f"\nComparing {earlier} to {later}...")

    for measure, moe_measure in MEASURES:

        change, moe, lower, upper, assessment = calculate_change(
            df,
            earlier,
            later,
            measure,
            moe_measure
        )

        temp = pd.DataFrame({
            "GEOID": df["GEOID"],
            "Earlier Period": earlier,
            "Later Period": later,
            "Measure": measure,
            "Earlier Value": pd.to_numeric(
                df[f"{earlier} {measure}"], errors="coerce"
            ),
            "Later Value": pd.to_numeric(
                df[f"{later} {measure}"], errors="coerce"
            ),
            "Change": change,
            "Change MOE": moe,
            "Lower 90%": lower,
            "Upper 90%": upper,
            "Change Assessment": assessment
        })

        results.append(temp)


# --------------------------------------------------
# COMBINE RESULTS
# --------------------------------------------------

changes = pd.concat(results, ignore_index=True)


# --------------------------------------------------
# BUILD SUMMARY
# --------------------------------------------------

summary_rows = []

for (earlier, later), group in changes.groupby(
    ["Earlier Period", "Later Period"]
):

    for measure, measure_group in group.groupby("Measure"):

        counts = measure_group[
            "Change Assessment"
        ].value_counts()

        summary_rows.append({
            "Earlier Period": earlier,
            "Later Period": later,
            "Measure": measure,
            "Increase": counts.get(
                "Increase distinguishable from zero", 0
            ),
            "Decrease": counts.get(
                "Decrease distinguishable from zero", 0
            ),
            "Not Distinguishable": counts.get(
                "Change not distinguishable from zero", 0
            ),
            "Unavailable": counts.get("Unavailable", 0),
            "Available Changes": measure_group["Change"].notna().sum()
        })

summary = pd.DataFrame(summary_rows)


# --------------------------------------------------
# DISPLAY KEY FINDINGS
# --------------------------------------------------

print("\nKEY RACIAL GAP CHANGES")
print("=" * 70)

key_measures = [
    "Poverty Gap (pp)",
    "Homeownership Gap (pp)",
    "Poverty Parity Ratio",
    "Homeownership Parity Ratio"
]

key_summary = summary[
    summary["Measure"].isin(key_measures)
]

print(key_summary.to_string(index=False))


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

changes.to_csv(OUTPUT_FILE, index=False)
summary.to_csv(SUMMARY_FILE, index=False)

print("\nCHANGE ANALYSIS COMPLETE")
print("=" * 70)

print("Tracts:", len(df))
print("Comparisons:", len(PERIODS))
print("Measures:", len(MEASURES))
print("Total result rows:", len(changes))

print("\nSaved files:")
print(OUTPUT_FILE)
print(SUMMARY_FILE)
