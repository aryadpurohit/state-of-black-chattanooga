
from pathlib import Path
import pandas as pd
import numpy as np

# ---------------------------------------------------------
# NEIGHBORHOOD DATA RELIABILITY REPORT
# Six priority neighborhoods, 2010–2024
# ---------------------------------------------------------

INPUT_FILE = Path(
    "data/processed/master_acs_comparison_with_uncertainty.csv"
)

OUTPUT_DIR = Path("data/processed")

OUTPUT_FILE = OUTPUT_DIR / "six_neighborhood_reliability_report.csv"
SUMMARY_FILE = OUTPUT_DIR / "six_neighborhood_reliability_summary.csv"

NEIGHBORHOODS = {
    "47065002500": "North East Lake",
    "47065001600": "Westside - Riverfront Corridor",
    "47065002000": "Southside Gardens",
    "47065003200": "Eastdale - Foxwood Heights",
    "47065003300": "Woodmore",
    "47065011402": "Lake Hills - Washington Hills",
}

PERIODS = ["2010", "2019", "2024"]

# Preliminary project screening thresholds.
# These are not official Census Bureau reliability standards.
USABLE_MOE_PERCENT = 30
CAUTION_MOE_PERCENT = 50

MOE_MULTIPLIER = 1.645


def classify_rate(rate, moe, denominator):
    """
    Evaluate the relative size of a rate's margin of error.

    Relative MOE = MOE / absolute rate * 100.

    The thresholds are preliminary project screening rules.
    """

    if pd.isna(rate) or pd.isna(moe) or pd.isna(denominator):
        return "Insufficient evidence - missing data"

    if denominator <= 0:
        return "Insufficient evidence - zero denominator"

    if moe < 0:
        return "Insufficient evidence - invalid MOE"

    # A zero rate makes a relative MOE undefined.
    if rate == 0:
        return "Insufficient evidence - zero rate"

    relative_moe = abs(moe / rate) * 100

    if relative_moe <= USABLE_MOE_PERCENT:
        return "Usable for comparison"

    if relative_moe <= CAUTION_MOE_PERCENT:
        return "Use with caution"

    return "Insufficient evidence - high relative MOE"


