"""Reproducible train/validation/final-test splitting."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import RANDOM_STATE
from src.data.loader import PROJECT_ROOT


@dataclass(frozen=True)
class DataSplits:
    X_train: pd.DataFrame
    X_val: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_val: pd.Series
    y_test: pd.Series


def get_split_path(task: str) -> Path:
    return PROJECT_ROOT / "data" / "processed" / "splits" / f"{task}_splits.joblib.gz"


def save_splits(splits: DataSplits, task: str) -> Path:
    split_path = get_split_path(task)
    split_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(splits, split_path)
    return split_path


def load_splits(task: str) -> DataSplits:
    split_path = get_split_path(task)
    if not split_path.exists():
        raise FileNotFoundError(
            f"Saved splits not found for task '{task}' at {split_path}. "
            f"Run `python main.py prepare --task {task}` first."
        )
    return joblib.load(split_path)


def split_supervised(X, y, *, stratify: bool, random_state: int = RANDOM_STATE) -> DataSplits:
    stratify_values = y if stratify else None
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=random_state,
        stratify=stratify_values,
    )
    inner_stratify = y_train_val if stratify else None
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val,
        y_train_val,
        test_size=0.20,
        random_state=random_state,
        stratify=inner_stratify,
    )

    return DataSplits(X_train, X_val, X_test, y_train, y_val, y_test)
