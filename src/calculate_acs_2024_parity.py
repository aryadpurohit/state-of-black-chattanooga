
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. SET UP FILE PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data" / "processed" / "acs_2024"

OUTPUT_DIR = DATA_DIR
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD PROCESSED CENSUS DATA
# --------------------------------------------------

poverty = pd.read_csv(
    DATA_DIR / "poverty_by_race.csv",
    dtype={"GEOID": str}
)

housing = pd.read_csv(
    DATA_DIR / "housing_by_race.csv",
    dtype={"GEOID": str}
)


# --------------------------------------------------
# 3. CALCULATE POVERTY PARITY
# --------------------------------------------------

poverty["Poverty Gap (pp)"] = (
    poverty["Black Poverty Rate"] -
    poverty["White Poverty Rate"]
)

poverty["Poverty Parity Ratio"] = (
    poverty["Black Poverty Rate"] /
    poverty["White Poverty Rate"].replace(0, np.nan)
    * 100
)


# --------------------------------------------------
# 4. CALCULATE HOMEOWNERSHIP PARITY
# --------------------------------------------------

housing["Homeownership Gap (pp)"] = (
    housing["Black Homeownership Rate"] -
    housing["White Homeownership Rate"]
)

housing["Homeownership Parity Ratio"] = (
    housing["Black Homeownership Rate"] /
    housing["White Homeownership Rate"].replace(0, np.nan)
    * 100
)


# --------------------------------------------------
# 5. COMBINE POVERTY AND HOUSING DATA
# --------------------------------------------------

parity = poverty.merge(
    housing,
    on="GEOID",
    how="inner"
)

parity = parity.replace([np.inf, -np.inf], np.nan)


# --------------------------------------------------
# 6. SAVE PARITY RESULTS
# --------------------------------------------------

output_file = OUTPUT_DIR / "parity_scores_2024.csv"

parity.to_csv(output_file, index=False)

print("\n2024 parity calculations completed!")

print("Number of census tracts:", len(parity))

print("Saved to:", output_file)

print("\nParity data preview:")

print(
    parity[
        [
            "GEOID",
            "White Poverty Rate",
            "Black Poverty Rate",
            "Poverty Gap (pp)",
            "Poverty Parity Ratio",
            "White Homeownership Rate",
            "Black Homeownership Rate",
            "Homeownership Gap (pp)",
            "Homeownership Parity Ratio"
        ]
    ].head()
)

print("\nMissing values:")

print(
    parity[
        [
            "Poverty Parity Ratio",
            "Homeownership Parity Ratio"
        ]
    ].isna().sum()
)
