
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/"
    "master_acs_comparison_2010_2019_2024_with_moes.csv"
)

OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / (
    "master_acs_comparison_with_uncertainty.csv"
)

QUALITY_FILE = OUTPUT_DIR / (
    "acs_rate_uncertainty_quality_report.csv"
)


# --------------------------------------------------
# ACS CONFIGURATION
# --------------------------------------------------

PERIODS = ["2010", "2019", "2024"]
RACES = ["white", "black"]

# ACS published MOEs are generally at the 90% confidence level.
# The Census Bureau's derived-estimate formulas can be applied
# directly to MOEs when all inputs use the same confidence level.


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def clean_numeric(series):
    """
    Convert numeric values to numbers.
    Negative values are treated as unavailable/sentinel values.
    """
    values = pd.to_numeric(series, errors="coerce")
    return values.where(values >= 0)


def get_column(df, column):
    if column not in df.columns:
        raise ValueError(f"Required column missing: {column}")

    return clean_numeric(df[column])


def proportion_moe(numerator, denominator, numerator_moe,
                   denominator_moe):
    """
    Calculate the ACS margin of error for a derived proportion.

    First use the Census derived-proportion formula:
        sqrt(MOE_num^2 - p^2 * MOE_den^2) / denominator

    If the radicand is negative, use the conservative ratio
    formula with a plus sign instead.
    
    Return the MOE in percentage points.
    """

    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    numerator_moe = pd.to_numeric(numerator_moe, errors="coerce")
    denominator_moe = pd.to_numeric(denominator_moe, errors="coerce")

    valid = (
        numerator.notna()
        & denominator.notna()
        & numerator_moe.notna()
        & denominator_moe.notna()
        & (numerator >= 0)
        & (denominator > 0)
        & (numerator_moe >= 0)
        & (denominator_moe >= 0)
    )

    result = pd.Series(np.nan, index=numerator.index, dtype=float)

    proportion = numerator[valid] / denominator[valid]

    radicand = (
        numerator_moe[valid] ** 2
        - (proportion ** 2) * (denominator_moe[valid] ** 2)
    )

    # Use the Census fallback formula when the first radicand
    # is negative.
    radicand = np.where(
        radicand >= 0,
        radicand,
        numerator_moe[valid] ** 2
        + (proportion ** 2) * (denominator_moe[valid] ** 2)
    )

    result.loc[valid] = (
        np.sqrt(radicand) / denominator[valid] * 100
    )

    return result


def difference_moe(moe_a, moe_b):
    """
    Approximate the MOE of a difference between two estimates.
    """
    moe_a = pd.to_numeric(moe_a, errors="coerce")
    moe_b = pd.to_numeric(moe_b, errors="coerce")

    valid = (
        moe_a.notna()
        & moe_b.notna()
        & (moe_a >= 0)
        & (moe_b >= 0)
    )

    result = pd.Series(np.nan, index=moe_a.index, dtype=float)

    result.loc[valid] = np.sqrt(
        moe_a[valid] ** 2 + moe_b[valid] ** 2
    )

    return result


def ratio_moe(numerator, denominator, numerator_moe,
              denominator_moe):
    """
    Calculate the MOE for a ratio where the numerator is not
    a subset of the denominator.

    Returns the MOE of the ratio expressed as a percentage.
    """

    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")
    numerator_moe = pd.to_numeric(numerator_moe, errors="coerce")
    denominator_moe = pd.to_numeric(denominator_moe, errors="coerce")

    valid = (
        numerator.notna()
        & denominator.notna()
        & numerator_moe.notna()
        & denominator_moe.notna()
        & (numerator >= 0)
        & (denominator > 0)
        & (numerator_moe >= 0)
        & (denominator_moe >= 0)
    )

    result = pd.Series(np.nan, index=numerator.index, dtype=float)

    ratio = numerator[valid] / denominator[valid]

    result.loc[valid] = (
        np.sqrt(
            numerator_moe[valid] ** 2
            + ratio ** 2 * denominator_moe[valid] ** 2
        )
        / denominator[valid]
        * 100
    )

    return result


# --------------------------------------------------
# LOAD MASTER DATASET
# --------------------------------------------------

print("\nCALCULATING ACS RATE UNCERTAINTY")
print("=" * 65)

df = pd.read_csv(
    INPUT_FILE,
    dtype={"GEOID": str}
)

df["GEOID"] = df["GEOID"].str.zfill(11)

if df["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs found.")

print("Tracts loaded:", len(df))


# --------------------------------------------------
# CALCULATE POVERTY AND HOUSING RATE MOEs
# --------------------------------------------------

quality_rows = []

