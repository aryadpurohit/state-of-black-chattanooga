
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# FILE LOCATION
# --------------------------------------------------

DATA_DIR = Path("data/processed/acs_2024")

# --------------------------------------------------
# FIND CSV FILES
# --------------------------------------------------

files = sorted(DATA_DIR.glob("*.csv"))

if not files:
    print("No CSV files found in:", DATA_DIR)
    raise SystemExit

print("\n2024 ACS DATA INVENTORY")
print("=" * 70)

for file in files:

    print(f"\nFILE: {file.name}")
    print("-" * 70)

    try:
        df = pd.read_csv(file, dtype={"GEOID": str})

        print("Rows:", len(df))
        print("Columns:", len(df.columns))
        print("\nColumn names:")

        for column in df.columns:
            print(f"  - {column}")

        if "GEOID" in df.columns:
            print("\nUnique GEOIDs:", df["GEOID"].nunique())
            print("Duplicate GEOIDs:", df["GEOID"].duplicated().sum())

        print("\nFirst 3 records:")
        print(df.head(3).to_string(index=False))

    except Exception as error:
        print("Could not inspect file:", error)

print("\nINVENTORY COMPLETE")
