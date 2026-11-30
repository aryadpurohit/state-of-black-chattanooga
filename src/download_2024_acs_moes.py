
import os
import requests
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("CENSUS_API_KEY")

BASE_URL = "https://api.census.gov/data/2024/acs/acs5"

STATE = "47"
COUNTY = "065"

OUTPUT_DIR = Path("data/raw/acs_2024_moe")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# TABLE VARIABLES
# --------------------------------------------------

TABLES = {
    "white_poverty_2024": [
        "B17001A_001E", "B17001A_001M",
        "B17001A_002E", "B17001A_002M"
    ],

    "black_poverty_2024": [
        "B17001B_001E", "B17001B_001M",
        "B17001B_002E", "B17001B_002M"
    ],

    "white_housing_2024": [
        "B25003A_001E", "B25003A_001M",
        "B25003A_002E", "B25003A_002M",
        "B25003A_003E", "B25003A_003M"
    ],

    "black_housing_2024": [
        "B25003B_001E", "B25003B_001M",
        "B25003B_002E", "B25003B_002M",
        "B25003B_003E", "B25003B_003M"
    ]
}


# --------------------------------------------------
# DOWNLOAD FUNCTION
# --------------------------------------------------

def download_table(name, variables):

    print(f"\nDownloading {name}...")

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
            f"Download failed: {name}\n"
            f"Status: {response.status_code}\n"
            f"Response: {response.text}"
        )

    data = response.json()

    df = pd.DataFrame(
        data[1:],
        columns=data[0]
    )

    df["GEOID"] = (
        df["state"].str.zfill(2)
        + df["county"].str.zfill(3)
        + df["tract"].str.zfill(6)
    )

    for column in variables:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.sort_values("GEOID")

    output_file = OUTPUT_DIR / f"{name}.csv"
    df.to_csv(output_file, index=False)

    print("Rows:", len(df))
    print("Unique GEOIDs:", df["GEOID"].nunique())
    print("Duplicate GEOIDs:", df["GEOID"].duplicated().sum())
    print("Saved:", output_file)

    return df


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("\n2024 ACS MARGIN OF ERROR DOWNLOAD")
    print("=" * 60)

    downloaded = {}

    for name, variables in TABLES.items():
        downloaded[name] = download_table(name, variables)

    print("\nFINAL VALIDATION")
    print("=" * 60)

    for name, df in downloaded.items():

        moe_columns = [
            column for column in df.columns
            if column.endswith("M")
        ]

        print(
            f"{name}: {len(df)} tracts, "
            f"{len(moe_columns)} MOE variables"
        )

    print("\n2024 MOE DOWNLOAD COMPLETE")


if __name__ == "__main__":
    main()
