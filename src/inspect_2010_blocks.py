
import geopandas as gpd
from pathlib import Path

# --------------------------------------------------
# 1. SET UP FILE PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

BLOCK_FILE = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "census_boundaries"
    / "tennessee_block_boundaries"
    / "tl_2010_47_tabblock10.shp"
)

OUTPUT_DIR = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "acs_2019"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD 2010 CENSUS BLOCK BOUNDARIES
# --------------------------------------------------

print("Loading 2010 Tennessee census block boundaries...")

blocks = gpd.read_file(BLOCK_FILE)

print("Total Tennessee blocks:", len(blocks))

# --------------------------------------------------
# 3. FILTER TO HAMILTON COUNTY
# --------------------------------------------------

hamilton_blocks = blocks[
    blocks["COUNTYFP10"] == "065"
].copy()

print("Hamilton County blocks:", len(hamilton_blocks))

# --------------------------------------------------
# 4. CHECK GEOGRAPHIC IDENTIFIERS
# --------------------------------------------------

print("\nColumns:")
print(hamilton_blocks.columns.tolist())

print("\nSample GEOIDs:")
print(hamilton_blocks["GEOID10"].head().tolist())

print("\nUnique census tracts:")
print(hamilton_blocks["TRACTCE10"].nunique())

# --------------------------------------------------
# 5. SAVE HAMILTON COUNTY BLOCK BOUNDARIES
# --------------------------------------------------

output_file = OUTPUT_DIR / "hamilton_2010_block_boundaries.geojson"

hamilton_blocks.to_file(output_file, driver="GeoJSON")

print("\n2010 block boundary preparation completed!")
print("Saved to:", output_file)
