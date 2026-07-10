"""
GRU + Random Forest Hybrid Model Training for QASB-IDS.
Supports training on multiple datasets:
  - synthetic: Generated IIoT traffic data (default)
  - swat: SWaT (Secure Water Treatment) testbed data
  - xiiotid: X-IIoTID industrial IoT intrusion detection data

Architecture: GRU feature extractor → Random Forest classifier
Falls back to RandomForest-only if TensorFlow is unavailable.
"""

import os
import sys
import json
import pickle
import argparse
import numpy as np
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from preprocess import load_dataset, preprocess, save_scaler, FEATURE_COLUMNS

SAVED_MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_model")


def _gru_path(dataset_name):
    return os.path.join(SAVED_MODEL_DIR, f"{dataset_name}_gru.h5")


def _rf_path(dataset_name):
    return os.path.join(SAVED_MODEL_DIR, f"{dataset_name}_rf.pkl")


def _model_path(dataset_name):
    return os.path.join(SAVED_MODEL_DIR, f"{dataset_name}_model.h5")


def _meta_path(dataset_name):
    return os.path.join(SAVED_MODEL_DIR, f"{dataset_name}_meta.json")


def _scaler_path(dataset_name):
    return os.path.join(SAVED_MODEL_DIR, f"{dataset_name}_scaler.pkl")


MODEL_PATH = os.path.join(SAVED_MODEL_DIR, "cnn_lstm_model.h5")
META_PATH = os.path.join(SAVED_MODEL_DIR, "model_meta.json")


def build_gru_classifier(input_shape=(1, 9), num_classes=5):
    """Build GRU classifier: GRU(128) → GRU(64) → Dense(64) → Softmax."""
    try:
        import tensorflow as tf
        from tensorflow import keras
        from tensorflow.keras import layers

        model = keras.Sequential([
            layers.Input(shape=input_shape),
            layers.GRU(units=128, return_sequences=True,
                       dropout=0.2, recurrent_dropout=0.1),
            layers.GRU(units=64, dropout=0.2),
            layers.Dense(64, activation='relu', name='gru_embedding'),
            layers.Dropout(0.3),
            layers.Dense(num_classes, activation='softmax')
        ])
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        model.summary()
        return model, "tensorflow"
    except ImportError:
        print("TensorFlow not available. Using RandomForest only.")
        return None, "sklearn"


def extract_gru_features(gru_model, X_data):
    """Extract embeddings from the 'gru_embedding' layer."""
    import tensorflow as tf
    extractor = tf.keras.Model(
        inputs=gru_model.input,
        outputs=gru_model.get_layer('gru_embedding').output
    )
    return extractor.predict(X_data, verbose=0)


def train_gru_rf(X_train, y_train, X_val, y_val, gru_save_path, rf_save_path,
                 num_features=9, num_classes=5):
    """Train GRU+RF hybrid: GRU learns features, RF classifies."""
    model, backend = build_gru_classifier(
        input_shape=(1, num_features), num_classes=num_classes
    )
    if backend == "sklearn":
        return train_sklearn(
            X_train.reshape(X_train.shape[0], -1), y_train,
            X_val.reshape(X_val.shape[0], -1), y_val, rf_save_path
        )

    # Stage 1: Train GRU
    print("\n[Stage 1/3] Training GRU feature extractor...")
    history = model.fit(X_train, y_train, epochs=20, batch_size=32,
                        validation_data=(X_val, y_val), verbose=1)
    os.makedirs(os.path.dirname(gru_save_path), exist_ok=True)
    model.save(gru_save_path)
    print(f"\nGRU model saved to: {gru_save_path}")

    # Stage 2: Extract features
    print("\n[Stage 2/3] Extracting GRU feature embeddings...")
    train_feats = extract_gru_features(model, X_train)
    val_feats = extract_gru_features(model, X_val)
    print(f"  Embedding shape: {train_feats.shape}")

    # Stage 3: Train RF on GRU embeddings
    print("\n[Stage 3/3] Training Random Forest on GRU embeddings...")
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score

    rf = RandomForestClassifier(n_estimators=200, max_depth=20,
                                min_samples_split=5, min_samples_leaf=2,
                                random_state=42, n_jobs=-1)
    rf.fit(train_feats, y_train)
    rf_pred = rf.predict(val_feats)
    rf_acc = accuracy_score(y_val, rf_pred)
    gru_loss, gru_acc = model.evaluate(X_val, y_val, verbose=0)
    print(f"\n  GRU+RF Accuracy: {rf_acc:.4f} | GRU-only: {gru_acc:.4f}")

    with open(rf_save_path, 'wb') as f:
        pickle.dump(rf, f)
    print(f"Random Forest saved to: {rf_save_path}")

    return {
        "backend": "gru_rf",
        "accuracy": float(rf_acc),
        "gru_accuracy": float(gru_acc),
        "loss": float(gru_loss),
        "epochs": 20,
        "history": {
            "accuracy": [float(a) for a in history.history['accuracy']],
            "val_accuracy": [float(a) for a in history.history['val_accuracy']]
        }
    }


