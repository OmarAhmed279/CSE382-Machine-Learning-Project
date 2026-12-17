"""Compare on validation and freeze the deployment choice before scoring test."""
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


def selected():
    path = OUT / "selected_model.json"
    if not path.exists():
        raise FileNotFoundError("Run train, tune and compare first.")
    return json.loads(path.read_text())


def save_plot(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def summarize(final=False):
    rows = []
    for name in available_models():
        for variant, mode in (("baseline", "training"), ("tuned", "tune")):
            data = json.loads((OUT/name/f"{variant}_{mode}_metrics.json").read_text())
            data["cv_f1_mean"] = data.get("best_cv_f1", data.get("cv_f1_mean"))
            rows.append({k:v for k,v in data.items() if k not in ("features","task","best_cv_f1")})
    table = pd.DataFrame(rows)
    best = table.sort_values(["f1","roc_auc"], ascending=False).iloc[0]
    choice = dict(model=best.model, variant=best.variant, validation_f1=best.f1,
                  criterion="Maximum validation F1, then ROC AUC, across baseline and tuned models")
    if final:
        if selected() != choice:
            raise ValueError("Validation results changed. Run compare first.")
        return score_test(table, choice)
    table.to_csv(OUT/"model_comparison.csv", index=False)
    (OUT/"selected_model.json").write_text(json.dumps(choice, indent=2))
    print(table[["model","variant","cv_f1_mean","f1","roc_auc"]].to_string(index=False))
    print(json.dumps(choice))
    for df, column, path in [(table,"variant","model_comparison"),
                             (pd.read_csv(OUT/"dimensionality_comparison.csv"),
                              "representation","pca_lda_comparison")]:
        ax = df.pivot(index="model", columns=column, values="f1").plot.bar(
            rot=0, figsize=(9,4), ylim=(0,1), ylabel="Validation F1", xlabel="",
            color=["#234866","#119484","#e69745"])
        for bars in ax.containers:
            ax.bar_label(bars, fmt="%.3f", padding=2)
        save_plot(ax.figure, path)
    return choice


def score_test(table, choice):
    splits, _ = load_classification_splits()
    y = splits.y_test
    fig, axes = plt.subplots(3,2,figsize=(9,11))
    roc, ra = plt.subplots(figsize=(8,6))
    pr, pa = plt.subplots(figsize=(8,6))
    results = []
    for i, row in table.iterrows():
        name, variant = row.model, row.variant
        model = joblib.load(get_artifact_path(name,variant))
        prob = model.predict_proba(splits.X_test)[:,1]
        pred = model.predict(splits.X_test)
        result = dict(model=name, variant=variant, evaluation_set="test",
                      **compute_metrics(y,pred,prob))
        save_metrics(result,name,variant,"evaluation")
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
    ra.plot([0,1],[0,1],":",color="grey")
    pa.axhline(y.mean(),ls=":",color="grey")
    ra.set_title("Cancellation detection on the held-out test set")
    pa.set_title("Precision and recall on the held-out test set")
    for picture, path in [(fig,"confusion_matrix"),(roc,"roc_curve"),(pr,"precision_recall_curve")]:
        save_plot(picture,path)
    pd.DataFrame(results).to_csv(OUT/"final_test_comparison.csv",index=False)
    payload = dict(winner=winner, rows=len(y), validation=table[["model","variant","f1"]].to_dict("records"))
    (PROJECT_ROOT/"gui"/"results.js").write_text("window.report = "+json.dumps(payload)+";\n")
    print(json.dumps(winner, indent=2))
    return winner
