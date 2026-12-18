"""Compare on validation and freeze the deployment choice before scoring test."""
from __future__ import annotations

import json

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, PrecisionRecallDisplay, RocCurveDisplay

from src.classification.classification import (
    OUT, PROJECT_ROOT, available_models, load_classification_splits,
    get_artifact_path, compute_metrics, save_metrics,
)
from src.dashboard_data import write_snapshot


def selected():
    path = OUT / "selected_model.json"
    if not path.exists():
        raise FileNotFoundError("Run train, tune and compare first.")
    return json.loads(path.read_text(encoding="utf-8"))


def latest_metrics(model: str, variant: str, mode: str | None = None) -> dict:
    """Return the newest validation metrics for a model/variant.

    Raw runs live under ``outputs/classification/runs/<run_id>/<model>/``.
    Legacy per-model files are accepted as a fallback, and old schema files
    without the current metric names are ignored.
    """
    mode = mode or ("training" if variant == "baseline" else "tune")
    candidates: list = []
    runs = OUT / "runs"
    if runs.is_dir():
        candidates.extend(sorted(runs.glob(f"*/{model}/{variant}_{mode}_metrics.json"), reverse=True))
    candidates.append(OUT / model / f"{variant}_{mode}_metrics.json")
    for path in candidates:
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        if "f1" not in data or "roc_auc" not in data:
            continue
        if data.get("model") != model or data.get("variant") != variant:
            continue
        if data.get("evaluation_set", "validation") != "validation":
            continue
        return data
    raise FileNotFoundError(
        f"No validation metrics found for {model}/{variant}. Run `python main.py train` or `tune` first."
    )


def pca_lda_table() -> pd.DataFrame:
    csv_path = OUT / "dimensionality_comparison.csv"
    if csv_path.is_file():
        return pd.read_csv(csv_path)
    json_path = OUT / "pca_lda_comparison.json"
    if json_path.is_file():
        return pd.DataFrame(json.loads(json_path.read_text(encoding="utf-8")))
    raise FileNotFoundError("Run `python main.py reduce --task classification` first.")


def save_plot(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def summarize(final=False):
    rows = []
    for name in available_models():
        for variant in ("baseline", "tuned"):
            data = dict(latest_metrics(name, variant))
            data["cv_f1_mean"] = data.get("best_cv_f1", data.get("cv_f1_mean"))
            rows.append({k: v for k, v in data.items() if k not in ("features", "task", "best_cv_f1")})
    table = pd.DataFrame(rows)
    best = table.sort_values(["f1", "roc_auc"], ascending=False).iloc[0]
    choice = dict(model=best.model, variant=best.variant, validation_f1=best.f1,
                  criterion="Maximum validation F1, then ROC AUC, across baseline and tuned models")
    if final:
        if selected() != choice:
            raise ValueError("Validation results changed. Run compare first.")
        return score_test(table, choice)
    OUT.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT/"model_comparison.csv", index=False)
    (OUT/"selected_model.json").write_text(json.dumps(choice, indent=2), encoding="utf-8")
    print(table[["model","variant","cv_f1_mean","f1","roc_auc"]].to_string(index=False))
    print(json.dumps(choice))
    pca_table = pca_lda_table()
    for df, column, path in [(table,"variant","model_comparison"),
                             (pca_table,"representation","pca_lda_comparison")]:
        ax = df.pivot(index="model", columns=column, values="f1").plot.bar(
            rot=0, figsize=(9,4), ylim=(0,1), ylabel="Validation F1", xlabel="",
            color=["#234866","#119484","#e69745"])
        for bars in ax.containers:
            ax.bar_label(bars, fmt="%.3f", padding=2)
        save_plot(ax.figure, path)
    write_snapshot()
    return choice


def score_test(table, choice):
    splits, _ = load_classification_splits()
    y = splits.y_test
    fig, axes = plt.subplots(3,2,figsize=(9,11))
    roc, ra = plt.subplots(figsize=(8,6))
    pr, pa = plt.subplots(figsize=(8,6))
    results = []
    winner = None
    for i, row in table.iterrows():
        name, variant = row.model, row.variant
        artifact = None
        artifact_path = row.get("artifact_path")
        if isinstance(artifact_path, str) and artifact_path:
            candidate = PROJECT_ROOT / artifact_path
            if candidate.is_file():
                artifact = candidate
        if artifact is None:
            artifact = get_artifact_path(name, variant)
        if not artifact.is_file():
            raise FileNotFoundError(
                f"Saved artifact not found for {name}/{variant}: {artifact}. "
                "Run `python main.py train` and `tune` first."
            )
        model = joblib.load(artifact)
        prob = model.predict_proba(splits.X_test)[:,1]
        pred = model.predict(splits.X_test)
        result = dict(model=name, variant=variant, evaluation_set="test",
                      artifact_path=artifact.relative_to(PROJECT_ROOT).as_posix(),
                      **compute_metrics(y,pred,prob))
        save_metrics(result, OUT / name / f"{variant}_evaluation_metrics.json")
        results.append(result)
        label = name.replace("_"," ").title()+" / "+variant
        ax = axes.flat[i]
        ConfusionMatrixDisplay.from_predictions(y,pred,display_labels=["Kept","Canceled"],
            cmap="Blues",colorbar=False,ax=ax,values_format="d")
        ax.set_title(label)
        style = dict(name=label,curve_kwargs={"linestyle": "-" if variant=="tuned" else "--"})
        RocCurveDisplay.from_predictions(y,prob,ax=ra,**style)
        PrecisionRecallDisplay.from_predictions(y,prob,ax=pa,name=label,**style["curve_kwargs"])
        if (name,variant)==(choice["model"],choice["variant"]):
            winner = result
    if winner is None:
        raise RuntimeError(f"Selected model {choice['model']}/{choice['variant']} was not evaluated on test.")
    ra.plot([0,1],[0,1],":",color="grey")
    pa.axhline(y.mean(),ls=":",color="grey")
    ra.set_title("Cancellation detection on the held-out test set")
    pa.set_title("Precision and recall on the held-out test set")
    for picture, path in [(fig,"confusion_matrix"),(roc,"roc_curve"),(pr,"precision_recall_curve")]:
        save_plot(picture,path)
    pd.DataFrame(results).to_csv(OUT/"final_test_comparison.csv",index=False)
    write_snapshot()
    print(json.dumps(winner, indent=2))
    return winner
