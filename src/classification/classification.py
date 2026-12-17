"""Booking cancellation experiments."""
from __future__ import annotations

import json
from datetime import datetime
import re
import shutil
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
from sklearn.model_selection import RandomizedSearchCV, GroupShuffleSplit, GroupKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from src.config import RANDOM_STATE
from src.data.loader import PROJECT_ROOT, load_h2
from src.data.splitter import DataSplits, save_splits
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
            n_jobs=1,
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
    # Rebuild deterministically so older serialized row splits cannot leak across runs.
    raw = load_h2()
    valid = clean_common(raw, drop_duplicates=False)
    dataset = valid.drop_duplicates().reset_index(drop=True)
    X, y = dataset[features], dataset["IsCanceled"].astype(int)
    groups = signatures(X)
    def holdout(rows):
        splitter = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=RANDOM_STATE)
        a, b = next(splitter.split(rows, groups=groups.iloc[rows]))
        return rows[a], rows[b]
    dev, test = holdout(np.arange(len(X)))
    train, val = holdout(dev)
    parts = dict(train=train, validation=val, test=test)
    splits = DataSplits(*(data.iloc[i] for data in (X, y) for i in parts.values()))
    if force_recreate:
        save_splits(splits, "classification")
        OUT.mkdir(parents=True, exist_ok=True)
        audit = dict(valid_missing={k:int(v) for k,v in valid.isna().sum().items() if v},
                     raw=len(raw), raw_duplicates=int(raw.duplicated().sum()),
                     invalid=len(raw)-len(valid), valid_duplicates=len(valid)-len(dataset),
                     retained=len(dataset), groups=groups.nunique(),
                     conflicting_groups=int((y.groupby(groups).nunique()>1).sum()),
                     rows={k:len(v) for k,v in parts.items()},
                     cancellations={k:int(y.iloc[v].sum()) for k,v in parts.items()},
                     overlap=sum(groups.iloc[v].nunique() for v in parts.values())-groups.nunique())
        assert audit["overlap"] == 0
        (OUT/"audit.json").write_text(json.dumps(audit, indent=2))
    return splits, features


OUT = PROJECT_ROOT / "outputs" / "classification"


def signatures(X):
    return pd.util.hash_pandas_object(X, index=False)


def folds(splits, n=5):
    X = splits.X_train
    cv = GroupKFold(n_splits=n, shuffle=True, random_state=RANDOM_STATE)
    return list(cv.split(X, groups=signatures(X)))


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
        if not re.fullmatch(r"[0-9]{8}_[0-9]{6}", run_id):
            raise ValueError("Expected run ID YYYYMMDD_HHMMSS")
        return model_dir / f"{variant}_{run_id}.joblib.gz"

    return model_dir / f"{variant}.joblib.gz"


def save_artifact(model: Pipeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)

def compute_metrics(y_true, y_pred, y_prob):
    return {
        "accuracy": float(
            accuracy_score(y_true, y_pred)
        ),
        "precision": float(
            precision_score(
                y_true, y_pred, zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                y_true, y_pred, zero_division=0
            )
        ),
        "f1": float(
            f1_score(
                y_true, y_pred, zero_division=0
            )
        ),
        "roc_auc": float(
            roc_auc_score(y_true, y_prob)
        ),
        "average_precision": float(
            average_precision_score(y_true, y_prob)
        ),
        "confusion_matrix": confusion_matrix(
            y_true, y_pred, labels=[0, 1]
        ).tolist(),
    }


