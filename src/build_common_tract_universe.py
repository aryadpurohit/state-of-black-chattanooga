
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

FILES = {
    "2010 White Poverty":
        "data/raw/acs_2010_acs5/white_poverty_2010.csv",
    "2010 Black Poverty":
        "data/raw/acs_2010_acs5/black_poverty_2010.csv",
    "2010 White Housing":
        "data/raw/acs_2010_acs5/white_housing_2010.csv",
    "2010 Black Housing":
        "data/raw/acs_2010_acs5/black_housing_2010.csv",

    "2019 White Poverty":
        "data/raw/acs_2019/white_poverty_2019.csv",
    "2019 Black Poverty":
        "data/raw/acs_2019/black_poverty_2019.csv",
    "2019 White Housing":
        "data/raw/acs_2019/white_housing_2019.csv",
    "2019 Black Housing":
        "data/raw/acs_2019/black_housing_2019.csv",

    "2024 White Poverty":
        "data/raw/acs_2024/white_poverty.csv",
    "2024 Black Poverty":
        "data/raw/acs_2024/black_poverty.csv",
    "2024 White Housing":
        "data/raw/acs_2024/white_housing.csv",
    "2024 Black Housing":
        "data/raw/acs_2024/black_housing.csv"
}

OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COMMON_FILE = OUTPUT_DIR / "common_tract_geoids.csv"
AUDIT_FILE = OUTPUT_DIR / "common_tract_geography_audit.csv"


# --------------------------------------------------
# LOAD GEOID SETS
# --------------------------------------------------

print("\nBUILDING COMMON TRACT UNIVERSE")
print("=" * 65)

geoid_sets = {}

for name, file_path in FILES.items():

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Missing dataset: {path}"
        )

    df = pd.read_csv(path, dtype={"GEOID": str})

    if "GEOID" not in df.columns:
        raise ValueError(f"GEOID column missing in {path}")

    if df["GEOID"].duplicated().any():
        raise ValueError(f"Duplicate GEOIDs in {path}")

    geoid_sets[name] = set(
        df["GEOID"].dropna().str.zfill(11)
    )

    print(f"{name}: {len(geoid_sets[name])} tracts")


# --------------------------------------------------
# FIND COMMON GEOIDS
# --------------------------------------------------

all_sets = list(geoid_sets.values())

common_geoids = set.intersection(*all_sets)

all_geoids = set.union(*all_sets)

print("\nGEOGRAPHIC SUMMARY")
print("-" * 65)

print(f"Common GEOIDs across all 12 datasets: {len(common_geoids)}")
print(f"Total unique GEOIDs across datasets: {len(all_geoids)}")

# --------------------------------------------------
# CREATE COMMON GEOID FILE
# --------------------------------------------------

common_df = pd.DataFrame({
    "GEOID": sorted(common_geoids)
})

common_df["Geography Status"] = "Comparable across all periods"

common_df.to_csv(COMMON_FILE, index=False)


# --------------------------------------------------
# CREATE GEOGRAPHIC AUDIT
# --------------------------------------------------

audit_rows = []

for geoid in sorted(all_geoids):

    row = {"GEOID": geoid}

    for name, geoids in geoid_sets.items():
        row[name] = (
            "Present" if geoid in geoids else "Missing"
        )

    row["Common Across All Periods"] = (
        "Yes" if geoid in common_geoids else "No"
    )

    audit_rows.append(row)

audit_df = pd.DataFrame(audit_rows)

audit_df.to_csv(AUDIT_FILE, index=False)


# --------------------------------------------------
# FINAL RESULTS
# --------------------------------------------------

print("\nFINAL RESULTS")
print("-" * 65)

print(f"Comparable tracts: {len(common_df)}")
print(f"Tracts outside common geography: {len(all_geoids - common_geoids)}")

print("\nSaved files:")
print(COMMON_FILE)
print(AUDIT_FILE)

print("\nCOMMON GEOGRAPHY BUILD COMPLETE")
