"""Build the dashboard snapshot from saved outputs and trained artifacts.

The dashboard is intentionally read-only with respect to experiments: it
collects metrics, tables and plots that already exist under ``outputs/`` so the
GUI never trains or refits a model while rendering.  Both the offline view
(``gui/results.js``) and the loopback server (``/api/dashboard``) use the same
dictionary shape.
"""

from __future__ import annotations

import ast
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.data.loader import PROJECT_ROOT
from src.features.features import (
    CLASSIFICATION_CATEGORICAL,
    CLASSIFICATION_NUMERIC,
    REGRESSION_CATEGORICAL,
    REGRESSION_NUMERIC,
)

OUTPUTS = PROJECT_ROOT / "outputs"
GUI = PROJECT_ROOT / "gui"

REGRESSION_MODELS = ["linear_regression", "hist_gradient_boosting", "random_forest"]
CLASSIFICATION_MODELS = ["logistic_regression", "decision_tree", "xgboost"]
CLUSTERING_ALGORITHMS = ["kmeans", "agglomerative", "gmm"]


def _read_json(path: Path, default: Any = None) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _read_csv(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    try:
        frame = pd.read_csv(path)
    except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError):
        return []
    if frame.empty:
        return []
    # to_json gives us native Python types and turns NaN into null, which keeps
    # the payload directly serializable by json.dumps and browser JSON.parse.
    return json.loads(frame.to_json(orient="records"))


def _indexed_csv(path: Path) -> list[dict[str, Any]]:
    rows = _read_csv(path)
    result: list[dict[str, Any]] = []
    for row in rows:
        label = row.pop("Unnamed: 0", row.pop("", None))
        result.append({"name": label, **row})
    return result


def _parse_matrix(value: Any) -> Any:
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


def _parse_params(value: Any) -> Any:
    """Parse ``best_params`` strings written by pandas CSV export."""
    if isinstance(value, dict) or value is None:
        return value
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return value
    return parsed if isinstance(parsed, dict) else value


def _artifact_exists(relative_path: str | None) -> bool:
    if not relative_path:
        return False
    return (PROJECT_ROOT / relative_path).is_file()


def _sample_booking() -> dict[str, Any]:
    rows = _read_csv(PROJECT_ROOT / "sample_booking.csv")
    return rows[0] if rows else {}


def _dataset_snapshot() -> dict[str, Any]:
    return {
        "summary": _read_json(OUTPUTS / "eda_summary.json", {}),
        "missing": _indexed_csv(OUTPUTS / "eda_missing_values.csv"),
        "cardinality": _indexed_csv(OUTPUTS / "eda_cardinality.csv"),
        "numeric_summary": _indexed_csv(OUTPUTS / "eda_numeric_summary.csv"),
        "plots": {
            "overview": "outputs/eda_overview.png"
            if (OUTPUTS / "eda_overview.png").is_file()
            else None,
        },
    }


def _regression_snapshot() -> dict[str, Any]:
    validation: list[dict[str, Any]] = []
    test: list[dict[str, Any]] = []

    for model in REGRESSION_MODELS:
        for variant, mode in (("baseline", "training"), ("tuned", "tune")):
            data = _read_json(
                OUTPUTS / "regression" / model / f"{variant}_{mode}_metrics.json"
            )
            if not data:
                continue
            row = dict(data)
            row["model"] = data.get("model", model)
            row["variant"] = data.get("variant", variant)
            row["evaluation_set"] = "validation"
            if data.get("best_cv_neg_mse") is not None:
                try:
                    row["cv_rmse"] = math.sqrt(-float(data["best_cv_neg_mse"]))
                except (TypeError, ValueError):
                    row["cv_rmse"] = None
            row["artifact_exists"] = _artifact_exists(data.get("artifact_path"))
            validation.append(row)

        for variant in ("baseline", "tuned"):
            data = _read_json(
                OUTPUTS / "regression" / model / f"{variant}_evaluate_metrics.json"
            )
            if not data:
                continue
            row = dict(data)
            row["model"] = data.get("model", model)
            row["variant"] = data.get("variant", variant)
            row["evaluation_set"] = "test"
            row["artifact_exists"] = _artifact_exists(data.get("artifact_path"))
            test.append(row)

    selected = _read_json(OUTPUTS / "regression" / "selected_model.json")
    leader = None
    selection_status = "not_finalized"
    criterion = "Lowest validation RMSE (derived for display; no saved selection file)"
    if isinstance(selected, dict) and selected.get("model") and selected.get("variant"):
        leader = next(
            (
                row
                for row in validation
                if row["model"] == selected["model"] and row["variant"] == selected["variant"]
            ),
            None,
        )
        selection_status = "finalized"
        criterion = selected.get("criterion", "Saved in outputs/regression/selected_model.json")
    if leader is None and validation:
        # Display-only leader; the project still needs an explicit regression
        # selection file before the locked test set is scored.
        ranked = sorted(
            validation,
            key=lambda row: (
                row.get("RMSE") if row.get("RMSE") is not None else float("inf"),
                -(row.get("R2") if row.get("R2") is not None else float("-inf")),
            ),
        )
        leader = ranked[0]

    return {
        "validation": validation,
        "test": test,
        "leader": leader,
        "selection_status": selection_status,
        "selection_criterion": criterion,
        "selected": selected if isinstance(selected, dict) else None,
        "plots": {},
    }


