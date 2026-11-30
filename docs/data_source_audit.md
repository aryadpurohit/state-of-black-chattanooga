# Data Source and Processing Audit
## State of Black Chattanooga Research Project

**Prepared by:** Arya Purohit  
**Organization:** Urban League of Greater Chattanooga  
**Project:** State of Black Chattanooga Data Analysis

---

## 1. Purpose

This document records the original data sources, processing scripts, analytical datasets, and quality-control outputs used in the State of Black Chattanooga research project.

The purpose is to make the research process transparent, organized, and reproducible. Each major stage is connected to the files and scripts used to prepare and analyze the data.

## 2. Raw Data Sources

Original data files are organized under `data/raw/`.

### 2.1 American Community Survey Data

The project uses American Community Survey (ACS) 5-Year Estimates for three reporting periods.

| Period | Directory | Measures |
|---|---|---|
| 2010 ACS 5-Year | `data/raw/acs_2010_acs5/` | Black and White poverty and housing |
| 2019 ACS 5-Year | `data/raw/acs_2019/` | Black and White poverty and housing |
| 2024 ACS 5-Year | `data/raw/acs_2024/` | Black and White poverty and housing |
| 2024 ACS MOEs | `data/raw/acs_2024_moe/` | Margins of error for poverty and housing |

The primary ACS tables are:

- **B17001A:** Poverty status by sex by age for the White alone population.
- **B17001B:** Poverty status by sex by age for the Black or African American alone population.
- **B25003A:** Tenure for the White alone householder population.
- **B25003B:** Tenure for the Black or African American alone householder population.

### 2.2 Population and Geographic Data

Additional source files are organized under:

- `data/raw/acs_2010/`
- `data/raw/census_boundaries/`

These include:

- 2010 Census block population.
- 2010 Census block boundaries.
- 2020 Census tract boundaries.
- 2024 Census tract boundaries.
- Geographic relationship and crosswalk files.

These files support geographic harmonization, population allocation investigations, and spatial analysis.

## 3. Data Collection Scripts

The project includes the following data collection scripts:

| Script | Purpose |
|---|---|
| `download_poverty_housing.py` | Downloads poverty and housing estimates |
| `download_2024_acs_moes.py` | Downloads 2024 ACS margins of error |
| `download_2010_block_population.py` | Downloads 2010 Census block population |
| `download_tract_boundaries.py` | Downloads Census geographic boundaries |
| `download_census_data.py` | Collects Census population data |

Raw source files are retained separately from processed analytical datasets.

## 4. Geographic Harmonization

Census tract boundaries can change between reporting periods. The project compares geographic identifiers to establish a consistent foundation for longitudinal analysis.

| Script | Purpose |
|---|---|
| `compare_acs_tract_geographies.py` | Compares tract GEOIDs across reporting periods |
| `build_common_tract_universe.py` | Identifies GEOIDs shared across all three periods |
| `build_block_crosswalk.py` | Builds a 2010 block to 2020 tract crosswalk |
| `allocate_2010_block_population.py` | Allocates 2010 block population to newer tract geography |

Important geographic outputs include:

- `data/processed/common_tract_geoids.csv`
- `data/processed/common_tract_geography_audit.csv`
- `data/processed/acs_2019/block_to_tract_crosswalk_2010_2020.csv`
- `data/processed/acs_2019/population_2010_block_allocated_to_2020_tracts.csv`
- `data/processed/acs_2019/population_2010_block_allocation_audit.csv`

The longitudinal ACS comparison uses 77 common tract GEOIDs. The 2024 geography contains 87 Hamilton County tracts.

The 2010 block population allocation is a separate geographic investigation. It is not used to redistribute ACS poverty or housing estimates across changed tract boundaries.

## 5. Master Data Preparation and Calculations

The master analytical dataset is developed through several processing stages.

| Script | Purpose | Main output |
|---|---|---|
| `build_master_acs_comparison.py` | Combines poverty and housing estimates across reporting periods | `master_acs_comparison_2010_2019_2024.csv` |
| `merge_2024_moes_into_master.py` | Adds 2024 margins of error | `master_acs_comparison_2010_2019_2024_with_moes.csv` |
| `calculate_acs_rate_uncertainty.py` | Calculates rates, disparity gaps, and approximate uncertainty | `master_acs_comparison_with_uncertainty.csv` |
| `validate_acs_uncertainty.py` | Reviews uncertainty estimates and intervals | `acs_uncertainty_validation.csv` |
| `analyze_acs_changes_over_time.py` | Analyzes changes between reporting periods | `acs_changes_over_time.csv` |

