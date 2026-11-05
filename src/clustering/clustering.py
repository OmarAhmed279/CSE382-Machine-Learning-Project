"""Milestone 1 K-Means baseline using booking-time attributes only."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data.loader import PROJECT_ROOT, load_h2
from src.preprocessing.preprocessor import clean_common

RANDOM_STATE = 42
NUMERIC = ["TotalNights", "Adults", "HasKids", "LeadTimeLog", "ADR", "TotalOfSpecialRequests"]
CATEGORICAL = ["ArrivalDateMonth", "Meal", "MarketSegment", "CustomerType", "ReservedRoomType"]


def _booking_features(dataset: pd.DataFrame) -> pd.DataFrame:
    features = pd.DataFrame(index=dataset.index)
    features["TotalNights"] = dataset["StaysInWeekendNights"] + dataset["StaysInWeekNights"]
    features["Adults"] = dataset["Adults"]
    features["HasKids"] = ((dataset["Children"].fillna(0) + dataset["Babies"]) > 0).astype(int)
    features["LeadTimeLog"] = np.log1p(dataset["LeadTime"])
    features["ADR"] = dataset["ADR"].clip(lower=0, upper=1_000)
    features["TotalOfSpecialRequests"] = dataset["TotalOfSpecialRequests"]
    for column in CATEGORICAL:
        features[column] = dataset[column]
    return features


def run_clustering_baseline(output_dir: str | Path | None = None) -> dict:
    output_path = Path(output_dir) if output_dir else PROJECT_ROOT / "outputs"
    output_path.mkdir(parents=True, exist_ok=True)
    dataset = clean_common(load_h2())
    features = _booking_features(dataset)

    preprocessor = ColumnTransformer(
        [
            ("numeric", StandardScaler(), NUMERIC),
            ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
        ]
    )
    matrix = preprocessor.fit_transform(features)
    model = KMeans(n_clusters=8, random_state=RANDOM_STATE)
    labels = model.fit_predict(matrix)

    metrics = {
        "task": "clustering",
        "algorithm": "KMeans baseline",
        "configuration": {"n_clusters": 8, "random_state": RANDOM_STATE},
        "rows": int(len(features)),
        "transformed_features": int(matrix.shape[1]),
        "silhouette_sample_size": int(min(5_000, len(features))),
        "silhouette": float(
            silhouette_score(
                matrix,
                labels,
                sample_size=min(5_000, len(features)),
                random_state=RANDOM_STATE,
            )
        ),
        "davies_bouldin": float(davies_bouldin_score(matrix, labels)),
        "inertia": float(model.inertia_),
        "features": NUMERIC + CATEGORICAL,
        "outcome_used_for_fitting": False,
    }
    (output_path / "clustering_baseline_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8", newline="\n"
    )

    profile_data = features[["TotalNights", "Adults", "HasKids", "ADR", "TotalOfSpecialRequests"]].copy()
    profile_data["cluster"] = labels
    profile_data["IsCanceled_posthoc"] = dataset["IsCanceled"].to_numpy()
    profile = profile_data.groupby("cluster").agg(
        size=("cluster", "size"),
        mean_nights=("TotalNights", "mean"),
        mean_adults=("Adults", "mean"),
        kids_share=("HasKids", "mean"),
        mean_ADR=("ADR", "mean"),
        mean_special_requests=("TotalOfSpecialRequests", "mean"),
        posthoc_cancel_rate=("IsCanceled_posthoc", "mean"),
    )
    profile.to_csv(output_path / "clustering_profiles.csv", lineterminator="\n")

    rng = np.random.default_rng(RANDOM_STATE)
    sample_indices = rng.choice(len(matrix), size=min(10_000, len(matrix)), replace=False)
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coordinates = pca.fit_transform(matrix[sample_indices])
    fig, axis = plt.subplots(figsize=(9, 7))
    scatter = axis.scatter(
        coordinates[:, 0], coordinates[:, 1], c=labels[sample_indices], s=5, alpha=0.5, cmap="tab10"
    )
    axis.set(
        title="K-Means baseline clusters (PCA projection)",
        xlabel=f"PC1 ({pca.explained_variance_ratio_[0]:.1%})",
        ylabel=f"PC2 ({pca.explained_variance_ratio_[1]:.1%})",
    )
    axis.legend(*scatter.legend_elements(), title="Cluster", fontsize=8)
    plt.tight_layout()
    plt.savefig(output_path / "clustering_pca.png", dpi=150)
    plt.close(fig)

    print(json.dumps(metrics, indent=2))
    print(f"Saved clustering outputs to {output_path}")
    return metrics


if __name__ == "__main__":
    run_clustering_baseline()
