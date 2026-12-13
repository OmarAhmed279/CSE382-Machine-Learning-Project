"""Reproducible train/validation/final-test splitting."""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from sklearn.model_selection import train_test_split

from data.loader import PROJECT_ROOT

@dataclass(frozen=True)
class DataSplits:
    X_train: pd.DataFrame
    X_val: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_val: pd.Series
    y_test: pd.Series

def get_split_dir(task: str) -> Path:
    return PROJECT_ROOT / "data" / "processed" / "splits" / task

def save_splits(splits: DataSplits, task: str) -> Path:
    split_dir = get_split_dir(task)
    split_dir.mkdir(parents=True, exist_ok=True)

    splits.X_train.to_parquet(split_dir / "X_train.parquet")
    splits.X_val.to_parquet(split_dir / "X_val.parquet")
    splits.X_test.to_parquet(split_dir / "X_test.parquet")

    splits.y_train.to_frame(name="target").to_parquet(split_dir / "y_train.parquet")
    splits.y_val.to_frame(name="target").to_parquet(split_dir / "y_val.parquet")
    splits.y_test.to_frame(name="target").to_parquet(split_dir / "y_test.parquet")

    return split_dir

def load_splits(task: str) -> DataSplits:
    split_dir = get_split_dir(task)
    if not (split_dir / "X_train.parquet").exists():
        raise FileNotFoundError(
            f"Saved splits not found for task '{task}' at {split_dir}. "
            f"Run `python main.py prepare --task {task}` first."
        )

    return DataSplits(
        X_train=pd.read_parquet(split_dir / "X_train.parquet"),
        X_val=pd.read_parquet(split_dir / "X_val.parquet"),
        X_test=pd.read_parquet(split_dir / "X_test.parquet"),
        y_train=pd.read_parquet(split_dir / "y_train.parquet")["target"],
        y_val=pd.read_parquet(split_dir / "y_val.parquet")["target"],
        y_test=pd.read_parquet(split_dir / "y_test.parquet")["target"],
    )

def split_supervised(X, y, *, stratify: bool, random_state: int = 42) -> DataSplits:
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

    dataSplit = DataSplits(
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    )

    return dataSplit