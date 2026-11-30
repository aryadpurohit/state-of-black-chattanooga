
import pandas as pd
import geopandas as gpd
from pathlib import Path

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

TARGET_FILE = Path(
    "data/processed/acs_2024/hamilton_tract_boundaries.geojson"
)

FILES = {
    "2010 ACS White Poverty":
        "data/raw/acs_2010_acs5/white_poverty_2010.csv",

    "2010 ACS Black Poverty":
        "data/raw/acs_2010_acs5/black_poverty_2010.csv",

    "2010 ACS White Housing":
        "data/raw/acs_2010_acs5/white_housing_2010.csv",

    "2010 ACS Black Housing":
        "data/raw/acs_2010_acs5/black_housing_2010.csv",

    "2019 ACS White Poverty":
        "data/raw/acs_2019/white_poverty_2019.csv",

    "2019 ACS Black Poverty":
        "data/raw/acs_2019/black_poverty_2019.csv",

    "2024 ACS White Poverty":
        "data/raw/acs_2024/white_poverty.csv",

    "2024 ACS Black Poverty":
        "data/raw/acs_2024/black_poverty.csv"
}

OUTPUT_DIR = Path("data/processed/acs_2019")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOAD TARGET 2020 TRACT GEOIDS
# --------------------------------------------------

print("\nTRACT GEOGRAPHY COMPARISON")
print("=" * 65)

boundaries = gpd.read_file(TARGET_FILE)

print("\nBoundary file columns:")
print(list(boundaries.columns))

possible_id_columns = [
    "GEOID",
    "GEOID20",
    "GEOID_20",
    "GEOID_2020",
    "TRACTCE",
    "GEOID10"
]

geoid_column = next(
    (
        column for column in possible_id_columns
        if column in boundaries.columns
    ),
    None
)

if geoid_column is None:
    raise ValueError(
        "Could not identify the tract GEOID column "
        "in the boundary file. Review the columns above."
    )

target_geoids = set(
    boundaries[geoid_column]
    .dropna()
    .astype(str)
    .str.zfill(11)
)

print("\nTarget boundary tracts:", len(target_geoids))


# --------------------------------------------------
# COMPARE EACH DATASET
# --------------------------------------------------

results = []

for name, file_path in FILES.items():

    path = Path(file_path)

    print(f"\n{name}")
    print("-" * 65)

    if not path.exists():
        print("File not found.")
        continue

    df = pd.read_csv(path, dtype={"GEOID": str})

    if "GEOID" not in df.columns:
        print("No GEOID column found.")
        continue

    geoids = set(
        df["GEOID"].dropna().astype(str).str.zfill(11)
    )

    matched = geoids & target_geoids
    missing = target_geoids - geoids
    extra = geoids - target_geoids

    print("Dataset tracts:", len(geoids))
    print("Matched target tracts:", len(matched))
    print("Target tracts missing from dataset:", len(missing))
    print("Dataset GEOIDs outside target geography:", len(extra))

    if missing:
        print("\nMissing target GEOIDs:")
        print(sorted(missing))

    if extra:
        print("\nGEOIDs outside target geography:")
        print(sorted(extra))

    results.append({
        "Dataset": name,
        "Dataset Tracts": len(geoids),
        "Matched Target Tracts": len(matched),
        "Missing Target Tracts": len(missing),
        "Extra GEOIDs": len(extra)
    })


# --------------------------------------------------
# SAVE SUMMARY
# --------------------------------------------------

summary = pd.DataFrame(results)

output_file = OUTPUT_DIR / "acs_tract_geography_comparison.csv"

summary.to_csv(output_file, index=False)

print("\nFINAL COMPARISON")
print("=" * 65)
print(summary.to_string(index=False))

print("\nSaved report:")
print(output_file)
