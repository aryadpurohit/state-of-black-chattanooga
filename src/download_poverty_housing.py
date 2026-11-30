
import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# --------------------------------------------------
# 1. PROJECT SETUP
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_DIR / ".env", override=True)

API_KEY = os.getenv("CENSUS_API_KEY")

if not API_KEY:
    raise ValueError("Census API key not found in .env")

URL = "https://api.census.gov/data/2024/acs/acs5"

STATE = "47"
COUNTY = "065"

RAW_FOLDER = PROJECT_DIR / "data" / "raw" / "acs_2024"

PROCESSED_FOLDER = (
    PROJECT_DIR / "data" / "processed" / "acs_2024"
)

RAW_FOLDER.mkdir(parents=True, exist_ok=True)
PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. DOWNLOAD CENSUS TABLES
# --------------------------------------------------

def download_table(table_name, variables, output_name):
    """Download one ACS table for Hamilton County census tracts."""

    params = [
        ("get", ",".join(["NAME"] + variables)),
        ("for", "tract:*"),
        ("in", f"state:{STATE}"),
        ("in", f"county:{COUNTY}"),
        ("key", API_KEY)
    ]

    print(f"\nDownloading {table_name}...")

    response = requests.get(
        URL,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(
        data[1:],
        columns=data[0]
    )

    # Create census tract GEOID
    df["GEOID"] = (
        df["state"] +
        df["county"] +
        df["tract"]
    )

    # Convert estimates to numeric values
    for column in variables:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    output_file = RAW_FOLDER / output_name

    df.to_csv(output_file, index=False)

    print(
        f"Saved {len(df)} census tracts to {output_name}"
    )

    return df


# --------------------------------------------------
# 3. DOWNLOAD POVERTY DATA
# --------------------------------------------------

white_poverty = download_table(
    "White poverty",
    [
        "B17001A_001E",
        "B17001A_002E"
    ],
    "white_poverty.csv"
)

black_poverty = download_table(
    "Black poverty",
    [
        "B17001B_001E",
        "B17001B_002E"
    ],
    "black_poverty.csv"
)


# --------------------------------------------------
# 4. DOWNLOAD HOUSING DATA
# --------------------------------------------------

white_housing = download_table(
    "White housing",
    [
        "B25003A_001E",
        "B25003A_002E",
        "B25003A_003E"
    ],
    "white_housing.csv"
)

black_housing = download_table(
    "Black housing",
    [
        "B25003B_001E",
        "B25003B_002E",
        "B25003B_003E"
    ],
    "black_housing.csv"
)


# --------------------------------------------------
# 5. CALCULATE POVERTY RATES
# --------------------------------------------------

poverty = pd.DataFrame({
    "GEOID": white_poverty["GEOID"],

    "White Poverty Rate": (
        white_poverty["B17001A_002E"] /
        white_poverty["B17001A_001E"].replace(0, float("nan"))
        * 100
    ),

    "Black Poverty Rate": (
        black_poverty["B17001B_002E"] /
        black_poverty["B17001B_001E"].replace(0, float("nan"))
        * 100
    )
})


# --------------------------------------------------
# 6. CALCULATE HOUSING RATES
# --------------------------------------------------

housing = pd.DataFrame({
    "GEOID": white_housing["GEOID"],

    "White Homeownership Rate": (
        white_housing["B25003A_002E"] /
        white_housing["B25003A_001E"].replace(0, float("nan"))
        * 100
    ),

    "Black Homeownership Rate": (
        black_housing["B25003B_002E"] /
        black_housing["B25003B_001E"].replace(0, float("nan"))
        * 100
    ),

    "White Renter Rate": (
        white_housing["B25003A_003E"] /
        white_housing["B25003A_001E"].replace(0, float("nan"))
        * 100
    ),

    "Black Renter Rate": (
        black_housing["B25003B_003E"] /
        black_housing["B25003B_001E"].replace(0, float("nan"))
        * 100
    )
})


# --------------------------------------------------
# 7. SAVE PROCESSED DATA
# --------------------------------------------------

poverty_output = (
    PROCESSED_FOLDER / "poverty_by_race.csv"
)

housing_output = (
    PROCESSED_FOLDER / "housing_by_race.csv"
)

poverty.to_csv(
    poverty_output,
    index=False
)

housing.to_csv(
    housing_output,
    index=False
)


# --------------------------------------------------
# 8. COMPLETION SUMMARY
# --------------------------------------------------

print("\n2024 poverty and housing downloads completed!")

print(f"Poverty records: {len(poverty)}")
print(f"Housing records: {len(housing)}")

print("\nPoverty data preview:")
print(poverty.head())

print("\nHousing data preview:")
print(housing.head())

print("\nFiles saved in:")
print(PROCESSED_FOLDER)
