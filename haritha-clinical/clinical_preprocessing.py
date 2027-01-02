
import pandas as pd
import os

INPUT_FILE = "data/integrated_dataset.csv"
OUTPUT_DIR = "haritha-clinical/outputs"

DISEASE_COLUMNS = {
    "Diabetes": "diabetes_age_adjusted_pct",
    "Hypertension": "hypertension_age_adjusted_pct",
    "Cardiovascular Disease": "coronary_heart_disease_age_adjusted_pct",
    "COPD": "copd_age_adjusted_pct"
}


def load_clinical_data():
    df = pd.read_csv(INPUT_FILE)

    required = [
        "state", "county", "community_id",
        *DISEASE_COLUMNS.values()
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.copy()

    for column in DISEASE_COLUMNS.values():
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.drop_duplicates(subset=["community_id"])

    print("Dataset loaded successfully!")
    print("Communities:", len(df))
    print("Disease indicators:", len(DISEASE_COLUMNS))
    print("\nMissing disease values:")
    print(df[list(DISEASE_COLUMNS.values())].isna().sum())

    return df


def prepare_clinical_data(df):
    disease_columns = list(DISEASE_COLUMNS.values())

    df[disease_columns] = df[disease_columns].fillna(
        df[disease_columns].median()
    )

    df["community_name"] = (
        df["county"].astype(str) + ", " + df["state"].astype(str)
    )

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df.to_csv(
        f"{OUTPUT_DIR}/cleaned_clinical_data.csv",
        index=False
    )

    return df


if __name__ == "__main__":
    data = load_clinical_data()
    data = prepare_clinical_data(data)

    print("\nClinical preprocessing completed!")
    print(data[["community_name"] +
               list(DISEASE_COLUMNS.values())].head())
