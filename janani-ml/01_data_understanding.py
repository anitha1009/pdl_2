import pandas as pd
from pathlib import Path

# Locate the project directory
project_dir = Path(__file__).resolve().parent.parent

# Locate the integrated dataset
data_path = project_dir / "data" / "integrated_dataset.csv"

# Load the dataset
df = pd.read_csv(data_path, dtype={"community_id": "string"})

# Display dataset dimensions
print("Dataset Shape:")
print(df.shape)

# Display column names
print("\nColumn Names:")
print(df.columns.tolist())

# Display first five records
print("\nFirst 5 Records:")
print(df.head())

# Display dataset information
print("\nDataset Information:")
df.info()


# Check missing values

print("\nMissing Values:")

missing_values = df.isnull().sum()

print(missing_values[missing_values > 0])


# Calculate missing value percentages

print("\nMissing Value Percentage:")

missing_percentage = (df.isnull().sum() / len(df)) * 100

print(missing_percentage[missing_percentage > 0].round(2))


# Check duplicate records

print("\nDuplicate Rows:")
print(df.duplicated().sum())


# Check unique communities

print("\nUnique Communities:")
print(df["community_id"].nunique())


# Check the number of states

print("\nNumber of States:")
print(df["state"].nunique())


# Verify outcome availability

print("\nOutcome Label Availability:")
print(df["outcome_label_available"].value_counts(dropna=False))


# Verify record type

print("\nIndividual Patient Records:")
print(df["is_individual_patient_record"].value_counts(dropna=False))


# Investigate missing rural food access values

print("\nRural Population for Missing LILA Values:")

missing_lila = df["rural_population_in_lila_tracts_pct"].isna()

print(df.loc[missing_lila, "rural_tract_population_2010"].value_counts(
    dropna=False
))