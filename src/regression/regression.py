"""ADR regression: baselines, tuning, evaluation, and inference."""

from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint, uniform
from sklearn.base import BaseEstimator
from sklearn.decomposition import PCA
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import SGDRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score, KFold, RandomizedSearchCV
from sklearn.pipeline import Pipeline

from src.config import RANDOM_STATE
from src.data.loader import PROJECT_ROOT, load_h2
from src.data.splitter import save_splits, split_supervised
from src.features.features import REGRESSION_CATEGORICAL, REGRESSION_NUMERIC
from src.models.base import ModelSpecification, TaskType
from src.preprocessing.preprocessor import (
    build_supervised_preprocessor,
    clean_common,
    clean_regression_target,
)

REGRESSION_MODELS: dict[str, ModelSpecification] = {
    "linear_regression": ModelSpecification(
        "linear_regression",
        TaskType.REGRESSION,
        lambda: SGDRegressor(random_state=RANDOM_STATE),
        {
            "model__penalty": ["l2", "elasticnet"],
            "model__alpha": loguniform(1e-5, 1e-2),
            "model__l1_ratio": uniform(0.0, 0.5),
            "model__learning_rate": ["invscaling", "adaptive"],
            "model__eta0": loguniform(1e-3, 5e-2),
            "pca__n_components": [None, 0.95],
        },
    ),
    "hist_gradient_boosting": ModelSpecification(
        "hist_gradient_boosting",
        TaskType.REGRESSION,
        lambda: HistGradientBoostingRegressor(random_state=RANDOM_STATE),
        {
            "model__learning_rate": loguniform(0.03, 0.15),
            "model__max_iter": randint(200, 600),
            "model__max_leaf_nodes": randint(31, 127),
            "model__min_samples_leaf": randint(5, 30),
            "model__l2_regularization": loguniform(1e-4, 5.0),
            "pca__n_components": [None, 0.95],
        },
    ),
    "random_forest": ModelSpecification(
        "random_forest",
        TaskType.REGRESSION,
        lambda: RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=1),
        {
            "model__n_estimators": [100, 150, 200],
            "model__max_depth": [20, 30, None],
            "model__min_samples_split": [2, 5, 10],
            "model__min_samples_leaf": [1, 2, 4],
            "model__max_features": [0.5, 0.7, 1.0],
            "model__max_samples": [0.8, None],
            "pca__n_components": [None, 0.95],
        },
    ),
}


def available_models() -> list[str]:
    return list(REGRESSION_MODELS.keys())


def load_regression_splits():
    dataset = clean_regression_target(clean_common(load_h2()))
    features = REGRESSION_NUMERIC + REGRESSION_CATEGORICAL
    X, y = dataset[features], dataset["ADR"]
    splits = split_supervised(X, y, stratify=False)
    save_splits(splits, "regression")
    return splits, features


def build_pipeline(estimator: BaseEstimator, n_components: int | float | None = None) -> Pipeline:
    steps: list[tuple[str, object]] = [
        (
            "preprocessor",
            build_supervised_preprocessor(REGRESSION_NUMERIC, REGRESSION_CATEGORICAL),
        )
    ]
    if n_components is not None:
        steps.append(("pca", PCA(n_components=n_components, random_state=RANDOM_STATE)))
    steps.append(("model", estimator))
    return Pipeline(steps)

def folds(n=5):
    return KFold(n_splits=n, shuffle=True, random_state=RANDOM_STATE)

def build_search_pipeline(spec: ModelSpecification) -> Pipeline:
    needs_pca = any(key.startswith("pca__") for key in spec.param_grid)
    return build_pipeline(spec.build(), n_components=0.95 if needs_pca else None)


def get_artifact_path(model_name: str, variant: str = "baseline") -> Path:
    root = PROJECT_ROOT / "artifacts" / "regression" / model_name
    return root / f"{variant}.joblib.gz"


def save_artifact(model: Pipeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)


