"""Leakage-safe data split for the cancellation baseline."""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.Features.Features import LEAKY_AND_NOISE_COLS, TARGET_COL


def run_preprocessing(file_path):
    print("Loading data...")
    df = pd.read_csv(file_path, na_values=["NULL", " NULL", "NULL "])
    df = df.drop(columns=[col for col in LEAKY_AND_NOISE_COLS if col in df.columns])
    for column in df.select_dtypes(include=["object", "string"]).columns:
        values = df[column].astype("string").str.strip()
        df[column] = values.astype(object).where(values.notna(), np.nan)

    # Fixed clipping prevents one extreme ADR value from dominating scaling.
    df["ADR"] = df["ADR"].clip(lower=0, upper=1000)
    X = df.drop(columns=[TARGET_COL])
    y = df[TARGET_COL].astype(int)

    # Lock the final test first, then make validation from the remaining data.
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val,
        y_train_val,
        test_size=0.20,
        random_state=42,
        stratify=y_train_val,
    )
    print(
        f"Split complete: train={len(X_train)}, validation={len(X_val)}, "
        f"final test locked={len(X_test)}"
    )
    return X_train, X_val, X_test, y_train, y_val, y_test
