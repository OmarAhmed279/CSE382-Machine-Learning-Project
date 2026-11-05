"""Milestone 1 cancellation classification baseline."""

from __future__ import annotations

import json
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline

from src.data.loader import PROJECT_ROOT, load_h2
from src.data.splitter import split_supervised
from src.features.features import CLASSIFICATION_CATEGORICAL, CLASSIFICATION_NUMERIC
from src.preprocessing.preprocessor import build_supervised_preprocessor, clean_common


def run_classification_baseline(output_dir: str | Path | None = None) -> dict:
    output_path = Path(output_dir) if output_dir else PROJECT_ROOT / "outputs"
    output_path.mkdir(parents=True, exist_ok=True)

    dataset = clean_common(load_h2())
    features = CLASSIFICATION_NUMERIC + CLASSIFICATION_CATEGORICAL
    X, y = dataset[features], dataset["IsCanceled"].astype(int)
    X_train, X_val, X_test, y_train, y_val, y_test = split_supervised(
        X, y, stratify=True
    )

    pipeline = Pipeline(
        [
            (
                "preprocessor",
                build_supervised_preprocessor(CLASSIFICATION_NUMERIC, CLASSIFICATION_CATEGORICAL),
            ),
            ("model", LogisticRegression(max_iter=1_000, random_state=42)),
        ]
    )
    pipeline.fit(X_train, y_train)
    prediction = pipeline.predict(X_val)
    probability = pipeline.predict_proba(X_val)[:, 1]
    matrix = confusion_matrix(y_val, prediction)

    metrics = {
        "task": "classification",
        "model": "LogisticRegression baseline",
        "prediction_point": "booking creation",
        "selection_partition": "validation",
        "random_state": 42,
        "rows_after_cleaning": int(len(dataset)),
        "split_rows": {
            "train": int(len(X_train)),
            "validation": int(len(X_val)),
            "final_test_locked": int(len(X_test)),
        },
        "accuracy": float(accuracy_score(y_val, prediction)),
        "precision": float(precision_score(y_val, prediction, zero_division=0)),
        "recall": float(recall_score(y_val, prediction, zero_division=0)),
        "F1": float(f1_score(y_val, prediction, zero_division=0)),
        "ROC_AUC": float(roc_auc_score(y_val, probability)),
        "confusion_matrix": matrix.tolist(),
        "features": features,
        "final_test_evaluated": False,
    }
    result_file = output_path / "classification_baseline_metrics.json"
    result_file.write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(metrics, indent=2))
    print(f"Saved {result_file}")
    return metrics


if __name__ == "__main__":
    run_classification_baseline()