for period in PERIODS:

    print(f"\nProcessing {period}...")

    for race in RACES:

        # ------------------------------------------
        # POVERTY RATE MOE
        # ------------------------------------------

        prefix = f"{period} {race}_poverty"

        total = get_column(df, f"{prefix} Total")
        below = get_column(df, f"{prefix} Below Poverty")

        total_moe = get_column(df, f"{prefix} Total MOE")
        below_moe = get_column(df, f"{prefix} Below Poverty MOE")

        rate_column = f"{period} {race.title()} Poverty Rate"
        moe_column = f"{period} {race.title()} Poverty Rate MOE"

        df[moe_column] = proportion_moe(
            below,
            total,
            below_moe,
            total_moe
        )

        quality_rows.append({
            "Period": period,
            "Race": race.title(),
            "Indicator": "Poverty",
            "Valid Rate MOEs": df[moe_column].notna().sum(),
            "Unavailable Rate MOEs": df[moe_column].isna().sum()
        })

        # ------------------------------------------
        # HOMEOWNERSHIP RATE MOE
        # ------------------------------------------

        prefix = f"{period} {race}_housing"

        total = get_column(df, f"{prefix} Total")
        owner = get_column(df, f"{prefix} Owner Occupied")

        total_moe = get_column(df, f"{prefix} Total MOE")
        owner_moe = get_column(df, f"{prefix} Owner Occupied MOE")

        moe_column = (
            f"{period} {race.title()} Homeownership Rate MOE"
        )

        df[moe_column] = proportion_moe(
            owner,
            total,
            owner_moe,
            total_moe
        )

        quality_rows.append({
            "Period": period,
            "Race": race.title(),
            "Indicator": "Homeownership",
            "Valid Rate MOEs": df[moe_column].notna().sum(),
            "Unavailable Rate MOEs": df[moe_column].isna().sum()
        })


    # --------------------------------------------------
    # GAP MOEs
    # --------------------------------------------------

    white_poverty_moe = df[
        f"{period} White Poverty Rate MOE"
    ]

    black_poverty_moe = df[
        f"{period} Black Poverty Rate MOE"
    ]

    white_home_moe = df[
        f"{period} White Homeownership Rate MOE"
    ]

    black_home_moe = df[
        f"{period} Black Homeownership Rate MOE"
    ]

    df[f"{period} Poverty Gap MOE"] = difference_moe(
        black_poverty_moe,
        white_poverty_moe
    )

    df[f"{period} Homeownership Gap MOE"] = difference_moe(
        black_home_moe,
        white_home_moe
    )


    # --------------------------------------------------
    # PARITY RATIO MOEs
    # --------------------------------------------------

    df[f"{period} Poverty Parity Ratio MOE"] = ratio_moe(
        df[f"{period} Black Poverty Rate"],
        df[f"{period} White Poverty Rate"],
        black_poverty_moe,
        white_poverty_moe
    )

    df[f"{period} Homeownership Parity Ratio MOE"] = ratio_moe(
        df[f"{period} Black Homeownership Rate"],
        df[f"{period} White Homeownership Rate"],
        black_home_moe,
        white_home_moe
    )


# --------------------------------------------------
# ZERO DENOMINATOR AND INVALID VALUE REVIEW
# --------------------------------------------------

print("\nDENOMINATOR QUALITY REVIEW")
print("=" * 65)

denominator_rows = []

for period in PERIODS:

    for race in RACES:

        for indicator in ["poverty", "housing"]:

            column = f"{period} {race}_{indicator} Total"

            raw = pd.to_numeric(df[column], errors="coerce")

            denominator_rows.append({
                "Period": period,
                "Race": race.title(),
                "Indicator": indicator.title(),
                "Zero Denominators": (raw == 0).sum(),
                "Negative or Sentinel Values": (raw < 0).sum(),
                "Missing Values": raw.isna().sum()
            })

denominator_report = pd.DataFrame(denominator_rows)

print(denominator_report.to_string(index=False))


# --------------------------------------------------
# MOE SUMMARY
# --------------------------------------------------

quality = pd.DataFrame(quality_rows)

print("\nRATE MOE AVAILABILITY")
print("=" * 65)
print(quality.to_string(index=False))


# --------------------------------------------------
# CHECK DERIVED ESTIMATES
# --------------------------------------------------

print("\nDERIVED MOE SUMMARY")
print("=" * 65)

derived_moe_columns = [
    column for column in df.columns
    if column.endswith("MOE")
]

for column in derived_moe_columns:

    if "Rate MOE" in column or "Gap MOE" in column or "Ratio MOE" in column:

        valid_count = df[column].notna().sum()

        print(
            f"{column}: {valid_count} valid, "
            f"{len(df) - valid_count} unavailable"
        )


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = df.sort_values("GEOID")

df.to_csv(OUTPUT_FILE, index=False)

quality.to_csv(QUALITY_FILE, index=False)

denominator_report.to_csv(
    OUTPUT_DIR / "acs_denominator_quality_report.csv",
    index=False
)

print("\nUNCERTAINTY CALCULATION COMPLETE")
print("=" * 65)

print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\nSaved files:")
print(OUTPUT_FILE)
print(QUALITY_FILE)
print(OUTPUT_DIR / "acs_denominator_quality_report.csv")
