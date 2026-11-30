from pathlib import Path
import zipfile
import requests
import geopandas as gpd

# Project folders
PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_FOLDER = PROJECT_DIR / "data" / "raw" / "census_boundaries"
PROCESSED_FOLDER = PROJECT_DIR / "data" / "processed" / "acs_2024"

RAW_FOLDER.mkdir(parents=True, exist_ok=True)
PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

# Official 2024 Census tract boundaries for Tennessee
URL = (
    "https://www2.census.gov/geo/tiger/GENZ2024/"
    "shp/cb_2024_47_tract_500k.zip"
)

ZIP_PATH = RAW_FOLDER / "tennessee_tract_boundaries.zip"
EXTRACT_FOLDER = RAW_FOLDER / "tennessee_tract_boundaries"

print("Downloading Tennessee census tract boundaries...")

response = requests.get(URL, timeout=120)
response.raise_for_status()

with open(ZIP_PATH, "wb") as file:
    file.write(response.content)

print("Download complete!")

# Extract the shapefile
print("Extracting boundary files...")

EXTRACT_FOLDER.mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(ZIP_PATH, "r") as zip_file:
    zip_file.extractall(EXTRACT_FOLDER)

# Find and read the shapefile
shapefile = next(EXTRACT_FOLDER.glob("*.shp"))

print("Reading census tract boundaries...")

tracts = gpd.read_file(shapefile)

# Keep only Hamilton County, Tennessee
# 47 = Tennessee; 065 = Hamilton County
hamilton_tracts = tracts[
    tracts["GEOID"].str.startswith("47065")
].copy()

# Save the Hamilton County boundaries as GeoJSON
OUTPUT_PATH = PROCESSED_FOLDER / "hamilton_tract_boundaries.geojson"

hamilton_tracts.to_file(OUTPUT_PATH, driver="GeoJSON")

print("\nBoundary download completed!")
print(f"Hamilton County census tracts: {len(hamilton_tracts)}")
print(f"Saved to: {OUTPUT_PATH}")

print("\nFirst five census tract GEOIDs:")
print(hamilton_tracts[["GEOID", "NAME"]].head())