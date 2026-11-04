"""Reproducible Milestone 1 data audit and plots."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pandas.api.types import is_numeric_dtype

from src.data.loader import PROJECT_ROOT, load_h2


def run_eda(output_dir: str | Path | None = None) -> dict:
    output_path = Path(output_dir) if output_dir else PROJECT_ROOT / "outputs"
    output_path.mkdir(parents=True, exist_ok=True)
    dataset = load_h2()

    missing = dataset.isna().sum().sort_values(ascending=False)
    cardinality = dataset.nunique(dropna=True).sort_values(ascending=False)
    numeric = dataset.select_dtypes(include="number")
    summary = {
        "rows": int(dataset.shape[0]),
        "columns": int(dataset.shape[1]),
        "duplicate_rows": int(dataset.duplicated().sum()),
        "duplicate_percentage": float(100 * dataset.duplicated().mean()),
        "missing_cells": int(dataset.isna().sum().sum()),
        "ADR_min": float(dataset["ADR"].min()),
        "ADR_max": float(dataset["ADR"].max()),
        "cancellation_rate": float(dataset["IsCanceled"].mean()),
        "column_types": {
            column: ("numeric" if is_numeric_dtype(dataset[column]) else "categorical/text")
            for column in dataset.columns
        },
    }
    (output_path / "eda_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8", newline="\n"
    )
    missing.rename("missing_count").to_csv(
        output_path / "eda_missing_values.csv", lineterminator="\n"
    )
    cardinality.rename("unique_values").to_csv(
        output_path / "eda_cardinality.csv", lineterminator="\n"
    )
    numeric.describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99]).T.to_csv(
        output_path / "eda_numeric_summary.csv", lineterminator="\n"
    )

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    dataset.loc[dataset["ADR"].between(0, 1_000), "ADR"].hist(bins=50, ax=axes[0, 0])
    axes[0, 0].set(title="ADR distribution (0 to 1000 shown)", xlabel="ADR", ylabel="Bookings")
    dataset["LeadTime"].hist(bins=50, ax=axes[0, 1])
    axes[0, 1].set(title="Lead time distribution", xlabel="Days", ylabel="Bookings")
    dataset["IsCanceled"].value_counts().sort_index().plot.bar(ax=axes[1, 0])
    axes[1, 0].set(title="Cancellation target balance", xlabel="IsCanceled", ylabel="Bookings")
    dataset["ArrivalDateMonth"].astype("string").str.strip().value_counts().plot.bar(ax=axes[1, 1])
    axes[1, 1].set(title="Bookings by arrival month", xlabel="Month", ylabel="Bookings")
    plt.tight_layout()
    plt.savefig(output_path / "eda_overview.png", dpi=150)
    plt.close(fig)

    print(json.dumps(summary, indent=2))
    print(f"Saved EDA tables and plot to {output_path}")
    return summary


if __name__ == "__main__":
    run_eda()
