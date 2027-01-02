import pandas as pd

from sklearn.cluster import KMeans
from sklearn.cluster import AgglomerativeClustering

from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    calinski_harabasz_score
)
df = pd.read_csv(
    "outputs/preprocessed_features.csv",
    dtype={"community_id": str}
)

X = df.drop(columns=["community_id"])

print("Feature Matrix Shape:")
print(X.shape)
results = []

for k in range(2, 9):

    models = {
        "KMeans": KMeans(
            n_clusters=k,
            random_state=42,
            n_init=30
        ),

        "Hierarchical": AgglomerativeClustering(
            n_clusters=k,
            linkage="ward"
        )
    }

    for name, model in models.items():

        labels = model.fit_predict(X)

        silhouette = silhouette_score(X, labels)

        db_score = davies_bouldin_score(X, labels)

        ch_score = calinski_harabasz_score(X, labels)

        results.append({
            "Algorithm": name,
            "K": k,
            "Silhouette": silhouette,
            "Davies_Bouldin": db_score,
            "Calinski_Harabasz": ch_score
        })
        evaluation = pd.DataFrame(results)

print("\nModel Evaluation Results:")

print(evaluation.round(4).to_string(index=False))

evaluation.to_csv(
    "outputs/model_evaluation.csv",
    index=False
)

print("\nStep 6 evaluation metrics complete.")