
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

COMMON_FILE = Path(
    "data/processed/common_tract_geoids.csv"
)

OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / "master_acs_comparison_2010_2019_2024.csv"
QUALITY_FILE = OUTPUT_DIR / "master_acs_comparison_quality_report.csv"


# --------------------------------------------------
# DATASET CONFIGURATION
# --------------------------------------------------

DATASETS = {
    "2010": {
        "white_poverty": {
            "file": "data/raw/acs_2010_acs5/white_poverty_2010.csv",
            "total": "B17001A_001E",
            "total_moe": "B17001A_001M",
            "numerator": "B17001A_002E",
            "numerator_moe": "B17001A_002M"
        },
        "black_poverty": {
            "file": "data/raw/acs_2010_acs5/black_poverty_2010.csv",
            "total": "B17001B_001E",
            "total_moe": "B17001B_001M",
            "numerator": "B17001B_002E",
            "numerator_moe": "B17001B_002M"
        },
        "white_housing": {
            "file": "data/raw/acs_2010_acs5/white_housing_2010.csv",
            "total": "B25003A_001E",
            "total_moe": "B25003A_001M",
            "owner": "B25003A_002E",
            "owner_moe": "B25003A_002M",
            "renter": "B25003A_003E",
            "renter_moe": "B25003A_003M"
        },
        "black_housing": {
            "file": "data/raw/acs_2010_acs5/black_housing_2010.csv",
            "total": "B25003B_001E",
            "total_moe": "B25003B_001M",
            "owner": "B25003B_002E",
            "owner_moe": "B25003B_002M",
            "renter": "B25003B_003E",
            "renter_moe": "B25003B_003M"
        }
    },

    "2019": {
        "white_poverty": {
            "file": "data/raw/acs_2019/white_poverty_2019.csv",
            "total": "B17001A_001E",
            "total_moe": "B17001A_001M",
            "numerator": "B17001A_002E",
            "numerator_moe": "B17001A_002M"
        },
        "black_poverty": {
            "file": "data/raw/acs_2019/black_poverty_2019.csv",
            "total": "B17001B_001E",
            "total_moe": "B17001B_001M",
            "numerator": "B17001B_002E",
            "numerator_moe": "B17001B_002M"
        },
        "white_housing": {
            "file": "data/raw/acs_2019/white_housing_2019.csv",
            "total": "B25003A_001E",
            "total_moe": "B25003A_001M",
            "owner": "B25003A_002E",
            "owner_moe": "B25003A_002M",
            "renter": "B25003A_003E",
            "renter_moe": "B25003A_003M"
        },
        "black_housing": {
            "file": "data/raw/acs_2019/black_housing_2019.csv",
            "total": "B25003B_001E",
            "total_moe": "B25003B_001M",
            "owner": "B25003B_002E",
            "owner_moe": "B25003B_002M",
            "renter": "B25003B_003E",
            "renter_moe": "B25003B_003M"
        }
    },

    "2024": {
        "white_poverty": {
            "file": "data/raw/acs_2024/white_poverty.csv",
            "total": "B17001A_001E",
            "numerator": "B17001A_002E"
        },
        "black_poverty": {
            "file": "data/raw/acs_2024/black_poverty.csv",
            "total": "B17001B_001E",
            "numerator": "B17001B_002E"
        },
        "white_housing": {
            "file": "data/raw/acs_2024/white_housing.csv",
            "total": "B25003A_001E",
            "owner": "B25003A_002E",
            "renter": "B25003A_003E"
        },
        "black_housing": {
            "file": "data/raw/acs_2024/black_housing.csv",
            "total": "B25003B_001E",
            "owner": "B25003B_002E",
            "renter": "B25003B_003E"
        }
    }
}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def load_dataset(period, indicator, config):

    path = Path(config["file"])

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    df = pd.read_csv(path, dtype={"GEOID": str})

    if "GEOID" not in df.columns:
        raise ValueError(f"GEOID missing from {path}")

    df["GEOID"] = df["GEOID"].str.zfill(11)

    if df["GEOID"].duplicated().any():
        raise ValueError(f"Duplicate GEOIDs in {path}")

    output = pd.DataFrame()
    output["GEOID"] = df["GEOID"]

    # Standardize all estimate and MOE column names.
    column_mapping = {
        "total": "Total",
        "total_moe": "Total MOE",
        "numerator": "Below Poverty",
        "numerator_moe": "Below Poverty MOE",
        "owner": "Owner Occupied",
        "owner_moe": "Owner Occupied MOE",
        "renter": "Renter Occupied",
        "renter_moe": "Renter Occupied MOE"
    }

    for source_key, standard_name in column_mapping.items():

        if source_key not in config:
            continue

        source_column = config[source_key]

        if source_column not in df.columns:
            raise ValueError(
                f"Missing column {source_column} in {path}"
            )

        output[f"{period} {indicator} {standard_name}"] = (
            pd.to_numeric(df[source_column], errors="coerce")
        )

    return output


def calculate_rate(numerator, denominator):

    numerator = pd.to_numeric(numerator, errors="coerce")
    denominator = pd.to_numeric(denominator, errors="coerce")

    return (
        numerator / denominator * 100
    ).where(denominator > 0)


