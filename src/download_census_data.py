
import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# Find the main project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]

# Load the private Census API key
load_dotenv(PROJECT_DIR / ".env")
API_KEY = os.getenv("CENSUS_API_KEY")

if not API_KEY:
    raise ValueError("Census API key not found. Check your .env file.")

# 2024 ACS 5-year API endpoint
URL = "https://api.census.gov/data/2024/acs/acs5"

# Hamilton County, Tennessee
STATE = "47"
COUNTY = "065"

# Population by race:
# B02001_002E = White alone
# B02001_003E = Black or African American alone
# M = margin of error
params = [
    ("get", "NAME,B02001_002E,B02001_002M,B02001_003E,B02001_003M"),
    ("for", "tract:*"),
    ("in", f"state:{STATE}"),
    ("in", f"county:{COUNTY}"),
    ("key", API_KEY)
]

print("Requesting Hamilton County census-tract data...")

response = requests.get(URL, params=params, timeout=60)
response.raise_for_status()

data = response.json()

# Convert the Census API response into a DataFrame
df = pd.DataFrame(data[1:], columns=data[0])

# Rename columns for readability
df = df.rename(columns={
    "NAME": "Census Tract",
    "B02001_002E": "White Population",
    "B02001_002M": "White Population MOE",
    "B02001_003E": "Black Population",
    "B02001_003M": "Black Population MOE"
})

# Convert population and margin-of-error columns to numbers
numeric_columns = [
    "White Population",
    "White Population MOE",
    "Black Population",
    "Black Population MOE"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Save the original downloaded data
output_folder = PROJECT_DIR / "data" / "raw" / "acs_2024"
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "hamilton_population_by_race.csv"
df.to_csv(output_file, index=False)

print("\nDownload successful!")
print(f"Census tracts retrieved: {len(df)}")
print(f"File saved to: {output_file}")

print("\nFirst five census tracts:")
print(df.head().to_string(index=False))
