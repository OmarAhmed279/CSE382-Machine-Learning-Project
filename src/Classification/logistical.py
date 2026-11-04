"""Logistic Regression M1 baseline, reviewed for portable and safe execution."""

import datetime
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.Features.Features import CONTINUOUS_FEATURES
from src.Preprocessing.preprocessing import run_preprocessing


def main():
    project_root = Path(__file__).resolve().parents[2]
    file_path = project_root / "data" / "H2.csv"
    X_train, X_val, X_test, y_train, y_val, y_test = run_preprocessing(file_path)

    numeric = [column for column in CONTINUOUS_FEATURES if column in X_train.columns]
    categorical = [column for column in X_train.columns if column not in numeric]
    preprocessor = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric,
            ),
            (
                "categorical",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            ),
        ]
    )
    model = Pipeline(
        [
            ("preprocessor", preprocessor),
            ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    model.fit(X_train, y_train)
    prediction = model.predict(X_val)
    probability = model.predict_proba(X_val)[:, 1]

    separator = "=" * 40
    output_lines = [
        separator,
        "  LOGISTIC REGRESSION BASELINE - VALIDATION",
        separator,
        f"Training rows: {len(X_train)}",
        f"Validation rows: {len(X_val)}",
        f"Final test rows locked until Milestone 2: {len(X_test)}",
        f"Accuracy:  {accuracy_score(y_val, prediction):.4f}",
        f"Precision: {precision_score(y_val, prediction):.4f}",
        f"Recall:    {recall_score(y_val, prediction):.4f}",
        f"F1-Score:  {f1_score(y_val, prediction):.4f}",
        f"ROC-AUC:   {roc_auc_score(y_val, probability):.4f}",
        "\nConfusion Matrix:",
        str(confusion_matrix(y_val, prediction)),
        "\nClassification Report:",
        classification_report(y_val, prediction),
    ]
    report_text = "\n".join(output_lines)
    print("\n" + report_text)

    output_dir = project_root / "Outputs"
    output_dir.mkdir(exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"logistic_regression_validation_{timestamp}.txt"
    output_file.write_text(report_text, encoding="utf-8", newline="\n")
    print(f"\n[INFO] Metrics saved to: {output_file}")


if __name__ == "__main__":
    main()
