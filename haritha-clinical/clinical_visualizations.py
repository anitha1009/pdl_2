import pandas as pd
import matplotlib.pyplot as plt
import os

OUTPUT_DIR = "haritha-clinical/outputs"


def generate_visualizations():

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load risk scoring results
    df = pd.read_csv(
        f"{OUTPUT_DIR}/clinical_risk_output.csv"
    )

    # 1. Risk category distribution
    risk_counts = df["clinical_risk_category"].value_counts()

    plt.figure(figsize=(7, 5))
    risk_counts.reindex(
        ["Low", "Medium", "High"]
    ).plot(kind="bar")

    plt.title("Community Clinical Risk Distribution")
    plt.xlabel("Risk Category")
    plt.ylabel("Number of Communities")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(
        f"{OUTPUT_DIR}/risk_category_distribution.png"
    )
    plt.close()

    # 2. Clinical risk score distribution
    plt.figure(figsize=(8, 5))
    plt.hist(
        df["clinical_risk_score"].dropna(),
        bins=20,
        edgecolor="black"
    )

    plt.title("Distribution of Clinical Risk Scores")
    plt.xlabel("Clinical Risk Score")
    plt.ylabel("Number of Communities")
    plt.tight_layout()
    plt.savefig(
        f"{OUTPUT_DIR}/clinical_risk_distribution.png"
    )
    plt.close()

    # 3. Disease prevalence comparison
    comparison = pd.read_csv(
        f"{OUTPUT_DIR}/disease_comparison.csv",
        index_col=0
    )

    plt.figure(figsize=(8, 5))
    comparison["Mean"].plot(kind="bar")

    plt.title("Average Disease Prevalence Comparison")
    plt.ylabel("Age-Adjusted Prevalence (%)")
    plt.xlabel("Disease")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(
        f"{OUTPUT_DIR}/disease_prevalence_comparison.png"
    )
    plt.close()

    print("Clinical visualizations generated successfully!")
    print("Check the outputs folder for three PNG files.")


if __name__ == "__main__":
    generate_visualizations()