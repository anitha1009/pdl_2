# UC09 — Member 1: real data pipeline

**Scope:** US nonmetropolitan counties and county equivalents, using 2013 USDA Rural-Urban Continuum Codes 4–9 as a broad rural-focused geography. Nonmetropolitan does not mean entirely rural. A separate boolean flag identifies the narrower RUCC 8–9 group. The cohort is intentionally limited to FIPS codes matched in all five data tables; geography changes (notably Connecticut county equivalents) and source noncoverage are recorded in join_audit.csv. Same FIPS does not prove identical historical boundaries, so the result is a prototype cross-source snapshot, not a boundary-harmonized longitudinal study.

## Inputs (original user downloads)
- CDC PLACES: PLACES__County_Data_(GIS_Friendly_Format),_2023_release_20270102.csv (or renamed CDC_PLACES_County_2023.csv); 2023 release; four measures use 2021 BRFSS.
- CDC SVI: SVI_2020_US_COUNTY.csv (or CDC_SVI_US_County_2020.csv); SVI_2022_US_COUNTY.csv (or CDC_SVI_US_County_2022.csv).
- AHRQ: clh_2020_county_2_0.xlsx; clh_2020_codebook_2_0.xlsx. AHRQ compiles ACS and AHRF and other sources; the file year does not necessarily equal the underlying measurement year. Codebook definitions are extracted into cleaned/ahrq_variable_mapping.csv. No separate ACS or HRSA downloads needed for these selected fields.
- USDA: FoodAccessResearchAtlasData2019.xlsx. Original tract IDs converted to five-digit county prefix. Aggregate by sums of 2010 tract populations. Low-income/low-access (LILA) flag denotes tracts with limited access at one mile urban/ten miles rural. The aggregate is a share of people living in *flagged tracts*, NOT food insecurity prevalence or individual need. Rural-only measure uses USDA's tract Urban flag and denominator of rural-tract population; blank where denominator is zero.

Official source pages:
* CDC PLACES https://data.cdc.gov/500-Cities-Places/PLACES-County-Data-GIS-Friendly-Format-2023-releas/7cmc-7y5g
* CDC SVI https://www.atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html
* AHRQ CLH https://www.ahrq.gov/data/innovations/clh-data.html#download
* USDA Food Access https://www.ers.usda.gov/data-products/food-access-research-atlas/download-the-data
* USDA Rural-Urban Continuum Codes https://www.ers.usda.gov/data-products/rural-urban-continuum-codes/documentation
* CDC PLACES FAQ https://www.cdc.gov/places/faqs/

## Run
From the repository root `python data/run_all.py` regenerates source extracts and all outputs from original downloads. `python data/run_all.py --use-extracts` regenerates integrated outputs from packaged, validated source extracts. See START_HERE_US_REAL.md for exact Windows commands.

## Outputs
- cleaned/: selected real source fields (including full county coverage and original source year labels); USDA deterministic county aggregation.
- source_manifest.csv: exact uploaded source filenames, file sizes and SHA-256 for audit.
- community_health.csv: four condition estimates and confidence interval strings, geography.
- community_sdoh.csv: real SVI 2022, AHRQ 2020, USDA 2019 indicators; broad nonmetro geography.
- sdoh_history.csv: only comparable 2020 and 2022 SVI releases; retain estimates and margins of error.
- sdoh_changes.csv: descriptive percentage-point changes for the eight selected raw SVI indicators (not confirmed deterioration).
- integrated_dataset.csv: one row per matched nonmetro county; combines health and social indicators.
- join_audit.csv: source-presence flags and inclusion/exclusion reasons for every union geography.
- data_quality.csv: field completeness and source vintage per included county, not accuracy or individual verification.
- validation_summary.txt: passed checks.
- eda_outputs/: descriptive summaries, charts, missingness and correlations.
- feature_contract.json: candidate real community indicators; target intentionally null.

## Limitations and interpretation
All clinical variables are adult area-level modeled prevalence estimates, not member diagnoses, exact patient counts or true outcomes. Crude estimates and age-adjusted estimates are distinct; use age-adjusted estimates for descriptive comparisons of each disease, preserve CIs and show missingness. CDC says PLACES should not rank overall county health or infer local time trends; do not treat composite prevalence ranks as overall health or predicted individual risk. EDA correlations are descriptive; PLACES modeling incorporates socioeconomic/demographic inputs, so correlations can partly reflect how estimates were constructed. No causal claims.
2020 and 2022 SVI ACS 5-year windows overlap; their raw percentage-point differences are not significance-tested, and changing ranks are not absolute changes. Food and AHRQ fields have one source vintage; no history fabricated. County outcomes and verified individual needs are unavailable. Missing values, including suppressed negative codes and undefined denominators, remain blank. No synthetic patients, fabricated outcome labels, clinical prediction or intervention impact estimates. Team can build disease-specific, transparent prioritization rules based on multiple indicators, with human review. Supervised prediction requires a genuine independently measured outcome and appropriate temporal/geographic validation; if unavailable, use descriptive or unsupervised analysis.
