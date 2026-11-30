
from pathlib import Path
import pandas as pd
import numpy as np

# ---------------------------------------------------------
# SIX-NEIGHBORHOOD COMPARISON
# Hamilton County, Tennessee
# ACS 5-year estimates: 2010, 2019, 2024
# ---------------------------------------------------------

INPUT_FILE = Path(
    "data/processed/master_acs_comparison_with_uncertainty.csv"
)

OUTPUT_DIR = Path("data/processed")
OUTPUT_FILE = OUTPUT_DIR / "six_neighborhood_comparison.csv"

NEIGHBORHOODS = {
    "47065002500": "North East Lake",
    "47065001600": "Westside - Riverfront Corridor",
    "47065002000": "Southside Gardens",
    "47065003200": "Eastdale - Foxwood Heights",
    "47065003300": "Woodmore",
    "47065011402": "Lake Hills - Washington Hills",
}

PERIODS = ["2010", "2019", "2024"]

# Approximate 90% confidence interval multiplier
MOE_MULTIPLIER = 1.645


def assess_gap(gap, moe):
    """
    Classify a gap using an approximate 90% confidence interval.
    This is a screening measure, not a formal significance test.
    """

    if pd.isna(gap) or pd.isna(moe):
        return "Unavailable"

    lower = gap - MOE_MULTIPLIER * moe
    upper = gap + MOE_MULTIPLIER * moe

    if lower > 0:
        return "Positive gap distinguishable from zero"

    if upper < 0:
        return "Negative gap distinguishable from zero"

    return "Gap not distinguishable from zero"


def safe_rate(numerator, denominator):
    """Calculate a percentage without treating zero denominators as zero rates."""

    if pd.isna(numerator) or pd.isna(denominator) or denominator <= 0:
        return np.nan

    return (numerator / denominator) * 100


