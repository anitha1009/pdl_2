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


def calculate_clinical_risk():
    df = pd.read_csv(INPUT_FILE)

    # Calculate percentile scores for each disease
    score_columns = []

    for disease, column in DISEASES.items():
        score_column = disease + "_percentile"
        df[score_column] = df[column].rank(pct=True) * 100
        score_columns.append(score_column)

    # Combined score: equal 25% weight per disease
    df["clinical_risk_score"] = df[score_columns].mean(axis=1)

    # Relative community-level risk categories
    df["clinical_risk_category"] = pd.cut(
        df["clinical_risk_score"],
        bins=[-1, 33.33, 66.67, 100],
        labels=["Low", "Medium", "High"]
    )

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    output_columns = [
        "state",
        "county",
        "community_id",
        *score_columns,
        "clinical_risk_score",
        "clinical_risk_category"
    ]

    result = df[output_columns].copy()

    result.to_csv(
        f"{OUTPUT_DIR}/clinical_risk_output.csv",
        index=False
    )

    print("\nCLINICAL RISK SCORING COMPLETED")
    print("\nRisk category distribution:")
    print(result["clinical_risk_category"].value_counts())

    print("\nTop 10 high-scoring communities:")
    print(
        result.sort_values(
            "clinical_risk_score",
            ascending=False
        )[["state", "county", "clinical_risk_score"]]
        .head(10).to_string(index=False)
    )


if __name__ == "__main__":
    calculate_clinical_risk()