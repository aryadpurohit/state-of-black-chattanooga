
from pathlib import Path
import pandas as pd
import numpy as np

# ---------------------------------------------------------
# FINAL NEIGHBORHOOD RESEARCH DATASET
# Six priority neighborhoods, 2010–2024
# ---------------------------------------------------------

DATA_DIR = Path("data/processed")

COMPARISON_FILE = DATA_DIR / "six_neighborhood_comparison.csv"
RELIABILITY_FILE = DATA_DIR / "six_neighborhood_reliability_report.csv"
HOUSING_FILE = DATA_DIR / "six_neighborhood_housing_diagnostic.csv"
PRIORITY_FILE = DATA_DIR / "evidence_based_tract_priority_report.csv"

OUTPUT_FILE = DATA_DIR / "final_neighborhood_research_dataset.csv"
QUALITY_FILE = DATA_DIR / "final_neighborhood_research_quality_report.csv"

NEIGHBORHOODS = {
    "47065002500": "North East Lake",
    "47065001600": "Westside - Riverfront Corridor",
    "47065002000": "Southside Gardens",
    "47065003200": "Eastdale - Foxwood Heights",
    "47065003300": "Woodmore",
    "47065011402": "Lake Hills - Washington Hills",
}


def require_file(path):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")


def find_priority_column(df):
    """Find the priority classification column."""

    candidates = [
        "Priority Category",
        "Category",
        "Priority",
    ]

    for column in candidates:
        if column in df.columns:
            return column

    raise ValueError(
        "Could not find a priority category column. "
        f"Available columns: {df.columns.tolist()}"
    )


