"""
Inference module for QASB-IDS.
Supports GRU+RF hybrid model with model switching between datasets:
  - synthetic (default), swat, xiiotid
"""

import os
import json
import pickle
import numpy as np

from preprocess import preprocess_single, load_scaler, LABEL_MAP, FEATURE_COLUMNS

SAVED_MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_model")

MODEL_PATH = os.path.join(SAVED_MODEL_DIR, "cnn_lstm_model.h5")
META_PATH = os.path.join(SAVED_MODEL_DIR, "model_meta.json")

_gru_model = None
_rf_model = None
_scaler = None
_backend = None
_active_dataset = "synthetic"
_active_meta = None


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


def get_active_dataset():
    return _active_dataset


def get_backend():
    global _backend, _active_dataset
    if _backend:
        return _backend
    meta_path = _meta_path(_active_dataset)
    if not os.path.exists(meta_path):
        meta_path = META_PATH
    if os.path.exists(meta_path):
        with open(meta_path, 'r') as f:
            meta = json.load(f)
        _backend = meta.get("backend", "sklearn")
    else:
        _backend = "sklearn"
    return _backend


def _get_meta():
    global _active_meta, _active_dataset
    meta_path = _meta_path(_active_dataset)
    if not os.path.exists(meta_path):
        meta_path = META_PATH
    if os.path.exists(meta_path):
        with open(meta_path, 'r') as f:
            _active_meta = json.load(f)
    else:
        _active_meta = {}
    return _active_meta


def load_model(dataset_name=None):
    """Load GRU feature extractor + RF classifier for the specified dataset."""
    global _gru_model, _rf_model, _scaler, _backend, _active_dataset, _active_meta

    if dataset_name is not None:
        _active_dataset = dataset_name
        _gru_model = None
        _rf_model = None
        _scaler = None
        _backend = None
        _active_meta = None

    if _rf_model is not None and _scaler is not None:
        return _rf_model, _scaler

    # Load scaler
    scaler_path = _scaler_path(_active_dataset)
    if os.path.exists(scaler_path):
        _scaler = load_scaler(scaler_path)
    else:
        _scaler = load_scaler()

    _get_meta()
    backend = get_backend()

    if backend == "gru_rf":
        # Load GRU model for feature extraction
        gru_path = _gru_path(_active_dataset)
        rf_path = _rf_path(_active_dataset)
        try:
            import tensorflow as tf
            _gru_model = tf.keras.models.load_model(gru_path)
            print(f"GRU model loaded ({_active_dataset}).")
        except Exception as e:
            print(f"Failed to load GRU model: {e}. Using RF-only fallback.")
            _gru_model = None
            _backend = "sklearn"

        if os.path.exists(rf_path):
            with open(rf_path, 'rb') as f:
                _rf_model = pickle.load(f)
            print(f"RF classifier loaded ({_active_dataset}).")
        else:
            print(f"RF model not found at {rf_path}.")
            _backend = "sklearn"

    elif backend == "tensorflow":
        # Legacy CNN-LSTM model support
        model_path = _model_path(_active_dataset)
        if not os.path.exists(model_path):
            model_path = MODEL_PATH
        try:
            import tensorflow as tf
            _rf_model = tf.keras.models.load_model(model_path)
            print(f"Legacy TF model loaded ({_active_dataset}).")
        except Exception as e:
            print(f"Failed to load TF model: {e}. Trying pickle.")
            with open(model_path, 'rb') as f:
                _rf_model = pickle.load(f)
            _backend = "sklearn"

    else:
        # sklearn-only (RF fallback)
        rf_path = _rf_path(_active_dataset)
        model_path = _model_path(_active_dataset)
        load_path = rf_path if os.path.exists(rf_path) else model_path
        if not os.path.exists(load_path):
            load_path = MODEL_PATH
        with open(load_path, 'rb') as f:
            _rf_model = pickle.load(f)
        print(f"Scikit-learn model loaded ({_active_dataset}).")

    return _rf_model, _scaler


def switch_model(dataset_name):
    """Switch to a different dataset model."""
    global _gru_model, _rf_model, _scaler, _backend, _active_dataset, _active_meta

    # Verify at least one model file exists
    has_gru_rf = (os.path.exists(_gru_path(dataset_name)) and
                  os.path.exists(_rf_path(dataset_name)))
    has_legacy = os.path.exists(_model_path(dataset_name))
    has_rf_only = os.path.exists(_rf_path(dataset_name))

    if not (has_gru_rf or has_legacy or has_rf_only):
        raise FileNotFoundError(
            f"No trained model found for dataset '{dataset_name}'. "
            f"Train first with: python train.py --dataset {dataset_name}"
        )

    _gru_model = None
    _rf_model = None
    _scaler = None
    _backend = None
    _active_meta = None
    _active_dataset = dataset_name

    load_model()
    return get_model_info()


