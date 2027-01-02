"""Descriptive, disease-specific EDA on real county modeled estimates."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data_cleaning import BASE,DISEASES,SVI
def main():
    out=BASE/"eda_outputs";out.mkdir(exist_ok=True)
    d=pd.read_csv(BASE/"integrated_dataset.csv",dtype={"community_id":"string"})
    disease_cols=[x+"_age_adjusted_pct" for x in DISEASES.values()]
    d[disease_cols].describe().T.to_csv(out/"disease_summary.csv")
    d.isna().sum().rename("missing_cells").to_csv(out/"missing_values.csv",header=True)
    d.groupby("state").size().rename("included_county_count").to_csv(out/"county_count_by_state.csv",header=True)
    d.groupby("rucc_2013").size().rename("county_count").to_csv(out/"rural_classification_counts.csv",header=True)
    d[[*disease_cols,*SVI.values(),"population_in_lila_tracts_pct","primary_care_physicians_per_1000"]].corr(method="spearman").to_csv(out/"spearman_correlations.csv")
    # Distribution, not a population-level mean and not a composite health ranking.
    ax=d[disease_cols].rename(columns=dict(zip(disease_cols,["Diabetes","Hypertension","CHD","COPD"]))).plot.box(figsize=(9,5))
    ax.set_title("Distribution of county disease estimates (age-adjusted)"); ax.set_ylabel("Estimated adult prevalence (%)");plt.tight_layout();plt.savefig(out/"disease_distributions.png",dpi=150);plt.close()
    ax=d.groupby("rucc_2013").size().plot.bar(color="#237e91",figsize=(8,5),rot=0)
    ax.set_title("Included nonmetropolitan counties by RUCC code");ax.set_xlabel("2013 Rural-Urban Continuum Code");ax.set_ylabel("Counties")
    plt.tight_layout();plt.savefig(out/"rural_classification_counts.png",dpi=150);plt.close()
    ax=d.plot.scatter(x="poverty_under_150_pct",y="diabetes_age_adjusted_pct",alpha=.4,color="#237e91",figsize=(8,5))
    ax.set_title("County poverty and estimated diabetes prevalence (descriptive)")
    ax.set_xlabel("Population below 150% of poverty threshold (%)");ax.set_ylabel("Age-adjusted diagnosed diabetes estimate (%)")
    plt.tight_layout();plt.savefig(out/"diabetes_poverty_scatter.png",dpi=150);plt.close()
    print("EDA generated: 5 CSV summaries and 3 plots.")
if __name__=="__main__":main()
