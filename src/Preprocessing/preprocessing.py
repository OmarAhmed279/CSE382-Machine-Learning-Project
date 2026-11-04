# preprocess.py
import os
import sys
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from Features.Features import CONTINUOUS_FEATURES, LEAKY_AND_NOISE_COLS, TARGET_COL


def run_preprocessing(file_path):
  print("Loading data...")
  df = pd.read_csv(file_path)

  # Step A: Drop leaks, noise, and ADR outliers
  df = df.drop(columns=[col for col in LEAKY_AND_NOISE_COLS if col in df.columns])
  df = df[df["ADR"] <= 5000]

  # Step B: Impute missing values
  df["Children"] = df["Children"].fillna(0)
  df["Country"] = df["Country"].fillna("Unknown")

  # Step C: Split into Features (X) and Target (y)
  X = df.drop(columns=[TARGET_COL])
  y = df[TARGET_COL]

  # Step D: Train/Test Split (Preventing data leakage)
  X_train, X_test, y_train, y_test = train_test_split(
      X, y, test_size=0.2, random_state=42, stratify=y
  )

  # Step E: Safe One-Hot Encoding (Concatenate briefly to ensure identical columns)
  df_combined = pd.concat([X_train, X_test], axis=0)
  df_combined_enc = pd.get_dummies(df_combined, drop_first=True)

  # Split back based on original indices
  X_train_enc = df_combined_enc.loc[X_train.index]
  X_test_enc = df_combined_enc.loc[X_test.index]

  # Step F: Selective Scaling
  cols_to_scale = [col for col in CONTINUOUS_FEATURES if col in X_train_enc.columns]

  scaler = StandardScaler()
  X_train_enc[cols_to_scale] = scaler.fit_transform(X_train_enc[cols_to_scale])
  X_test_enc[cols_to_scale] = scaler.transform(X_test_enc[cols_to_scale])

  print(f"Preprocessing complete. Training shape: {X_train_enc.shape}")
  return X_train_enc, X_test_enc, y_train, y_test


if __name__ == "__main__":
  path = r"C:\Users\DELL\CSE382-Machine-Learning-Project\data\H2.csv"
  X_train, X_test, y_train, y_test = run_preprocessing(path)