def train_sklearn(X_train_flat, y_train, X_val_flat, y_val, model_save_path):
    """Fallback: RandomForest only (no GRU)."""
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score

    print("\nTraining RandomForest classifier (fallback)...")
    clf = RandomForestClassifier(n_estimators=200, max_depth=20,
                                 random_state=42, n_jobs=-1)
    clf.fit(X_train_flat, y_train)
    y_pred = clf.predict(X_val_flat)
    val_acc = accuracy_score(y_val, y_pred)
    print(f"Validation Accuracy: {val_acc:.4f}")

    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    with open(model_save_path, 'wb') as f:
        pickle.dump(clf, f)
    print(f"Model saved to: {model_save_path}")

    return {
        "backend": "sklearn", "accuracy": float(val_acc), "loss": 0.0,
        "epochs": 1,
        "history": {"accuracy": [float(val_acc)], "val_accuracy": [float(val_acc)]}
    }


def _train_pipeline(X, y, feature_columns, num_classes, dataset_name, label_map):
    """Shared training pipeline for all datasets."""
    from sklearn.model_selection import train_test_split

    gru_save_path = _gru_path(dataset_name)
    rf_save_path = _rf_path(dataset_name)
    meta_save_path = _meta_path(dataset_name)

    num_features = X.shape[2]
    print(f"Features: {num_features} | Classes: {num_classes}")

    X_flat = X.reshape(X.shape[0], -1)
    X_train_f, X_val_f, y_train, y_val = train_test_split(
        X_flat, y, test_size=0.2, random_state=42, stratify=y
    )
    X_train = X_train_f.reshape(X_train_f.shape[0], 1, num_features)
    X_val = X_val_f.reshape(X_val_f.shape[0], 1, num_features)
    print(f"Train: {X_train.shape[0]} | Val: {X_val.shape[0]}")

    try:
        result = train_gru_rf(X_train, y_train, X_val, y_val,
                              gru_save_path, rf_save_path,
                              num_features=num_features, num_classes=num_classes)
    except Exception as e:
        print(f"GRU+RF training failed: {e}\nFalling back to RandomForest...")
        result = train_sklearn(
            X_train.reshape(X_train.shape[0], -1), y_train,
            X_val.reshape(X_val.shape[0], -1), y_val, rf_save_path
        )

    meta = {
        "dataset": dataset_name, "trained_at": datetime.now().isoformat(),
        "samples": int(X.shape[0]), "features": feature_columns,
        "num_features": num_features, "num_classes": num_classes,
        "label_map": label_map, "backend": result["backend"],
        "accuracy": result["accuracy"], "loss": result["loss"],
        "epochs": result["epochs"], "architecture": "GRU + Random Forest Hybrid"
    }
    os.makedirs(SAVED_MODEL_DIR, exist_ok=True)
    with open(meta_save_path, 'w') as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved to: {meta_save_path}")
    return result


