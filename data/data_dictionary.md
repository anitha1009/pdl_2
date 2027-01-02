# Data dictionary — UC09 real US community data

**Primary key:** community_id (five-digit string; preserve leading zeros). One row per included nonmetropolitan county or county equivalent in integrated_dataset.csv. History primary key: (community_id, svi_year). All percentages are 0–100 unless specified. Empty cells mean unavailable, suppressed or undefined; never substitute zero for missing. Source years are historical vintages, not necessarily exact measurement dates.

| Column | Meaning / unit | Source |
|---|---|---|
| community_id | 5-digit state+county FIPS string | Source geographic IDs |
| state, county | State / county label, 2022 naming | CDC SVI 2022 |
| svi_year | CDC SVI release year: 2022 in integrated file; 2020/2022 in history | CDC |
| poverty_under_150_pct | Percent below 150% of federal poverty threshold | CDC SVI EP_POV150 |
| unemployment_pct | Percent unemployed as defined in SVI | CDC SVI EP_UNEMP |
| housing_cost_burden_pct | Percent housing cost-burdened per SVI | CDC SVI EP_HBURD |
| crowding_pct | Percent occupied housing units with more people than rooms | CDC SVI EP_CROWD |
| no_vehicle_pct | Percent households without vehicle; proxy, not verified transportation need | CDC SVI EP_NOVEH |
| uninsured_pct | Percent without health insurance | CDC SVI EP_UNINSUR |
| no_high_school_diploma_pct | Percent without high school diploma per SVI denominator | CDC SVI EP_NOHSDP |
| no_internet_pct | Percent households without internet per SVI | CDC SVI EP_NOINT |
| svi_national_rank | Overall SVI percentile ranking (0–1); relative, not an absolute risk probability | CDC SVI RPL_THEMES |
| *_moe | Margin of error of corresponding SVI percentage; not direct change uncertainty | CDC SVI MP_* |
| ahrq_state, ahrq_county | AHRQ labels retained for provenance | AHRQ |
| rucc_2013 | 2013 USDA county rural-urban continuum code (4–9 in integrated table) | AHRQ AHRF_USDA_RUCC_2013 |
| lacking_complete_plumbing_pct | Percent housing units lacking complete plumbing; not full water/sanitation assessment | AHRQ ACS_PCT_HU_PLUMBING |
| median_age_ahrq | Median age, years | AHRQ ACS_MEDIAN_AGE |
| primary_care_physicians_per_1000 | Non-federal primary care physicians per 1,000 people | AHRQ AHRF_PHYS_PRIMARY_RATE |
| rural_health_clinic_count | Count of rural health clinics | AHRQ POS_TOT_RHC |
| hospital_beds_per_1000 | Hospital beds per 1,000 population | AHRQ AHRF_HOSP_BED_RATE |
| ahrq_file_year | CLH file year (2020); variable measurement periods can differ | AHRQ |
| rural_scope | Constant nonmetropolitan_2013; broad rural-focused definition | Derived from RUCC |
| most_rural_nonmetro | True for RUCC 8 or 9; not proof every resident is rural | Derived from RUCC |
| usda_tract_count | Count of matched source census tracts by county prefix | USDA |
| usda_population_2010 | Sum of source Pop2010 | USDA |
| population_in_lila_tracts | Sum of Pop2010 for tracts flagged LILATracts_1And10 | USDA derived |
| rural_tract_population_2010 | Sum of Pop2010 where Urban=0 | USDA derived |
| rural_population_in_lila_tracts | Sum of Pop2010 where Urban=0 and LILATracts_1And10=1 | USDA derived |
| population_in_lila_tracts_pct | 100 × population_in_lila_tracts / usda_population_2010; proxy not direct food insecurity | USDA derived |
| rural_tract_population_pct | 100 × rural_tract_population_2010 / usda_population_2010 | USDA derived |
| rural_population_in_lila_tracts_pct | 100 × rural_population_in_lila_tracts / rural_tract_population_2010; blank if no rural tract population | USDA derived |
| usda_atlas_release_year | 2019 food atlas vintage (tract population is 2010) | USDA |
| sdoh_data_level | community: area-level estimates | Project metadata |
| individual_verification | not_applicable: no individual records or verified individual needs | Project metadata |
| places_total_population | Total county population (not adult prevalence denominator) | CDC PLACES TotalPopulation |
| diabetes_crude_pct | Crude estimated adult diagnosed diabetes prevalence | PLACES DIABETES_CrudePrev |
| diabetes_age_adjusted_pct | Age-adjusted estimated adult diagnosed diabetes prevalence | PLACES DIABETES_AdjPrev |
| hypertension_crude_pct | Crude estimated adult diagnosed high blood pressure prevalence | PLACES BPHIGH_CrudePrev |
| hypertension_age_adjusted_pct | Age-adjusted estimated adult diagnosed high blood pressure prevalence | PLACES BPHIGH_AdjPrev |
| coronary_heart_disease_crude_pct | Crude estimated adult coronary heart disease prevalence | PLACES CHD_CrudePrev |
| coronary_heart_disease_age_adjusted_pct | Age-adjusted estimated adult coronary heart disease prevalence | PLACES CHD_AdjPrev |
| copd_crude_pct | Crude estimated adult COPD prevalence | PLACES COPD_CrudePrev |
| copd_age_adjusted_pct | Age-adjusted estimated adult COPD prevalence | PLACES COPD_AdjPrev |
| *_crude_95ci, *_age_adjusted_95ci | Published source confidence interval string for corresponding measure; not a prediction interval | CDC PLACES *_Crude95CI / *_Adj95CI |
| places_release_year | 2023 dataset release | CDC PLACES |
| places_measure_year | 2021 survey year for the four chosen measures | CDC PLACES metadata |
| health_missing_fields | Missing age-adjusted values among four disease indicators | Derived |
| sdoh_missing_fields | Missing values among eight raw SVI percentages plus whole-county LILA population share, plumbing and primary care physicians per 1,000 (11 fields) | Derived |
| health_completeness_pct | 100 × (1 - health_missing_fields/4) | Derived; not accuracy |
| sdoh_completeness_pct | 100 × (1 - sdoh_missing_fields/11) | Derived; not accuracy |
| record_type | Original agency estimates and deterministic aggregates | Project metadata |
| is_individual_patient_record | Always false | Project metadata |
| outcome_label_available | Always false; no independently validated future outcome | Project metadata |

Other output-only fields:
- sdoh_history.csv: source and history_note document provenance and limitations.
- sdoh_changes.csv: *_2020 / *_2022 are raw percentages; *_change_pp = 2022 minus 2020 in percentage points. comparison_note clarifies overlapping survey periods, no confirmed deterioration.
- join_audit.csv: in_svi_2020, in_svi_2022, in_places, in_ahrq, in_usda indicate key presence in respective inputs; all_sources_match = all true; nonmetro_2013 = RUCC 4–9; included = all five matches and nonmetro; reason gives inclusion/exclusion status.
- cleaned/places.csv retains places_state and places_county from CDC; cleaned/ahrq_variable_mapping.csv includes original AHRQ variable names, descriptions and upstream sources.
- source_manifest.csv: source, original filename, bytes, SHA-256.
- data_quality.csv: selected quality fields and provenance from integrated table, not individual data confidence.

All source columns are historical. Do not interpret prevalence as a risk prediction, use proxy percentages to label individuals, or rank overall county health. See README.md for methodology and limitations.
