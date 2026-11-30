
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/"
    "master_acs_comparison_with_uncertainty.csv"
)

OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / "acs_uncertainty_validation.csv"
SUMMARY_FILE = OUTPUT_DIR / "acs_uncertainty_validation_summary.csv"

PERIODS = ["2010", "2019", "2024"]


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("\nACS UNCERTAINTY VALIDATION")
print("=" * 65)

df = pd.read_csv(INPUT_FILE, dtype={"GEOID": str})
df["GEOID"] = df["GEOID"].str.zfill(11)

if df["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs found.")

print("Tracts loaded:", len(df))


# --------------------------------------------------
# VALIDATE MOE VALUES
# --------------------------------------------------

quality_rows = []

for period in PERIODS:

    for indicator in [
        "White Poverty Rate MOE",
        "Black Poverty Rate MOE",
        "White Homeownership Rate MOE",
        "Black Homeownership Rate MOE",
        "Poverty Gap MOE",
        "Homeownership Gap MOE",
        "Poverty Parity Ratio MOE",
        "Homeownership Parity Ratio MOE"
    ]:

        column = f"{period} {indicator}"
        values = pd.to_numeric(df[column], errors="coerce")

        quality_rows.append({
            "Period": period,
            "Measure": indicator,
            "Available": values.notna().sum(),
            "Unavailable": values.isna().sum(),
            "Negative MOEs": (values < 0).sum(),
            "Infinite Values": np.isinf(values).sum()
        })


quality = pd.DataFrame(quality_rows)


# --------------------------------------------------
# BUILD RACIAL GAP CONFIDENCE INTERVALS
# --------------------------------------------------

for period in PERIODS:

    for indicator in ["Poverty", "Homeownership"]:

        gap_column = f"{period} {indicator} Gap (pp)"
        moe_column = f"{period} {indicator} Gap MOE"

        gap = pd.to_numeric(df[gap_column], errors="coerce")
        moe = pd.to_numeric(df[moe_column], errors="coerce")

        lower = gap - moe
        upper = gap + moe

        df[f"{period} {indicator} Gap Lower 90%"] = lower
        df[f"{period} {indicator} Gap Upper 90%"] = upper

        status = pd.Series(
            "Unavailable",
            index=df.index,
            dtype="object"
        )

        valid = gap.notna() & moe.notna()

        status.loc[valid & (lower > 0)] = (
            "Positive gap distinguishable from zero"
        )

        status.loc[valid & (upper < 0)] = (
            "Negative gap distinguishable from zero"
        )

        status.loc[
            valid & (lower <= 0) & (upper >= 0)
        ] = "Gap not distinguishable from zero"

        df[f"{period} {indicator} Gap Assessment"] = status


# --------------------------------------------------
# BUILD PARITY RATIO CONFIDENCE INTERVALS
# --------------------------------------------------

for period in PERIODS:

    for indicator in ["Poverty", "Homeownership"]:

        ratio_column = f"{period} {indicator} Parity Ratio"
        moe_column = f"{period} {indicator} Parity Ratio MOE"

        ratio = pd.to_numeric(
            df[ratio_column],
            errors="coerce"
        )

        moe = pd.to_numeric(
            df[moe_column],
            errors="coerce"
        )

        lower = ratio - moe
        upper = ratio + moe

        df[f"{period} {indicator} Parity Lower 90%"] = lower
        df[f"{period} {indicator} Parity Upper 90%"] = upper

        status = pd.Series(
            "Unavailable",
            index=df.index,
            dtype="object"
        )

        valid = ratio.notna() & moe.notna()

        status.loc[valid & (lower > 100)] = (
            "Above parity distinguishable from 100"
        )

        status.loc[valid & (upper < 100)] = (
            "Below parity distinguishable from 100"
        )

        status.loc[
            valid & (lower <= 100) & (upper >= 100)
        ] = "Parity not distinguishable from 100"

        df[f"{period} {indicator} Parity Assessment"] = status


# --------------------------------------------------
# SUMMARIZE GAP ASSESSMENTS
# --------------------------------------------------

summary_rows = []

for period in PERIODS:

    for indicator in ["Poverty", "Homeownership"]:

        column = f"{period} {indicator} Gap Assessment"

        counts = df[column].value_counts()

        summary_rows.append({
            "Period": period,
            "Indicator": indicator,
            "Positive Gap": counts.get(
                "Positive gap distinguishable from zero", 0
            ),
            "Negative Gap": counts.get(
                "Negative gap distinguishable from zero", 0
            ),
            "Not Distinguishable": counts.get(
                "Gap not distinguishable from zero", 0
            ),
            "Unavailable": counts.get("Unavailable", 0)
        })

summary = pd.DataFrame(summary_rows)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\nMOE VALIDATION")
print("=" * 65)
print(quality.to_string(index=False))

print("\nRACIAL GAP ASSESSMENTS")
print("=" * 65)
print(summary.to_string(index=False))


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

df.to_csv(OUTPUT_FILE, index=False)
quality.to_csv(
    OUTPUT_DIR / "acs_moe_validation_details.csv",
    index=False
)
summary.to_csv(SUMMARY_FILE, index=False)

print("\nVALIDATION COMPLETE")
print("=" * 65)

print("Tracts:", len(df))
print("Columns:", len(df.columns))

print("\nSaved files:")
print(OUTPUT_FILE)
print(OUTPUT_DIR / "acs_moe_validation_details.csv")
print(SUMMARY_FILE)
