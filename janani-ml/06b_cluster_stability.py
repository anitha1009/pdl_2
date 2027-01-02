import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    adjusted_rand_score,
    silhouette_samples
)
df = pd.read_csv(
    "outputs/preprocessed_features.csv",
    dtype={"community_id": str}
)

X = df.drop(columns=["community_id"])

model = KMeans(
    n_clusters=2,
    random_state=42,
    n_init=30
)

labels = model.fit_predict(X)

print("Final Cluster Distribution:")
print(pd.Series(labels).value_counts().sort_index())

silhouette_values = silhouette_samples(X, labels)

print("\nAverage Silhouette Score:")
print(round(silhouette_values.mean(), 4))

print("\nNegative Silhouette Counties:")
print((silhouette_values < 0).sum())

print("\nNegative Silhouette Percentage:")
print(round((silhouette_values < 0).mean() * 100, 2))

rng = np.random.default_rng(42)

stability_scores = []

for i in range(50):

    indices = rng.permutation(len(X))

    split = int(0.8 * len(X))

    train_indices = indices[:split]
    test_indices = indices[split:]

    X_train = X.iloc[train_indices]
    X_test = X.iloc[test_indices]

    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    new_model = KMeans(
        n_clusters=2,
        random_state=100 + i,
        n_init=30
    )

    new_model.fit(X_train_scaled)

    new_labels = new_model.predict(X_test_scaled)

    ari = adjusted_rand_score(
        labels[test_indices],
        new_labels
    )

    stability_scores.append(ari)

print("\nCluster Stability Results:")

print("Mean ARI:", round(np.mean(stability_scores), 4))

print("Minimum ARI:", round(np.min(stability_scores), 4))

print("Maximum ARI:", round(np.max(stability_scores), 4))

print("Standard Deviation:",
      round(np.std(stability_scores), 4))

cluster_results = pd.DataFrame({
    "community_id": df["community_id"],
    "cluster": labels,
    "silhouette_score": silhouette_values
})

cluster_results.to_csv(
    "outputs/final_clusters.csv",
    index=False
)

pd.DataFrame({
    "iteration": range(1, 51),
    "ARI": stability_scores
}).to_csv(
    "outputs/cluster_stability.csv",
    index=False
)
evaluation = pd.read_csv(
    "outputs/model_evaluation.csv"
)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

metrics = [
    ("Silhouette", "Silhouette Score"),
    ("Davies_Bouldin", "Davies-Bouldin Index"),
    ("Calinski_Harabasz", "Calinski-Harabasz Score")
]

for ax, (metric, title) in zip(axes.flat, metrics):

    for algorithm in evaluation["Algorithm"].unique():

        data = evaluation[
            evaluation["Algorithm"] == algorithm
        ]

        ax.plot(
            data["K"],
            data[metric],
            marker="o",
            label=algorithm
        )

    ax.set_title(title)
    ax.set_xlabel("Number of Clusters")
    ax.set_ylabel("Score")
    ax.legend()
    ax.grid(alpha=0.3)

axes[1, 1].plot(
    range(1, 51),
    stability_scores,
    color="green",
    marker="."
)

axes[1, 1].axhline(
    np.mean(stability_scores),
    color="red",
    linestyle="--",
    label="Mean ARI"
)

axes[1, 1].set_title("Cluster Stability")
axes[1, 1].set_xlabel("Iteration")
axes[1, 1].set_ylabel("Adjusted Rand Index")
axes[1, 1].legend()
axes[1, 1].grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    "outputs/model_evaluation.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nStep 6B complete.")