These datasets form the foundation for the project's longitudinal and neighborhood-level analysis.

## 6. Neighborhood Analysis

### 6.1 Tract-Level Trend Analysis

`build_neighborhood_trend_report.py` produces several research outputs:

- `common_tract_weighted_rates.csv`
- `top_black_poverty_rate_increases.csv`
- `top_black_poverty_rate_decreases.csv`
- `persistent_poverty_gap_tracts.csv`
- `homeownership_gap_tract_trends.csv`
- `tract_uncertainty_review.csv`
- `neighborhood_priority_summary.csv`

These outputs help identify geographic patterns, changes in poverty rates, and persistent disparities.

### 6.2 Evidence-Based Priority Screening

`build_evidence_based_priority_report.py` produces:

- `evidence_based_tract_priority_report.csv`
- `evidence_based_priority_summary.csv`

The report uses project-defined research screening categories:

- High-priority persistent disparity.
- Emerging poverty gap concern.
- Persistent poverty gap.
- Monitor / insufficient evidence.

These categories are internal research classifications, not official Census designations or definitive neighborhood rankings.

### 6.3 Six-Neighborhood Comparison

`build_six_neighborhood_comparison.py` produces:

`data/processed/six_neighborhood_comparison.csv`

This dataset compares six selected neighborhoods across the 2010, 2019, and 2024 ACS periods.

### 6.4 Reliability and Housing Diagnostics

| Script | Output |
|---|---|
| `build_neighborhood_reliability_report.py` | `six_neighborhood_reliability_report.csv` |
| `investigate_six_neighborhood_housing.py` | `six_neighborhood_housing_diagnostic.csv` |

These reports provide additional information about estimate reliability, margins of error, housing counts, and potential interpretation concerns.

## 7. Final Research Dataset

The final neighborhood research dataset is assembled using:

`build_final_neighborhood_research_dataset.py`

Its primary inputs are:

- `six_neighborhood_comparison.csv`
- `six_neighborhood_reliability_report.csv`
- `six_neighborhood_housing_diagnostic.csv`
- `evidence_based_tract_priority_report.csv`

Its outputs are:

- `final_neighborhood_research_dataset.csv`
- `final_neighborhood_research_quality_report.csv`

The dataset contains 18 records representing six neighborhoods across three ACS periods.

The cleaned version is created using:

`clean_final_neighborhood_research_dataset.py`

Its outputs are:

- `final_neighborhood_research_dataset_clean.csv`
- `final_neighborhood_research_cleaning_report.csv`

The cleaned dataset contains 56 columns after removing 14 verified duplicate columns.

## 8. Quality Assurance

Quality assurance was performed throughout the project.

Important validation outputs include:

- `master_acs_comparison_quality_report.csv`
- `master_acs_moe_merge_quality_report.csv`
- `acs_denominator_quality_report.csv`
- `acs_rate_uncertainty_quality_report.csv`
- `acs_uncertainty_validation_summary.csv`
- `common_tract_geography_audit.csv`
- `final_neighborhood_research_quality_report.csv`
- `final_neighborhood_research_cleaning_report.csv`

The final cleaned research dataset passed all seven validation checks:

1. Expected record count.
2. Unique neighborhood count.
3. Unique neighborhood-period records.
4. Missing priority categories.
5. Missing reliability classifications.
6. Missing research caution notes.
7. Housing count reconciliation.

## 9. Data Interpretation and Limitations

ACS five-year estimates are survey estimates and contain uncertainty. Margins of error should be considered when interpreting estimated rates and differences.

Derived margins of error and uncertainty intervals are approximate and may not fully account for covariance between estimates.

The 77-tract common geographic universe is used for longitudinal comparability. The newer 2024 geography contains additional tracts that are not included in that common-tract comparison.

Neighborhood priority categories are project-defined research screening labels. They should not be interpreted as official rankings or definitive assessments of neighborhood conditions.

The analysis is intended to identify patterns, document limitations, and support further investigation and community discussion.

## 10. Repository Organization

The research project separates files by purpose:

```text
state-of-black-chattanooga/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│   └── Python data collection, processing,
│       analysis, and validation scripts
│
├── dashboard/
│
├── visualizations/
│
├── fact_sheets/
│
├── docs/
│   ├── research_methodology_and_findings.md
│   ├── data_source_audit.md
│   └── reproduction_guide.md
│
├── requirements.txt
├── .gitignore
└── README.md
```

This structure separates original data, analytical outputs, source code, and research documentation to support transparency and reproducibility.
