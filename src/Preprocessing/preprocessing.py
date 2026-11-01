# preprocess.py
import sys
import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Ensure Python looks in the current directory for custom modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Now this will resolve cleanly
from Features.Features import LEAKY_AND_NOISE_COLS, CONTINUOUS_FEATURES, TARGET_COL

def run_preprocessing(file_path):
    print("Loading data...")
    df = pd.read_csv(file_path)

    # Step A: Drop leaks, noise, and the extreme ADR outlier (> 5000)
    df = df.drop(columns=[col for col in LEAKY_AND_NOISE_COLS if col in df.columns])
    df = df[df['ADR'] <= 5000]

    # Step B: Impute missing values
    df['Children'] = df['Children'].fillna(0)
    df['Country'] = df['Country'].fillna('Unknown')

    # Step C: Split into Features (X) and Target (y)
    X = df.drop(columns=[TARGET_COL])
    y = df[TARGET_COL]

    # Step D: Train/Test Split (Preventing data leakage)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Step E: One-Hot Encoding (Converts text categories into 0/1 binary columns)
    X_train_enc = pd.get_dummies(X_train, drop_first=True)
    X_test_enc = pd.get_dummies(X_test, drop_first=True)

    # Align columns so train and test have identical structures
    X_train_enc, X_test_enc = X_train_enc.align(X_test_enc, join='left', axis=1, fill_value=0)

    # Step F: Selective Scaling (Scale continuous features; leave binaries alone)
    cols_to_scale = [col for col in CONTINUOUS_FEATURES if col in X_train_enc.columns]

    scaler = StandardScaler()
    X_train_enc[cols_to_scale] = scaler.fit_transform(X_train_enc[cols_to_scale])
    X_test_enc[cols_to_scale] = scaler.transform(X_test_enc[cols_to_scale])

    print(f"Preprocessing complete. Training shape: {X_train_enc.shape}")

    # Return the clean outputs so your model training script can consume them
    return X_train_enc, X_test_enc, y_train, y_test


if __name__ == '__main__':
    # Test running preprocessing independently
    path = r'C:\Users\DELL\CSE382-Machine-Learning-Project\data\H2.csv'
    X_train, X_test, y_train, y_test = run_preprocessing(path)