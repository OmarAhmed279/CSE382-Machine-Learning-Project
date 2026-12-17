"""Clustering baselines, hyperparameter optimization, and inference.

Three algorithms are supported: K-Means, Agglomerative Hierarchical Clustering,
and a Gaussian Mixture Model. Each algorithm is fitted once with a baseline
configuration and once after an unsupervised parameter search. Candidates are
ranked by Silhouette (higher is better), tie-broken by Davies-Bouldin (lower is
better), and tiny/degenerate clusters are rejected by a minimum cluster share.
"""

from __future__ import annotations

import itertools
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage as scipy_linkage
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import davies_bouldin_score, pairwise_distances, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import RANDOM_STATE
from src.data.loader import PROJECT_ROOT, load_h2
from src.preprocessing.preprocessor import clean_common

NUMERIC = ["TotalNights", "Adults", "HasKids", "LeadTimeLog", "ADR", "TotalOfSpecialRequests"]
CATEGORICAL = ["ArrivalDateMonth", "Meal", "MarketSegment", "CustomerType", "ReservedRoomType"]
METRIC_SAMPLE_SIZE = 5_000
MIN_CLUSTER_FRACTION = 0.05


@dataclass(frozen=True)
class ClusteringSpec:
    name: str
    baseline_factory: Callable[[], Any]
    param_grid: dict[str, list[Any]]
    sample_size: int | None = None


CLUSTERING_MODELS: dict[str, ClusteringSpec] = {
    "kmeans": ClusteringSpec(
        name="kmeans",
        baseline_factory=lambda: KMeans(n_clusters=8, random_state=RANDOM_STATE, n_init=10),
        param_grid={"n_clusters": list(range(2, 13))},
        sample_size=None,
    ),
    "agglomerative": ClusteringSpec(
        name="agglomerative",
        baseline_factory=lambda: AgglomerativeClustering(n_clusters=8, linkage="ward"),
        param_grid={
            "n_clusters": list(range(2, 11)),
            "linkage": ["ward", "complete", "average"],
        },
        sample_size=5_000,
    ),
    "gmm": ClusteringSpec(
        name="gmm",
        baseline_factory=lambda: GaussianMixture(
            n_components=8,
            covariance_type="diag",
            random_state=RANDOM_STATE,
            n_init=3,
            max_iter=200,
        ),
        param_grid={
            "n_components": list(range(2, 11)),
            "covariance_type": ["diag", "tied"],
        },
        sample_size=20_000,
    ),
}


def available_algorithms() -> list[str]:
    return list(CLUSTERING_MODELS.keys())


def resolve_algorithm_names(algorithm: str) -> list[str]:
    if algorithm == "all":
        return available_algorithms()
    if algorithm not in CLUSTERING_MODELS:
        raise ValueError(f"Unknown clustering algorithm: {algorithm}")
    return [algorithm]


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


def _prepare_data():
    dataset = clean_common(load_h2())
    features = _booking_features(dataset)
    preprocessor = ColumnTransformer(
        [
            ("numeric", StandardScaler(), NUMERIC),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL,
            ),
        ]
    )
    matrix = np.asarray(preprocessor.fit_transform(features))
    return dataset, features, preprocessor, matrix


def _sample_indices(size: int, sample_size: int | None) -> np.ndarray | None:
    if sample_size is None or sample_size >= size:
        return None
    rng = np.random.default_rng(RANDOM_STATE)
    return np.sort(rng.choice(size, size=sample_size, replace=False))


def _fit_model(spec: ClusteringSpec, params: dict[str, Any], matrix: np.ndarray):
    model = spec.baseline_factory()
    if params:
        model.set_params(**params)
    indices = _sample_indices(len(matrix), spec.sample_size)
    fit_matrix = matrix if indices is None else matrix[indices]
    labels = model.fit_predict(fit_matrix)
    return model, labels, indices


def _score(matrix: np.ndarray, labels: np.ndarray) -> tuple[float, float]:
    silhouette = float(
        silhouette_score(
            matrix,
            labels,
            sample_size=min(METRIC_SAMPLE_SIZE, len(matrix)),
            random_state=RANDOM_STATE,
        )
    )
    davies_bouldin = float(davies_bouldin_score(matrix, labels))
    return silhouette, davies_bouldin