def classify_gap(gap, moe):
    """
    Evaluate whether the approximate 90% interval
    around a Black-White gap excludes zero.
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


def main():

    print("\nSIX-NEIGHBORHOOD RELIABILITY ANALYSIS")
    print("=" * 75)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE, dtype={"GEOID": str})
    df["GEOID"] = df["GEOID"].str.zfill(11)

    selected = df[df["GEOID"].isin(NEIGHBORHOODS)].copy()

    missing = set(NEIGHBORHOODS) - set(selected["GEOID"])

    if missing:
        raise ValueError(f"Missing GEOIDs: {sorted(missing)}")

    if selected["GEOID"].duplicated().any():
        raise ValueError("Duplicate GEOIDs found.")

    results = []

    for _, row in selected.iterrows():

        geoid = row["GEOID"]
        neighborhood = NEIGHBORHOODS[geoid]

        for year in PERIODS:

            # ---------------------------------------------
            # POVERTY
            # ---------------------------------------------

            white_poverty_rate = row.get(
                f"{year} White Poverty Rate"
            )

            black_poverty_rate = row.get(
                f"{year} Black Poverty Rate"
            )

            white_poverty_moe = row.get(
                f"{year} White Poverty Rate MOE"
            )

            black_poverty_moe = row.get(
                f"{year} Black Poverty Rate MOE"
            )

            poverty_gap = row.get(
                f"{year} Poverty Gap (pp)"
            )

            poverty_gap_moe = row.get(
                f"{year} Poverty Gap MOE"
            )

            white_poverty_denominator = row.get(
                f"{year} white_poverty Total"
            )

            black_poverty_denominator = row.get(
                f"{year} black_poverty Total"
            )

            white_poverty_status = classify_rate(
                white_poverty_rate,
                white_poverty_moe,
                white_poverty_denominator
            )

            black_poverty_status = classify_rate(
                black_poverty_rate,
                black_poverty_moe,
                black_poverty_denominator
            )

            poverty_gap_status = classify_gap(
                poverty_gap,
                poverty_gap_moe
            )

            # ---------------------------------------------
            # HOMEOWNERSHIP
            # ---------------------------------------------

            white_home_rate = row.get(
                f"{year} White Homeownership Rate"
            )

            black_home_rate = row.get(
                f"{year} Black Homeownership Rate"
            )

            white_home_moe = row.get(
                f"{year} White Homeownership Rate MOE"
            )

            black_home_moe = row.get(
                f"{year} Black Homeownership Rate MOE"
            )

            home_gap = row.get(
                f"{year} Homeownership Gap (pp)"
            )

            home_gap_moe = row.get(
                f"{year} Homeownership Gap MOE"
            )

            white_home_denominator = row.get(
                f"{year} white_housing Total"
            )

            black_home_denominator = row.get(
                f"{year} black_housing Total"
            )

            white_home_status = classify_rate(
                white_home_rate,
                white_home_moe,
                white_home_denominator
            )

            black_home_status = classify_rate(
                black_home_rate,
                black_home_moe,
                black_home_denominator
            )

            home_gap_status = classify_gap(
                home_gap,
                home_gap_moe
            )

            results.append({

                "GEOID": geoid,
                "Neighborhood": neighborhood,
                "ACS Period": year,

                # Poverty
                "White Poverty Rate (%)": white_poverty_rate,
                "White Poverty Rate MOE": white_poverty_moe,
                "White Poverty Reliability": white_poverty_status,

                "Black Poverty Rate (%)": black_poverty_rate,
                "Black Poverty Rate MOE": black_poverty_moe,
                "Black Poverty Reliability": black_poverty_status,

                "Poverty Gap (pp)": poverty_gap,
                "Poverty Gap MOE": poverty_gap_moe,
                "Poverty Gap Assessment": poverty_gap_status,

                # Homeownership
                "White Homeownership Rate (%)": white_home_rate,
                "White Homeownership Rate MOE": white_home_moe,
                "White Homeownership Reliability": white_home_status,

                "Black Homeownership Rate (%)": black_home_rate,
                "Black Homeownership Rate MOE": black_home_moe,
                "Black Homeownership Reliability": black_home_status,

                "Homeownership Gap (pp)": home_gap,
                "Homeownership Gap MOE": home_gap_moe,
                "Homeownership Gap Assessment": home_gap_status,
            })

    report = pd.DataFrame(results)

    report = report.sort_values(
        ["Neighborhood", "ACS Period"]
    ).reset_index(drop=True)

    # -----------------------------------------------------
    # SUMMARY BY NEIGHBORHOOD
    # -----------------------------------------------------

    summary = []

    for neighborhood, group in report.groupby("Neighborhood"):

        poverty_usable = (
            group["White Poverty Reliability"].eq("Usable for comparison")
            & group["Black Poverty Reliability"].eq("Usable for comparison")
        ).sum()

        home_usable = (
            group["White Homeownership Reliability"].eq("Usable for comparison")
            & group["Black Homeownership Reliability"].eq("Usable for comparison")
        ).sum()

        summary.append({
            "Neighborhood": neighborhood,
            "Poverty Periods Usable": poverty_usable,
            "Poverty Periods with Caution or Insufficient Evidence": (
                len(group) - poverty_usable
            ),
            "Homeownership Periods Usable": home_usable,
            "Homeownership Periods with Caution or Insufficient Evidence": (
                len(group) - home_usable
            ),
            "Poverty Gaps Distinguishable from Zero": group[
                "Poverty Gap Assessment"
            ].str.contains("distinguishable from zero", na=False).sum(),
            "Homeownership Gaps Distinguishable from Zero": group[
                "Homeownership Gap Assessment"
            ].str.contains("distinguishable from zero", na=False).sum(),
        })

    summary_df = pd.DataFrame(summary)

    # -----------------------------------------------------
    # SAVE OUTPUTS
    # -----------------------------------------------------

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report.to_csv(OUTPUT_FILE, index=False)
    summary_df.to_csv(SUMMARY_FILE, index=False)

    # -----------------------------------------------------
    # DISPLAY RESULTS
    # -----------------------------------------------------

    print("\nDETAILED RELIABILITY RESULTS")
    print("=" * 75)

    display_columns = [
        "Neighborhood",
        "ACS Period",
        "White Poverty Reliability",
        "Black Poverty Reliability",
        "Poverty Gap Assessment",
        "White Homeownership Reliability",
        "Black Homeownership Reliability",
        "Homeownership Gap Assessment",
    ]

    print(report[display_columns].to_string(index=False))

    print("\nNEIGHBORHOOD SUMMARY")
    print("=" * 75)

    print(summary_df.to_string(index=False))

    print("\nFINAL VALIDATION")
    print("=" * 75)
    print(f"Total records: {len(report)}")
    print(f"Expected records: 18")
    print(f"Unique neighborhoods: {report['GEOID'].nunique()}")
    print(f"Unique ACS periods: {report['ACS Period'].nunique()}")

    print("\nRELIABILITY ANALYSIS COMPLETE")
    print("=" * 75)
    print(f"Detailed report: {OUTPUT_FILE}")
    print(f"Summary report: {SUMMARY_FILE}")

    print("\nIMPORTANT METHODOLOGICAL NOTES")
    print("- Relative MOE thresholds are preliminary project rules.")
    print("- A gap not distinguishable from zero is not automatically unreliable.")
    print("- These approximate intervals are not definitive significance tests.")
    print("- Reliability classifications are separate for each race and measure.")


if __name__ == "__main__":
    main()
