"""Milestone 1 ADR regression baseline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
from numpy.random import uniform
from scipy.stats import loguniform
from sklearn.base import BaseEstimator
from sklearn.linear_model import LinearRegression, SGDRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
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

REGRESSION_MODELS: dict[str, ModelSpecification] = {
    "linear_regression": ModelSpecification(
        "linear_regression",
        TaskType.REGRESSION,
        SGDRegressor,
        {
            'sgd__loss': ['squared_error', 'huber', 'epsilon_insensitive'],
            'sgd__penalty': [None, 'l2', 'l1', 'elasticnet'],
            'sgd__alpha': [loguniform(1e-5, 1e-1)],
            'sgd__learning_rate': ['constant', 'invscaling', 'adaptive'],
            'sgd__eta0': [loguniform(1e-4, 1e-1)],
            'sgd__power_t': [uniform(0.1, 0.5)]
        }
    ),
}

def run_linear_regression_no_opt(output_dir: str | Path | None = None) -> dict:
    output_path = Path(output_dir) if output_dir else PROJECT_ROOT / "outputs" / "regression_output" / "linear_regression" / "no_optimization"
    output_path.mkdir(parents=True, exist_ok=True)

    dataset = clean_regression_target(clean_common(load_h2()))
    features = REGRESSION_NUMERIC + REGRESSION_CATEGORICAL
    X, y = dataset[features], dataset["ADR"]
    X_train, X_val, X_test, y_train, y_val, y_test = split_supervised(
        X, y, stratify=False
    )

    pipeline = Pipeline(
        [
            ("preprocessor", build_supervised_preprocessor(REGRESSION_NUMERIC, REGRESSION_CATEGORICAL)),
            ("model", LinearRegression()),
        ]
    )
    pipeline.fit(X_train, y_train)
    prediction = pipeline.predict(X_val)

    save_path = Path(PROJECT_ROOT) / "models/regression_models/linear_regression/no_optimization/lin_reg_no_opti.joblib.gz"

    save_path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(pipeline, save_path)

    metrics = {
        "task": "regression",
        "model": "Linear Regression No Optimization",
        "selection_partition": "validation",
        "random_state": 42,
        "rows_after_cleaning": int(len(dataset)),
        "split_rows": {
            "train": int(len(X_train)),
            "validation": int(len(X_val)),
            "final_test_locked": int(len(X_test)),
        },
        "MAE": float(mean_absolute_error(y_val, prediction)),
        "MSE": float(mean_squared_error(y_val, prediction)),
        "RMSE": float(np.sqrt(mean_squared_error(y_val, prediction))),
        "R2": float(r2_score(y_val, prediction)),
        "features": features,
        "final_test_evaluated": False,
    }
    result_file = output_path / "regression_baseline_metrics.json"
    result_file.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(metrics, indent=2))
    print(f"Saved {result_file}")
    return metrics


if __name__ == "__main__":
    run_linear_regression_no_opt()
