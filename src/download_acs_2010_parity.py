
import requests
import pandas as pd
import os

from pathlib import Path
from dotenv import load_dotenv

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("CENSUS_API_KEY")

BASE_URL = "https://api.census.gov/data/2010/acs/acs5"

STATE = "47"
COUNTY = "065"

OUTPUT_DIR = Path("data/raw/acs_2010_acs5")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# ACS TABLES AND VARIABLES
# --------------------------------------------------

TABLES = {
    "white_poverty_2010": [
        "B17001A_001E",
        "B17001A_001M",
        "B17001A_002E",
        "B17001A_002M"
    ],

    "black_poverty_2010": [
        "B17001B_001E",
        "B17001B_001M",
        "B17001B_002E",
        "B17001B_002M"
    ],

    "white_housing_2010": [
        "B25003A_001E",
        "B25003A_001M",
        "B25003A_002E",
        "B25003A_002M",
        "B25003A_003E",
        "B25003A_003M"
    ],

    "black_housing_2010": [
        "B25003B_001E",
        "B25003B_001M",
        "B25003B_002E",
        "B25003B_002M",
        "B25003B_003E",
        "B25003B_003M"
    ]
}


# --------------------------------------------------
# DOWNLOAD FUNCTION
# --------------------------------------------------

def download_table(table_name, variables):

    print(f"\nDownloading {table_name}...")

    params = {
        "get": ",".join(["NAME"] + variables),
        "for": "tract:*",
        "in": f"state:{STATE} county:{COUNTY}"
    }

    if API_KEY:
        params["key"] = API_KEY

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=60
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"API request failed for {table_name}.\n"
            f"Status: {response.status_code}\n"
            f"Response: {response.text}"
        )

    data = response.json()

    df = pd.DataFrame(
        data[1:],
        columns=data[0]
    )

    # Build 11-digit tract GEOID
    df["GEOID"] = (
        df["state"].str.zfill(2)
        + df["county"].str.zfill(3)
        + df["tract"].str.zfill(6)
    )

    # Convert estimates and MOEs to numeric
    for column in variables:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.sort_values("GEOID")

    output_file = OUTPUT_DIR / f"{table_name}.csv"

    df.to_csv(output_file, index=False)

    print(f"Saved: {output_file}")
    print(f"Tracts downloaded: {len(df)}")
    print(f"Unique GEOIDs: {df['GEOID'].nunique()}")
    print(f"Duplicate GEOIDs: {df['GEOID'].duplicated().sum()}")

    return df


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    print("\n2010 ACS 5-YEAR DATA DOWNLOAD")
    print("=" * 60)

    print("Geography: Hamilton County, Tennessee")
    print("ACS period: 2006–2010")
    print("Target: 87 census tracts")

    if not API_KEY:
        print(
            "\nNo Census API key found. "
            "Continuing without one."
        )

    downloaded = {}

    for table_name, variables in TABLES.items():

        downloaded[table_name] = download_table(
            table_name,
            variables
        )

    # --------------------------------------------------
    # FINAL VALIDATION
    # --------------------------------------------------

    print("\nDOWNLOAD VALIDATION")
    print("=" * 60)

    for name, df in downloaded.items():

        print(f"\n{name}")
        print(f"Rows: {len(df)}")
        print(f"Unique GEOIDs: {df['GEOID'].nunique()}")
        print(
            "Duplicate GEOIDs:",
            df["GEOID"].duplicated().sum()
        )

    geoid_sets = [
        set(df["GEOID"])
        for df in downloaded.values()
    ]

    common_geoids = set.intersection(*geoid_sets)
    all_geoids = set.union(*geoid_sets)

    print("\nGEOGRAPHIC COVERAGE")
    print(f"Common GEOIDs: {len(common_geoids)}")
    print(f"All GEOIDs combined: {len(all_geoids)}")

    if len(common_geoids) != 87:
        print(
            "\nWARNING: Expected 87 common tract GEOIDs. "
            "Investigate geographic coverage."
        )
    else:
        print("\nAll four tables cover the same 87 tracts.")

    print("\nDOWNLOAD COMPLETE")


if __name__ == "__main__":
    main()

