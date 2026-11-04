"""Milestone 1 command-line entry point."""

from __future__ import annotations

import argparse

from src.classification.classification import run_classification_baseline
from src.clustering.clustering import run_clustering_baseline
from src.eda.analysis import run_eda
from src.regression.regression import run_regression_baseline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CSE382 City Hotel ML project")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("analyze", help="Generate dataset audit tables and EDA plots")

    train = sub.add_parser("train", help="Train a supervised Milestone 1 baseline")
    train.add_argument("--task", choices=("regression", "classification"), required=True)

    sub.add_parser("cluster", help="Run the Milestone 1 K-Means baseline")
    sub.add_parser("all", help="Run EDA and all three Milestone 1 baselines")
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
    elif args.command == "all":
        run_eda()
        run_regression_baseline()
        run_classification_baseline()
        run_clustering_baseline()


if __name__ == "__main__":
    main()
