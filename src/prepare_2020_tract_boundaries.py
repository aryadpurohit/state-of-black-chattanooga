
import geopandas as gpd
from pathlib import Path

# --------------------------------------------------
# 1. SET UP FILE PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "census_boundaries"
    / "tracts_2020"
    / "tl_2020_47_tract.shp"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "processed" / "acs_2019"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "hamilton_2020_tract_boundaries.geojson"


# --------------------------------------------------
# 2. LOAD TENNESSEE TRACT BOUNDARIES
# --------------------------------------------------

print("Loading 2020 Tennessee census tract boundaries...")

tracts = gpd.read_file(INPUT_FILE)

print("Total Tennessee tracts:", len(tracts))


# --------------------------------------------------
# 3. FILTER HAMILTON COUNTY
# --------------------------------------------------

print("\nFiltering Hamilton County...")

hamilton = tracts[
    tracts["COUNTYFP"].astype(str).str.zfill(3) == "065"
].copy()

print("Hamilton County tracts:", len(hamilton))


# --------------------------------------------------
# 4. VALIDATE THE DATA
# --------------------------------------------------

print("\nBoundary validation:")

print("Unique GEOIDs:", hamilton["GEOID"].nunique())
print("Missing GEOIDs:", hamilton["GEOID"].isna().sum())
print("Invalid geometries:", (~hamilton.geometry.is_valid).sum())
print("Empty geometries:", hamilton.geometry.is_empty.sum())

if len(hamilton) != 87:
    raise ValueError(
        f"Expected 87 Hamilton County tracts, found {len(hamilton)}."
    )

if hamilton["GEOID"].nunique() != 87:
    raise ValueError("GEOIDs are not unique.")


# --------------------------------------------------
# 5. STANDARDIZE GEOIDS AND CRS
# --------------------------------------------------

hamilton["GEOID"] = hamilton["GEOID"].astype(str).str.zfill(11)

hamilton = hamilton.to_crs("EPSG:4326")


# --------------------------------------------------
# 6. SAVE THE BOUNDARIES
# --------------------------------------------------

hamilton.to_file(OUTPUT_FILE, driver="GeoJSON")

print("\n2020 boundary preparation completed!")
print("Saved to:", OUTPUT_FILE)
