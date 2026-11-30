Research Reproduction Guide
State of Black Chattanooga
Author: Arya Purohit
Project: State of Black Chattanooga Data Analysis
Primary language: Python
Primary libraries: pandas, NumPy, GeoPandas

1. Overview
This guide documents how to reproduce the project's main longitudinal ACS analysis and six-neighborhood research dataset.
All commands should be run from the root directory of the state-of-black-chattanooga repository.
The pipeline uses ACS 5-Year Estimates for 2010, 2019, and 2024.
2. Prerequisites
Before running the pipeline:
Python 3 must be installed.
Required Python libraries must be installed.
Raw ACS and Census files must be available in data/raw/.
The project must be opened from its repository root.
Install the primary libraries if needed:
python3 -m pip install pandas numpy requests python-dotenv geopandas plotly streamlit
Some download scripts may require a Census API key configured in the project's environment file.
Do not commit API keys or other credentials to GitHub.
3. Main Research Pipeline
Step 1: Build the Common Tract Geography
python3 src/build_common_tract_universe.py
Inputs:
2010 poverty and housing datasets.
2019 poverty and housing datasets.
2024 poverty and housing datasets.
Outputs:
data/processed/common_tract_geoids.csv
data/processed/common_tract_geography_audit.csv
Purpose:
Identifies Census tract GEOIDs shared across the three reporting periods.
Step 2: Build the Master ACS Comparison
python3 src/build_master_acs_comparison.py
Inputs:
common_tract_geoids.csv
Raw 2010, 2019, and 2024 ACS poverty and housing datasets.
Outputs:
master_acs_comparison_2010_2019_2024.csv
master_acs_comparison_quality_report.csv
Purpose:
Combines the poverty and housing estimates into a common longitudinal dataset.
Step 3: Merge 2024 Margins of Error
python3 src/merge_2024_moes_into_master.py
Inputs:
master_acs_comparison_2010_2019_2024.csv
Raw 2024 MOE files in data/raw/acs_2024_moe/
Outputs:
master_acs_comparison_2010_2019_2024_with_moes.csv
master_acs_moe_merge_quality_report.csv
Purpose:
Adds the 2024 margins of error to the master comparison.
Step 4: Calculate Rate and Gap Uncertainty
python3 src/calculate_acs_rate_uncertainty.py
Input:
master_acs_comparison_2010_2019_2024_with_moes.csv
Outputs:
master_acs_comparison_with_uncertainty.csv
acs_rate_uncertainty_quality_report.csv
acs_denominator_quality_report.csv
Purpose:
Calculates derived rates, disparity gaps, and approximate uncertainty measures.
Step 5: Validate ACS Uncertainty
python3 src/validate_acs_uncertainty.py
Input:
master_acs_comparison_with_uncertainty.csv
Outputs:
acs_uncertainty_validation.csv
acs_moe_validation_details.csv
acs_uncertainty_validation_summary.csv
Purpose:
Reviews uncertainty intervals and the availability of estimates.
Step 6: Analyze Changes Over Time
python3 src/analyze_acs_changes_over_time.py
Input:
acs_uncertainty_validation.csv
Outputs:
acs_changes_over_time.csv
acs_changes_over_time_summary.csv
Purpose:
Examines changes across:
2010–2019
2019–2024
2010–2024
Step 7: Build Neighborhood Trend Reports
python3 src/build_neighborhood_trend_report.py
Inputs:
acs_uncertainty_validation.csv
acs_changes_over_time.csv
Outputs include:
common_tract_weighted_rates.csv
top_black_poverty_rate_increases.csv
top_black_poverty_rate_decreases.csv
persistent_poverty_gap_tracts.csv
homeownership_gap_tract_trends.csv
tract_uncertainty_review.csv
neighborhood_priority_summary.csv
Purpose:
Identifies tract-level trends and patterns that warrant further investigation.
Step 8: Build the Evidence-Based Priority Report
python3 src/build_evidence_based_priority_report.py
Inputs:
acs_uncertainty_validation.csv
acs_changes_over_time.csv
Outputs:
evidence_based_tract_priority_report.csv
evidence_based_priority_summary.csv
Purpose:
Classifies tracts using the project's research screening rules.
Step 9: Build the Six-Neighborhood Comparison
python3 src/build_six_neighborhood_comparison.py
Input:
master_acs_comparison_with_uncertainty.csv
Output:
six_neighborhood_comparison.csv
Purpose:
Creates the comparison dataset for the six selected neighborhoods across all three reporting periods.
Step 10: Build Neighborhood Reliability Report
python3 src/build_neighborhood_reliability_report.py
Input:
master_acs_comparison_with_uncertainty.csv
Outputs:
six_neighborhood_reliability_report.csv
six_neighborhood_reliability_summary.csv
Purpose:
Classifies the reliability of the selected neighborhoods' rates and disparity estimates using project-defined screening thresholds.
Step 11: Investigate Neighborhood Housing Estimates
python3 src/investigate_six_neighborhood_housing.py
Input:
master_acs_comparison_with_uncertainty.csv
Output:
six_neighborhood_housing_diagnostic.csv
Purpose:
Checks owner-occupied and renter-occupied housing counts and identifies estimates requiring caution.
Step 12: Assemble the Final Neighborhood Research Dataset
python3 src/build_final_neighborhood_research_dataset.py
Inputs:
six_neighborhood_comparison.csv
six_neighborhood_reliability_report.csv
six_neighborhood_housing_diagnostic.csv
evidence_based_tract_priority_report.csv
Outputs:
final_neighborhood_research_dataset.csv
final_neighborhood_research_quality_report.csv
Purpose:
Combines the neighborhood-level analysis, reliability assessments, housing diagnostics, and priority classifications.
Step 13: Clean the Final Research Dataset
python3 src/clean_final_neighborhood_research_dataset.py
Input:
final_neighborhood_research_dataset.csv
Outputs:
final_neighborhood_research_dataset_clean.csv
final_neighborhood_research_cleaning_report.csv
Purpose:
Removes verified duplicate columns, standardizes missing caution notes, and validates the final dataset.
4. Final Research Outputs
The primary final research dataset is:
data/processed/final_neighborhood_research_dataset_clean.csv
It contains:
Six neighborhoods.
Three ACS reporting periods.
Poverty rates by race.
Homeownership rates by race.
Poverty and homeownership disparity gaps.
Margins of error and reliability assessments.
Housing count diagnostics.
Priority classifications.
Research caution notes.
The cleaned dataset contains 18 records and 56 columns.
5. Optional Geographic and Diagnostic Workflows
The project also contains scripts for additional geographic and population investigations.
These include:
build_block_crosswalk.py
allocate_2010_block_population.py
analyze_unallocated_population.py
investigate_low_population_tracts.py
investigate_incomplete_block_counts.py
validate_2010_population_allocation.py
validate_tract_population_quality.py
These scripts support geographic quality assurance and population allocation research. They are not all required to regenerate the final six-neighborhood dataset if the necessary processed inputs already exist.
6. Important Interpretation Notes
The longitudinal comparison uses 77 common tract GEOIDs.
The 2024 geography contains 87 tracts.
ACS five-year estimates represent five-year collection periods.
Margins of error and derived uncertainty measures should be considered when interpreting differences.
The project's 30% and 50% relative-MOE thresholds are preliminary screening rules, not official Census standards.
Approximate uncertainty intervals should not be described as definitive statistical significance tests.
Neighborhood priority categories are research screening labels, not official rankings.
7. Reproducibility and File Organization
The project uses the following directory structure:
state-of-black-chattanooga/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│
├── dashboard/
│
├── visualizations/
│
├── fact_sheets/
│
├── docs/
│
└── README.md
Raw source files should be preserved. Processed datasets should be regenerated using the scripts in src/ when the underlying data or methodology changes.
The original and cleaned final neighborhood datasets should both be retained to support auditing and validation.

