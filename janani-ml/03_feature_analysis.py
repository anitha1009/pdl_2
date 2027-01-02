import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# Define directories
base_dir = Path(__file__).resolve().parent

output_dir = base_dir / "outputs"

# Load selected features
df = pd.read_csv(
    output_dir / "selected_features.csv",
    dtype={"community_id": "string"}
)

# Separate identifiers from ML features
X = df.drop(columns=["community_id"])

print("Feature Matrix Shape:")
print(X.shape)

# Calculate Pearson correlation

correlation = X.corr(method="pearson")

print("\nCorrelation Matrix:")
print(correlation.round(2).to_string())

# Save correlation matrix

correlation.to_csv(
    output_dir / "correlation_matrix.csv"
)

# Create correlation heatmap

plt.figure(figsize=(16, 12))

sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    center=0,
    vmin=-1,
    vmax=1,
    linewidths=0.5
)

plt.title(
    "Correlation Heatmap of SDoH Features",
    fontsize=16
)

plt.tight_layout()

plt.savefig(
    output_dir / "correlation_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# Identify highly correlated feature pairs

print("\nHighly Correlated Features:")

high_corr = []

for i in range(len(correlation.columns)):
    for j in range(i + 1, len(correlation.columns)):

        value = correlation.iloc[i, j]

        if abs(value) >= 0.80:

            high_corr.append({
                "Feature_1": correlation.columns[i],
                "Feature_2": correlation.columns[j],
                "Correlation": round(value, 3)
            })

high_corr_df = pd.DataFrame(
    high_corr,
    columns=["Feature_1", "Feature_2", "Correlation"]
)

if high_corr_df.empty:
    print("No highly correlated pairs found.")
else:
    print(high_corr_df.to_string(index=False))

high_corr_df.to_csv(
    output_dir / "high_correlations.csv",
    index=False
)
# Outlier detection

outlier_results = []

for column in X.columns:

    Q1 = X[column].quantile(0.25)
    Q3 = X[column].quantile(0.75)

    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    outliers = X[
        (X[column] < lower_bound) |
        (X[column] > upper_bound)
    ]

    outlier_results.append({
        "Feature": column,
        "Lower_Bound": round(lower_bound, 2),
        "Upper_Bound": round(upper_bound, 2),
        "Outlier_Count": len(outliers),
        "Outlier_Percentage": round(
            len(outliers) / len(X) * 100, 2
        )
    })

outlier_df = pd.DataFrame(outlier_results)

print("\nOutlier Analysis:")
print(outlier_df.to_string(index=False))

outlier_df.to_csv(
    output_dir / "outlier_analysis.csv",
    index=False
)

# Calculate skewness

skewness = X.skew().round(3)

print("\nFeature Skewness:")
print(skewness)

skewness.to_csv(
    output_dir / "skewness.csv",
    header=["Skewness"]
)

# Generate boxplots

fig, axes = plt.subplots(
    4, 3,
    figsize=(18, 16)
)

axes = axes.flatten()

for i, column in enumerate(X.columns):

    sns.boxplot(
        x=X[column],
        ax=axes[i],
        color="skyblue"
    )

    axes[i].set_title(
        column.replace("_", " ").title(),
        fontsize=10
    )

    axes[i].set_xlabel("")

plt.suptitle(
    "Outlier Analysis of SDoH Features",
    fontsize=18
)

plt.tight_layout()

plt.savefig(
    output_dir / "feature_boxplots.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nFeature analysis completed successfully!")