def main():

    print("\nSIX-NEIGHBORHOOD COMPARISON")
    print("=" * 70)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE, dtype={"GEOID": str})
    df["GEOID"] = df["GEOID"].str.zfill(11)

    print(f"Master dataset records: {len(df)}")

    selected = df[df["GEOID"].isin(NEIGHBORHOODS)].copy()

    missing = set(NEIGHBORHOODS) - set(selected["GEOID"])

    if missing:
        raise ValueError(f"Missing neighborhood GEOIDs: {sorted(missing)}")

    if selected["GEOID"].duplicated().any():
        raise ValueError("Duplicate GEOIDs found in the master dataset.")

    results = []

    for _, row in selected.iterrows():

        geoid = row["GEOID"]
        neighborhood = NEIGHBORHOODS[geoid]

        for year in PERIODS:

            poverty_gap = row.get(f"{year} Poverty Gap (pp)")
            poverty_gap_moe = row.get(f"{year} Poverty Gap MOE")

            home_gap = row.get(f"{year} Homeownership Gap (pp)")
            home_gap_moe = row.get(f"{year} Homeownership Gap MOE")

            white_poverty = safe_rate(
                row.get(f"{year} white_poverty Below Poverty"),
                row.get(f"{year} white_poverty Total")
            )

            black_poverty = safe_rate(
                row.get(f"{year} black_poverty Below Poverty"),
                row.get(f"{year} black_poverty Total")
            )

            white_homeownership = safe_rate(
                row.get(f"{year} white_housing Owner Occupied"),
                row.get(f"{year} white_housing Total")
            )

            black_homeownership = safe_rate(
                row.get(f"{year} black_housing Owner Occupied"),
                row.get(f"{year} black_housing Total")
            )

            white_poverty_moe = row.get(
                f"{year} White Poverty Rate MOE"
            )

            black_poverty_moe = row.get(
                f"{year} Black Poverty Rate MOE"
            )

            white_homeownership_moe = row.get(
                f"{year} White Homeownership Rate MOE"
            )

            black_homeownership_moe = row.get(
                f"{year} Black Homeownership Rate MOE"
            )

            results.append({
                "GEOID": geoid,
                "Neighborhood": neighborhood,
                "ACS Period": year,

                # Poverty rates and counts
                "White Poverty Rate (%)": white_poverty,
                "Black Poverty Rate (%)": black_poverty,
                "White Poverty Denominator": row.get(
                    f"{year} white_poverty Total"
                ),
                "Black Poverty Denominator": row.get(
                    f"{year} black_poverty Total"
                ),
                "White Poverty Rate MOE": white_poverty_moe,
                "Black Poverty Rate MOE": black_poverty_moe,

                # Poverty gap
                "Poverty Gap (pp)": poverty_gap,
                "Poverty Gap MOE": poverty_gap_moe,
                "Poverty Gap Assessment": assess_gap(
                    poverty_gap, poverty_gap_moe
                ),

                # Homeownership rates and counts
                "White Homeownership Rate (%)": white_homeownership,
                "Black Homeownership Rate (%)": black_homeownership,
                "White Housing Denominator": row.get(
                    f"{year} white_housing Total"
                ),
                "Black Housing Denominator": row.get(
                    f"{year} black_housing Total"
                ),
                "White Homeownership Rate MOE": white_homeownership_moe,
                "Black Homeownership Rate MOE": black_homeownership_moe,

                # Homeownership gap
                "Homeownership Gap (pp)": home_gap,
                "Homeownership Gap MOE": home_gap_moe,
                "Homeownership Gap Assessment": assess_gap(
                    home_gap, home_gap_moe
                ),
            })

    comparison = pd.DataFrame(results)

    # -----------------------------------------------------
    # DATA QUALITY CHECKS
    # -----------------------------------------------------

    comparison = comparison.sort_values(
        ["Neighborhood", "ACS Period"]
    ).reset_index(drop=True)

    comparison["Poverty Denominator Issue"] = (
        comparison["White Poverty Denominator"].isna()
        | comparison["Black Poverty Denominator"].isna()
        | (comparison["White Poverty Denominator"] <= 0)
        | (comparison["Black Poverty Denominator"] <= 0)
    )

    comparison["Housing Denominator Issue"] = (
        comparison["White Housing Denominator"].isna()
        | comparison["Black Housing Denominator"].isna()
        | (comparison["White Housing Denominator"] <= 0)
        | (comparison["Black Housing Denominator"] <= 0)
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(OUTPUT_FILE, index=False)

    # -----------------------------------------------------
    # SUMMARY OUTPUT
    # -----------------------------------------------------

    print("\nNEIGHBORHOOD COMPARISON")
    print("=" * 70)

    display_columns = [
        "Neighborhood",
        "ACS Period",
        "Black Poverty Rate (%)",
        "White Poverty Rate (%)",
        "Poverty Gap (pp)",
        "Black Homeownership Rate (%)",
        "White Homeownership Rate (%)",
        "Homeownership Gap (pp)",
    ]

    print(
        comparison[display_columns].round(2).to_string(index=False)
    )

    print("\nUNCERTAINTY ASSESSMENT")
    print("=" * 70)

    for measure in [
        "Poverty Gap Assessment",
        "Homeownership Gap Assessment"
    ]:
        print(f"\n{measure}:")
        print(comparison[measure].value_counts(dropna=False).to_string())

    print("\nDATA QUALITY")
    print("=" * 70)
    print(f"Total records: {len(comparison)}")
    print(f"Unique neighborhoods: {comparison['GEOID'].nunique()}")
    print(f"Expected records: {len(NEIGHBORHOODS) * len(PERIODS)}")
    print(
        "Poverty denominator issues:",
        int(comparison["Poverty Denominator Issue"].sum())
    )
    print(
        "Housing denominator issues:",
        int(comparison["Housing Denominator Issue"].sum())
    )

    print("\nCOMPARISON COMPLETE")
    print("=" * 70)
    print(f"Saved: {OUTPUT_FILE}")

    print(
        "\nNote: ACS margins of error are used to create approximate "
        "90% interval screening assessments. These should not be "
        "interpreted as definitive statistical significance tests."
    )


if __name__ == "__main__":
    main()
