# County profiles for the SDoH dashboard

**Janani M · Member 3 · Machine learning and explainability**

This module groups 1,974 US counties using 12 indicators of socioeconomic conditions and healthcare access. It explains which features distinguish the groups and which features support each county's assignment. Each observation represents a county. The data cannot establish an individual member's needs or predict their clinical outcomes.

## Use the results

Start with [county explanations](outputs/county_explanations.csv). Preserve `community_id` as a five-character string, including leading zeros. Join [feature contributions](outputs/feature_contributions.csv) by `community_id` and [profile means](outputs/cluster_profiles.csv) by `cluster`. Keep the county's own values separate from profile averages.

| Indicator | Cluster 0 · Higher socioeconomic barriers | Cluster 1 · Lower socioeconomic barriers |
|---|---:|---:|
| Counties | 752 | 1,222 |
| Below 150% of the poverty threshold | 33.50% | 21.28% |
| No high school diploma | 17.61% | 9.39% |
| No internet access | 24.92% | 16.05% |
| Uninsured | 13.46% | 8.19% |
| Unemployment | 6.62% | 3.93% |
| Primary care physicians per 1,000 | 0.350 | 0.521 |
| Hospital beds per 1,000 | 2.678 | 3.439 |

Each county has equal weight in the averages. The names describe relative differences within this dataset. Recheck them after retraining because cluster numbers can switch.

### Check the dashboard integration

- Confirm that the joined table retains 1,974 unique county IDs. Flag the 148 rows with a negative silhouette as possible overlap.
- Search for `01005`. Barbour County, Alabama, belongs to Cluster 0 in this run. The strongest supporting feature is `no_high_school_diploma_pct` (+4.4092). The strongest opposing feature is `lacking_complete_plumbing_pct` (−0.3869).
- The 12 contributions for Barbour County sum to about 17.4927. Each contribution measures the squared distance to the other centre minus the squared distance to the assigned centre for one feature. Positive values favour the assignment. The sum is in squared model units and has no probability interpretation.

## Evaluation

We compared K-Means and Ward hierarchical clustering with 2 to 8 groups. Two-group K-Means scored best across the [14 configurations](outputs/model_evaluation.csv) on mean silhouette (0.2018), Davies–Bouldin (1.8337) and Calinski–Harabasz (493.4752).

Across [50 subsampling trials](outputs/cluster_stability.csv), we refitted on 80% of counties and compared the remaining assignments with the full-data grouping. The mean Adjusted Rand Index was 0.9678. This indicates repeatability under resampling. The low mean silhouette shows that the profiles still overlap.

![Clustering comparison and stability across 50 trials](outputs/model_evaluation.png)

The [feature ranking](outputs/feature_separation.csv) uses absolute differences between [standardised cluster centres](outputs/cluster_centres_standardised.csv). The largest differences involve poverty, educational attainment and internet access. These describe group differences and do not establish causation.

## Run the analysis

Use the [integrated county dataset](../data/integrated_dataset.csv) in the repository. From the `janani-ml` directory, activate a Python virtual environment and run the following commands in order. The scripts write to `outputs/`. Close any Matplotlib chart window to let that script finish.

```bash
python -m pip install -r requirements.txt
python 01_data_understanding.py
python 02_feature_selection.py
python 03_feature_analysis.py
python 04_preprocessing.py
python 05_clustering.py
python 06_model_evaluation.py
python 06b_cluster_stability.py
python 07_county_explainability.py
```

Step 4 produces the preprocessed features. Step 6B saves the assignments and stability scores. Step 7 repeats the two-cluster fit with seed 42 and 30 initialisations, verifies the assignments and exports the explanations.