def get_metrics_path(model_name: str, variant: str = "baseline", mode: str = "training") -> Path:
    root = PROJECT_ROOT / "outputs" / "regression" / model_name
    return root / f"{variant}_{mode}_metrics.json"


def compute_metrics(y_true, y_pred) -> dict[str, float]:
    mse = float(mean_squared_error(y_true, y_pred))
    return {
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "MSE": mse,
        "RMSE": float(np.sqrt(mse)),
        "R2": float(r2_score(y_true, y_pred)),
    }


def save_metrics(metrics: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")


def resolve_model_names(model: str) -> list[str]:
    if model == "all":
        return available_models()
    if model not in REGRESSION_MODELS:
        raise ValueError(f"Unknown regression model: {model}")
    return [model]


def train_regression(model: str = "all", PCA: bool = False) -> list[dict]:
    splits, features = load_regression_splits()
    results = []

    for model_name in resolve_model_names(model):
        print(f"Running {model_name}")
        spec = REGRESSION_MODELS[model_name]
        if PCA:
            pipeline = build_pipeline(spec.build(), n_components=0.95)
        else:
            pipeline = build_pipeline(spec.build(), n_components=None)
        pipeline.fit(splits.X_train, splits.y_train)

        artifact_path = get_artifact_path(model_name, "baseline")
        save_artifact(pipeline, artifact_path)

        val_preds = pipeline.predict(splits.X_val)
        metrics = {
            "task": "regression",
            "mode": "train",
            "model": model_name,
            "variant": "baseline",
            "random_state": RANDOM_STATE,
            "split_rows": {
                "train": len(splits.X_train),
                "validation": len(splits.X_val),
                "test": len(splits.X_test),
            },
            **compute_metrics(splits.y_val, val_preds),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
        }

        metrics_path = get_metrics_path(model_name)
        save_metrics(metrics, metrics_path)
        print(json.dumps(metrics, indent=2))
        print(f"Saved {metrics_path}")
        results.append(metrics)

    return results


def tune_regression(model: str = "all", cv: int = 5, n_iter: int = 45) -> list[dict]:
    splits, features = load_regression_splits()
    results = []

    for model_name in resolve_model_names(model):
        print(f"Running {model_name}")
        spec = REGRESSION_MODELS[model_name]
        search = RandomizedSearchCV(
            estimator=build_search_pipeline(spec),
            param_distributions=spec.param_grid,
            n_iter=n_iter,
            scoring="neg_mean_squared_error",
            cv=cv,
            n_jobs=-1,
            refit=True,
            random_state=RANDOM_STATE,
        )
        search.fit(splits.X_train, splits.y_train)
        best_pipeline = search.best_estimator_

        artifact_path = get_artifact_path(model_name, "tuned")
        save_artifact(best_pipeline, artifact_path)

        val_preds = best_pipeline.predict(splits.X_val)
        metrics = {
            "task": "regression",
            "mode": "tune",
            "model": model_name,
            "variant": "tuned",
            "random_state": RANDOM_STATE,
            "split_rows": {
                "train": len(splits.X_train),
                "validation": len(splits.X_val),
                "test": len(splits.X_test),
            },
            "cv_folds": cv,
            "n_iter": n_iter,
            "best_params": search.best_params_,
            "best_cv_neg_mse": float(search.best_score_),
            **compute_metrics(splits.y_val, val_preds),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
        }

        metrics_path = get_metrics_path(model_name, variant="tuned", mode="tune")
        save_metrics(metrics, metrics_path)
        print(json.dumps(metrics, indent=2))
        print(f"Saved {metrics_path}")
        results.append(metrics)

    return results


def evaluate_regression(model: str = "all", variant: str = "tuned") -> list[dict]:
    splits, features = load_regression_splits()
    results = []

    for model_name in resolve_model_names(model):
        artifact_path = get_artifact_path(model_name, variant)
        if not artifact_path.exists():
            raise FileNotFoundError(f"{artifact_path} does not exist")

        pipeline = joblib.load(artifact_path)
        preds = pipeline.predict(splits.X_test)

        metrics = {
            "task": "regression",
            "mode": "evaluate",
            "model": model_name,
            "variant": variant,
            "random_state": RANDOM_STATE,
            "split_rows": {
                "train": len(splits.X_train),
                "validation": len(splits.X_val),
                "test": len(splits.X_test),
            },
            **compute_metrics(splits.y_test, preds),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
        }

        metrics_path = get_metrics_path(model_name, variant=variant, mode="evaluate")
        save_metrics(metrics, metrics_path)
        print(json.dumps(metrics, indent=2))
        print(f"Saved {metrics_path}")
        results.append(metrics)

    return results


def predict_regression(input_data: pd.DataFrame, model: str = "linear_regression", variant: str = "tuned"):
    artifact_path = get_artifact_path(model, variant)
    if not artifact_path.exists():
        raise FileNotFoundError(
            f"Saved regression artifact not found for {model}/{variant}: {artifact_path} does not exist. "
            f"Train it first (for example `python main.py train --task regression --model {model}` "
            f"for baseline or `python main.py tune --task regression --model {model}` for tuned) "
            "or choose another model/variant."
        )

    pipeline = joblib.load(artifact_path)
    features = REGRESSION_NUMERIC + REGRESSION_CATEGORICAL
    return pipeline.predict(input_data[features])

def compare_regression_reducers(model: str = "all", pca_n_components: int | float = 0.95, cv: int = 5) -> list[dict]:
    splits, features = load_regression_splits()

    reducers: dict[str, int | float | None] = {
        "original": None,
        "pca": pca_n_components,
    }

    cv_splitter = folds(n=cv)

    results = []

    for model_name in resolve_model_names(model):
        spec = REGRESSION_MODELS[model_name]

        for reducer_name, n_components in reducers.items():
            print(f"Running {model_name} - {reducer_name}")
            pipeline = build_pipeline(spec.build(), n_components=n_components)

            start = perf_counter()
            scores = cross_val_score(
                pipeline,
                splits.X_train,
                splits.y_train,
                cv=cv_splitter,
                scoring="neg_mean_squared_error",
                n_jobs=1,
            )
            pipeline.fit(splits.X_train, splits.y_train)
            elapsed = perf_counter() - start

            val_preds = pipeline.predict(splits.X_val)
            artifact_path = get_artifact_path(model_name, reducer_name)
            save_artifact(pipeline, artifact_path)

            metrics = {
                "task": "regression",
                "mode": "compare_reducers",
                "model": model_name,
                "variant": reducer_name,
                "representation": reducer_name,
                "random_state": RANDOM_STATE,
                "split_rows": {
                    "train": len(splits.X_train),
                    "validation": len(splits.X_val),
                    "test": len(splits.X_test),
                },
                "cv_folds": cv,
                "cv_and_fit_seconds": float(elapsed),
                "components": int(pipeline[:-1].transform(splits.X_val.iloc[:1]).shape[1]),
                "cv_neg_mse_mean": float(scores.mean()),
                "cv_neg_mse_std": float(scores.std()),
                **compute_metrics(splits.y_val, val_preds),
                "features": features,
                "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
            }

            if reducer_name == "pca":
                pca = pipeline.named_steps["pca"]
                metrics["components"] = int(pca.n_components_)
                metrics["explained_variance"] = float(pca.explained_variance_ratio_.sum())

            metrics_path = get_metrics_path(
                model_name, variant=reducer_name, mode="compare_reducers"
            )
            save_metrics(metrics, metrics_path)
            results.append(metrics)

    output_dir = PROJECT_ROOT / "outputs" / "regression"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(results)
    csv_path = output_dir / "dimensionality_comparison.csv"
    json_path = output_dir / "dimensionality_comparison.json"

    df.to_csv(csv_path, index=False)
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8", newline="\n")
    print(df)

    return results

if __name__ == "__main__":
    tune_regression("all")