def predict(features_dict):
    """Run prediction using GRU+RF hybrid or fallback."""
    global _active_meta

    model, scaler = load_model()
    backend = get_backend()
    meta = _get_meta()

    feature_columns = meta.get("features", FEATURE_COLUMNS)
    label_map_raw = meta.get("label_map", {str(k): v for k, v in LABEL_MAP.items()})
    label_map = {int(k): v for k, v in label_map_raw.items()}

    if backend == "gru_rf" and _gru_model is not None:
        # GRU+RF hybrid inference
        import tensorflow as tf
        X = preprocess_single(features_dict, scaler, feature_columns=feature_columns)
        extractor = tf.keras.Model(
            inputs=_gru_model.input,
            outputs=_gru_model.get_layer('gru_embedding').output
        )
        gru_features = extractor.predict(X, verbose=0)
        probabilities = _rf_model.predict_proba(gru_features)[0]

    elif backend == "tensorflow":
        X = preprocess_single(features_dict, scaler, feature_columns=feature_columns)
        probabilities = model.predict(X, verbose=0)[0]

    else:
        # sklearn RF-only
        num_features = len(feature_columns)
        values = np.array([[features_dict[col] for col in feature_columns]],
                          dtype=np.float32)
        values = np.nan_to_num(values, nan=0.0, posinf=1e6, neginf=-1e6)
        values = scaler.transform(values)
        probabilities = model.predict_proba(values)[0]

    predicted_class = int(np.argmax(probabilities))
    confidence = float(probabilities[predicted_class])

    return {
        "label": label_map.get(predicted_class, f"Class {predicted_class}"),
        "label_id": predicted_class,
        "confidence": round(confidence, 4),
        "is_threat": predicted_class != 0,
        "dataset": _active_dataset,
        "all_probabilities": {
            label_map.get(i, f"Class {i}"): round(float(p), 4)
            for i, p in enumerate(probabilities)
        }
    }


def get_model_info():
    meta = _get_meta()
    return {
        "dataset": _active_dataset,
        "accuracy": meta.get("accuracy", 0),
        "loss": meta.get("loss", 0),
        "backend": meta.get("backend", "unknown"),
        "trained_at": meta.get("trained_at", "unknown"),
        "samples": meta.get("samples", 0),
        "num_features": meta.get("num_features", 0),
        "num_classes": meta.get("num_classes", 0),
        "label_map": meta.get("label_map", {}),
        "epochs": meta.get("epochs", 0),
        "architecture": meta.get("architecture", "GRU + Random Forest Hybrid")
    }


def list_available_models():
    models = []
    for ds_name in ["synthetic", "swat", "xiiotid"]:
        meta_path = _meta_path(ds_name)
        has_model = (os.path.exists(_gru_path(ds_name)) or
                     os.path.exists(_rf_path(ds_name)) or
                     os.path.exists(_model_path(ds_name)))

        if has_model and os.path.exists(meta_path):
            with open(meta_path, 'r') as f:
                meta = json.load(f)
            models.append({
                "dataset": ds_name,
                "accuracy": meta.get("accuracy", 0),
                "loss": meta.get("loss", 0),
                "backend": meta.get("backend", "unknown"),
                "trained_at": meta.get("trained_at", "unknown"),
                "samples": meta.get("samples", 0),
                "num_features": meta.get("num_features", 0),
                "num_classes": meta.get("num_classes", 0),
                "is_active": ds_name == _active_dataset,
                "status": "trained"
            })
        else:
            models.append({
                "dataset": ds_name, "accuracy": 0, "loss": 0,
                "backend": "none", "trained_at": "never",
                "samples": 0, "num_features": 0, "num_classes": 0,
                "is_active": ds_name == _active_dataset,
                "status": "not_trained"
            })
    return models


def reload_model():
    """Force reload model (used after retraining)."""
    global _gru_model, _rf_model, _scaler, _backend, _active_meta
    _gru_model = None
    _rf_model = None
    _scaler = None
    _backend = None
    _active_meta = None
    return load_model()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="QASB-IDS Prediction Test")
    parser.add_argument("--dataset", type=str, default="synthetic",
                        choices=["synthetic", "swat", "xiiotid"])
    args = parser.parse_args()

    print(f"Loading model for: {args.dataset}")
    load_model(args.dataset)
    info = get_model_info()
    print(f"Model Info: {json.dumps(info, indent=2)}")

    print(f"\nAll available models:")
    for m in list_available_models():
        active = " [ACTIVE]" if m["is_active"] else ""
        print(f"  {m['dataset']}: {m['status']} | acc={m['accuracy']:.4f}{active}")

    if args.dataset == "synthetic":
        test_features = {
            "packet_size": 1200, "duration": 0.05, "protocol": 0,
            "src_port": 54321, "dst_port": 80, "failed_attempts": 0,
            "login_flag": 0, "request_rate": 850.0, "entropy_score": 2.5
        }
        result = predict(test_features)
        print(f"\nPrediction: {result['label']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Is Threat: {result['is_threat']}")
        print(f"Probabilities: {result['all_probabilities']}")
