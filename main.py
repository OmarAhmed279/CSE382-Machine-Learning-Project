"""Command-line entry point for the CSE382 City Hotel ML project."""

from __future__ import annotations

import argparse
import json
import webbrowser
from pathlib import Path

import pandas as pd

from src.classification.classification import (
    load_classification_splits,
    run_classification_baseline,
)
from src.clustering.clustering import run_clustering
from src.eda.analysis import run_eda
from src.regression.regression import (
    evaluate_regression,
    load_regression_splits,
    predict_regression,
    train_regression,
    tune_regression,
)

PROJECT_ROOT = Path(__file__).resolve().parent


def launch_gui() -> None:
    gui_path = PROJECT_ROOT / "gui" / "index.html"
    if not gui_path.exists():
        raise FileNotFoundError(f"GUI was not found at {gui_path}")
    print(f"Opening dashboard: {gui_path}")
    if not webbrowser.open_new_tab(gui_path.as_uri()):
        print("The browser did not open automatically. Open gui/index.html manually.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CSE382 City Hotel ML project")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("analyze", help="Generate dataset audit tables and EDA plots")

    train = sub.add_parser("train", help="Train a supervised baseline")
    train.add_argument("--task", choices=("regression", "classification"), required=True)
    train.add_argument("--model", default="all", help="Model name or 'all'")

    tune = sub.add_parser("tune", help="Tune a supervised model with CV")
    tune.add_argument("--task", choices=("regression",), required=True)
    tune.add_argument("--model", default="all", help="Model name or 'all'")
    tune.add_argument("--cv", type=int, default=5, help="Cross-validation folds")
    tune.add_argument("--n-iter", type=int, default=20, help="RandomizedSearchCV iterations")

    evaluate = sub.add_parser("evaluate", help="Evaluate a saved model on the locked test set")
    evaluate.add_argument("--task", choices=("regression",), required=True)
    evaluate.add_argument("--model", default="all", help="Model name or 'all'")
    evaluate.add_argument("--variant", choices=("baseline", "tuned"), default="tuned")

    cluster = sub.add_parser("cluster", help="Train and tune clustering algorithms")
    cluster.add_argument(
        "--algorithm",
        default="all",
        choices=("all", "kmeans", "agglomerative", "gmm"),
    )

    prepare = sub.add_parser("prepare", help="Build and save supervised splits")
    prepare.add_argument("--task", choices=("regression", "classification"), required=True)

    predict = sub.add_parser("predict", help="Predict ADR from a CSV file")
    predict.add_argument("--task", choices=("regression",), required=True)
    predict.add_argument("--model", default="linear_regression")
    predict.add_argument("--variant", choices=("baseline", "tuned"), default="tuned")
    predict.add_argument("--input", required=True, help="CSV with the H2 feature columns")

    sub.add_parser("gui", help="Open the visual dashboard")
    sub.add_parser("all", help="Run every baseline task, then open the dashboard")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "analyze":
        run_eda()
    elif args.command == "train" and args.task == "regression":
        train_regression(args.model)
    elif args.command == "train" and args.task == "classification":
        run_classification_baseline()
    elif args.command == "tune" and args.task == "regression":
        tune_regression(args.model, cv=args.cv, n_iter=args.n_iter)
    elif args.command == "evaluate" and args.task == "regression":
        evaluate_regression(args.model, variant=args.variant)
    elif args.command == "cluster":
        run_clustering(args.algorithm)
    elif args.command == "prepare" and args.task == "regression":
        load_regression_splits()
        print("Saved regression splits.")
    elif args.command == "prepare" and args.task == "classification":
        load_classification_splits()
        print("Saved classification splits.")
    elif args.command == "predict" and args.task == "regression":
        input_data = pd.read_csv(args.input)
        predictions = predict_regression(input_data, args.model, args.variant)
        print(json.dumps({"predictions": predictions.tolist()}, indent=2))
    elif args.command == "gui":
        launch_gui()
    elif args.command == "all":
        run_eda()
        train_regression("all")
        run_classification_baseline()
        run_clustering("all")
        launch_gui()


if __name__ == "__main__":
    main()