def _classification_runs_snapshot() -> list[dict[str, Any]]:
    """Fallback validation table from raw run metrics when compare has not run."""
    runs = OUTPUTS / "classification" / "runs"
    rows: list[dict[str, Any]] = []
    for model in CLASSIFICATION_MODELS:
        for variant, mode in (("baseline", "training"), ("tuned", "tune")):
            candidates: list[Path] = []
            if runs.is_dir():
                candidates.extend(
                    sorted(runs.glob(f"*/{model}/{variant}_{mode}_metrics.json"), reverse=True)
                )
            candidates.append(
                OUTPUTS / "classification" / model / f"{variant}_{mode}_metrics.json"
            )
            for path in candidates:
                data = _read_json(path)
                if not isinstance(data, dict) or "f1" not in data or "roc_auc" not in data:
                    continue
                if data.get("evaluation_set", "validation") != "validation":
                    continue
                row = dict(data)
                row.setdefault("cv_f1_mean", data.get("best_cv_f1"))
                row["evaluation_set"] = "validation"
                rows.append(row)
                break
    return rows


def _classification_snapshot() -> dict[str, Any]:
    validation = _read_csv(OUTPUTS / "classification" / "model_comparison.csv")
    if not validation:
        validation = _classification_runs_snapshot()
    test = _read_csv(OUTPUTS / "classification" / "final_test_comparison.csv")
    pca_lda = _read_csv(
        OUTPUTS / "classification" / "dimensionality_comparison.csv"
    )
    if not pca_lda:
        pca_lda = _read_json(OUTPUTS / "classification" / "pca_lda_comparison.json", [])
        if not isinstance(pca_lda, list):
            pca_lda = []
    selected = _read_json(OUTPUTS / "classification" / "selected_model.json")
    audit = _read_json(OUTPUTS / "classification" / "audit.json", {})

    for row in validation:
        if "confusion_matrix" in row:
            row["confusion_matrix"] = _parse_matrix(row["confusion_matrix"])
        if "best_params" in row:
            row["best_params"] = _parse_params(row["best_params"])
        if row.get("model") and row.get("variant"):
            row["artifact_exists"] = _artifact_exists(
                f"artifacts/classification/{row['model']}/{row['variant']}.joblib.gz"
            )
    for row in test:
        if "confusion_matrix" in row:
            row["confusion_matrix"] = _parse_matrix(row["confusion_matrix"])
        if row.get("model") and row.get("variant"):
            row["artifact_exists"] = _artifact_exists(
                f"artifacts/classification/{row['model']}/{row['variant']}.joblib.gz"
            )
    for row in pca_lda:
        if "confusion_matrix" in row:
            row["confusion_matrix"] = _parse_matrix(row["confusion_matrix"])
        if row.get("model") and row.get("representation"):
            row["artifact_exists"] = _artifact_exists(
                f"artifacts/classification/{row['model']}/{row['representation']}.joblib.gz"
            )

    selected_test = None
    if isinstance(selected, dict):
        selected_test = next(
            (
                row
                for row in test
                if row.get("model") == selected.get("model")
                and row.get("variant") == selected.get("variant")
            ),
            None,
        )
    if not test:
        for model in CLASSIFICATION_MODELS:
            for variant in ("baseline", "tuned"):
                data = _read_json(
                    OUTPUTS / "classification" / model / f"{variant}_evaluation_metrics.json"
                )
                if isinstance(data, dict):
                    test.append(data)
    if selected_test is None and isinstance(selected, dict):
        model, variant = selected.get("model"), selected.get("variant")
        if model and variant:
            data = _read_json(
                OUTPUTS / "classification" / model / f"{variant}_evaluation_metrics.json"
            )
            if data:
                selected_test = dict(data)
                if "confusion_matrix" in selected_test:
                    selected_test["confusion_matrix"] = _parse_matrix(
                        selected_test["confusion_matrix"]
                    )
                selected_test["artifact_exists"] = _artifact_exists(
                    f"artifacts/classification/{model}/{variant}.joblib.gz"
                )
    if not test and isinstance(selected_test, dict):
        test = [selected_test]

    plots = {}
    for name in (
        "confusion_matrix",
        "roc_curve",
        "precision_recall_curve",
        "model_comparison",
        "pca_lda_comparison",
    ):
        path = OUTPUTS / "classification" / f"{name}.png"
        if path.is_file():
            plots[name] = f"outputs/classification/{name}.png"

    return {
        "validation": validation,
        "test": test,
        "selected": selected if isinstance(selected, dict) else None,
        "selected_test": selected_test,
        "pca_lda": pca_lda,
        "audit": audit,
        "plots": plots,
    }


