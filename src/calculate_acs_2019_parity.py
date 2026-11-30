
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. SET UP FILE PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data" / "raw" / "acs_2019"

OUTPUT_DIR = PROJECT_DIR / "data" / "processed" / "acs_2019"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD CENSUS DATA
# --------------------------------------------------

white_poverty = pd.read_csv(
    DATA_DIR / "white_poverty_2019.csv",
    dtype={"GEOID": str}
)

black_poverty = pd.read_csv(
    DATA_DIR / "black_poverty_2019.csv",
    dtype={"GEOID": str}
)

white_housing = pd.read_csv(
    DATA_DIR / "white_housing_2019.csv",
    dtype={"GEOID": str}
)

black_housing = pd.read_csv(
    DATA_DIR / "black_housing_2019.csv",
    dtype={"GEOID": str}
)


# --------------------------------------------------
# 3. CALCULATE POVERTY RATES
# --------------------------------------------------

poverty = white_poverty[
    [
        "GEOID",
        "NAME",
        "B17001A_001E",
        "B17001A_001M",
        "B17001A_002E",
        "B17001A_002M",
        "B17001A_018E",
        "B17001A_018M"
    ]
].copy()

poverty = poverty.merge(
    black_poverty[
        [
            "GEOID",
            "B17001B_001E",
            "B17001B_001M",
            "B17001B_002E",
            "B17001B_002M",
            "B17001B_018E",
            "B17001B_018M"
        ]
    ],
    on="GEOID",
    how="inner"
)

# Convert estimate columns to numeric
poverty_columns = [
    "B17001A_001E",
    "B17001A_002E",
    "B17001A_018E",
    "B17001B_001E",
    "B17001B_002E",
    "B17001B_018E"
]

poverty[poverty_columns] = poverty[poverty_columns].apply(
    pd.to_numeric, errors="coerce"
)

# Total White population below poverty
poverty["White Below Poverty"] = (
    poverty["B17001A_002E"] +
    poverty["B17001A_018E"]
)

# Total Black population below poverty
poverty["Black Below Poverty"] = (
    poverty["B17001B_002E"] +
    poverty["B17001B_018E"]
)

# White poverty rate
poverty["White Poverty Rate"] = (
    poverty["White Below Poverty"] /
    poverty["B17001A_001E"].replace(0, np.nan) * 100
)

# Black poverty rate
poverty["Black Poverty Rate"] = (
    poverty["Black Below Poverty"] /
    poverty["B17001B_001E"].replace(0, np.nan) * 100
)

# Poverty percentage-point gap
poverty["Poverty Gap (pp)"] = (
    poverty["Black Poverty Rate"] -
    poverty["White Poverty Rate"]
)

# Black-to-White poverty parity ratio
poverty["Poverty Parity Ratio"] = (
    poverty["Black Poverty Rate"] /
    poverty["White Poverty Rate"].replace(0, np.nan) * 100
)


# --------------------------------------------------
# 4. CALCULATE HOMEOWNERSHIP RATES
# --------------------------------------------------

housing = white_housing[
    ["GEOID", "NAME"]
].copy()

housing = housing.merge(
    white_housing[
        [
            "GEOID",
            "B25003A_001E",
            "B25003A_001M",
            "B25003A_002E",
            "B25003A_002M"
        ]
    ],
    on="GEOID",
    how="inner"
)

housing = housing.merge(
    black_housing[
        [
            "GEOID",
            "B25003B_001E",
            "B25003B_001M",
            "B25003B_002E",
            "B25003B_002M"
        ]
    ],
    on="GEOID",
    how="inner"
)

# Convert estimate columns to numeric
housing_columns = [
    "B25003A_001E",
    "B25003A_002E",
    "B25003B_001E",
    "B25003B_002E"
]

housing[housing_columns] = housing[housing_columns].apply(
    pd.to_numeric, errors="coerce"
)

# White homeownership rate
housing["White Homeownership Rate"] = (
    housing["B25003A_002E"] /
    housing["B25003A_001E"].replace(0, np.nan) * 100
)

# Black homeownership rate
housing["Black Homeownership Rate"] = (
    housing["B25003B_002E"] /
    housing["B25003B_001E"].replace(0, np.nan) * 100
)

# Homeownership percentage-point gap
housing["Homeownership Gap (pp)"] = (
    housing["Black Homeownership Rate"] -
    housing["White Homeownership Rate"]
)

# Black-to-White homeownership parity ratio
housing["Homeownership Parity Ratio"] = (
    housing["Black Homeownership Rate"] /
    housing["White Homeownership Rate"].replace(0, np.nan) * 100
)


# --------------------------------------------------
# 5. COMBINE POVERTY AND HOUSING DATA
# --------------------------------------------------

parity = poverty.merge(
    housing.drop(columns=["NAME"]),
    on="GEOID",
    how="inner"
)

# Replace infinite values with missing values
parity = parity.replace([np.inf, -np.inf], np.nan)


# --------------------------------------------------
# 6. SAVE RESULTS
# --------------------------------------------------

output_file = OUTPUT_DIR / "parity_scores_2019.csv"

parity.to_csv(output_file, index=False)

print("\n2019 parity calculations completed!")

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
    ].head().to_string(index=False)
)

print("\nMissing values:")

print(
    parity[
        [
            "White Poverty Rate",
            "Black Poverty Rate",
            "Poverty Parity Ratio",
            "White Homeownership Rate",
            "Black Homeownership Rate",
            "Homeownership Parity Ratio"
        ]
    ].isna().sum()
)
