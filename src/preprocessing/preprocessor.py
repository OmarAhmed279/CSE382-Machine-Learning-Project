"""Shared, leakage-aware preprocessing."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def clean_common(dataset: pd.DataFrame, drop_duplicates: bool=True ) -> pd.DataFrame:
    """Apply row-local cleaning only; no learned statistics are used here."""
    cleaned = dataset.copy()
    object_columns = cleaned.select_dtypes(include=["object", "string"]).columns
    for column in object_columns:
        values = cleaned[column].astype("string").str.strip()
        values = values.replace({"NULL": pd.NA, "nan": pd.NA})
        cleaned[column] = values.astype(object).where(values.notna(), np.nan)
    if drop_duplicates:
        cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    guests = cleaned[["Adults", "Children", "Babies"]].fillna(0).sum(axis=1)
    nights = cleaned["StaysInWeekendNights"] + cleaned["StaysInWeekNights"]
    return cleaned.loc[(guests > 0) & (nights > 0)].reset_index(drop=True)


def clean_regression_target(dataset: pd.DataFrame) -> pd.DataFrame:
    """Use fixed domain bounds instead of a full-dataset target quantile."""
    return dataset.loc[dataset["ADR"].between(0.01, 1_000.0)].reset_index(drop=True)


def build_supervised_preprocessor(numeric_features: list[str], categorical_features: list[str]):
    numeric = Pipeline(
        [("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]
    )
    categorical = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        [("numeric", numeric, numeric_features), ("categorical", categorical, categorical_features)],
        remainder="drop",
    )
