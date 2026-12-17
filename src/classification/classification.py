"""Milestone 1 cancellation classification baseline."""
from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.base import BaseEstimator
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from src.config import RANDOM_STATE
from src.data.loader import PROJECT_ROOT, load_h2
from src.data.splitter import DataSplits, get_split_path, load_splits, save_splits, split_supervised
from src.features.features import CLASSIFICATION_CATEGORICAL, CLASSIFICATION_NUMERIC
from src.models.base import ModelSpecification, TaskType
from src.preprocessing.preprocessor import build_supervised_preprocessor, clean_common
      
CLASSIFICATION_MODELS: dict[str, ModelSpecification] = { 
    "logistic_regression": ModelSpecification(
        "logistic_regression",
        TaskType.CLASSIFICATION,
        lambda: LogisticRegression(max_iter=1_000, random_state=RANDOM_STATE),
        {
            "model__C": loguniform(1e-3, 1e2),
            "model__solver": ["lbfgs"],
        },
    ),
    "decision_tree": ModelSpecification(
        "decision_tree",
        TaskType.CLASSIFICATION,
        lambda: DecisionTreeClassifier(random_state=RANDOM_STATE),
        {
            "model__max_depth": [4, 6, 10, 16, 25, None],
            "model__min_samples_split": randint(2, 30),
            "model__min_samples_leaf": randint(1, 20),
            "model__criterion": ["gini", "entropy"],
        },
    ),
    "xgboost": ModelSpecification(
        "xgboost",
        TaskType.CLASSIFICATION,
        lambda: XGBClassifier(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=6,
            eval_metric="logloss",
            n_jobs=-1,
            random_state=RANDOM_STATE,
        ),
        {
            "model__n_estimators": randint(100, 400),
            "model__max_depth": randint(3, 10),
            "model__learning_rate": loguniform(0.01, 0.3),
            "model__subsample": [0.6, 0.8, 1.0],
            "model__colsample_bytree": [0.6, 0.8, 1.0],
            "model__min_child_weight": randint(1, 10),
        },
    ),
}


def available_models() -> list[str]:
    return list(CLASSIFICATION_MODELS.keys())

def resolve_model_names(model: str) -> list[str]:
    if model == "all":
        return available_models()
    if model not in CLASSIFICATION_MODELS:
        raise ValueError(f"Unknown classification model: {model}")
    return [model]


def load_classification_splits(force_recreate: bool = False) -> tuple[DataSplits, list[str]]:
    features = CLASSIFICATION_NUMERIC + CLASSIFICATION_CATEGORICAL
    split_path = get_split_path("classification")
    if split_path.exists() and not force_recreate:
        return load_splits("classification"), features

    dataset = clean_common(load_h2(),False)
    X, y = dataset[features], dataset["IsCanceled"].astype(int)
    splits = split_supervised(X, y, stratify=True)
    save_splits(splits, "classification")
    return splits, features


def build_pipeline(estimator: BaseEstimator, reducer: BaseEstimator | None = None) -> Pipeline:
    steps: list[tuple[str, BaseEstimator]] = [
        (
            "preprocessor",
            build_supervised_preprocessor(CLASSIFICATION_NUMERIC, CLASSIFICATION_CATEGORICAL),
        )
    ]
    if reducer is not None:
        steps.append(("reducer", reducer))
    steps.append(("model", estimator))
    return Pipeline(steps)

def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def create_run_dir(run_id: str | None = None) -> tuple[str, Path]:
    resolved_id = run_id or _timestamp()
    run_dir = PROJECT_ROOT / "outputs" / "classification" / "runs" / resolved_id
    run_dir.mkdir(parents=True, exist_ok=True)
    return resolved_id, run_dir


def get_run_metrics_path(
    run_dir: Path,
    model_name: str,
    variant: str = "baseline",
    mode: str = "train",
) -> Path:
    model_dir = run_dir / model_name
    model_dir.mkdir(parents=True, exist_ok=True)
    return model_dir / f"{variant}_{mode}_metrics.json"


def get_artifact_path(model_name: str, variant: str = "baseline", run_id: str | None = None) -> Path:
    model_dir = PROJECT_ROOT / "artifacts" / "classification" / model_name
    if run_id:
        return model_dir / f"{variant}_{run_id}.joblib.gz"

    canonical = model_dir / f"{variant}.joblib.gz"
    if canonical.exists():
        return canonical

    run_artifacts = sorted(model_dir.glob(f"{variant}_*.joblib.gz"))
    if run_artifacts:
        return run_artifacts[-1]
    return canonical


def save_artifact(model: Pipeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)



