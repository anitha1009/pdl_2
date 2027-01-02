
import pandas as pd
import matplotlib.pyplot as plt
import os

INPUT_FILE = "haritha-clinical/outputs/cleaned_clinical_data.csv"
OUTPUT_DIR = "haritha-clinical/outputs"

DISEASES = {
    "Diabetes": "diabetes_age_adjusted_pct",
    "Hypertension": "hypertension_age_adjusted_pct",
    "Cardiovascular Disease": "coronary_heart_disease_age_adjusted_pct",
    "COPD": "copd_age_adjusted_pct"
}


def compare_diseases():

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = pd.read_csv(INPUT_FILE)

    # Calculate disease statistics
    summary = pd.DataFrame({
        disease: {
            "Mean": df[column].mean(),
            "Minimum": df[column].min(),
            "Maximum": df[column].max(),
            "Median": df[column].median()
        }
        for disease, column in DISEASES.items()
    }).T

    # Save comparison results
    summary.to_csv(
        f"{OUTPUT_DIR}/disease_comparison.csv"
    )

    print("\nDISEASE COMPARISON")
    print(summary.round(2).to_string())

    # Generate bar chart
    plt.figure(figsize=(10, 6))

    plt.bar(
        summary.index,
        summary["Mean"]
    )

    plt.title("Average Disease Prevalence Across Communities")
    plt.xlabel("Disease")
    plt.ylabel("Age-Adjusted Prevalence (%)")

    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()

    # Save chart without opening a separate window
    plt.savefig(
        f"{OUTPUT_DIR}/disease_comparison.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("\nDisease comparison completed successfully!")
    print("CSV and PNG files saved in the outputs folder.")


if __name__ == "__main__":
    compare_diseases()
