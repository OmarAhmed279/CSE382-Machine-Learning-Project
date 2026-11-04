"""Reproducible train/validation/final-test splitting."""

from sklearn.model_selection import train_test_split


def split_supervised(X, y, *, stratify: bool, random_state: int = 42):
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
    return X_train, X_val, X_test, y_train, y_val, y_test
