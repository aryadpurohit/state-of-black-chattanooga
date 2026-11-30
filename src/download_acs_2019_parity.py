
import os
import requests
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

# --------------------------------------------------
# 1. LOAD CENSUS API KEY
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env", override=True)

API_KEY = os.getenv("CENSUS_API_KEY")

if not API_KEY:
    raise ValueError(
        "API_KEY not found. Check your .env file."
    )


# --------------------------------------------------
# 2. SET UP DOWNLOAD LOCATION
# --------------------------------------------------

BASE_URL = "https://api.census.gov/data/2019/acs/acs5"

OUTPUT_DIR = PROJECT_DIR / "data" / "raw" / "acs_2019"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 3. DOWNLOAD CENSUS TABLES
# --------------------------------------------------

def download_table(variables, filename):

    """Download one ACS table for Hamilton County census tracts."""

    params = [
        ("get", ",".join(["NAME"] + variables)),
        ("for", "tract:*"),
        ("in", "state:47"),
        ("in", "county:065"),
        ("key", API_KEY)
    ]

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(
        data[1:],
        columns=data[0]
    )

    # Create a consistent census tract identifier
    df["GEOID"] = (
        df["state"] +
        df["county"] +
        df["tract"]
    )

    output_path = OUTPUT_DIR / filename

    df.to_csv(output_path, index=False)

    print(f"Downloaded {filename}: {len(df)} tracts")



# --------------------------------------------------
# 4. DOWNLOAD POVERTY DATA
# --------------------------------------------------

# White population poverty data
download_table(
    [
        "B17001A_001E",
        "B17001A_001M",
        "B17001A_002E",
        "B17001A_002M",
        "B17001A_018E",
        "B17001A_018M"
    ],
    "white_poverty_2019.csv"
)

# Black population poverty data
download_table(
    [
        "B17001B_001E",
        "B17001B_001M",
        "B17001B_002E",
        "B17001B_002M",
        "B17001B_018E",
        "B17001B_018M"
    ],
    "black_poverty_2019.csv"
)


# --------------------------------------------------
# 5. DOWNLOAD HOUSING DATA
# --------------------------------------------------

# White householders
download_table(
    [
        "B25003A_001E",
        "B25003A_001M",
        "B25003A_002E",
        "B25003A_002M",
        "B25003A_003E",
        "B25003A_003M"
    ],
    "white_housing_2019.csv"
)


# Black householders
download_table(
    [
        "B25003B_001E",
        "B25003B_001M",
        "B25003B_002E",
        "B25003B_002M",
        "B25003B_003E",
        "B25003B_003M"
    ],
    "black_housing_2019.csv"
)


# --------------------------------------------------
# 6. COMPLETION MESSAGE
# --------------------------------------------------

print("\n2019 ACS downloads completed!")

print(f"Files saved in: {OUTPUT_DIR}")
