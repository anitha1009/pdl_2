from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans

# Define output directory

base_dir = Path(__file__).resolve().parent

out = base_dir / "outputs"


# Load preprocessed dataset

df = pd.read_csv(
    out / "preprocessed_features.csv",
    dtype={"community_id": "string"}
)


# Preserve community identifiers

assignments = df[["community_id"]].copy()


# Create ML feature matrix

X = df.drop(columns="community_id")


print("Feature Matrix Shape:")
print(X.shape)

# Check community IDs

if (
    df["community_id"].isna().any()
    or not df["community_id"].is_unique
):
    raise ValueError(
        "Check for missing or duplicate community IDs."
    )


# Check feature matrix

if X.shape != (1974, 12) or not np.isfinite(
    X.to_numpy()
).all():
    raise ValueError(
        "Check the shape and numeric values from Step 4."
    )

# Store clustering experiment results

results = []


# Experiment with K values from 1 to 8

for k in range(1, 9):

    model = KMeans(
        n_clusters=k,
        init="k-means++",
        n_init=20,
        random_state=42
    )

    # Train model and obtain cluster labels

    labels = model.fit_predict(X)

    # Count communities in each cluster

    sizes = np.bincount(labels, minlength=k)

    # Validate cluster assignments

    if sizes.min() == 0 or sizes.sum() != len(X):
        raise ValueError(
            f"Check the cluster sizes for k={k}."
        )

    # Store cluster assignments

    assignments[f"cluster_k{k}"] = labels

    # Store experiment results

    results.append({
        "k": k,
        "inertia": model.inertia_,
        "smallest_group": sizes.min(),
        "largest_group": sizes.max()
    })

    # Demonstrate one county assignment

    if k == 3:

        distances = model.transform(X.iloc[[0]])[0]

        print("\nExample Community ID:")
        print(df.loc[0, "community_id"])

        print("\nDistances to centres 0, 1, 2:")
        print(distances.round(3))

        print("\nAssigned Cluster:")
        print(labels[0])

        print("\nGroup Sizes for K=3:")
        print(sizes)

        # Convert results into a DataFrame

summary = pd.DataFrame(results)


print("\nK-Means Clustering Results:")

print(
    summary.round(2).to_string(index=False)
)


# Save experiment results

summary.to_csv(
    out / "kmeans_trials.csv",
    index=False
)


# Save community cluster assignments

assignments.to_csv(
    out / "county_cluster_trials.csv",
    index=False
)
# Create elbow curve

plt.figure(figsize=(8, 5))

plt.plot(
    summary["k"],
    summary["inertia"],
    marker="o"
)

plt.xticks(summary["k"])

plt.xlabel("Number of clusters (k)")

plt.ylabel("Inertia (sum of squared distances)")

plt.title("K-Means on 12 county indicators")

plt.grid(alpha=0.25)

plt.tight_layout()


# Save graph

plt.savefig(
    out / "elbow_curve.png",
    dpi=200
)

plt.close()


print("\nStep 5 complete.")