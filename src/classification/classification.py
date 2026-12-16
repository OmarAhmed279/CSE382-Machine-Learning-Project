"""Milestone 1 cancellation classification baseline."""
from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter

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

def get_artifact_path(model_name: str, variant: str = "baseline") -> Path:
    return PROJECT_ROOT / "artifacts" / "classification" / model_name / f"{variant}.joblib.gz"


def save_artifact(model: Pipeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)