def train_on_dataset(dataset_name="synthetic", sample_size=50000):
    """Train GRU+RF on the specified dataset."""
    print("=" * 60)
    print(f"QASB-IDS — Training GRU+RF on: {dataset_name.upper()}")
    print("=" * 60)
    if dataset_name == "synthetic":
        return train_synthetic()
    elif dataset_name == "swat":
        return train_swat(sample_size=sample_size)
    elif dataset_name == "xiiotid":
        return train_xiiotid(sample_size=sample_size)
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")


def train_synthetic():
    """Train GRU+RF on synthetic IIoT dataset."""
    from preprocess import LABEL_MAP
    df = load_dataset()
    print(f"Dataset loaded: {df.shape[0]} samples, {df.shape[1]} columns")
    X, y, scaler = preprocess(df, fit_scaler=True)
    save_scaler(scaler)
    save_scaler(scaler, _scaler_path("synthetic"))
    print(f"Features preprocessed. Shape: {X.shape}")
    result = _train_pipeline(X, y, FEATURE_COLUMNS, 5, "synthetic",
                             {str(k): v for k, v in LABEL_MAP.items()})
    print(f"\nTraining complete! Accuracy: {result['accuracy']:.4f}")
    return result


def train_swat(sample_size=50000):
    """Train GRU+RF on SWaT dataset."""
    from swat_adapter import (load_swat_dataset, preprocess_swat,
                              get_label_map, get_num_classes)
    df = load_swat_dataset(sample_size=sample_size)
    X, y, scaler, feature_cols = preprocess_swat(df, fit_scaler=True)
    save_scaler(scaler, _scaler_path("swat"))
    label_map = {str(k): v for k, v in get_label_map().items()}
    result = _train_pipeline(X, y, feature_cols, get_num_classes(), "swat", label_map)
    print(f"\nSWaT Training complete! Accuracy: {result['accuracy']:.4f}")
    return result


def train_xiiotid(sample_size=50000):
    """Train GRU+RF on X-IIoTID dataset."""
    from xiiotid_adapter import (load_xiiotid_dataset, preprocess_xiiotid,
                                 get_num_classes)
    df, label_map_raw, label_encoder = load_xiiotid_dataset(sample_size=sample_size)
    X, y, scaler, feature_cols = preprocess_xiiotid(df, fit_scaler=True)
    save_scaler(scaler, _scaler_path("xiiotid"))
    label_map = {str(k): v for k, v in label_map_raw.items()}
    le_path = os.path.join(SAVED_MODEL_DIR, "xiiotid_label_encoder.pkl")
    with open(le_path, 'wb') as f:
        pickle.dump(label_encoder, f)
    result = _train_pipeline(X, y, feature_cols, get_num_classes(label_map_raw),
                             "xiiotid", label_map)
    print(f"\nX-IIoTID Training complete! Accuracy: {result['accuracy']:.4f}")
    return result


def train():
    """Backward compatible. Trains on synthetic data."""
    return train_synthetic()


def train_all(sample_size=50000):
    """Train GRU+RF on all three datasets."""
    results = {}
    for ds in ["synthetic", "swat", "xiiotid"]:
        print(f"\n{'#' * 60}\n# Training GRU+RF on: {ds.upper()}\n{'#' * 60}\n")
        try:
            results[ds] = train_on_dataset(ds, sample_size=sample_size)
        except Exception as e:
            print(f"ERROR training on {ds}: {e}")
            results[ds] = {"error": str(e)}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="QASB-IDS GRU+RF Model Training")
    parser.add_argument("--dataset", type=str, default="synthetic",
                        choices=["synthetic", "swat", "xiiotid", "all"],
                        help="Dataset to train on")
    parser.add_argument("--sample-size", type=int, default=50000,
                        help="Sample size for large datasets (0 for full)")
    args = parser.parse_args()
    sample_size = args.sample_size if args.sample_size > 0 else None
    if args.dataset == "all":
        train_all(sample_size=sample_size)
    else:
        train_on_dataset(args.dataset, sample_size=sample_size)
