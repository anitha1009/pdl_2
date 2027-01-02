import pandas as pd
import os

INPUT_FILE = "haritha-clinical/outputs/cleaned_clinical_data.csv"
OUTPUT_DIR = "haritha-clinical/outputs"

DISEASES = {
    "Diabetes": "diabetes_age_adjusted_pct",
    "Hypertension": "hypertension_age_adjusted_pct",
    "Cardiovascular_Disease": "coronary_heart_disease_age_adjusted_pct",
    "COPD": "copd_age_adjusted_pct"
}


def analyze_multiple_diseases():
    df = pd.read_csv(INPUT_FILE)

    high_columns = []

    for disease, column in DISEASES.items():
        high_column = disease + "_high"
        threshold = df[column].quantile(0.75)

        df[high_column] = df[column] >= threshold
        high_columns.append(high_column)

    df["high_prevalence_disease_count"] = (
        df[high_columns].sum(axis=1)
    )

    df["multiple_disease_burden"] = df[
        "high_prevalence_disease_count"
    ].apply(
        lambda x: "High Multiple Burden" if x >= 3
        else "Moderate Multiple Burden" if x == 2
        else "Lower Multiple Burden"
    )

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df.to_csv(
        f"{OUTPUT_DIR}/multi_disease_analysis.csv",
        index=False
    )

    print("\nMULTIPLE DISEASE BURDEN ANALYSIS")
    print(
        df["multiple_disease_burden"].value_counts()
    )

    print("\nTop 10 communities with multiple high-prevalence diseases:")

    print(
        df.sort_values(
            "high_prevalence_disease_count",
            ascending=False
        )[[
            "state",
            "county",
            "high_prevalence_disease_count",
            "multiple_disease_burden"
        ]].head(10).to_string(index=False)
    )


if __name__ == "__main__":
    analyze_multiple_diseases()