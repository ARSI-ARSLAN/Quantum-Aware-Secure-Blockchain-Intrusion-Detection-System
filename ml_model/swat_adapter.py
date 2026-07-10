"""
SWaT (Secure Water Treatment) Dataset Adapter for QASB-IDS.
Loads and preprocesses the SWaT testbed dataset for model training.

Dataset details:
  - 51 sensor/actuator columns + Timestamp + Normal/Attack label
  - Binary classification: Normal (0) vs Attack (1)
  - Source: D:\\IS+BC\\datasets\\SWaT\\merged.csv
"""

import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder

# Default path to SWaT dataset
SWAT_DATASET_DIR = os.path.join("D:\\", "IS+BC", "datasets", "SWaT")
SWAT_MERGED_PATH = os.path.join(SWAT_DATASET_DIR, "merged.csv")

# Columns to drop (non-numeric / identifiers)
DROP_COLUMNS = ["Timestamp"]

# Label mapping
SWAT_LABEL_MAP = {
    0: "Normal",
    1: "Attack"
}


def load_swat_dataset(csv_path=None, sample_size=50000, random_state=42):
    """
    Load the SWaT dataset from CSV.

    Args:
        csv_path: Path to the merged CSV file. Defaults to SWAT_MERGED_PATH.
        sample_size: Number of rows to sample (None for full dataset).
        random_state: Random seed for reproducible sampling.

    Returns:
        pd.DataFrame with cleaned columns and binary label.
    """
    if csv_path is None:
        csv_path = SWAT_MERGED_PATH

    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"SWaT dataset not found at: {csv_path}\n"
            f"Expected location: {SWAT_MERGED_PATH}"
        )

    print(f"Loading SWaT dataset from: {csv_path}")
    df = pd.read_csv(csv_path)

    # Clean column names (strip whitespace)
    df.columns = df.columns.str.strip()

    # Drop non-feature columns
    for col in DROP_COLUMNS:
        if col in df.columns:
            df = df.drop(columns=[col])

    # Convert label column
    label_col = "Normal/Attack"
    if label_col in df.columns:
        df[label_col] = df[label_col].str.strip()
        df["label"] = (df[label_col] == "Attack").astype(int)
        df = df.drop(columns=[label_col])
    else:
        raise ValueError(f"Label column '{label_col}' not found in dataset")

    # Convert all feature columns to numeric, coerce errors
    feature_cols = [c for c in df.columns if c != "label"]
    for col in feature_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop columns that are entirely NaN after conversion
    df = df.dropna(axis=1, how="all")

    # Fill remaining NaN with column median
    df = df.fillna(df.median(numeric_only=True))

    # Sample if dataset is too large
    if sample_size and len(df) > sample_size:
        print(f"Sampling {sample_size} rows from {len(df)} total rows...")
        df = df.sample(n=sample_size, random_state=random_state).reset_index(drop=True)

    print(f"SWaT dataset loaded: {df.shape[0]} samples, {df.shape[1]} columns")
    print(f"Label distribution:\n{df['label'].value_counts().sort_index()}")

    return df


def get_swat_feature_columns(df):
    """Get the list of feature columns (everything except 'label')."""
    return [c for c in df.columns if c != "label"]


def preprocess_swat(df, fit_scaler=True, scaler=None):
    """
    Preprocess SWaT features: scale and reshape for CNN-LSTM.

    Args:
        df: DataFrame with feature columns and 'label'.
        fit_scaler: If True, fit a new scaler. If False, use provided scaler.
        scaler: Pre-fitted scaler (required when fit_scaler=False).

    Returns:
        X (reshaped for CNN-LSTM), y, scaler, feature_columns list
    """
    feature_cols = get_swat_feature_columns(df)
    X = df[feature_cols].values.astype(np.float32)
    y = df["label"].values.astype(np.int32)

    if fit_scaler:
        scaler = StandardScaler()
        X = scaler.fit_transform(X)
    else:
        if scaler is None:
            raise ValueError("Scaler must be provided when fit_scaler=False")
        X = scaler.transform(X)

    # Reshape for CNN-LSTM: (batch, timesteps=1, features)
    num_features = X.shape[1]
    X = X.reshape((X.shape[0], 1, num_features))

    return X, y, scaler, feature_cols


def get_label_map():
    """Return the SWaT label mapping."""
    return SWAT_LABEL_MAP


def get_num_classes():
    """Return the number of classes for SWaT (binary)."""
    return 2


if __name__ == "__main__":
    # Quick test
    df = load_swat_dataset(sample_size=5000)
    X, y, scaler, feat_cols = preprocess_swat(df)
    print(f"\nX shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print(f"Features ({len(feat_cols)}): {feat_cols[:10]}...")
    print(f"Classes: {np.unique(y)}")
