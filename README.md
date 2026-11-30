# State of Black Chattanooga: Data Analysis & Neighborhood Research

An exploratory data analytics project examining racial economic disparities, poverty, and homeownership across Hamilton County, Tennessee.

## Project Overview

The State of Black Chattanooga project analyzes socioeconomic data to better understand economic disparities affecting Black residents in the Chattanooga area.

Using U.S. Census Bureau American Community Survey (ACS) estimates, this project examines changes in poverty and homeownership across three reporting periods: 2010, 2019, and 2024.

The project combines data collection, geographic harmonization, statistical analysis, uncertainty assessment, and neighborhood-level research to produce evidence that can support community understanding and further policy discussions.

The long-term goal is to develop an interactive public-facing dashboard that makes these findings accessible to both technical and nontechnical audiences.

## Research Objectives

- Analyze racial disparities in poverty and homeownership.
- Compare socioeconomic trends across ACS reporting periods.
- Examine neighborhood-level differences across six selected Chattanooga-area neighborhoods.
- Evaluate data reliability using Census margins of error.
- Identify persistent and emerging disparities that warrant further investigation.
- Develop an interactive data visualization platform for public access.

## Data Sources

The primary source is the U.S. Census Bureau's American Community Survey 5-year estimates.

| Reporting period | ACS dataset |
|---|---|
| 2010 | 2006–2010 ACS 5-year estimates |
| 2019 | 2015–2019 ACS 5-year estimates |
| 2024 | 2020–2024 ACS 5-year estimates |

Primary Census tables:

- **B17001A:** Poverty status by age for the White alone population.
- **B17001B:** Poverty status by age for the Black or African American alone population.
- **B25003A:** Tenure by race of householder for White alone householders.
- **B25003B:** Tenure by race of householder for Black or African American alone householders.

Additional Census geographic data was used to harmonize historical census geography with 2020 census tract boundaries.

## Methodology

### 1. Data Collection and Preparation

Census data was collected using Python scripts and the Census API. Data was organized by reporting period, demographic group, and socioeconomic indicator.

### 2. Geographic Harmonization

Because census tract boundaries changed between reporting periods, the longitudinal comparison uses 77 census tracts with matching geographic identifiers across all three periods.

The 2024 analysis can also use the full set of 87 Hamilton County census tracts.

Areal interpolation was used to allocate 2010 block-level population estimates to 2020 tract boundaries for geographic analysis. This method assumes population is uniformly distributed within each source block and is documented as a limitation.

### 3. Economic Parity Calculations

The project calculates poverty rates and homeownership rates for Black and White populations.

**Poverty rate**

Below-poverty population divided by the corresponding poverty-status population.

**Homeownership rate**

Owner-occupied households divided by total occupied households.

**Parity ratio**

Black rate divided by White rate, multiplied by 100.

A ratio of 100 represents parity between the two groups.

**Poverty gap**

Black poverty rate minus White poverty rate.

**Homeownership gap**

Black homeownership rate minus White homeownership rate.

### 4. Uncertainty and Data Quality

Census margins of error (MOEs) are incorporated into the analysis to evaluate the reliability of estimates.

The project uses derived rate and gap uncertainty calculations, approximate 90% intervals, and data-quality checks.

Preliminary relative-MOE thresholds are used to categorize individual rates for research screening. These thresholds are project-specific and are not official Census Bureau reliability standards.

### 5. Neighborhood-Level Analysis

Six selected neighborhoods are examined across the three reporting periods:

- Eastdale – Foxwood Heights
- Lake Hills – Washington Hills
- North East Lake
- Southside Gardens
- Westside – Riverfront Corridor
- Woodmore

The analysis combines neighborhood comparisons, reliability classifications, housing diagnostics, and evidence-based research screening.

Priority categories are intended to identify areas for further investigation, not to establish definitive neighborhood rankings.

## Preliminary Findings

The longitudinal comparison of 77 common census tracts produced the following weighted estimates:

| Indicator | 2010 | 2019 | 2024 |
|---|---:|---:|---:|
| White poverty rate | 10.24% | 10.09% | 8.99% |
| Black poverty rate | 29.28% | 24.65% | 26.03% |
| Poverty gap | 19.03 pp | 14.56 pp | 17.05 pp |
| White homeownership rate | 72.37% | 70.99% | 70.96% |
| Black homeownership rate | 44.28% | 38.57% | 43.27% |
| Homeownership gap | -28.09 pp | -32.43 pp | -27.68 pp |

*These are pooled estimates across the 77 common census tracts. They should not be interpreted as estimates for every Hamilton County tract.*

Additional research identified persistent and emerging poverty-gap concerns across selected census tracts. These findings are preliminary screening results and should be interpreted alongside estimate uncertainty and neighborhood context.

## Technology Stack

- **Python** – Data processing and statistical analysis
- **Pandas** – Data cleaning and manipulation
- **GeoPandas** – Geographic data processing
- **Requests** – Census API data collection
- **Plotly** – Interactive visualizations
- **Streamlit** – Interactive dashboard development
- **Git and GitHub** – Version control and project management

## Repository Structure

```text
state-of-black-chattanooga/
│
├── dashboard/
│   ├── app.py
│   └── tract_map.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   ├── data_source_audit.md
│   ├── reproduction_guide.md
│   └── research_methodology_and_findings.md
│
├── fact_sheets/
├── notebooks/
├── src/
│
├── visualizations/
├── .gitignore
├── README.md
└── requirements.txt
```

## Reproducibility

The repository includes Python scripts for data collection, geographic harmonization, data validation, uncertainty calculations, and neighborhood analysis.

Start by reviewing:

- `docs/research_methodology_and_findings.md`
- `docs/data_source_audit.md`
- `docs/reproduction_guide.md`

The processed datasets and quality reports are available in `data/processed/`.

Raw Census data and geographic source files are not included in the Git repository. Refer to the reproduction guide for information about obtaining the source data.

## Limitations

- Historical census tract boundaries are not identical across reporting periods.
- Geographic allocation uses areal interpolation and assumes uniform population distribution within source blocks.
- ACS estimates contain sampling uncertainty.
- Some neighborhood-level estimates have high relative margins of error or zero estimates that require caution.
- Approximate uncertainty intervals do not account for every possible covariance relationship.
- Research priority categories are exploratory screening tools, not official rankings or definitive statistical conclusions.

These limitations are considered throughout the analysis to avoid overstating what the data supports.

## Project Status

**Research and data preparation:** Completed for the current six-neighborhood comparison.

**Interactive dashboard:** In development.

**Future work:**
- Expand interactive neighborhood-level visualizations.
- Incorporate additional socioeconomic indicators, including education.
- Develop public-facing neighborhood fact sheets.
- Connect validated datasets to an interactive Streamlit dashboard.
- Translate findings into evidence-informed policy research questions.

## Acknowledgments

This project is part of research and data analytics work involving the State of Black Chattanooga reports and community-focused socioeconomic analysis in Chattanooga, Tennessee.

Data is primarily sourced from the U.S. Census Bureau's American Community Survey.

---

*This project uses data analysis to help make community-level socioeconomic trends more understandable, transparent, and accessible.*