def save_metrics(metrics: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")


def compute_metrics(y_true, y_pred, y_prob) -> dict:
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "F1": float(f1_score(y_true, y_pred, zero_division=0)),
        "ROC_AUC": float(roc_auc_score(y_true, y_prob)),
        "PR_AUC": float(average_precision_score(y_true, y_prob)),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def _json_safe_params(params: dict) -> dict:
    clean = {}
    for k, v in params.items():
        if isinstance(v, np.integer):
            clean[k] = int(v)
        elif isinstance(v, np.floating):
            clean[k] = float(v)
        else:
            clean[k] = v
    return clean


def train_classification(model: str = "all") -> list[dict]:
    splits, features = load_classification_splits()
    results = []
    run_id, run_dir = create_run_dir()

    for model_name in resolve_model_names(model):
        spec = CLASSIFICATION_MODELS[model_name]
        pipeline = build_pipeline(spec.build())

        t0 = perf_counter()
        pipeline.fit(splits.X_train, splits.y_train)
        fit_seconds = perf_counter() - t0

        artifact_path = get_artifact_path(model_name, "baseline", run_id=run_id)
        save_artifact(pipeline, artifact_path)

        val_preds = pipeline.predict(splits.X_val)
        val_probs = pipeline.predict_proba(splits.X_val)[:, 1]

        metrics = {
            "task": "classification",
            "mode": "train",
            "model": model_name,
            "variant": "baseline",
            "prediction_point": "booking creation",
            "selection_partition": "validation",
            "random_state": RANDOM_STATE,
            "fit_seconds": fit_seconds,
            "split_rows": {
                "train": int(len(splits.X_train)),
                "validation": int(len(splits.X_val)),
                "test": int(len(splits.X_test)),
            },
            **compute_metrics(splits.y_val, val_preds, val_probs),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
            "final_test_evaluated": False,
        }

        metrics_path = get_run_metrics_path(run_dir, model_name, variant="baseline", mode="train")
        save_metrics(metrics, metrics_path)
        print(json.dumps(metrics, indent=2))
        print(f"Saved {metrics_path}")
        results.append(metrics)

    return results


def tune_classification(model: str = "all", cv: int = 3, n_iter: int = 15) -> list[dict]:
    splits, features = load_classification_splits()
    results = []
    run_id, run_dir = create_run_dir()

    for model_name in resolve_model_names(model):
        spec = CLASSIFICATION_MODELS[model_name]
        search = RandomizedSearchCV(
            estimator=build_pipeline(spec.build()),
            param_distributions=spec.param_grid,
            n_iter=n_iter,
            scoring="roc_auc",
            cv=cv,
            n_jobs=1,
            refit=True,
            random_state=RANDOM_STATE,
        )

        t0 = perf_counter()
        search.fit(splits.X_train, splits.y_train)
        tune_seconds = perf_counter() - t0

        best_pipeline = search.best_estimator_
        artifact_path = get_artifact_path(model_name, "tuned", run_id=run_id)
        save_artifact(best_pipeline, artifact_path)

        val_preds = best_pipeline.predict(splits.X_val)
        val_probs = best_pipeline.predict_proba(splits.X_val)[:, 1]

        metrics = {
            "task": "classification",
            "mode": "tune",
            "model": model_name,
            "variant": "tuned",
            "prediction_point": "booking creation",
            "selection_partition": "validation",
            "random_state": RANDOM_STATE,
            "tune_seconds": tune_seconds,
            "cv_folds": cv,
            "n_iter": n_iter,
            "best_params": _json_safe_params(search.best_params_),
            "best_cv_roc_auc": float(search.best_score_),
            "split_rows": {
                "train": int(len(splits.X_train)),
                "validation": int(len(splits.X_val)),
                "test": int(len(splits.X_test)),
            },
            **compute_metrics(splits.y_val, val_preds, val_probs),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
            "final_test_evaluated": False,
        }

        metrics_path = get_run_metrics_path(run_dir, model_name, variant="tuned", mode="tune")
        save_metrics(metrics, metrics_path)
        print(json.dumps(metrics, indent=2))
        print(f"Saved {metrics_path}")
        results.append(metrics)

    return results

def compare_pca_lda(
    lda_model: str = "logistic_regression",
    pca_models: list[str] | None = None,
    pca_variance: float = 0.95,
) -> dict:
    """Compare models with vs. without PCA (on validation) and Original vs. PCA vs. LDA."""
    splits, _ = load_classification_splits()
    pca_targets = pca_models or ["logistic_regression", "decision_tree"]

    # Determine retained PCA components strictly from preprocessed X_train
    prep = build_supervised_preprocessor(CLASSIFICATION_NUMERIC, CLASSIFICATION_CATEGORICAL)
    X_train_proc = prep.fit_transform(splits.X_train)
    pca_probe = PCA(n_components=pca_variance, random_state=RANDOM_STATE).fit(X_train_proc)
    n_components = int(pca_probe.n_components_)
    explained_ratio = float(np.sum(pca_probe.explained_variance_ratio_))

    with_vs_without_pca: dict[str, dict] = {}
    for target in pca_targets:
        spec = CLASSIFICATION_MODELS[target]

        pipe_no_pca = build_pipeline(spec.build(), reducer=None)
        pipe_no_pca.fit(splits.X_train, splits.y_train)

        pipe_pca = build_pipeline(
            spec.build(),
            reducer=PCA(n_components=n_components, random_state=RANDOM_STATE),
        )
        pipe_pca.fit(splits.X_train, splits.y_train)

        with_vs_without_pca[target] = {
            "without_pca": compute_metrics(
                splits.y_val,
                pipe_no_pca.predict(splits.X_val),
                pipe_no_pca.predict_proba(splits.X_val)[:, 1],
            ),
            "with_pca": compute_metrics(
                splits.y_val,
                pipe_pca.predict(splits.X_val),
                pipe_pca.predict_proba(splits.X_val)[:, 1],
            ),
        }

    # Original vs. PCA vs. LDA on `lda_model` (1 discriminant component for binary IsCanceled)
    lda_spec = CLASSIFICATION_MODELS[lda_model]
    pipe_orig = build_pipeline(lda_spec.build(), reducer=None).fit(splits.X_train, splits.y_train)
    pipe_pca_single = build_pipeline(
        lda_spec.build(),
        reducer=PCA(n_components=n_components, random_state=RANDOM_STATE),
    ).fit(splits.X_train, splits.y_train)
    pipe_lda = build_pipeline(
        lda_spec.build(),
        reducer=LinearDiscriminantAnalysis(n_components=1),
    ).fit(splits.X_train, splits.y_train)

    summary = {
        "task": "classification",
        "evaluation_partition": "validation",
        "random_state": RANDOM_STATE,
        "pca": {
            "target_variance": pca_variance,
            "n_components": n_components,
            "cumulative_explained_variance": explained_ratio,
            "models_with_vs_without_pca": with_vs_without_pca,
        },
        "representation_comparison": {
            "model": lda_model,
            "original": compute_metrics(
                splits.y_val,
                pipe_orig.predict(splits.X_val),
                pipe_orig.predict_proba(splits.X_val)[:, 1],
            ),
            "pca": compute_metrics(
                splits.y_val,
                pipe_pca_single.predict(splits.X_val),
                pipe_pca_single.predict_proba(splits.X_val)[:, 1],
            ),
            "lda": compute_metrics(
                splits.y_val,
                pipe_lda.predict(splits.X_val),
                pipe_lda.predict_proba(splits.X_val)[:, 1],
            ),
        },
    }

    out_path = PROJECT_ROOT / "outputs" / "classification" / "pca_lda_comparison.json"
    save_metrics(summary, out_path)
    print(json.dumps(summary, indent=2))
    print(f"Saved {out_path}")
    return summary


def evaluate_classification(
    model: str = "all",
    variant: str = "tuned",
    source_run_id: str | None = None,
) -> list[dict]:
    splits, features = load_classification_splits()
    results = []
    run_id, run_dir = create_run_dir()

    for model_name in resolve_model_names(model):
        artifact_path = get_artifact_path(model_name, variant, run_id=source_run_id)
        if not artifact_path.exists():
            raise FileNotFoundError(f"{artifact_path} does not exist")

        pipeline = joblib.load(artifact_path)
        preds = pipeline.predict(splits.X_test)
        probs = pipeline.predict_proba(splits.X_test)[:, 1]

        metrics = {
            "task": "classification",
            "mode": "evaluate",
            "model": model_name,
            "variant": variant,
            "prediction_point": "booking creation",
            "evaluation_partition": "test",
            "random_state": RANDOM_STATE,
            "split_rows": {
                "train": int(len(splits.X_train)),
                "validation": int(len(splits.X_val)),
                "test": int(len(splits.X_test)),
            },
            **compute_metrics(splits.y_test, preds, probs),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
            "final_test_evaluated": True,
        }

        metrics_path = get_run_metrics_path(run_dir, model_name, variant=variant, mode="evaluate")
        save_metrics(metrics, metrics_path)
        print(json.dumps(metrics, indent=2))
        print(f"Saved {metrics_path}")
        results.append(metrics)

    return results


def predict_classification(
    input_data: pd.DataFrame,
    model: str = "xgboost",
    variant: str = "tuned",
    run_id: str | None = None,
) -> dict:
    artifact_path = get_artifact_path(model, variant, run_id=run_id)
    if not artifact_path.exists() and variant == "tuned":
        artifact_path = get_artifact_path(model, "baseline", run_id=run_id)
    if not artifact_path.exists():
        raise FileNotFoundError(f"{artifact_path} does not exist")

    pipeline = joblib.load(artifact_path)
    features = CLASSIFICATION_NUMERIC + CLASSIFICATION_CATEGORICAL
    X_in = input_data[features]
    preds = pipeline.predict(X_in)
    probs = pipeline.predict_proba(X_in)[:, 1]
    return {
        "predictions": preds.tolist(),
        "cancel_probabilities": probs.tolist(),
    }


if __name__ == "__main__":
    train_classification("all")
    tune_classification("all", cv=3, n_iter=10)
    compare_pca_lda()