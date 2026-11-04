"""Milestone 1 command-line entry point."""

from __future__ import annotations

import argparse
import webbrowser
from pathlib import Path

from src.classification.classification import run_classification_baseline
from src.clustering.clustering import run_clustering_baseline
from src.eda.analysis import run_eda
from src.regression.regression import run_regression_baseline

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

    train = sub.add_parser("train", help="Train a supervised Milestone 1 baseline")
    train.add_argument("--task", choices=("regression", "classification"), required=True)

    sub.add_parser("cluster", help="Run the Milestone 1 K-Means baseline")
    sub.add_parser("gui", help="Open the visual dashboard")
    sub.add_parser("all", help="Run every M1 task, then open the dashboard")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "analyze":
        run_eda()
    elif args.command == "train" and args.task == "regression":
        run_regression_baseline()
    elif args.command == "train" and args.task == "classification":
        run_classification_baseline()
    elif args.command == "cluster":
        run_clustering_baseline()
    elif args.command == "gui":
        launch_gui()
    elif args.command == "all":
        run_eda()
        run_regression_baseline()
        run_classification_baseline()
        run_clustering_baseline()
        launch_gui()


if __name__ == "__main__":
    main()
