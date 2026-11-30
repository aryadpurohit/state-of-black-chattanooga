
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

MASTER_FILE = Path(
    "data/processed/"
    "master_acs_comparison_2010_2019_2024.csv"
)

MOE_DIR = Path("data/raw/acs_2024_moe")
OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / (
    "master_acs_comparison_2010_2019_2024_with_moes.csv"
)

QUALITY_FILE = OUTPUT_DIR / (
    "master_acs_moe_merge_quality_report.csv"
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

TABLES = {
    "white_poverty": {
        "file": "white_poverty_2024.csv",
        "estimates": {
            "B17001A_001E": "2024 white_poverty Total",
            "B17001A_002E": "2024 white_poverty Below Poverty"
        },
        "moes": {
            "B17001A_001M": "2024 white_poverty Total MOE",
            "B17001A_002M": "2024 white_poverty Below Poverty MOE"
        }
    },

    "black_poverty": {
        "file": "black_poverty_2024.csv",
        "estimates": {
            "B17001B_001E": "2024 black_poverty Total",
            "B17001B_002E": "2024 black_poverty Below Poverty"
        },
        "moes": {
            "B17001B_001M": "2024 black_poverty Total MOE",
            "B17001B_002M": "2024 black_poverty Below Poverty MOE"
        }
    },

    "white_housing": {
        "file": "white_housing_2024.csv",
        "estimates": {
            "B25003A_001E": "2024 white_housing Total",
            "B25003A_002E": "2024 white_housing Owner Occupied",
            "B25003A_003E": "2024 white_housing Renter Occupied"
        },
        "moes": {
            "B25003A_001M": "2024 white_housing Total MOE",
            "B25003A_002M": "2024 white_housing Owner Occupied MOE",
            "B25003A_003M": "2024 white_housing Renter Occupied MOE"
        }
    },

    "black_housing": {
        "file": "black_housing_2024.csv",
        "estimates": {
            "B25003B_001E": "2024 black_housing Total",
            "B25003B_002E": "2024 black_housing Owner Occupied",
            "B25003B_003E": "2024 black_housing Renter Occupied"
        },
        "moes": {
            "B25003B_001M": "2024 black_housing Total MOE",
            "B25003B_002M": "2024 black_housing Owner Occupied MOE",
            "B25003B_003M": "2024 black_housing Renter Occupied MOE"
        }
    }
}


# --------------------------------------------------
# LOAD MASTER DATASET
# --------------------------------------------------

print("\nMERGING 2024 ACS MARGINS OF ERROR")
print("=" * 65)

master = pd.read_csv(
    MASTER_FILE,
    dtype={"GEOID": str}
)

master["GEOID"] = master["GEOID"].str.zfill(11)

if master["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOIDs in master dataset.")

print("Master dataset rows:", len(master))


# --------------------------------------------------
# MERGE EACH MOE DATASET
# --------------------------------------------------

quality_rows = []

for name, config in TABLES.items():

    print(f"\nProcessing {name}...")

    file_path = MOE_DIR / config["file"]

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    df = pd.read_csv(
        file_path,
        dtype={"GEOID": str}
    )

    df["GEOID"] = df["GEOID"].str.zfill(11)

    if df["GEOID"].duplicated().any():
        raise ValueError(f"Duplicate GEOIDs in {file_path}")

    required_columns = (
        list(config["estimates"].keys())
        + list(config["moes"].keys())
    )

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in {file_path}: {missing_columns}"
        )

    # Compare downloaded estimates with master estimates.
    estimate_differences = []

    for source_column, master_column in config["estimates"].items():

        downloaded = pd.to_numeric(
            df.set_index("GEOID")[source_column],
            errors="coerce"
        )

        existing = master.set_index("GEOID")[master_column]

        comparison = pd.concat(
            [downloaded.rename("Downloaded"),
             existing.rename("Master")],
            axis=1
        )

        difference = (
            comparison["Downloaded"] - comparison["Master"]
        ).abs()

        estimate_differences.append(difference.max())

    max_difference = max(estimate_differences)

    # Keep GEOID and MOE fields only.
    moe_data = df[
        ["GEOID"] + list(config["moes"].keys())
    ].rename(columns=config["moes"])

    for column in config["moes"].values():
        moe_data[column] = pd.to_numeric(
            moe_data[column],
            errors="coerce"
        )

    before_rows = len(master)

    master = master.merge(
        moe_data,
        on="GEOID",
        how="left",
        validate="one_to_one"
    )

    if len(master) != before_rows:
        raise ValueError("Unexpected change in master row count.")

    moe_columns = list(config["moes"].values())

    quality_rows.append({
        "Dataset": name,
        "Downloaded Tracts": len(df),
        "Matched Master Tracts": master[moe_columns].notna().all(axis=1).sum(),
        "MOE Columns Added": len(moe_columns),
        "Maximum Estimate Difference": max_difference
    })

    print("MOE columns added:", len(moe_columns))
    print("Maximum estimate difference:", max_difference)


# --------------------------------------------------
# CREATE QUALITY REPORT
# --------------------------------------------------

quality = pd.DataFrame(quality_rows)

print("\nMERGE QUALITY REPORT")
print("=" * 65)
print(quality.to_string(index=False))


# --------------------------------------------------
# CHECK ZERO DENOMINATORS
# --------------------------------------------------

print("\nZERO DENOMINATOR REVIEW")
print("=" * 65)

zero_rows = []

for period in ["2010", "2019", "2024"]:

    for race in ["white", "black"]:

        for indicator in ["poverty", "housing"]:

            column = f"{period} {race}_{indicator} Total"

            zero_count = (master[column] == 0).sum()

            missing_count = master[column].isna().sum()

            zero_rows.append({
                "Period": period,
                "Race": race.title(),
                "Indicator": indicator.title(),
                "Zero Denominators": zero_count,
                "Missing Denominators": missing_count
            })

zero_report = pd.DataFrame(zero_rows)

print(zero_report.to_string(index=False))


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

master = master.sort_values("GEOID")

master.to_csv(OUTPUT_FILE, index=False)

quality.to_csv(QUALITY_FILE, index=False)

print("\nMERGE COMPLETE")
print("=" * 65)

print("Final rows:", len(master))
print("Final columns:", len(master.columns))

print("\nSaved files:")
print(OUTPUT_FILE)
print(QUALITY_FILE)
