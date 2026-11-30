from pathlib import Path
import pandas as pd
import geopandas as gpd

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_FOLDER = PROJECT_DIR / "data" / "processed" / "acs_2024"

# Load census tract boundaries
print("Loading census tract boundaries...")
tracts = gpd.read_file(
    DATA_FOLDER / "hamilton_tract_boundaries.geojson"
)

# Load population data
print("Loading population data...")
population = pd.read_csv(
    PROJECT_DIR / "data" / "raw" / "acs_2024"
    / "hamilton_population_by_race.csv",
    dtype={"state": str, "county": str, "tract": str}
)

# Create GEOID for population data
population["GEOID"] = (
    population["state"]
    + population["county"]
    + population["tract"]
)

population = population[
    ["GEOID", "White Population", "Black Population"]
]

# Load processed poverty and housing data
print("Loading poverty and housing data...")

poverty = pd.read_csv(
    DATA_FOLDER / "poverty_by_race.csv",
    dtype={"GEOID": str}
)

housing = pd.read_csv(
    DATA_FOLDER / "housing_by_race.csv",
    dtype={"GEOID": str}
)
# Join all datasets to geographic boundaries
print("Combining datasets...")

map_data = tracts.merge(population, on="GEOID", how="left")
map_data = map_data.merge(poverty, on="GEOID", how="left")
map_data = map_data.merge(housing, on="GEOID", how="left")

# Save combined geographic dataset
output_file = DATA_FOLDER / "hamilton_tract_map_data.geojson"

map_data.to_file(output_file, driver="GeoJSON")

print("\nMap data preparation completed!")
print(f"Number of census tracts: {len(map_data)}")
print(f"Saved to: {output_file}")

print("\nAvailable map indicators:")
print([
    "White Population",
    "Black Population",
    "White Poverty Rate",
    "Black Poverty Rate",
    "White Homeownership Rate",
    "Black Homeownership Rate",
    "White Renter Rate",
    "Black Renter Rate"
])