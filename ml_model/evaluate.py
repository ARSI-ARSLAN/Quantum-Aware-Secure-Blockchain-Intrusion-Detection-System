"""
Model evaluation for QASB-IDS.
Generates confusion matrix, classification report, and accuracy metrics.
Supports evaluation of GRU+RF hybrid models on multiple datasets.
"""

import os
import sys
import json
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

from preprocess import load_dataset, preprocess, load_scaler, LABEL_MAP
from predict import load_model, get_backend, get_model_info, _gru_path

SAVED_MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_model")


def evaluate(dataset_name="synthetic"):
    """Evaluate GRU+RF model performance on the specified dataset."""
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

    print("=" * 60)
    print(f"QASB-IDS — GRU+RF Model Evaluation ({dataset_name.upper()})")
    print("=" * 60)

    model, scaler = load_model(dataset_name)
    backend = get_backend()
    meta = get_model_info()

    # Load and preprocess the appropriate dataset
    if dataset_name == "synthetic":
        df = load_dataset()
        feature_columns = meta.get("features", None)
        X, y, _ = preprocess(df, fit_scaler=False, scaler=scaler,
                             feature_columns=feature_columns)
        label_map = LABEL_MAP
    elif dataset_name == "swat":
        from swat_adapter import load_swat_dataset, preprocess_swat, get_label_map
        df = load_swat_dataset(sample_size=10000)
        X, y, _, feature_cols = preprocess_swat(df, fit_scaler=False, scaler=scaler)
        label_map = get_label_map()
    elif dataset_name == "xiiotid":
        from xiiotid_adapter import load_xiiotid_dataset, preprocess_xiiotid
        df, label_map_raw, _ = load_xiiotid_dataset(sample_size=10000)
        X, y, _, feature_cols = preprocess_xiiotid(df, fit_scaler=False, scaler=scaler)
        label_map = label_map_raw
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")

    # Run predictions based on backend
    if backend == "gru_rf":
        try:
            import tensorflow as tf
            from predict import _gru_model
            if _gru_model is not None:
                extractor = tf.keras.Model(
                    inputs=_gru_model.input,
                    outputs=_gru_model.get_layer('gru_embedding').output
                )
                gru_features = extractor.predict(X, verbose=0)
                y_pred = model.predict(gru_features)
            else:
                X_flat = X.reshape(X.shape[0], -1)
                y_pred = model.predict(X_flat)
        except Exception:
            X_flat = X.reshape(X.shape[0], -1)
            y_pred = model.predict(X_flat)
    elif backend == "tensorflow":
        y_proba = model.predict(X, verbose=0)
        y_pred = np.argmax(y_proba, axis=1)
    else:
        X_flat = X.reshape(X.shape[0], -1)
        y_pred = model.predict(X_flat)

    acc = accuracy_score(y, y_pred)
    cm = confusion_matrix(y, y_pred)
    unique_labels = sorted(np.unique(np.concatenate([y, y_pred])))
    target_names = [label_map.get(i, f"Class {i}") for i in unique_labels]
    report = classification_report(y, y_pred, target_names=target_names,
                                   labels=unique_labels)

    print(f"\nDataset: {dataset_name}")
    print(f"Backend: {backend}")
    print(f"Architecture: GRU + Random Forest Hybrid")
    print(f"Overall Accuracy: {acc:.4f}")
    print(f"\nConfusion Matrix:\n{cm}")
    print(f"\nClassification Report:\n{report}")

    return {"dataset": dataset_name, "accuracy": acc,
            "confusion_matrix": cm.tolist(), "report": report}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="QASB-IDS GRU+RF Evaluation")
    parser.add_argument("--dataset", type=str, default="synthetic",
                        choices=["synthetic", "swat", "xiiotid"])
    args = parser.parse_args()
    evaluate(args.dataset)