def _tune(spec: ClusteringSpec, matrix: np.ndarray) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    keys = list(spec.param_grid)
    combinations = list(itertools.product(*(spec.param_grid[key] for key in keys)))
    candidates: list[dict[str, Any]] = []
    best: dict[str, Any] | None = None

    for combination in combinations:
        params = dict(zip(keys, combination))
        model, labels, indices = _fit_model(spec, params, matrix)
        fit_matrix = matrix if indices is None else matrix[indices]
        counts = np.bincount(labels)
        counts = counts[counts > 0]
        n_clusters = int(len(counts))
        if n_clusters < 2:
            continue

        silhouette, davies_bouldin = _score(fit_matrix, labels)
        min_size = int(counts.min())
        min_fraction = float(min_size / len(labels))
        candidate: dict[str, Any] = {
            "params": params,
            "n_clusters": n_clusters,
            "silhouette": silhouette,
            "davies_bouldin": davies_bouldin,
            "min_cluster_size": min_size,
            "min_cluster_fraction": min_fraction,
            "valid": bool(min_fraction >= MIN_CLUSTER_FRACTION),
        }
        if hasattr(model, "inertia_"):
            candidate["inertia"] = float(model.inertia_)
        if hasattr(model, "bic"):
            candidate["bic"] = float(model.bic(fit_matrix))
            candidate["aic"] = float(model.aic(fit_matrix))
        candidates.append(candidate)

        if not candidate["valid"]:
            continue
        if best is None or (
            silhouette > best["silhouette"]
            or (silhouette == best["silhouette"] and davies_bouldin < best["davies_bouldin"])
        ):
            best = candidate

    if best is None:
        raise RuntimeError(f"No valid parameter combination found for {spec.name}")
    return best, candidates


def _artifact_path(name: str, variant: str) -> Path:
    return PROJECT_ROOT / "artifacts" / "clustering" / name / f"{variant}.joblib.gz"


def _metrics_path(name: str, variant: str) -> Path:
    return PROJECT_ROOT / "outputs" / "clustering" / name / f"{variant}_metrics.json"


def _flatten_candidate(candidate: dict[str, Any], selected: bool = False) -> dict[str, Any]:
    row: dict[str, Any] = {
        "n_clusters": candidate["n_clusters"],
        "silhouette": candidate["silhouette"],
        "davies_bouldin": candidate["davies_bouldin"],
        "min_cluster_size": candidate["min_cluster_size"],
        "min_cluster_fraction": candidate["min_cluster_fraction"],
        "valid": candidate["valid"],
        "selected": selected,
    }
    for key, value in candidate["params"].items():
        row[f"param_{key}"] = value
    for key in ("inertia", "bic", "aic"):
        if key in candidate:
            row[key] = candidate[key]
    return row


