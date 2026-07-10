"""
X-IIoTID Dataset Adapter for QASB-IDS.
Loads and preprocesses the X-IIoTID industrial IoT intrusion detection dataset.

Dataset details:
  - 65 columns: network flow features + system metrics + labels
  - 3 label columns: class1 (binary), class2 (category), class3 (fine-grained)
  - We use class2 for multi-class classification by default
  - Source: D:\\IS+BC\\datasets\\X-IIoTID dataset\\X-IIoTID dataset.csv
"""

import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder

# Default path to X-IIoTID dataset
XIIOTID_DATASET_DIR = os.path.join("D:\\", "IS+BC", "datasets", "X-IIoTID dataset")
XIIOTID_PATH = os.path.join(XIIOTID_DATASET_DIR, "X-IIoTID dataset.csv")

# Columns to drop (non-numeric identifiers / redundant labels)
DROP_COLUMNS = [
    "Date", "Timestamp", "Scr_IP", "Des_IP",
    "Service", "Conn_state"
]

# Label columns in the dataset
LABEL_COLUMNS = ["class1", "class2", "class3"]


def load_xiiotid_dataset(csv_path=None, label_column="class2",
                         sample_size=50000, random_state=42):
    """
    Load the X-IIoTID dataset from CSV.

    Args:
        csv_path: Path to the CSV file. Defaults to XIIOTID_PATH.
        label_column: Which label column to use ('class1', 'class2', or 'class3').
        sample_size: Number of rows to sample (None for full dataset).
        random_state: Random seed for reproducible sampling.

    Returns:
        df: pd.DataFrame with numeric features and integer 'label' column.
        label_map: dict mapping integer labels to string names.
        label_encoder: fitted LabelEncoder instance.
    """
    if csv_path is None:
        csv_path = XIIOTID_PATH

    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"X-IIoTID dataset not found at: {csv_path}\n"
            f"Expected location: {XIIOTID_PATH}"
        )

    print(f"Loading X-IIoTID dataset from: {csv_path}")
    df = pd.read_csv(csv_path)

    # Clean column names
    df.columns = df.columns.str.strip()

    # Extract the chosen label column before dropping
    if label_column not in df.columns:
        raise ValueError(
            f"Label column '{label_column}' not found. "
            f"Available: {[c for c in LABEL_COLUMNS if c in df.columns]}"
        )

    label_series = df[label_column].str.strip()

    # Encode labels to integers
    label_encoder = LabelEncoder()
    df["label"] = label_encoder.fit_transform(label_series)

    # Build label map
    label_map = {i: name for i, name in enumerate(label_encoder.classes_)}

    # Drop non-feature columns
    cols_to_drop = DROP_COLUMNS + LABEL_COLUMNS
    for col in cols_to_drop:
        if col in df.columns:
            df = df.drop(columns=[col])

    # Convert all feature columns to numeric
    feature_cols = [c for c in df.columns if c != "label"]
    for col in feature_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop columns that are entirely NaN
    df = df.dropna(axis=1, how="all")

    # Convert boolean columns to int
    for col in df.columns:
        if col != "label" and df[col].dtype == bool:
            df[col] = df[col].astype(int)

    # Fill remaining NaN with column median
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

    # Sample if dataset is too large
    if sample_size and len(df) > sample_size:
        print(f"Sampling {sample_size} rows from {len(df)} total rows...")
        # Stratified-like sampling: try to preserve class distribution
        df = df.sample(n=sample_size, random_state=random_state).reset_index(drop=True)

    print(f"X-IIoTID dataset loaded: {df.shape[0]} samples, {df.shape[1]} columns")
    print(f"Label column: {label_column}")
    print(f"Label mapping: {label_map}")
    print(f"Label distribution:\n{df['label'].value_counts().sort_index()}")

    return df, label_map, label_encoder


def get_xiiotid_feature_columns(df):
    """Get the list of feature columns (everything except 'label')."""
    return [c for c in df.columns if c != "label"]


def preprocess_xiiotid(df, fit_scaler=True, scaler=None):
    """
    Preprocess X-IIoTID features: scale and reshape for CNN-LSTM.

    Args:
        df: DataFrame with feature columns and 'label'.
        fit_scaler: If True, fit a new scaler. If False, use provided scaler.
        scaler: Pre-fitted scaler (required when fit_scaler=False).

    Returns:
        X (reshaped for CNN-LSTM), y, scaler, feature_columns list
    """
    feature_cols = get_xiiotid_feature_columns(df)
    X = df[feature_cols].values.astype(np.float32)
    y = df["label"].values.astype(np.int32)

    # Replace any remaining inf values
    X = np.nan_to_num(X, nan=0.0, posinf=1e6, neginf=-1e6)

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


def get_num_classes(label_map):
    """Return the number of classes."""
    return len(label_map)


if __name__ == "__main__":
    # Quick test
    df, label_map, le = load_xiiotid_dataset(sample_size=5000)
    X, y, scaler, feat_cols = preprocess_xiiotid(df)
    print(f"\nX shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print(f"Features ({len(feat_cols)}): {feat_cols[:10]}...")
    print(f"Classes: {label_map}")
