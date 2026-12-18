"""Clustering baselines, hyperparameter optimization, and inference.

Study map for the whole module:

1. ``_prepare_data``      -> clean H2, build booking-time features, scale/encode them.
2. ``_fit_model``         -> fit one algorithm with one parameter setting.
3. ``_score``             -> compute unsupervised metrics (Silhouette, Davies-Bouldin).
4. ``_tune``              -> try every parameter combination and pick the best valid one.
5. ``_run_variant``       -> fit, score, save artifacts/metrics/figures for one variant.
6. ``run_clustering``     -> baseline + tuned workflow for one or all algorithms.
7. ``predict_cluster``    -> load a saved pipeline and assign cluster labels to new rows.

Three algorithms are supported: K-Means, Agglomerative Hierarchical Clustering,
and a Gaussian Mixture Model. Each algorithm is fitted once with a baseline
configuration and once after an unsupervised parameter search. Candidates are
ranked by Silhouette (higher is better), tie-broken by Davies-Bouldin (lower is
better), and tiny/degenerate clusters are rejected by a minimum cluster share.

Important leakage rule: ``IsCanceled`` is never used as a clustering feature.
It is only joined after fitting when saving cluster profiles for interpretation.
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

# Agg backend lets plots be saved to files on headless machines/servers.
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
from src.features.features import CLUSTERING_NUMERIC, CLUSTERING_CATEGORICAL

# Feature groups used for clustering are defined in ``src/features/features.py``.
# Only booking-time attributes are included so clusters describe booking/customer
# segments, not outcomes that happen later (cancellation, assigned room, etc.).
# Engineered features below are created in ``_booking_features`` before scaling.

# Silhouette is O(n^2) in memory/time, so estimate it on a fixed random sample
# when the fitted dataset is larger than this. Davies-Bouldin is cheaper and is
# computed on the full fitted matrix.
METRIC_SAMPLE_SIZE = 5_000

# Reject solutions where a cluster is smaller than 5% of the fitted rows.
# Without this, an algorithm can "cheat" by isolating one outlier and still get
# a high Silhouette score while producing a useless segment.
MIN_CLUSTER_FRACTION = 0.05


@dataclass(frozen=True)
class ClusteringSpec:
    """Static configuration for one clustering algorithm.

    Attributes:
        name: Key used in the CLI, output paths, and comparison JSON.
        baseline_factory: Builds the untuned model with default parameters.
        param_grid: Parameter values tried during exhaustive tuning.
        sample_size: Optional fixed row sample used for expensive algorithms
            (Agglomerative/GMM); ``None`` means use the full cleaned dataset.
    """

    name: str
    baseline_factory: Callable[[], Any]
    param_grid: dict[str, list[Any]]
    sample_size: int | None = None


# Registry of supported algorithms and their search spaces.
# K-Means uses all rows; Agglomerative uses 5k rows because hierarchical
# clustering is roughly O(n^2); GMM uses 20k rows for tractability.
CLUSTERING_MODELS: dict[str, ClusteringSpec] = {
    "kmeans": ClusteringSpec(
        name="kmeans",
        baseline_factory=lambda: KMeans(n_clusters=8, random_state=RANDOM_STATE, n_init=10),
        # Search sensible cluster counts (2..12); n_init=10 reduces bad local
        # optima by running K-Means initialization ten times.
        param_grid={"n_clusters": list(range(2, 13))},
        sample_size=None,
    ),
    "agglomerative": ClusteringSpec(
        name="agglomerative",
        baseline_factory=lambda: AgglomerativeClustering(n_clusters=8, linkage="ward"),
        # Try cluster count and linkage rule. Ward is common with Euclidean
        # distance, but complete/average are also compared.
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
        # GMM models each cluster as a Gaussian component. Covariance type
        # controls how much freedom each component has in shape/orientation.
        param_grid={
            "n_components": list(range(2, 11)),
            "covariance_type": ["diag", "tied"],
        },
        sample_size=20_000,
    ),
}


def available_algorithms() -> list[str]:
    """Return the names of all supported clustering algorithms."""
    return list(CLUSTERING_MODELS.keys())


def resolve_algorithm_names(algorithm: str) -> list[str]:
    """Turn a CLI value ('all' or one name) into a list of algorithm keys."""
    if algorithm == "all":
        return available_algorithms()
    if algorithm not in CLUSTERING_MODELS:
        raise ValueError(f"Unknown clustering algorithm: {algorithm}")
    return [algorithm]


def _booking_features(dataset: pd.DataFrame) -> pd.DataFrame:
    """Build the booking-time feature frame used by all clustering algorithms.

    This is where feature engineering happens:
    - ``TotalNights`` combines weekend + weekday nights into one length signal.
    - ``HasKids`` turns Children/Babies into a binary family indicator.
    - ``LeadTimeLog`` uses log1p to compress the heavy right tail of LeadTime.
    - ``ADR`` is clipped to [0, 1000] so extreme values do not dominate distances.
    - Categorical columns are copied as-is; they are encoded later by the pipeline.

    Notice that ``IsCanceled`` is intentionally absent here.
    """
    features = pd.DataFrame(index=dataset.index)
    features["TotalNights"] = dataset["StaysInWeekendNights"] + dataset["StaysInWeekNights"]
    features["Adults"] = dataset["Adults"]
    # fillna(0) handles missing Children before the comparison; Babies has no missing.
    features["HasKids"] = ((dataset["Children"].fillna(0) + dataset["Babies"]) > 0).astype(int)
    features["LeadTimeLog"] = np.log1p(dataset["LeadTime"])
    features["ADR"] = dataset["ADR"].clip(lower=0, upper=1_000)
    features["TotalOfSpecialRequests"] = dataset["TotalOfSpecialRequests"]
    for column in CLUSTERING_CATEGORICAL:
        features[column] = dataset[column]
    return features


def _prepare_data():
    """Load clean data, create features, and fit the shared preprocessing transformer.

    Returns:
        dataset: Cleaned booking DataFrame (used later for post-hoc profiles).
        features: Engineered feature DataFrame.
        preprocessor: Fitted ColumnTransformer (scaling + one-hot encoding).
        matrix: Dense numeric matrix passed to clustering algorithms.

    Leakage note: cleaning/feature scaling here uses no target label. ``IsCanceled``
    is not part of ``features``, so the transformer cannot learn from the outcome.
    """
    # clean_common() drops exact duplicate rows and invalid zero-guest/zero-night rows.
    dataset = clean_common(load_h2())
    features = _booking_features(dataset)

    # ColumnTransformer applies different preprocessing to different columns:
    # - StandardScaler centers numeric columns (mean 0, std 1) because distance-based
    #   clustering would otherwise let large-scale columns (ADR, LeadTime) dominate.
    # - OneHotEncoder converts categories into binary indicator columns; unseen
    #   categories at inference become all zeros instead of crashing.
    preprocessor = ColumnTransformer(
        [
            ("numeric", StandardScaler(), CLUSTERING_NUMERIC),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CLUSTERING_CATEGORICAL,
            ),
        ]
    )
    # Sparse output is disabled so the matrix is a regular dense NumPy array,
    # which K-Means/Agglomerative/GMM and our plotting code expect.
    matrix = np.asarray(preprocessor.fit_transform(features))
    return dataset, features, preprocessor, matrix


def _sample_indices(size: int, sample_size: int | None) -> np.ndarray | None:
    """Return deterministic row indices for sampling, or None to use all rows.

    The RNG is seeded with RANDOM_STATE so sampling is reproducible across runs.
    Sorting the indices keeps rows in their original order, which makes debugging
    and any positional alignment easier.
    """
    if sample_size is None or sample_size >= size:
        return None
    rng = np.random.default_rng(RANDOM_STATE)
    return np.sort(rng.choice(size, size=sample_size, replace=False))


def _fit_model(spec: ClusteringSpec, params: dict[str, Any], matrix: np.ndarray):
    """Fit one clustering model and return (model, labels, sampled_indices).

    ``params`` overrides the baseline factory defaults. If the algorithm has a
    configured sample size, the model is fitted only on that subset and the
    chosen indices are returned so metrics/plots can use the same rows.
    """
    model = spec.baseline_factory()
    # set_params accepts keys like n_clusters/linkage/n_components directly.
    if params:
        model.set_params(**params)
    indices = _sample_indices(len(matrix), spec.sample_size)
    fit_matrix = matrix if indices is None else matrix[indices]
    # fit_predict fits the model and immediately returns each row's cluster label.
    labels = model.fit_predict(fit_matrix)
    return model, labels, indices


def _score(matrix: np.ndarray, labels: np.ndarray) -> tuple[float, float]:
    """Compute internal clustering quality metrics for the fitted rows.

    - Silhouette: measures how much closer each point is to its own cluster than
      to the nearest other cluster. Ranges from -1 to 1; higher is better.
    - Davies-Bouldin: average similarity between each cluster and its most
      similar neighbor. Lower is better (0 is ideal).
    """
    silhouette = float(
        silhouette_score(
            matrix,
            labels,
            # Estimate Silhouette on at most METRIC_SAMPLE_SIZE rows for speed;
            # the seed makes this estimate reproducible.
            sample_size=min(METRIC_SAMPLE_SIZE, len(matrix)),
            random_state=RANDOM_STATE,
        )
    )
    davies_bouldin = float(davies_bouldin_score(matrix, labels))
    return silhouette, davies_bouldin


def _tune(spec: ClusteringSpec, matrix: np.ndarray) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Exhaustively evaluate the parameter grid without using target labels.

    Returns:
        best: The selected candidate dictionary.
        candidates: Every candidate (valid or rejected), used for search_results.csv
            and the selection plots.

    Selection rule:
        1. Reject candidates that produce fewer than 2 clusters or a cluster
           smaller than MIN_CLUSTER_FRACTION of fitted rows.
        2. Among valid candidates, maximize Silhouette.
        3. Break exact Silhouette ties by minimizing Davies-Bouldin.
    """
    keys = list(spec.param_grid)
    # itertools.product creates every combination of parameter values, e.g.
    # n_clusters x linkage for Agglomerative.
    combinations = list(itertools.product(*(spec.param_grid[key] for key in keys)))
    candidates: list[dict[str, Any]] = []
    best: dict[str, Any] | None = None

    for combination in combinations:
        params = dict(zip(keys, combination))
        model, labels, indices = _fit_model(spec, params, matrix)
        fit_matrix = matrix if indices is None else matrix[indices]

        # Count rows in each produced cluster. np.bincount counts label ids;
        # removing zeros ignores any label id that was not actually used.
        counts = np.bincount(labels)
        counts = counts[counts > 0]
        n_clusters = int(len(counts))
        if n_clusters < 2:
            # A single-cluster solution is not useful for clustering.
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
            # Invalid candidates are kept in the table for transparency but
            # cannot be selected as the final model.
            "valid": bool(min_fraction >= MIN_CLUSTER_FRACTION),
        }
        # Algorithm-specific diagnostics that help interpret the search plots.
        if hasattr(model, "inertia_"):
            # K-Means inertia = sum of squared distances to assigned centers.
            candidate["inertia"] = float(model.inertia_)
        if hasattr(model, "bic"):
            # BIC/AIC are likelihood-based GMM diagnostics; lower is better.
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
    """Location of the saved preprocessing+model pipeline for one variant."""
    return PROJECT_ROOT / "artifacts" / "clustering" / name / f"{variant}.joblib.gz"