def _clustering_snapshot() -> dict[str, Any]:
    comparison = _read_json(OUTPUTS / "clustering" / "comparison.json", [])
    if not isinstance(comparison, list):
        comparison = []

    profiles: dict[str, list[dict[str, Any]]] = {}
    search_top: dict[str, list[dict[str, Any]]] = {}
    plots: dict[str, dict[str, str]] = {}

    for algorithm in CLUSTERING_ALGORITHMS:
        for variant in ("baseline", "tuned"):
            profile_path = (
                OUTPUTS / "clustering" / algorithm / f"{variant}_profiles.csv"
            )
            if profile_path.is_file():
                profiles[f"{algorithm}/{variant}"] = _read_csv(profile_path)

        search_path = OUTPUTS / "clustering" / algorithm / "search_results.csv"
        search_rows = _read_csv(search_path)
        if search_rows:
            search_top[algorithm] = search_rows[:5]

        algorithm_plots: dict[str, str] = {}
        for name in (
            "selection",
            "baseline_pca",
            "tuned_pca",
            "dendrogram",
        ):
            path = OUTPUTS / "clustering" / algorithm / f"{name}.png"
            if path.is_file():
                algorithm_plots[name] = (
                    f"outputs/clustering/{algorithm}/{name}.png"
                )
        if algorithm_plots:
            plots[algorithm] = algorithm_plots

    tuned = [row for row in comparison if row.get("variant") == "tuned"]
    leader = None
    if tuned:
        leader = max(
            tuned,
            key=lambda row: (
                row.get("silhouette") if row.get("silhouette") is not None else float("-inf")
            ),
        )

    return {
        "comparison": comparison,
        "leader": leader,
        "selection_criterion": "Highest tuned Silhouette (tie-break: lower Davies-Bouldin)",
        "profiles": profiles,
        "search_top": search_top,
        "plots": plots,
    }


def build_snapshot() -> dict[str, Any]:
    """Return the complete JSON-serializable dashboard payload."""
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dataset": _dataset_snapshot(),
        "sample_booking": _sample_booking(),
        "field_sets": {
            "regression_numeric": REGRESSION_NUMERIC,
            "regression_categorical": REGRESSION_CATEGORICAL,
            "classification_numeric": CLASSIFICATION_NUMERIC,
            "classification_categorical": CLASSIFICATION_CATEGORICAL,
        },
        "regression": _regression_snapshot(),
        "classification": _classification_snapshot(),
        "clustering": _clustering_snapshot(),
    }


def write_snapshot(target: Path | None = None) -> dict[str, Any]:
    """Write ``gui/results.js`` for the offline dashboard view.

    ``window.report`` is kept as a small backward-compatible alias for the
    classification summary so older snippets or bookmarks do not break.
    """
    payload = build_snapshot()
    path = target or GUI / "results.js"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["window.dashboardData = " + json.dumps(payload, indent=2) + ";\n"]

    classification = payload["classification"]
    selected = classification.get("selected")
    selected_test = classification.get("selected_test")
    if selected and selected_test:
        winner = {
            "model": selected_test.get("model", selected.get("model")),
            "variant": selected_test.get("variant", selected.get("variant")),
            "evaluation_set": selected_test.get("evaluation_set", "test"),
            **{
                key: selected_test.get(key)
                for key in (
                    "accuracy",
                    "precision",
                    "recall",
                    "f1",
                    "roc_auc",
                    "average_precision",
                    "confusion_matrix",
                )
            },
        }
        legacy = {
            "winner": winner,
            "rows": payload["classification"]["audit"].get("rows", {}).get("test"),
            "validation": [
                {
                    "model": row.get("model"),
                    "variant": row.get("variant"),
                    "f1": row.get("f1"),
                }
                for row in classification["validation"]
            ],
        }
        lines.append("window.report = " + json.dumps(legacy) + ";\n")

    path.write_text("".join(lines), encoding="utf-8", newline="\n")
    return payload


if __name__ == "__main__":
    output = write_snapshot()
    print(f"Saved {GUI / 'results.js'} ({len(output)} dashboard sections)")