def main():

    print("\nFINAL NEIGHBORHOOD RESEARCH DATASET")
    print("=" * 75)

    # -----------------------------------------------------
    # CHECK INPUT FILES
    # -----------------------------------------------------

    input_files = [
        COMPARISON_FILE,
        RELIABILITY_FILE,
        HOUSING_FILE,
        PRIORITY_FILE,
    ]

    for path in input_files:
        require_file(path)

    # -----------------------------------------------------
    # LOAD DATA
    # -----------------------------------------------------

    comparison = pd.read_csv(
        COMPARISON_FILE,
        dtype={"GEOID": str}
    )

    reliability = pd.read_csv(
        RELIABILITY_FILE,
        dtype={"GEOID": str}
    )

    housing = pd.read_csv(
        HOUSING_FILE,
        dtype={"GEOID": str}
    )

    priority = pd.read_csv(
        PRIORITY_FILE,
        dtype={"GEOID": str}
    )

    for df in [comparison, reliability, housing, priority]:
        df["GEOID"] = df["GEOID"].str.zfill(11)

    comparison["ACS Period"] = comparison["ACS Period"].astype(str)
    reliability["ACS Period"] = reliability["ACS Period"].astype(str)
    housing["ACS Period"] = housing["ACS Period"].astype(str)

    print(f"Comparison records: {len(comparison)}")
    print(f"Reliability records: {len(reliability)}")
    print(f"Housing diagnostic records: {len(housing)}")
    print(f"Priority records: {len(priority)}")

    # -----------------------------------------------------
    # VALIDATE GEOGRAPHIC COVERAGE
    # -----------------------------------------------------

    expected_geoids = set(NEIGHBORHOODS)

    for name, df in [
        ("Comparison", comparison),
        ("Reliability", reliability),
        ("Housing", housing),
        ("Priority", priority),
    ]:
        found = set(df["GEOID"])
        missing = expected_geoids - found

        if missing:
            raise ValueError(
                f"{name} dataset is missing GEOIDs: {sorted(missing)}"
            )

    # -----------------------------------------------------
    # MERGE COMPARISON AND RELIABILITY
    # -----------------------------------------------------

    if comparison.duplicated(["GEOID", "ACS Period"]).any():
        raise ValueError("Duplicate comparison GEOID-period records.")

    if reliability.duplicated(["GEOID", "ACS Period"]).any():
        raise ValueError("Duplicate reliability GEOID-period records.")

    research = comparison.merge(
        reliability,
        on=["GEOID", "Neighborhood", "ACS Period"],
        how="left",
        validate="one_to_one",
        suffixes=("", "_reliability")
    )

    # -----------------------------------------------------
    # ADD HOUSING SOURCE COUNTS AND MOEs
    # -----------------------------------------------------

    housing_fields = [
        "Total Occupied Housing Units",
        "Total Occupied MOE",
        "Owner Occupied Units",
        "Owner Occupied MOE",
        "Renter Occupied Units",
        "Renter Occupied MOE",
        "Denominator Status",
        "Owner Count Status",
        "Count Relationship Check",
    ]

    missing_housing_fields = [
        field for field in housing_fields
        if field not in housing.columns
    ]

    if missing_housing_fields:
        raise ValueError(
            f"Housing diagnostic is missing columns: {missing_housing_fields}"
        )

    housing_wide = housing.pivot(
        index=["GEOID", "ACS Period"],
        columns="Householder Race",
        values=housing_fields
    )

    housing_wide.columns = [
        f"{race} {field}"
        for field, race in housing_wide.columns
    ]

    housing_wide = housing_wide.reset_index()

    research = research.merge(
        housing_wide,
        on=["GEOID", "ACS Period"],
        how="left",
        validate="one_to_one"
    )

    # -----------------------------------------------------
    # ADD PRIORITY CATEGORY
    # -----------------------------------------------------

    priority_column = find_priority_column(priority)

    if priority["GEOID"].duplicated().any():
        raise ValueError("Priority dataset has duplicate GEOIDs.")

    priority_fields = ["GEOID", priority_column]

    # Preserve additional useful priority fields if available.
    optional_priority_fields = [
        "2010 Poverty Gap",
        "2019 Poverty Gap",
        "2024 Poverty Gap",
        "Distinguishable Positive Gap Count",
        "Minimum Black Poverty Denominator",
    ]

    for field in optional_priority_fields:
        if field in priority.columns:
            priority_fields.append(field)

    priority_subset = priority[priority_fields].copy()

    if priority_column != "Priority Category":
        priority_subset = priority_subset.rename(
            columns={priority_column: "Priority Category"}
        )

    research = research.merge(
        priority_subset,
        on="GEOID",
        how="left",
        validate="many_to_one"
    )

    # -----------------------------------------------------
    # ADD NEIGHBORHOOD LABELS
    # -----------------------------------------------------

    research["Neighborhood"] = research["GEOID"].map(NEIGHBORHOODS)

    # -----------------------------------------------------
    # CREATE INTERPRETATION FLAGS
    # -----------------------------------------------------

    research["Poverty Gap Direction"] = np.select(
        [
            research["Poverty Gap (pp)"] > 0,
            research["Poverty Gap (pp)"] < 0,
            research["Poverty Gap (pp)"] == 0,
        ],
        [
            "Black poverty rate higher",
            "White poverty rate higher",
            "Rates equal",
        ],
        default="Unavailable"
    )

    research["Homeownership Gap Direction"] = np.select(
        [
            research["Homeownership Gap (pp)"] < 0,
            research["Homeownership Gap (pp)"] > 0,
            research["Homeownership Gap (pp)"] == 0,
        ],
        [
            "Black homeownership rate lower",
            "White homeownership rate lower",
            "Rates equal",
        ],
        default="Unavailable"
    )

    # Flag zero owner estimates rather than interpreting them as
    # proof that no homeowners exist.
    zero_owner_columns = [
        "Black Owner Occupied Units",
        "White Owner Occupied Units",
    ]

    research["Zero Owner Estimate Present"] = (
        research[zero_owner_columns].eq(0).any(axis=1)
    )

    research["Housing Counts Reconcile"] = (
        research["Black Count Relationship Check"].eq("Counts reconcile")
        & research["White Count Relationship Check"].eq("Counts reconcile")
    )

    research["Research Caution Notes"] = ""

    for index, row in research.iterrows():

        notes = []

        if row["Zero Owner Estimate Present"]:
            notes.append(
                "At least one zero owner-occupied ACS estimate; interpret cautiously"
            )

        if not row["Housing Counts Reconcile"]:
            notes.append("Housing count relationship requires review")

        if row["Poverty Gap Assessment"] == "Gap not distinguishable from zero":
            notes.append(
                "Poverty gap not distinguishable from zero under approximate interval rule"
            )

        if row["Homeownership Gap Assessment"] == "Gap not distinguishable from zero":
            notes.append(
                "Homeownership gap not distinguishable from zero under approximate interval rule"
            )

        research.at[index, "Research Caution Notes"] = "; ".join(notes)

    # -----------------------------------------------------
    # ORGANIZE AND SAVE FINAL DATASET
    # -----------------------------------------------------

    research = research.sort_values(
        ["Neighborhood", "ACS Period"]
    ).reset_index(drop=True)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    research.to_csv(OUTPUT_FILE, index=False)

    # -----------------------------------------------------
    # CREATE QUALITY REPORT
    # -----------------------------------------------------

    quality = pd.DataFrame([
        {
            "Validation": "Expected records",
            "Result": 18,
            "Status": "Expected",
        },
        {
            "Validation": "Actual records",
            "Result": len(research),
            "Status": "Pass" if len(research) == 18 else "Review",
        },
        {
            "Validation": "Unique neighborhoods",
            "Result": research["GEOID"].nunique(),
            "Status": (
                "Pass"
                if research["GEOID"].nunique() == 6
                else "Review"
            ),
        },
        {
            "Validation": "Missing priority categories",
            "Result": research["Priority Category"].isna().sum(),
            "Status": (
                "Pass"
                if research["Priority Category"].notna().all()
                else "Review"
            ),
        },
        {
            "Validation": "Missing poverty reliability assessments",
            "Result": research["Poverty Gap Assessment"].isna().sum(),
            "Status": (
                "Pass"
                if research["Poverty Gap Assessment"].notna().all()
                else "Review"
            ),
        },
        {
            "Validation": "Missing homeownership reliability assessments",
            "Result": research["Homeownership Gap Assessment"].isna().sum(),
            "Status": (
                "Pass"
                if research["Homeownership Gap Assessment"].notna().all()
                else "Review"
            ),
        },
        {
            "Validation": "Housing count mismatches",
            "Result": (~research["Housing Counts Reconcile"]).sum(),
            "Status": (
                "Pass"
                if research["Housing Counts Reconcile"].all()
                else "Review"
            ),
        },
        {
            "Validation": "Rows with zero owner estimates",
            "Result": research["Zero Owner Estimate Present"].sum(),
            "Status": "Flagged for interpretation",
        },
    ])

    quality.to_csv(QUALITY_FILE, index=False)

    # -----------------------------------------------------
    # DISPLAY SUMMARY
    # -----------------------------------------------------

    print("\nPRIORITY CATEGORY COUNTS")
    print("=" * 75)

    print(
        research[["GEOID", "Neighborhood", "Priority Category"]]
        .drop_duplicates()
        .sort_values("Priority Category")
        .to_string(index=False)
    )

    print("\nPOVERTY AND HOMEOWNERSHIP SUMMARY")
    print("=" * 75)

    summary_columns = [
        "Neighborhood",
        "ACS Period",
        "Black Poverty Rate (%)",
        "White Poverty Rate (%)",
        "Poverty Gap (pp)",
        "Black Homeownership Rate (%)",
        "White Homeownership Rate (%)",
        "Homeownership Gap (pp)",
        "Poverty Gap Assessment",
        "Homeownership Gap Assessment",
    ]

    print(
        research[summary_columns]
        .round(2)
        .to_string(index=False)
    )

    print("\nFINAL QUALITY REPORT")
    print("=" * 75)
    print(quality.to_string(index=False))

    print("\nFINAL DATASET CREATED")
    print("=" * 75)
    print(f"Research dataset: {OUTPUT_FILE}")
    print(f"Quality report: {QUALITY_FILE}")
    print(f"Total records: {len(research)}")
    print(f"Total columns: {len(research.columns)}")


if __name__ == "__main__":
    main()