def _save_search_outputs(
    name: str,
    best: dict[str, Any],
    candidates: list[dict[str, Any]],
) -> None:
    output_dir = PROJECT_ROOT / "outputs" / "clustering" / name
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [
        _flatten_candidate(candidate, selected=candidate["params"] == best["params"])
        for candidate in candidates
    ]
    table = pd.DataFrame(rows).sort_values(
        ["valid", "silhouette", "davies_bouldin"],
        ascending=[False, False, True],
    )
    table.to_csv(output_dir / "search_results.csv", index=False, lineterminator="\n")

    x_column = "param_n_clusters" if "param_n_clusters" in table else "param_n_components"
    if "param_linkage" in table:
        group_column = "param_linkage"
    elif "param_covariance_type" in table:
        group_column = "param_covariance_type"
    else:
        group_column = None

    if "inertia" in table.columns and table["inertia"].notna().any():
        third_metric = "inertia"
    elif "bic" in table.columns and table["bic"].notna().any():
        third_metric = "bic"
    else:
        third_metric = "min_cluster_fraction"
    third_label = {
        "inertia": "Inertia (elbow, lower is better)",
        "bic": "BIC (lower is better)",
        "min_cluster_fraction": "Smallest cluster share",
    }[third_metric]

    metrics = [
        ("silhouette", "Silhouette (higher is better)"),
        ("davies_bouldin", "Davies-Bouldin (lower is better)"),
        (third_metric, third_label),
    ]
    groups = (
        sorted(table[group_column].dropna().unique()) if group_column else ["all"]
    )

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    for axis, (metric, label) in zip(axes, metrics):
        for index, group in enumerate(groups):
            if group_column:
                subset = table[table[group_column] == group]
                legend_label = str(group)
            else:
                subset = table
                legend_label = f"selected={best['params']}"
            subset = subset.sort_values(x_column)
            color = f"C{index}"
            valid = subset[subset["valid"]]
            invalid = subset[~subset["valid"]]
            axis.plot(
                valid[x_column],
                valid[metric],
                marker="o",
                color=color,
                label=legend_label,
            )
            if len(invalid):
                axis.scatter(
                    invalid[x_column],
                    invalid[metric],
                    marker="x",
                    color=color,
                    alpha=0.45,
                )
        if metric in best:
            axis.scatter(
                best["params"].get("n_clusters", best["params"].get("n_components")),
                best[metric],
                marker="*",
                s=220,
                color="gold",
                edgecolor="black",
                zorder=5,
            )
        axis.set_xlabel("Number of clusters")
        axis.set_ylabel(label)
        axis.set_title(label)
        axis.grid(alpha=0.3)
        if group_column:
            axis.legend(fontsize=8, title=group_column.replace("param_", ""))

    fig.suptitle(
        f"{name} parameter selection "
        f"(x = rejected: smallest cluster < {MIN_CLUSTER_FRACTION:.0%})"
    )
    plt.tight_layout()
    plt.savefig(output_dir / "selection.png", dpi=150)
    plt.close(fig)


def _save_profiles(
    dataset: pd.DataFrame,
    features: pd.DataFrame,
    labels: np.ndarray,
    path: Path,
) -> None:
    profile_data = features[
        ["TotalNights", "Adults", "HasKids", "ADR", "TotalOfSpecialRequests"]
    ].copy()
    profile_data["cluster"] = labels
    profile_data["IsCanceled_posthoc"] = dataset.loc[features.index, "IsCanceled"].to_numpy()
    profile = profile_data.groupby("cluster").agg(
        size=("cluster", "size"),
        mean_nights=("TotalNights", "mean"),
        mean_adults=("Adults", "mean"),
        kids_share=("HasKids", "mean"),
        mean_ADR=("ADR", "mean"),
        mean_special_requests=("TotalOfSpecialRequests", "mean"),
        posthoc_cancel_rate=("IsCanceled_posthoc", "mean"),
    )
    profile["share"] = profile["size"] / profile["size"].sum()
    profile = profile[
        [
            "size",
            "share",
            "mean_nights",
            "mean_adults",
            "kids_share",
            "mean_ADR",
            "mean_special_requests",
            "posthoc_cancel_rate",
        ]
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    profile.to_csv(path, lineterminator="\n")


def _save_pca_plot(matrix: np.ndarray, labels: np.ndarray, path: Path, title: str) -> None:
    rng = np.random.default_rng(RANDOM_STATE)
    indices = rng.choice(len(matrix), size=min(10_000, len(matrix)), replace=False)
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coordinates = pca.fit_transform(matrix[indices])
    fig, axis = plt.subplots(figsize=(9, 7))
    scatter = axis.scatter(
        coordinates[:, 0],
        coordinates[:, 1],
        c=labels[indices],
        s=5,
        alpha=0.5,
        cmap="tab10",
    )
    axis.set(
        title=title,
        xlabel=f"PC1 ({pca.explained_variance_ratio_[0]:.1%})",
        ylabel=f"PC2 ({pca.explained_variance_ratio_[1]:.1%})",
    )
    axis.legend(*scatter.legend_elements(), title="Cluster", fontsize=8)
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=150)
    plt.close(fig)