def save_metrics(metrics, model_name, variant, mode, run=None):

    path = (
        PROJECT_ROOT
        / "outputs"
        / "classification"
        / model_name
        / f"{variant}_{mode}_metrics.json"
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    if mode == "training":
        shutil.copyfile(path, path.with_name("baseline_train_metrics.json"))
        shutil.copyfile(path, path.with_name("baseline_train_latest_metrics.json"))
    elif mode == "tune":
        shutil.copyfile(path, path.with_name("tuned_tune_latest_metrics.json"))
    if run:
        run_id, directory = run
        target = get_run_metrics_path(directory, model_name, variant, mode)
        shutil.copyfile(path, target)
        if mode in ("training", "tune"):
            shutil.copyfile(get_artifact_path(model_name, variant),
                            get_artifact_path(model_name, variant, run_id))
        print(f"Saved run {run_id}")
    print(f"Saved metrics: {path}")




def train_classification(model="all"):

    splits, features = load_classification_splits()

    results = []
    run = create_run_dir()

    cv = folds(splits)

    for model_name in resolve_model_names(model):

        print(f"\nTraining {model_name}...")

        spec = CLASSIFICATION_MODELS[model_name]

        pipeline = build_pipeline(spec.build())

        start = perf_counter()

        pipeline.fit(
            splits.X_train,
            splits.y_train
        )

        training_time = perf_counter() - start

        cv_scores = cross_val_score(
            pipeline,
            splits.X_train,
            splits.y_train,
            scoring="f1",
            cv=cv,
            n_jobs=1
        )

        predictions = pipeline.predict(
            splits.X_val
        )

        probabilities = pipeline.predict_proba(
            splits.X_val
        )[:, 1]

        metrics = {
            "task": "classification",
            "model": model_name,
            "variant": "baseline",
            "evaluation_set": "validation",
            "training_time_seconds": training_time,
            "cv_f1_mean": float(cv_scores.mean()),
            "cv_f1_std": float(cv_scores.std()),
            "features": features,

            **compute_metrics(
                splits.y_val,
                predictions,
                probabilities
            )
        }

        save_artifact(
            pipeline,
            get_artifact_path(model_name, "baseline")
        )

        save_metrics(
            metrics,
            model_name,
            "baseline",
            "training", run
        )

        print(json.dumps(metrics, indent=2))

        results.append(metrics)

    return results


def run_classification_baseline(model="all"):

    return train_classification(model)


def tune_classification(model="all", cv=5, n_iter=20):

    splits, features = load_classification_splits()

    results = []
    run = create_run_dir()

    cv_strategy = folds(splits, cv)

    for model_name in resolve_model_names(model):

        print(f"\nTuning {model_name}...")

        spec = CLASSIFICATION_MODELS[model_name]

        pipeline = build_pipeline(spec.build())

        search = RandomizedSearchCV(
            estimator=pipeline,
            param_distributions=spec.param_grid,
            n_iter=n_iter,
            scoring="f1",
            cv=cv_strategy,
            n_jobs=4,
            random_state=RANDOM_STATE,
            refit=True,
            error_score="raise",
            verbose=1
        )

        start = perf_counter()

        search.fit(
            splits.X_train,
            splits.y_train
        )

        training_time = perf_counter() - start

        best_pipeline = search.best_estimator_
        OUT.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(search.cv_results_).to_csv(OUT/f"{model_name}_search.csv", index=False)

        predictions = best_pipeline.predict(
            splits.X_val
        )

        probabilities = best_pipeline.predict_proba(
            splits.X_val
        )[:, 1]

        metrics = {
            "task": "classification",
            "model": model_name,
            "variant": "tuned",
            "evaluation_set": "validation",
            "cv_folds": cv,
            "n_iter": n_iter,
            "best_params": search.best_params_,
            "best_cv_f1": float(search.best_score_),
            "cv_f1_std": float(search.cv_results_["std_test_score"][search.best_index_]),
            "training_time_seconds": training_time,
            "features": features,

            **compute_metrics(
                splits.y_val,
                predictions,
                probabilities
            )
        }

        save_artifact(
            best_pipeline,
            get_artifact_path(model_name, "tuned")
        )

        save_metrics(
            metrics,
            model_name,
            "tuned",
            "tune", run
        )

        print(json.dumps(metrics, indent=2))

        results.append(metrics)

    return results


def evaluate_classification(model="all", variant="tuned", source_run_id=None):

    splits, features = load_classification_splits()

    results = []
    run = create_run_dir()

    for model_name in resolve_model_names(model):

        artifact_path = get_artifact_path(
            model_name,
            variant, source_run_id
        )

        if not artifact_path.exists():

            raise FileNotFoundError(
                f"Train {model_name} first: {artifact_path}"
            )

        pipeline = joblib.load(artifact_path)

        predictions = pipeline.predict(
            splits.X_test
        )

        probabilities = pipeline.predict_proba(
            splits.X_test
        )[:, 1]

        metrics = {
            "task": "classification",
            "model": model_name,
            "variant": variant,
            "evaluation_set": "test",
            "features": features,

            **compute_metrics(
                splits.y_test,
                predictions,
                probabilities
            )
        }

        save_metrics(
            metrics,
            model_name,
            variant,
            "evaluation", run
        )

        print(json.dumps(metrics, indent=2))

        results.append(metrics)

    return results


def predict_classification(
    input_data,
    model="logistic_regression",
    variant="tuned", run_id=None
):

    if model not in CLASSIFICATION_MODELS:
        raise ValueError(f"Unknown model: {model}")

    artifact_path = get_artifact_path(
        model,
        variant, run_id
    )

    if not artifact_path.exists():
        raise FileNotFoundError(
            f"Model not found: {artifact_path}"
        )

    features = (
        CLASSIFICATION_NUMERIC
        + CLASSIFICATION_CATEGORICAL
    )

    missing = [
        column
        for column in features
        if column not in input_data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing input columns: {missing}"
        )

    pipeline = joblib.load(artifact_path)

    X = input_data[features].copy()

    for col in CLASSIFICATION_CATEGORICAL:
        X[col] = X[col].astype("string").str.strip().replace({"NULL": pd.NA, "": pd.NA}).astype(object)
        X[col] = X[col].where(X[col].notna(), np.nan)
    for col in CLASSIFICATION_NUMERIC:
        X[col] = pd.to_numeric(X[col], errors="raise")
    if X.empty:
        raise ValueError("Expected at least one booking")
    guests = X[["Adults", "Children", "Babies"]].fillna(0).sum(axis=1)
    nights = X["StaysInWeekendNights"] + X["StaysInWeekNights"]
    if (guests <= 0).any() or (nights <= 0).any() or (X[CLASSIFICATION_NUMERIC] < 0).any().any():
        raise ValueError("Expected positive guest and night totals and nonnegative values")
    predictions = pipeline.predict(X)

    probabilities = pipeline.predict_proba(X)[:, 1]

    return pd.DataFrame({
        "IsCanceled": predictions.astype(int),
        "CancellationProbability": probabilities,
        "Prediction": np.where(
            predictions == 1,
            "Canceled",
            "Not Canceled"
        )
    })


def compare_classification_reducers(model="all", pca_variance=.95, single=False):

    splits, features = load_classification_splits()

    reducers = {
        "original": lambda: None,

        "pca": lambda: PCA(
            n_components=pca_variance,
            random_state=RANDOM_STATE
        ),

        "lda": lambda: LinearDiscriminantAnalysis(
            n_components=1
        )
    }

    cv = folds(splits)

    results = []

    for model_name in resolve_model_names(model):

        for reducer_name, factory in reducers.items():

            print(f"Running {model_name} - {reducer_name}")

            spec = CLASSIFICATION_MODELS[model_name]

            pipeline = build_pipeline(
                spec.build(),
                factory()
            )

            start = perf_counter()
            scores = cross_val_score(
                pipeline,
                splits.X_train,
                splits.y_train,
                cv=cv,
                scoring="f1",
                n_jobs=1
            )

            pipeline.fit(
                splits.X_train,
                splits.y_train
            )

            predictions = pipeline.predict(
                splits.X_val
            )

            probabilities = pipeline.predict_proba(
                splits.X_val
            )[:, 1]

            metrics = {
                "model": model_name,
                "representation": reducer_name,
                "cv_and_fit_seconds": perf_counter()-start,
                "components": pipeline[:-1].transform(splits.X_val.iloc[:1]).shape[1],
                "cv_f1_mean": float(scores.mean()),
                "cv_f1_std": float(scores.std()),

                **compute_metrics(
                    splits.y_val,
                    predictions,
                    probabilities
                )
            }

            if reducer_name == "pca":

                pca = pipeline.named_steps["reducer"]

                metrics["components"] = int(
                    pca.n_components_
                )

                metrics["explained_variance"] = float(
                    pca.explained_variance_ratio_.sum()
                )

            if not single:
                save_artifact(pipeline, get_artifact_path(model_name, reducer_name))

            results.append(metrics)

    if single:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT/"pca_lda_comparison.json").write_text(json.dumps(results, indent=2))
        print(pd.DataFrame(results))
        return results

    path = (
        PROJECT_ROOT
        / "outputs"
        / "classification"
        / "dimensionality_comparison.csv"
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    pd.DataFrame(results).to_csv(
        path,
        index=False
    )

    (OUT / "pca_lda_comparison.json").write_text(pd.DataFrame(results).to_json(orient="records", indent=2))
    print(pd.DataFrame(results))

    return results