def _metrics_path(name: str, variant: str) -> Path:
    """Location of the metrics JSON for one algorithm/variant."""
    return PROJECT_ROOT / "outputs" / "clustering" / name / f"{variant}_metrics.json"


def _flatten_candidate(candidate: dict[str, Any], selected: bool = False) -> dict[str, Any]:
    """Convert one search candidate into a flat row suitable for a CSV table.

    Parameter dicts like ``{'n_clusters': 2, 'linkage': 'ward'}`` are expanded
    into columns ``param_n_clusters`` and ``param_linkage``.
    """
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
    """Write search_results.csv and selection.png for a tuning run.

    The CSV contains every candidate with a ``selected`` flag. The plot shows
    Silhouette, Davies-Bouldin, and a third algorithm-specific diagnostic as the
    cluster count changes. Rejected parameter settings are drawn with an ``x``
    and the chosen setting is marked with a gold star.
    """
    output_dir = PROJECT_ROOT / "outputs" / "clustering" / name
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [
        _flatten_candidate(candidate, selected=candidate["params"] == best["params"])
        for candidate in candidates
    ]
    # Sort best candidates first: valid rows, highest silhouette, lowest DB.
    table = pd.DataFrame(rows).sort_values(
        ["valid", "silhouette", "davies_bouldin"],
        ascending=[False, False, True],
    )
    table.to_csv(output_dir / "search_results.csv", index=False, lineterminator="\n")

    # Choose the x-axis column used by the selection plots.
    x_column = "param_n_clusters" if "param_n_clusters" in table else "param_n_components"
    # If a candidate has multiple categorical settings (linkage or covariance),
    # draw one line per setting so comparisons are readable.
    if "param_linkage" in table:
        group_column = "param_linkage"
    elif "param_covariance_type" in table:
        group_column = "param_covariance_type"
    else:
        group_column = None

    # Pick the third diagnostic based on what the algorithm provides.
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
            # Solid line/markers = candidates that pass the minimum-share rule.
            axis.plot(
                valid[x_column],
                valid[metric],
                marker="o",
                color=color,
                label=legend_label,
            )
            # x markers = rejected candidates, still shown so you can see why
            # the constraint matters (e.g. degenerate average-linkage clusters).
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
    """Aggregate cluster characteristics into an interpretable profile table.

    This is a post-hoc description step: ``IsCanceled`` is joined here only to
    show the cancellation rate of each discovered cluster. It was not used to
    fit the clusters or choose their parameters.
    """
    profile_data = features[
        ["TotalNights", "Adults", "HasKids", "ADR", "TotalOfSpecialRequests"]
    ].copy()
    profile_data["cluster"] = labels
    # Align cancellation labels by the feature frame's index, then group by cluster.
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
    """Save a 2D PCA scatter plot to visualize cluster separation.

    PCA is used only as a visualization helper here; clustering is still done in
    the full scaled/encoded feature space. Plotting at most 10,000 points keeps
    the figure readable and fast to render.
    """
    rng = np.random.default_rng(RANDOM_STATE)
    indices = rng.choice(len(matrix), size=min(10_000, len(matrix)), replace=False)
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    # Fit PCA on the sampled transformed data and project to two dimensions.
    coordinates = pca.fit_transform(matrix[indices])
    fig, axis = plt.subplots(figsize=(9, 7))
    scatter = axis.scatter(
        coordinates[:, 0],
        coordinates[:, 1],
        c=labels[indices],  # color each point by its cluster label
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
    """Draw a truncated hierarchical-clustering dendrogram for interpretation.

    Scikit-learn's AgglomerativeClustering does not expose the merge tree, so we
    recompute it with SciPy's ``linkage`` using the same linkage method. The tree
    is truncated to the last 30 merges so the figure stays readable.
    """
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
    """Fit, evaluate, save, and visualize one algorithm/variant run.

    ``variant`` is either ``"baseline"`` (factory defaults) or ``"tuned"``
    (parameters chosen by ``_tune``). The fitted preprocessing transformer and
    model are bundled into one scikit-learn Pipeline so inference applies the
    exact same transformations without retraining.
    """
    model, labels, indices = _fit_model(spec, params or {}, matrix)
    fit_matrix = matrix if indices is None else matrix[indices]
    silhouette, davies_bouldin = _score(fit_matrix, labels)
    # Only count labels that actually appear (bincount can contain zero counts).
    counts = np.bincount(labels)
    counts = counts[counts > 0]

    # AgglomerativeClustering has no native predict(); store centroid prototypes
    # so saved pipelines can assign new bookings by nearest centroid.
    # cluster_ids_ maps nearest-centroid positions back to real cluster labels.
    if not hasattr(model, "predict"):
        cluster_ids = np.unique(labels)
        model.cluster_centers_ = np.vstack(
            [fit_matrix[labels == cluster_id].mean(axis=0) for cluster_id in cluster_ids]
        )
        model.cluster_ids_ = cluster_ids

    # Collect all metrics and metadata into a JSON-serializable dictionary.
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
        # Algorithm-specific diagnostics: present only for the relevant model.
        "inertia": float(model.inertia_) if hasattr(model, "inertia_") else None,
        "bic": float(model.bic(fit_matrix)) if hasattr(model, "bic") else None,
        "aic": float(model.aic(fit_matrix)) if hasattr(model, "aic") else None,
        "features": CLUSTERING_NUMERIC + CLUSTERING_CATEGORICAL,
        # Explicit audit flag: the outcome label was never used for fitting.
        "outcome_used_for_fitting": False,
        "random_state": RANDOM_STATE,
    }
    if search_result is not None:
        metrics["best_search"] = search_result

    # Save the complete fitted pipeline (preprocessing + clustering model).
    # At inference time this ensures scaling/encoding matches training exactly.
    artifact_path = _artifact_path(spec.name, variant)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    pipeline = Pipeline([("preprocessor", preprocessor), ("model", model)])
    joblib.dump(pipeline, artifact_path)
    metrics["artifact_path"] = artifact_path.relative_to(PROJECT_ROOT).as_posix()

    metrics_path = _metrics_path(spec.name, variant)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")

    # Decide which rows/labels to use for the profile table:
    # - If the full dataset was fitted, every row has a label.
    # - If the model has native predict (K-Means/GMM), label all rows through it.
    # - Otherwise (Agglomerative on a 5k sample), profile only the fitted sample.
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

    # The dendrogram is most informative for the tuned hierarchical solution.
    if spec.name == "agglomerative" and variant == "tuned":
        dendrogram_path = PROJECT_ROOT / "outputs" / "clustering" / "agglomerative" / "dendrogram.png"
        _save_dendrogram(
            model,
            fit_matrix,
            dendrogram_path,
            f"Agglomerative dendrogram ({params}, 5,000-row sample)",
        )

    # Backward-compatible Milestone 1 files are refreshed from K-Means baseline.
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
    """Run baseline + tuning + tuned fit for one algorithm or all algorithms.

    The cleaned data and fitted preprocessor are prepared once and reused, so
    every algorithm is compared on the same feature matrix and scaling.
    """
    dataset, features, preprocessor, matrix = _prepare_data()
    results: list[dict[str, Any]] = []

    for name in resolve_algorithm_names(algorithm):
        spec = CLUSTERING_MODELS[name]

        # 1) Untuned baseline configuration.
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

        # 2) Search all parameter combinations and write search tables/plots.
        best, candidates = _tune(spec, matrix)
        _save_search_outputs(name, best, candidates)

        # 3) Fit and save the selected tuned configuration.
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

    # Merge results into one comparison file. If the user runs only one algorithm,
    # rows for the other algorithms from a previous run are preserved.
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

    No retraining happens here: the saved joblib pipeline loads the fitted
    scaler/encoder and clustering model and applies them to new booking rows.
    """
    if algorithm not in CLUSTERING_MODELS:
        raise ValueError(f"Unknown clustering algorithm: {algorithm}")

    # Prefer the requested variant. If tuned is requested but missing, fall back
    # to baseline rather than silently retraining a model.
    artifact_path = _artifact_path(algorithm, variant)
    if not artifact_path.exists() and variant == "tuned":
        artifact_path = _artifact_path(algorithm, "baseline")
    if not artifact_path.exists():
        raise FileNotFoundError(f"{artifact_path} does not exist")

    pipeline = joblib.load(artifact_path)
    model = pipeline.named_steps["model"]
    # Build the same engineered columns used during fitting. The pipeline's
    # preprocessor handles scaling and one-hot encoding internally.
    features = _booking_features(input_data)

    # K-Means and GMM implement predict(), so let the full pipeline transform
    # and label the rows directly.
    if hasattr(model, "predict"):
        return pipeline.predict(features)

    # Agglomerative fallback: transform rows to the same feature space, measure
    # Euclidean distance to each stored centroid, and pick the closest one.
    if hasattr(model, "cluster_centers_"):
        transformed = pipeline.named_steps["preprocessor"].transform(features)
        distances = pairwise_distances(transformed, np.asarray(model.cluster_centers_))
        nearest = np.argmin(distances, axis=1)
        # Map centroid position (0, 1, ...) back to the original cluster label id.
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
