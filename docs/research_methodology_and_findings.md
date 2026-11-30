# State of Black Chattanooga: Neighborhood Research

## Research Methodology and Preliminary Findings

**Prepared by:** Arya Purohit  
**Organization:** Urban League of Greater Chattanooga  
**Analysis periods:** 2010, 2019, and 2024 ACS 5-Year Estimates

---

## 1. Project Overview

This research examines differences in poverty and homeownership between Black and White populations across selected Chattanooga-area neighborhoods.

The objectives are to:

- Identify patterns in economic inequality.
- Examine how disparities have changed over time.
- Identify neighborhoods and Census tracts that warrant further investigation.
- Develop a reliable data foundation for public-facing research and interactive visualizations.

The analysis uses American Community Survey (ACS) 5-Year Estimates from 2010, 2019, and 2024.

Six neighborhoods were selected for focused comparisons:

1. Eastdale – Foxwood Heights
2. Lake Hills – Washington Hills
3. North East Lake
4. Southside Gardens
5. Westside – Riverfront Corridor
6. Woodmore

The research focuses on two primary indicators: poverty and homeownership.

## 2. Data Sources

The primary data source is the U.S. Census Bureau's American Community Survey 5-Year Estimates.

| Analysis period | ACS collection period |
|---|---|
| 2010 ACS 5-Year Estimates | 2006–2010 |
| 2019 ACS 5-Year Estimates | 2015–2019 |
| 2024 ACS 5-Year Estimates | 2020–2024 |

The analysis uses the following ACS tables:

- **B17001A:** Poverty status by sex by age for the White alone population.
- **B17001B:** Poverty status by sex by age for the Black or African American alone population.
- **B25003A:** Tenure for the White alone householder population.
- **B25003B:** Tenure for the Black or African American alone householder population.

Additional Census population and geographic data support geographic comparisons and quality checks.

## 3. Geographic Harmonization

Census tract boundaries can change between reporting periods. Comparing estimates from different geographic boundaries as though they represent identical areas can produce misleading conclusions.

The project compared tract GEOIDs across the three reporting periods.

The 2010 and 2019 datasets contained 82 Hamilton County tracts, while the 2024 geography contained 87. The geographic comparison identified 77 GEOIDs shared across all three periods.

These 77 common GEOIDs form the geographic foundation for the longitudinal comparison.

The project also investigated how 2010 Census block population could be allocated to newer tract boundaries using areal interpolation. This work helped document geographic changes and assess allocation quality. It was not used to redistribute ACS poverty or housing estimates across changed tract boundaries.

## 4. Data Preparation and Validation

Before calculating rates, the datasets were organized by Census tract GEOID and reporting period.

The preparation process included:

- Reviewing source files and variable definitions.
- Matching geographic identifiers across reporting periods.
- Checking for missing and duplicate GEOIDs.
- Reviewing denominators and count relationships.
- Merging 2024 margins of error into the master dataset.
- Calculating derived rates and uncertainty measures.
- Checking whether owner-occupied and renter-occupied counts reconciled with total occupied housing units.
- Documenting missing estimates and data-quality concerns.

A master comparison dataset was created for the 77 common tracts.

Additional uncertainty calculations, validation reports, and neighborhood research datasets were developed from this master dataset.

The final six-neighborhood research dataset contains 18 records: six neighborhoods across three ACS periods. Its cleaned version contains 56 columns and passed all seven final validation checks.

## 5. Calculation Methods

### 5.1 Poverty Rate

The poverty rate is calculated separately for Black and White populations:

\[
\text{Poverty Rate} =
\frac{\text{Population Below Poverty}}
{\text{Population for Whom Poverty Status Is Determined}}
\times 100
\]

### 5.2 Homeownership Rate

The homeownership rate is calculated separately by race of householder:

\[
\text{Homeownership Rate} =
\frac{\text{Owner-Occupied Housing Units}}
{\text{Total Occupied Housing Units}}
\times 100
\]

These housing measures describe the race of the householder, not the racial composition of every person living in the household.

### 5.3 Poverty Gap

The poverty gap measures the difference between the Black and White poverty rates:

\[
\text{Poverty Gap} =
\text{Black Poverty Rate} -
\text{White Poverty Rate}
\]

A positive result means the Black poverty rate is higher. A negative result means the White poverty rate is higher.

### 5.4 Homeownership Gap

The homeownership gap is calculated as:

\[
\text{Homeownership Gap} =
\text{Black Homeownership Rate} -
\text{White Homeownership Rate}
\]

A negative result means the Black homeownership rate is lower. A positive result means it is higher.

Both gaps are expressed in percentage points, not percentage change.

## 6. Accounting for Uncertainty

ACS estimates are survey estimates and therefore contain uncertainty. Margins of error (MOEs) were incorporated to avoid treating every observed difference as exact.

The project derived approximate uncertainty measures for rates, disparity gaps, and changes over time.

Approximate 90% intervals were used to assess whether estimated gaps were distinguishable from zero.

The project also developed preliminary rate-reliability categories:

- **Usable for comparison:** Relative MOE at or below 30%.
- **Use with caution:** Relative MOE above 30% and at or below 50%.
- **Insufficient evidence – high relative MOE:** Relative MOE above 50%.
- **Insufficient evidence – zero rate:** A zero estimated rate for which a relative MOE cannot be meaningfully calculated.

The 30% and 50% thresholds are project-defined screening rules, not official Census Bureau standards.