def _save_dendrogram(
    model: AgglomerativeClustering,
    fit_matrix: np.ndarray,
    path: Path,
    title: str,
) -> None:
    linkage_method = str(model.get_params().get("linkage", "ward"))
    tree = scipy_linkage(fit_matrix, method=linkage_method, metric="euclidean")
    fig, axis = plt.subplots(figsize=(13, 6))
    dendrogram(
        tree,
        truncate_mode="lastp",
        p=30,
        leaf_rotation=90,
        leaf_font_size=8,
        show_leaf_counts=True,
        ax=axis,
    )
    axis.set(
        title=title,
        xlabel="Cluster / sample count (truncated to 30 merges)",
        ylabel="Linkage distance",
    )
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=150)
    plt.close(fig)


def _run_variant(
    spec: ClusteringSpec,
    params: dict[str, Any] | None,
    variant: str,
    dataset: pd.DataFrame,
    features: pd.DataFrame,
    preprocessor: ColumnTransformer,
    matrix: np.ndarray,
    search_result: dict[str, Any] | None = None,
) -> dict[str, Any]:
    model, labels, indices = _fit_model(spec, params or {}, matrix)
    fit_matrix = matrix if indices is None else matrix[indices]
    silhouette, davies_bouldin = _score(fit_matrix, labels)
    counts = np.bincount(labels)
    counts = counts[counts > 0]

    # AgglomerativeClustering has no native predict(); store centroid prototypes
    # so saved pipelines can assign new bookings by nearest centroid.
    if not hasattr(model, "predict"):
        cluster_ids = np.unique(labels)
        model.cluster_centers_ = np.vstack(
            [fit_matrix[labels == cluster_id].mean(axis=0) for cluster_id in cluster_ids]
        )
        model.cluster_ids_ = cluster_ids

    metrics: dict[str, Any] = {
        "task": "clustering",
        "algorithm": spec.name,
        "variant": variant,
        "configuration": {
            key: value
            for key, value in model.get_params().items()
            if isinstance(value, (str, int, float, bool, type(None)))
        },
        "rows_total": int(len(matrix)),
        "rows_fitted": int(len(fit_matrix)),
        "sample_size": spec.sample_size,
        "transformed_features": int(matrix.shape[1]),
        "n_clusters": int(len(np.unique(labels))),
        "min_cluster_size": int(counts.min()),
        "min_cluster_fraction": float(counts.min() / len(labels)),
        "min_cluster_fraction_constraint": MIN_CLUSTER_FRACTION,
        "silhouette": silhouette,
        "davies_bouldin": davies_bouldin,
        "inertia": float(model.inertia_) if hasattr(model, "inertia_") else None,
        "bic": float(model.bic(fit_matrix)) if hasattr(model, "bic") else None,
        "aic": float(model.aic(fit_matrix)) if hasattr(model, "aic") else None,
        "features": NUMERIC + CATEGORICAL,
        "outcome_used_for_fitting": False,
        "random_state": RANDOM_STATE,
    }
    if search_result is not None:
        metrics["best_search"] = search_result

    artifact_path = _artifact_path(spec.name, variant)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    pipeline = Pipeline([("preprocessor", preprocessor), ("model", model)])
    joblib.dump(pipeline, artifact_path)
    metrics["artifact_path"] = artifact_path.relative_to(PROJECT_ROOT).as_posix()

    metrics_path = _metrics_path(spec.name, variant)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")

    if indices is None:
        profile_features = features
        profile_labels = labels
    elif hasattr(model, "predict"):
        profile_features = features
        profile_labels = model.predict(matrix)
    else:
        profile_features = features.iloc[indices]
        profile_labels = labels

    profiles_path = metrics_path.with_name(f"{variant}_profiles.csv")
    _save_profiles(dataset, profile_features, profile_labels, profiles_path)

    pca_path = metrics_path.with_name(f"{variant}_pca.png")
    _save_pca_plot(
        fit_matrix,
        labels,
        pca_path,
        f"{spec.name} {variant} clusters (PCA projection)",
    )

    if spec.name == "agglomerative" and variant == "tuned":
        dendrogram_path = PROJECT_ROOT / "outputs" / "clustering" / "agglomerative" / "dendrogram.png"
        _save_dendrogram(
            model,
            fit_matrix,
            dendrogram_path,
            f"Agglomerative dendrogram ({params}, 5,000-row sample)",
        )

    if spec.name == "kmeans" and variant == "baseline":
        (PROJECT_ROOT / "outputs" / "clustering_baseline_metrics.json").write_text(
            json.dumps(metrics, indent=2), encoding="utf-8", newline="\n"
        )
        shutil.copyfile(profiles_path, PROJECT_ROOT / "outputs" / "clustering_profiles.csv")
        shutil.copyfile(pca_path, PROJECT_ROOT / "outputs" / "clustering_pca.png")

    print(json.dumps(metrics, indent=2))
    print(f"Saved {metrics_path}")
    return metrics


