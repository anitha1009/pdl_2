import pandas as pd
from pathlib import Path

# Define project directory
project_dir = Path(__file__).resolve().parent.parent

# Locate dataset
data_path = project_dir / "data" / "integrated_dataset.csv"

# Load dataset
df = pd.read_csv(
    data_path,
    dtype={"community_id": "string"}
)
# Social and healthcare accessibility features

selected_features = [
    "poverty_under_150_pct",
    "unemployment_pct",
    "housing_cost_burden_pct",
    "no_high_school_diploma_pct",
    "uninsured_pct",
    "crowding_pct",
    "no_vehicle_pct",
    "no_internet_pct",
    "lacking_complete_plumbing_pct",
    "population_in_lila_tracts_pct",
    "hospital_beds_per_1000",
    "primary_care_physicians_per_1000"
]

# Create feature matrix
X = df[selected_features].copy()

print("Selected Features:")
print(X.columns.tolist())

print("\nFeature Matrix Shape:")
print(X.shape)

print("\nFirst Five Records:")
print(X.head())


# Check missing values

print("\nMissing Values:")
print(X.isnull().sum())

# Check total missing values

print("\nTotal Missing Values:")
print(X.isnull().sum().sum())

# Check data types

print("\nFeature Data Types:")
print(X.dtypes)

# Check unique values

print("\nUnique Values Per Feature:")
print(X.nunique())

# Generate statistical summary

print("\nStatistical Summary:")

summary = X.describe().T

print(summary.round(2).to_string())

# Create output directory

output_dir = Path(__file__).resolve().parent / "outputs"

output_dir.mkdir(exist_ok=True)

# Preserve community IDs for future mapping

selected_data = df[["community_id"] + selected_features].copy()

# Save selected features

selected_data.to_csv(
    output_dir / "selected_features.csv",
    index=False
)

# Save statistical summary

summary.to_csv(
    output_dir / "statistical_summary.csv"
)

print("\nFeature selection completed successfully!")