Rate reliability and gap assessments answer different questions. A rate may have a high relative MOE while its estimated gap has a different uncertainty classification.

The derived MOEs and intervals are approximate and may not fully account for covariance between estimates. They should be treated as screening tools rather than definitive statistical significance tests.

## 7. Neighborhood Findings

### 7.1 North East Lake

North East Lake had a consistently large positive Black–White poverty gap.

| Year | Black poverty rate | White poverty rate | Poverty gap |
|---|---:|---:|---:|
| 2010 | 60.99% | 24.03% | +36.96 pp |
| 2019 | 58.73% | 25.35% | +33.38 pp |
| 2024 | 52.63% | 17.34% | +35.29 pp |

The estimated poverty gap remained substantial throughout the analysis. The 2010 gap was distinguishable from zero under the project's approximate interval rule, while the 2019 and 2024 gaps were not.

The Black–White homeownership gap was also consistently negative, ranging from approximately 41 to 43 percentage points.

### 7.2 Southside Gardens

Southside Gardens showed a substantial narrowing in its estimated poverty gap.

| Year | Black poverty rate | White poverty rate | Poverty gap |
|---|---:|---:|---:|
| 2010 | 64.59% | 27.01% | +37.58 pp |
| 2019 | 27.90% | 10.55% | +17.35 pp |
| 2024 | 19.70% | 11.05% | +8.65 pp |

The estimated homeownership gap also narrowed considerably by 2024. The 2024 homeownership gap was not distinguishable from zero under the approximate interval rule.

### 7.3 Woodmore

Woodmore experienced a notable shift in its poverty gap.

| Year | Black poverty rate | White poverty rate | Poverty gap |
|---|---:|---:|---:|
| 2010 | 16.59% | 5.49% | +11.10 pp |
| 2019 | 5.92% | 18.73% | −12.81 pp |
| 2024 | 37.15% | 7.04% | +30.11 pp |

The 2024 estimate represents a substantial change from 2019 and warrants additional investigation. The 2024 positive gap was distinguishable from zero under the approximate interval rule.

### 7.4 Eastdale – Foxwood Heights

The estimated poverty gap shifted from positive in 2010 to negative in 2019 and positive again in 2024.

The 2024 estimate showed a 22.77 percentage-point positive gap.

The homeownership gap was negative in all three periods. The 2024 homeownership gap was distinguishable from zero under the approximate interval rule.

### 7.5 Lake Hills – Washington Hills

The estimated poverty gap changed direction over time, moving from negative in 2010 and 2019 to positive in 2024.

The 2024 Black poverty rate was 22.74%, compared with 11.44% for the White population. However, the estimated poverty gap was not distinguishable from zero under the approximate interval rule.

The homeownership gap also changed direction between periods, illustrating why estimates should be reviewed alongside their uncertainty.

### 7.6 Westside – Riverfront Corridor

Westside – Riverfront Corridor had a positive estimated poverty gap in all three periods. The 2024 gap was 38.52 percentage points.

However, the homeownership estimates require particular caution. Several owner-occupied estimates were zero or very small and had substantial uncertainty relative to the estimated rates.

These estimates should not be interpreted as proof that no homeowners exist in the neighborhood.

## 8. Neighborhood Priority Screening

A separate analysis classified the 77 common tracts into four evidence-based screening categories.

| Category | Number of tracts |
|---|---:|
| High-priority persistent disparity | 3 |
| Emerging poverty gap concern | 3 |
| Persistent poverty gap | 12 |
| Monitor / insufficient evidence | 59 |

These categories are project-defined research screening labels. They are not official Census classifications or definitive neighborhood rankings.

The purpose is to identify places where the available estimates suggest a need for closer examination.

## 9. Limitations

Several limitations should be considered when interpreting the findings:

1. **Survey uncertainty:** ACS estimates contain margins of error. Small populations can produce especially uncertain estimates.
2. **Changing geography:** The longitudinal analysis uses 77 common tract GEOIDs to improve geographic comparability.
3. **Five-year estimates:** Each ACS period represents a five-year collection window, not a single-year observation.
4. **Population definitions:** Poverty rates and housing tenure measures use different population and household definitions.
5. **Housing estimates:** Zero or small owner-occupied estimates should be interpreted cautiously.
6. **Approximate uncertainty calculations:** Derived MOEs and intervals are screening tools and may omit covariance.
7. **Limited indicators:** Poverty and homeownership do not capture every aspect of economic opportunity or neighborhood well-being.

The analysis identifies patterns and questions for further research. It does not establish the causes of those patterns.

## 10. Recommended Next Steps

The next stage of the project should focus on communicating the findings and expanding the analysis.

Recommended next steps include:

- Develop clear visual comparisons of poverty and homeownership trends.
- Highlight changes between the three ACS periods.
- Include uncertainty and reliability indicators in visualizations.
- Incorporate additional indicators, particularly education and economic opportunity.
- Compare findings with the State of Black Chattanooga report data.
- Connect quantitative findings with neighborhood context and community knowledge.
- Develop accessible fact sheets and policy questions for further investigation.

## Conclusion

This research establishes a validated foundation for examining Black–White disparities in poverty and homeownership across selected Chattanooga neighborhoods.

By combining longitudinal ACS estimates, geographic harmonization, data validation, and uncertainty screening, the project provides a careful approach to identifying trends and areas that deserve additional attention.

The findings should support further research and informed community discussion, not rank or stigmatize neighborhoods.

The next phase will focus on presenting these findings through an interactive dashboard and other accessible research materials.