def run_clustering(algorithm: str = "all") -> list[dict[str, Any]]:
    dataset, features, preprocessor, matrix = _prepare_data()
    results: list[dict[str, Any]] = []

    for name in resolve_algorithm_names(algorithm):
        spec = CLUSTERING_MODELS[name]
        results.append(
            _run_variant(
                spec=spec,
                params=None,
                variant="baseline",
                dataset=dataset,
                features=features,
                preprocessor=preprocessor,
                matrix=matrix,
            )
        )
        best, candidates = _tune(spec, matrix)
        _save_search_outputs(name, best, candidates)
        results.append(
            _run_variant(
                spec=spec,
                params=best["params"],
                variant="tuned",
                dataset=dataset,
                features=features,
                preprocessor=preprocessor,
                matrix=matrix,
                search_result=best,
            )
        )

    comparison_path = PROJECT_ROOT / "outputs" / "clustering" / "comparison.json"
    comparison_path.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict[str, Any]] = []
    if comparison_path.exists():
        try:
            existing = json.loads(comparison_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = []
    updated_algorithms = {result["algorithm"] for result in results}
    merged = [row for row in existing if row.get("algorithm") not in updated_algorithms]
    merged.extend(results)
    merged.sort(key=lambda row: (row.get("algorithm", ""), row.get("variant", "")))
    comparison_path.write_text(json.dumps(merged, indent=2), encoding="utf-8", newline="\n")
    print(f"Saved {comparison_path}")
    return results


def predict_cluster(
    input_data: pd.DataFrame,
    algorithm: str = "kmeans",
    variant: str = "tuned",
) -> np.ndarray:
    """Assign cluster labels using a saved preprocessing/model pipeline.

    K-Means and GMM use their native ``predict``. Agglomerative artifacts use
    nearest-centroid assignment in the transformed feature space (the model
    stores centroid prototypes at fit time because scikit-learn's hierarchical
    estimator has no native ``predict``).
    """
    if algorithm not in CLUSTERING_MODELS:
        raise ValueError(f"Unknown clustering algorithm: {algorithm}")
    artifact_path = _artifact_path(algorithm, variant)
    if not artifact_path.exists() and variant == "tuned":
        artifact_path = _artifact_path(algorithm, "baseline")
    if not artifact_path.exists():
        raise FileNotFoundError(f"{artifact_path} does not exist")

    pipeline = joblib.load(artifact_path)
    model = pipeline.named_steps["model"]
    features = _booking_features(input_data)

    if hasattr(model, "predict"):
        return pipeline.predict(features)

    if hasattr(model, "cluster_centers_"):
        transformed = pipeline.named_steps["preprocessor"].transform(features)
        distances = pairwise_distances(transformed, np.asarray(model.cluster_centers_))
        nearest = np.argmin(distances, axis=1)
        cluster_ids = getattr(model, "cluster_ids_", None)
        if cluster_ids is not None:
            return np.asarray(cluster_ids)[nearest]
        return nearest

    raise ValueError(
        f"The {algorithm}/{variant} artifact does not support out-of-sample prediction."
    )


# Backwards-compatible name used by main.py before the M2 refactor.
def run_clustering_baseline(output_dir: str | Path | None = None) -> list[dict[str, Any]]:
    return run_clustering("kmeans")


if __name__ == "__main__":
    run_clustering("all")
