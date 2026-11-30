
from pathlib import Path
import pandas as pd
import numpy as np

# ---------------------------------------------------------
# INVESTIGATE HOUSING COUNTS FOR SIX PRIORITY NEIGHBORHOODS
# ---------------------------------------------------------

INPUT_FILE = Path(
    "data/processed/master_acs_comparison_with_uncertainty.csv"
)

OUTPUT_FILE = Path(
    "data/processed/six_neighborhood_housing_diagnostic.csv"
)

NEIGHBORHOODS = {
    "47065002500": "North East Lake",
    "47065001600": "Westside - Riverfront Corridor",
    "47065002000": "Southside Gardens",
    "47065003200": "Eastdale - Foxwood Heights",
    "47065003300": "Woodmore",
    "47065011402": "Lake Hills - Washington Hills",
}

PERIODS = ["2010", "2019", "2024"]


def main():

    print("\nSIX-NEIGHBORHOOD HOUSING DIAGNOSTIC")
    print("=" * 75)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE, dtype={"GEOID": str})
    df["GEOID"] = df["GEOID"].str.zfill(11)

    selected = df[df["GEOID"].isin(NEIGHBORHOODS)].copy()

    missing = set(NEIGHBORHOODS) - set(selected["GEOID"])

    if missing:
        raise ValueError(f"Missing GEOIDs: {sorted(missing)}")

    results = []

    for _, row in selected.iterrows():

        geoid = row["GEOID"]
        neighborhood = NEIGHBORHOODS[geoid]

        for year in PERIODS:

            for race in ["white", "black"]:

                prefix = f"{year} {race}_housing"

                total = row.get(f"{prefix} Total")
                total_moe = row.get(f"{prefix} Total MOE")

                owner = row.get(f"{prefix} Owner Occupied")
                owner_moe = row.get(f"{prefix} Owner Occupied MOE")

                renter = row.get(f"{prefix} Renter Occupied")
                renter_moe = row.get(f"{prefix} Renter Occupied MOE")

                if pd.notna(total) and total > 0 and pd.notna(owner):
                    calculated_rate = owner / total * 100
                else:
                    calculated_rate = np.nan

                if pd.isna(total) or total <= 0:
                    denominator_status = "Missing or zero denominator"
                elif total < 50:
                    denominator_status = "Small denominator - review"
                else:
                    denominator_status = "Denominator available"

                if pd.isna(owner):
                    owner_status = "Missing owner count"
                elif owner == 0:
                    owner_status = "Zero owner estimate"
                else:
                    owner_status = "Owner estimate available"

                results.append({
                    "GEOID": geoid,
                    "Neighborhood": neighborhood,
                    "ACS Period": year,
                    "Householder Race": race.title(),

                    "Total Occupied Housing Units": total,
                    "Total Occupied MOE": total_moe,

                    "Owner Occupied Units": owner,
                    "Owner Occupied MOE": owner_moe,

                    "Renter Occupied Units": renter,
                    "Renter Occupied MOE": renter_moe,

                    "Calculated Homeownership Rate (%)": calculated_rate,

                    "Denominator Status": denominator_status,
                    "Owner Count Status": owner_status,
                })

    diagnostic = pd.DataFrame(results)

    diagnostic = diagnostic.sort_values(
        ["Neighborhood", "ACS Period", "Householder Race"]
    ).reset_index(drop=True)

    # -----------------------------------------------------
    # CHECK OWNER + RENTER COUNTS AGAINST TOTAL
    # -----------------------------------------------------

    diagnostic["Owner Plus Renter"] = (
        diagnostic["Owner Occupied Units"]
        + diagnostic["Renter Occupied Units"]
    )

    diagnostic["Count Difference"] = (
        diagnostic["Total Occupied Housing Units"]
        - diagnostic["Owner Plus Renter"]
    )

    diagnostic["Count Relationship Check"] = np.where(
        diagnostic["Count Difference"].abs() < 0.01,
        "Counts reconcile",
        "Review count difference"
    )

    # -----------------------------------------------------
    # SAVE FULL DIAGNOSTIC
    # -----------------------------------------------------

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    diagnostic.to_csv(OUTPUT_FILE, index=False)

    # -----------------------------------------------------
    # DISPLAY RESULTS
    # -----------------------------------------------------

    print("\nHOUSING COUNTS AND MARGINS OF ERROR")
    print("=" * 75)

    display_columns = [
        "Neighborhood",
        "ACS Period",
        "Householder Race",
        "Total Occupied Housing Units",
        "Total Occupied MOE",
        "Owner Occupied Units",
        "Owner Occupied MOE",
        "Renter Occupied Units",
        "Renter Occupied MOE",
        "Calculated Homeownership Rate (%)",
    ]

    print(
        diagnostic[display_columns]
        .round(2)
        .to_string(index=False)
    )

    # -----------------------------------------------------
    # FLAG UNUSUAL ESTIMATES
    # -----------------------------------------------------

    print("\nESTIMATES REQUIRING REVIEW")
    print("=" * 75)

    flagged = diagnostic[
        (diagnostic["Denominator Status"] != "Denominator available")
        | (diagnostic["Owner Count Status"] != "Owner estimate available")
        | (diagnostic["Count Relationship Check"] != "Counts reconcile")
    ]

    if flagged.empty:
        print("No zero counts, small denominators, or count mismatches found.")
    else:
        print(
            flagged[
                [
                    "Neighborhood",
                    "ACS Period",
                    "Householder Race",
                    "Total Occupied Housing Units",
                    "Owner Occupied Units",
                    "Denominator Status",
                    "Owner Count Status",
                    "Count Relationship Check",
                ]
            ].to_string(index=False)
        )

    # -----------------------------------------------------
    # FINAL VALIDATION
    # -----------------------------------------------------

    print("\nFINAL VALIDATION")
    print("=" * 75)

    print(f"Total records: {len(diagnostic)}")
    print(f"Expected records: {len(NEIGHBORHOODS) * len(PERIODS) * 2}")
    print(f"Unique neighborhoods: {diagnostic['GEOID'].nunique()}")
    print(
        "Missing total occupied counts:",
        int(diagnostic["Total Occupied Housing Units"].isna().sum())
    )
    print(
        "Missing owner counts:",
        int(diagnostic["Owner Occupied Units"].isna().sum())
    )
    print(
        "Count mismatches:",
        int(
            (
                diagnostic["Count Relationship Check"]
                != "Counts reconcile"
            ).sum()
        )
    )

    print("\nHOUSING DIAGNOSTIC COMPLETE")
    print("=" * 75)
    print(f"Saved: {OUTPUT_FILE}")

    print(
        "\nImportant: ACS estimates and margins of error are survey-based. "
        "A zero estimate does not necessarily mean there are literally "
        "no homeowners in a neighborhood."
    )


if __name__ == "__main__":
    main()
