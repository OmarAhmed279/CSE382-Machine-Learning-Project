"""Milestone 1 ADR regression baseline."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import uniform, randint
from scipy.stats import loguniform
from sklearn.base import BaseEstimator
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import SGDRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.pipeline import Pipeline

from models.base import ModelSpecification, TaskType
from src.data.loader import PROJECT_ROOT, load_h2
from src.data.splitter import split_supervised
from src.features.features import REGRESSION_CATEGORICAL, REGRESSION_NUMERIC
from src.preprocessing.preprocessor import (
    build_supervised_preprocessor,
    clean_common,
    clean_regression_target,
)

RANDOM_STATE = 42

REGRESSION_MODELS: dict[str, ModelSpecification] = {
    "linear_regression": ModelSpecification(
        "linear_regression",
        TaskType.REGRESSION,
        SGDRegressor,
        {
            "model__loss": ["squared_error", "huber", "epsilon_insensitive"],
            "model__epsilon": loguniform(0.1, 10.0),  # Used when loss is huber or epsilon_insensitive
            "model__penalty": [None, "l2", "l1", "elasticnet"],
            "model__alpha": loguniform(1e-5, 1e-1),
            "model__l1_ratio": uniform(0.0, 1.0),  # Used when penalty is elasticnet
            "model__learning_rate": ["constant", "invscaling", "adaptive"],
            "model__eta0": loguniform(1e-4, 1e-1),
            "model__power_t": uniform(0.1, 0.5),  # Samples in [0.1, 0.6]; used when learning_rate='invscaling'
        }
    ),"hist_gradient_boosting": ModelSpecification(
        "hist_gradient_boosting",
        TaskType.REGRESSION,
        lambda: HistGradientBoostingRegressor(random_state=RANDOM_STATE),
        {
            "model__learning_rate": loguniform(0.01, 0.2),
            "model__max_iter": randint(150, 500),
            "model__max_leaf_nodes": randint(15, 127),
            "model__min_samples_leaf": randint(10, 80),
            "model__l2_regularization": loguniform(1e-4, 10.0),
            "model__max_bins": [128, 255],
        },
    ),
    "random_forest": ModelSpecification(
        "random_forest",
        TaskType.REGRESSION,
        lambda: RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=-1),
        {
            "model__n_estimators": randint(100, 350),
            "model__max_depth": [12, 20, 30, None],
            "model__min_samples_split": randint(2, 15),
            "model__min_samples_leaf": randint(1, 10),
            "model__max_features": ["sqrt", "log2", 0.5, 0.8],
        },
    ),
}

def available_models() -> list[str]:
    return list(REGRESSION_MODELS.keys())

def load_regression_splits():
    dataset = clean_regression_target(clean_common(load_h2()))
    features = REGRESSION_NUMERIC + REGRESSION_CATEGORICAL
    X, y = dataset[features], dataset["ADR"]
    datasplit = split_supervised(
        X, y, stratify=False
    )
    return datasplit, features

def build_pipeline(estimator: BaseEstimator) -> Pipeline:
    return Pipeline(
        [
            ("preprocessor", build_supervised_preprocessor(REGRESSION_NUMERIC, REGRESSION_CATEGORICAL)),
            ("model", estimator),
        ]
    )

def get_artifact_path(model_name: str, variant: str = "baseline") -> Path:
    root = PROJECT_ROOT / "artifacts" / "regression" / model_name
    return root / f"{variant}.joblib.gz"

def save_artifact(model: Pipeline, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)

def get_metrics_path(model_name: str, variant: str = "baseline", mode: str = "training") -> Path:
    root = PROJECT_ROOT / "outputs" / "regression" / model_name
    return root / f"{variant}_{mode}_metrics.json"

def compute_metrics(y_true, y_pred) -> dict[str, float]:
    return {
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "MSE": float(mean_squared_error(y_true, y_pred)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": float(r2_score(y_true, y_pred)),
    }

def save_metrics(metrics: dict, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")

def resolve_model_names(model: str) -> list[str]:
    if model == "all":
        return available_models()
    if model not in REGRESSION_MODELS:
        raise ValueError(f"Unknown regression model: {model}")
    return [model]

def run_linear_regression_no_opt(output_dir: str | Path | None = None) -> dict:
    output_path = Path(output_dir) if output_dir else PROJECT_ROOT / "outputs" / "regression_output" / "linear_regression" / "no_optimization"
    output_path.mkdir(parents=True, exist_ok=True)


def train_regression(model: str):
    datasplit, features = load_regression_splits()
    results = []

    for model_name in resolve_model_names(model): #looks for model, if found train it, if model == all, train all of them
        spec = REGRESSION_MODELS[model_name]
        pipeline = build_pipeline(spec.build())
        pipeline.fit(datasplit.X_train, datasplit.y_train)

        artifact_path = get_artifact_path(model_name, "baseline")
        save_artifact(pipeline, artifact_path)

        val_preds = pipeline.predict(datasplit.X_val)
        metrics = {
            "task": "regression",
            "mode": "train",
            "model": model_name,
            "variant": "baseline",
            "random_state": 42, #remember to make a file wide constant RANDOM_STATE instead of hardcoding it
            "split_rows": {"train": len(datasplit.X_train), "validation": len(datasplit.X_val), "test": len(datasplit.X_test)},
            **compute_metrics(datasplit.y_val, val_preds),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
        }

        metrics_path = get_metrics_path(model_name)
        save_metrics(metrics, metrics_path)
        #add print here or in main.py?
        results.append(metrics)

    return results

def tune_regression(model: str, cv: int = 5, num_iter: int = 30) -> list[dict]:
    datasplit, features = load_regression_splits()
    results = []

    for model_name in resolve_model_names(model):
        spec = REGRESSION_MODELS[model_name]
        search = RandomizedSearchCV(
            estimator=build_pipeline(spec.build()),
            param_distributions=spec.param_grid,
            n_iter=num_iter, #make this a variable you can control
            scoring="neg_mean_squared_error",
            cv=cv,
            n_jobs=-1,
            refit=True,
        )
        search.fit(datasplit.X_train, datasplit.y_train)
        best_pipeline = search.best_estimator_

        artifact_path = get_artifact_path(model_name, "tuned")
        save_artifact(best_pipeline, artifact_path)

        val_preds = best_pipeline.predict(datasplit.X_val)
        metrics = {
            "task": "regression",
            "mode": "tune",
            "model": model_name,
            "variant": "tuned",
            "random_state": 42,  # remember to make a file wide constant RANDOM_STATE instead of hardcoding it
            "split_rows": {"train": len(datasplit.X_train), "validation": len(datasplit.X_val),
                           "test": len(datasplit.X_test)},
            **compute_metrics(datasplit.y_val, val_preds),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
        }

        metrics_path = get_metrics_path(model_name, variant="tuned", mode="tune")
        save_metrics(metrics, metrics_path)
        results.append(metrics)

    return results

def evaluate_regression(model: str, variant: str = "tuned"):
    datasplit, features = load_regression_splits()
    results = []

    for model_name in resolve_model_names(model):
        artifact_path = get_artifact_path(model_name, variant)
        used_variant = variant

        if not artifact_path.exists():
            raise FileNotFoundError(f"{artifact_path} does not exist")
            continue

        pipeline = joblib.load(artifact_path)
        preds = pipeline.predict(datasplit.X_test)

        metrics = {
            "task": "regression",
            "mode": "evaluate",
            "model": model_name,
            "variant": used_variant,
            "random_state": 42,  # remember to make a file wide constant RANDOM_STATE instead of hardcoding it
            "split_rows": {"train": len(datasplit.X_train), "validation": len(datasplit.X_val),
                           "test": len(datasplit.X_test)},
            **compute_metrics(datasplit.y_test, preds),
            "features": features,
            "artifact_path": artifact_path.relative_to(PROJECT_ROOT).as_posix(),
        }

        metrics_path = get_metrics_path(model_name, variant=used_variant, mode="evaluate")
        save_metrics(metrics, metrics_path)
        results.append(metrics)

    return results

def predict_regression(input: pd.DataFrame, model: str, variant: str = "tuned"): #this is for prediction only, takes new input and predicts ADR, no Error calculation
    artifact_path = get_artifact_path(model, variant)
    if not artifact_path.exists() and variant == "tuned":
        artifact_path = get_artifact_path(model, "baseline")

    if not artifact_path.exists():
        raise FileNotFoundError(f"{artifact_path} does not exist")

    pipeline = joblib.load(artifact_path)
    features = REGRESSION_NUMERIC + REGRESSION_CATEGORICAL
    return pipeline.predict(input[features])

if __name__ == "__main__":
    tune_regression("all")