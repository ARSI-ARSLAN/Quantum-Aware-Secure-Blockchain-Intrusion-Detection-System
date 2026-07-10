"""
Feature preprocessing for QASB-IDS ML pipeline.
Handles scaling and encoding of IIoT traffic features.
Supports variable feature counts for multi-dataset GRU+RF training.
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = [
    'packet_size', 'duration', 'protocol', 'src_port', 'dst_port',
    'failed_attempts', 'login_flag', 'request_rate', 'entropy_score'
]

LABEL_MAP = {
    0: "Normal",
    1: "DoS Attack",
    2: "Injection Attack",
    3: "Malware",
    4: "Suspicious Activity"
}

def load_dataset(csv_path=None):
    """Load the IIoT dataset from CSV."""
    if csv_path is None:
        csv_path = os.path.join(os.path.dirname(__file__), "iiot_dataset.csv")
    df = pd.read_csv(csv_path)
    return df

def preprocess(df, fit_scaler=True, scaler=None, feature_columns=None):
    """
    Preprocess features: extract, scale, and reshape for CNN-LSTM.
    Returns X (reshaped), y, and fitted scaler.

    Args:
        df: DataFrame with feature and label columns.
        fit_scaler: If True, fit a new StandardScaler.
        scaler: Pre-fitted scaler (required when fit_scaler=False).
        feature_columns: List of feature column names. Defaults to FEATURE_COLUMNS.
    """
    if feature_columns is None:
        feature_columns = FEATURE_COLUMNS

    X = df[feature_columns].values.astype(np.float32)
    y = df['label'].values.astype(np.int32) if 'label' in df.columns else None

    # Handle inf/nan
    X = np.nan_to_num(X, nan=0.0, posinf=1e6, neginf=-1e6)

    if fit_scaler:
        scaler = StandardScaler()
        X = scaler.fit_transform(X)
    else:
        if scaler is None:
            raise ValueError("Scaler must be provided when fit_scaler=False")
        X = scaler.transform(X)

    # Reshape for GRU+RF: (batch, timesteps=1, features)
    num_features = X.shape[1]
    X = X.reshape((X.shape[0], 1, num_features))

    return X, y, scaler

def save_scaler(scaler, path=None):
    """Save the fitted scaler to disk."""
    if path is None:
        path = os.path.join(os.path.dirname(__file__), "saved_model", "scaler.pkl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        pickle.dump(scaler, f)
    print(f"Scaler saved to: {path}")

def load_scaler(path=None):
    """Load a saved scaler from disk."""
    if path is None:
        path = os.path.join(os.path.dirname(__file__), "saved_model", "scaler.pkl")
    with open(path, 'rb') as f:
        scaler = pickle.load(f)
    return scaler

def preprocess_single(features_dict, scaler, feature_columns=None):
    """
    Preprocess a single sample for prediction.
    features_dict: dict with feature keys.
    Returns numpy array shaped (1, 1, num_features).
    """
    if feature_columns is None:
        feature_columns = FEATURE_COLUMNS
    num_features = len(feature_columns)
    values = np.array([[features_dict[col] for col in feature_columns]], dtype=np.float32)
    values = np.nan_to_num(values, nan=0.0, posinf=1e6, neginf=-1e6)
    values = scaler.transform(values)
    return values.reshape((1, 1, num_features))
