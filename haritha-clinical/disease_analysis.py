import pandas as pd
import os

INPUT_FILE = "haritha-clinical/outputs/cleaned_clinical_data.csv"
OUTPUT_DIR = "haritha-clinical/outputs"

DISEASES = {
    "Diabetes": "diabetes_age_adjusted_pct",
    "Hypertension": "hypertension_age_adjusted_pct",
    "Cardiovascular Disease": "coronary_heart_disease_age_adjusted_pct",
    "COPD": "copd_age_adjusted_pct"
}


def analyze_diseases():
    df = pd.read_csv(INPUT_FILE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []

    for disease, column in DISEASES.items():
        results.append({
            "Disease": disease,
            "Average Prevalence (%)": round(df[column].mean(), 2),
            "Minimum Prevalence (%)": round(df[column].min(), 2),
            "Maximum Prevalence (%)": round(df[column].max(), 2),
            "Communities Analyzed": df[column].count()
        })

    summary = pd.DataFrame(results)

    summary.to_csv(
        f"{OUTPUT_DIR}/disease_summary.csv",
        index=False
    )

    print("\nDISEASE ANALYSIS SUMMARY")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    analyze_diseases()