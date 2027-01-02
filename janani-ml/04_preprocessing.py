import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import FunctionTransformer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

# Define directories

base_dir = Path(__file__).resolve().parent

output_dir = base_dir / "outputs"

model_dir = base_dir / "saved_models"

model_dir.mkdir(exist_ok=True)


# Load selected features

df = pd.read_csv(
    output_dir / "selected_features.csv",
    dtype={"community_id": "string"}
)


# Separate community IDs

community_ids = df["community_id"]

X = df.drop(columns=["community_id"])


print("Original Shape:")
print(X.shape)

# Load original dataset for investigation

original_df = pd.read_csv(
    base_dir.parent / "data" / "integrated_dataset.csv",
    dtype={"community_id": "string"}
)


# Examine highest hospital bed values

columns_to_check = [
    "state",
    "county",
    "community_id",
    "places_total_population",
    "hospital_beds_per_1000"
]

print("\nTop 10 Hospital Bed Values:")

print(
    original_df.nlargest(
        10,
        "hospital_beds_per_1000"
    )[columns_to_check].to_string(index=False)
)


# Select highly skewed features

log_features = [
    "hospital_beds_per_1000",
    "no_vehicle_pct",
    "crowding_pct",
    "lacking_complete_plumbing_pct"
]

# Verify non-negative values

if (X[log_features] < 0).any().any():
    raise ValueError("Negative values found in log features")


# Create transformed copy for analysis

X_log = X.copy()

X_log[log_features] = np.log1p(X_log[log_features])


# Compare skewness

skew_comparison = pd.DataFrame({
    "Before": X.skew(),
    "After": X_log.skew()
})

print("\nSkewness Comparison:")

print(skew_comparison.round(3).to_string())


# Save comparison

skew_comparison.to_csv(
    output_dir / "skewness_comparison.csv"
)

# Create log transformer

log_transformer = FunctionTransformer(
    np.log1p,
    feature_names_out="one-to-one"
)


# Apply log transformation to selected features

column_transformer = ColumnTransformer(
    transformers=[
        ("log", log_transformer, log_features)
    ],
    remainder="passthrough",
    verbose_feature_names_out=False
)


# Build preprocessing pipeline

preprocessor = Pipeline([
    ("transformation", column_transformer),
    ("scaling", StandardScaler())
])


# Fit and transform original features

X_scaled = preprocessor.fit_transform(X)

# Get transformed feature names

feature_names = preprocessor.get_feature_names_out()


# Convert array into DataFrame

scaled_df = pd.DataFrame(
    X_scaled,
    columns=feature_names
)


print("\nScaled Dataset Shape:")
print(scaled_df.shape)


print("\nMean After Scaling:")
print(scaled_df.mean().round(4))


print("\nStandard Deviation After Scaling:")
print(scaled_df.std(ddof=0).round(4))


print("\nMissing Values After Scaling:")
print(scaled_df.isnull().sum().sum())


print("\nAll Values Finite:")
print(np.isfinite(X_scaled).all())


print("\nFirst Five Scaled Records:")
print(scaled_df.head())

# Restore community IDs for identification

scaled_df.insert(
    0,
    "community_id",
    community_ids
)


# Save processed dataset

scaled_df.to_csv(
    output_dir / "preprocessed_features.csv",
    index=False
)


# Save preprocessing pipeline

joblib.dump(
    preprocessor,
    model_dir / "preprocessor.joblib"
)


print("\nPreprocessing completed successfully!")