def calculate_ratio(black_rate, white_rate):

    return (
        black_rate / white_rate * 100
    ).where(white_rate > 0)


# --------------------------------------------------
# LOAD COMMON GEOGRAPHY
# --------------------------------------------------

print("\nBUILDING MASTER ACS COMPARISON DATASET")
print("=" * 65)

common = pd.read_csv(
    COMMON_FILE,
    dtype={"GEOID": str}
)

common["GEOID"] = common["GEOID"].str.zfill(11)

if common["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs in common geography file.")

master = common[["GEOID"]].copy()

print(f"Common comparison tracts: {len(master)}")


# --------------------------------------------------
# LOAD AND MERGE ALL RAW DATASETS
# --------------------------------------------------

for period, indicators in DATASETS.items():

    print(f"\nProcessing {period} ACS data...")

    for indicator, config in indicators.items():

        print(f"  Loading {indicator}...")

        data = load_dataset(period, indicator, config)

        master = master.merge(
            data,
            on="GEOID",
            how="left",
            validate="one_to_one"
        )


# --------------------------------------------------
# CALCULATE POVERTY AND HOUSING RATES
# --------------------------------------------------

for period in DATASETS:

    print(f"Calculating {period} indicators...")

    # Poverty rates
    for race in ["white", "black"]:

        total = master[
            f"{period} {race}_poverty Total"
        ]

        below = master[
            f"{period} {race}_poverty Below Poverty"
        ]

        master[
            f"{period} {race.title()} Poverty Rate"
        ] = calculate_rate(below, total)

    # Housing rates
    for race in ["white", "black"]:

        total = master[
            f"{period} {race}_housing Total"
        ]

        owner = master[
            f"{period} {race}_housing Owner Occupied"
        ]

        renter = master[
            f"{period} {race}_housing Renter Occupied"
        ]

        master[
            f"{period} {race.title()} Homeownership Rate"
        ] = calculate_rate(owner, total)

        master[
            f"{period} {race.title()} Renter Rate"
        ] = calculate_rate(renter, total)

    # Poverty gap: Black rate minus White rate
    master[f"{period} Poverty Gap (pp)"] = (
        master[f"{period} Black Poverty Rate"]
        - master[f"{period} White Poverty Rate"]
    )

    # Poverty parity ratio
    master[f"{period} Poverty Parity Ratio"] = calculate_ratio(
        master[f"{period} Black Poverty Rate"],
        master[f"{period} White Poverty Rate"]
    )

    # Homeownership gap: Black rate minus White rate
    master[f"{period} Homeownership Gap (pp)"] = (
        master[f"{period} Black Homeownership Rate"]
        - master[f"{period} White Homeownership Rate"]
    )

    # Homeownership parity ratio
    master[f"{period} Homeownership Parity Ratio"] = calculate_ratio(
        master[f"{period} Black Homeownership Rate"],
        master[f"{period} White Homeownership Rate"]
    )


# --------------------------------------------------
# DATA QUALITY CHECKS
# --------------------------------------------------

print("\nDATA QUALITY CHECKS")
print("=" * 65)

quality_rows = []

for period in DATASETS:

    for indicator, race in [
        ("poverty", "White"),
        ("poverty", "Black"),
        ("housing", "White"),
        ("housing", "Black")
    ]:

        prefix = f"{period} {race.lower()}_{indicator}"

        total_column = f"{prefix} Total"

        if indicator == "poverty":
            numerator_column = f"{prefix} Below Poverty"
        else:
            numerator_column = f"{prefix} Owner Occupied"

        total = master[total_column]
        numerator = master[numerator_column]

        missing = total.isna().sum() + numerator.isna().sum()
        zero_denominators = (total == 0).sum()

        invalid_counts = (
            (numerator < 0)
            | (total < 0)
            | (numerator > total)
        ).sum()

        quality_rows.append({
            "Period": period,
            "Indicator": indicator,
            "Race": race,
            "Missing Estimate Cells": missing,
            "Zero Denominators": zero_denominators,
            "Invalid Count Relationships": invalid_counts
        })

quality = pd.DataFrame(quality_rows)

print(quality.to_string(index=False))


# --------------------------------------------------
# CHECK MARGINS OF ERROR
# --------------------------------------------------

print("\nMARGIN OF ERROR AVAILABILITY")
print("=" * 65)

for period in DATASETS:

    moe_columns = [
        column for column in master.columns
        if column.startswith(period)
        and column.endswith("MOE")
    ]

    print(
        f"{period}: {len(moe_columns)} MOE columns available"
    )


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

master = master.sort_values("GEOID")

master.to_csv(OUTPUT_FILE, index=False)
quality.to_csv(QUALITY_FILE, index=False)

print("\nMASTER DATASET COMPLETE")
print("=" * 65)

print("Rows:", len(master))
print("Columns:", len(master.columns))
print("Unique GEOIDs:", master["GEOID"].nunique())

print("\nSaved files:")
print(OUTPUT_FILE)
print(QUALITY_FILE)
