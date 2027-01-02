import pandas as pd
import numpy as np

from sklearn.cluster import KMeans
from pathlib import Path

BASE = Path(__file__).resolve().parent

OUTPUT = BASE / "outputs"

DATA = BASE.parent / "data"

features = pd.read_csv(
    OUTPUT / "preprocessed_features.csv",
    dtype={"community_id": str}
)

clusters = pd.read_csv(
    OUTPUT / "final_clusters.csv",
    dtype={"community_id": str}
)

original = pd.read_csv(
    DATA / "integrated_dataset.csv",
    dtype={"community_id": str}
)

print("Preprocessed Data Shape:")
print(features.shape)

print("\nCluster Data Shape:")
print(clusters.shape)

print("\nOriginal Data Shape:")
print(original.shape)

features = features.set_index("community_id")

clusters = clusters.set_index("community_id")

original = original.set_index("community_id")

for table in [features, clusters, original]:

    if table.index.hasnans or not table.index.is_unique:

        raise ValueError(
            "Missing or duplicate Community IDs detected"
        )
if (
    set(features.index) != set(clusters.index)
    or set(features.index) != set(original.index)
):
    raise ValueError("Community IDs do not match")

clusters = clusters.loc[features.index].copy()

original = original.loc[features.index].copy()

X = features

labels = clusters["cluster"]

print("\nFeature Matrix Shape:")
print(X.shape)

print("\nCluster Distribution:")
print(labels.value_counts().sort_index())

model = KMeans(
    n_clusters=2,
    random_state=42,
    n_init=30
)

model.fit(X)

centres = pd.DataFrame(
    model.cluster_centers_,
    columns=X.columns
)

centres.index.name = "cluster"

if np.array_equal(model.labels_, labels.to_numpy()):

    print("\nCluster assignments verified")

elif np.array_equal(
    model.labels_,
    1 - labels.to_numpy()
):

    centres = centres.iloc[::-1].reset_index(drop=True)
    centres.index.name = "cluster"

    print("\nCluster numbering aligned")

else:

    raise ValueError(
        "Cluster assignments differ from Step 6B"
    )

print("\nCluster Centres:")

print(centres.T.round(4))

feature_separation = (
    centres.loc[0] - centres.loc[1]
).abs()

feature_separation = feature_separation.sort_values(
    ascending=False
)

print("\nFeature Separation Ranking:")

print(feature_separation.round(4))

print("\nTop 5 Distinguishing Features:")

print(feature_separation.head(5).round(4))

assigned_centres = centres.loc[
    labels.to_numpy()
].to_numpy()

alternative_centres = centres.loc[
    1 - labels.to_numpy()
].to_numpy()

print("\nAssigned Centres Shape:")
print(assigned_centres.shape)

print("\nAlternative Centres Shape:")
print(alternative_centres.shape)

X_values = X.to_numpy()

assigned_distance = (
    X_values - assigned_centres
) ** 2

alternative_distance = (
    X_values - alternative_centres
) ** 2

contribution_values = (
    alternative_distance - assigned_distance
)

contributions = pd.DataFrame(
    contribution_values,
    columns=X.columns,
    index=X.index
)

print("\nFeature Contributions Shape:")

print(contributions.shape)

print("\nSample Feature Contributions:")

print(contributions.head())

clusters["strongest_support"] = (
    contributions.idxmax(axis=1)
).where(
    contributions.max(axis=1) > 0,
    ""
)

clusters["strongest_opposition"] = (
    contributions.idxmin(axis=1)
).where(
    contributions.min(axis=1) < 0,
    ""
)

clusters["squared_distance_gap"] = (
    contributions.sum(axis=1)
)

clusters["negative_silhouette"] = (
    clusters["silhouette_score"] < 0
)

if (clusters["squared_distance_gap"] < -1e-7).any():

    raise ValueError(
        "Some assignments disagree with cluster centres"
    )

print("\nCounty Level Explanations:")

print(clusters.head())

original_features = original[X.columns].apply(
    pd.to_numeric
)

if not np.isfinite(original_features.to_numpy()).all():

    raise ValueError(
        "Invalid values in original features"
    )

cluster_profiles = original_features.groupby(
    labels
).mean()

cluster_profiles.insert(
    0,
    "counties",
    labels.value_counts()
)

print("\nCluster Profiles:")

print(cluster_profiles.T.round(3).to_string())

county_explanations = original[
    ["state", "county"]
].join(clusters)

example_id = "01005"

print("\nExample County Explanation:")

print(
    county_explanations.loc[example_id]
)

print("\nIndividual Feature Contributions:")

print(
    contributions.loc[example_id]
    .sort_values(ascending=False)
    .round(4)
)

cluster_profiles.to_csv(
    OUTPUT / "cluster_profiles.csv"
)

county_explanations.to_csv(
    OUTPUT / "county_explanations.csv"
)

contributions.to_csv(
    OUTPUT / "feature_contributions.csv"
)

centres.to_csv(
    OUTPUT / "cluster_centres_standardised.csv"
)

feature_separation.to_csv(
    OUTPUT / "feature_separation.csv",
    header=["separation"]
)

print("\nAll explainability files saved successfully.")

print("\nStep 7 complete.")
