"""
Detection routes for QASB-IDS.
Handles /predict and /simulate endpoints.
Supports multi-dataset simulation (synthetic, swat, xiiotid).
"""

import sys
import os
import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

# Add project root to path for ml_model and simulation imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml_model"))

from models.database import get_db, DetectionLog
from models.schemas import PredictRequest, PredictResponse, SimulateRequest
from core.security import get_current_user

router = APIRouter(prefix="/api", tags=["Detection"])

# Lazy load these modules
_predictor = None
_blockchain = None
_traffic_gen = None


def get_predictor():
    global _predictor
    if _predictor is None:
        from ml_model.predict import predict as ml_predict, load_model
        load_model()
        _predictor = ml_predict
    return _predictor


def get_blockchain():
    global _blockchain
    if _blockchain is None:
        from blockchain.blockchain import Blockchain
        _blockchain = Blockchain()
    return _blockchain


def get_traffic_gen():
    global _traffic_gen
    if _traffic_gen is None:
        from simulation.traffic_generator import (
            generate_traffic, generate_device_id, generate_traffic_for_dataset
        )
        _traffic_gen = {
            "generate_traffic": generate_traffic,
            "generate_device_id": generate_device_id,
            "generate_traffic_for_dataset": generate_traffic_for_dataset,
        }
    return _traffic_gen


def reset_blockchain_instance():
    """Reset the cached blockchain instance."""
    global _blockchain
    _blockchain = None


def reload_predictor():
    """Reload the ML model predictor."""
    global _predictor
    _predictor = None
    try:
        from ml_model.predict import reload_model
        reload_model()
    except Exception:
        pass


def _safe_get(features, key, default=0):
    """Safely get a feature value, returning default if key doesn't exist."""
    return features.get(key, default)


def _log_detection(db, device_id, result, features, block_hash):
    """
    Log a detection result to the database.
    Handles both synthetic (9 features) and dataset-specific feature schemas
    by safely extracting fields that may not exist in every schema.
    """
    log_entry = DetectionLog(
        timestamp=datetime.utcnow(),
        device_id=device_id,
        attack_type=result["label"],
        confidence=result["confidence"],
        is_threat=result["is_threat"],
        packet_size=_safe_get(features, "packet_size", 0),
        duration=_safe_get(features, "duration",
                           _safe_get(features, "Duration", 0.0)),
        protocol=_safe_get(features, "protocol", 0),
        src_port=_safe_get(features, "src_port",
                           _safe_get(features, "Scr_port", 0)),
        dst_port=_safe_get(features, "dst_port",
                           _safe_get(features, "Des_port", 0)),
        failed_attempts=_safe_get(features, "failed_attempts",
                                  _safe_get(features, "Login_attempt", 0)),
        login_flag=_safe_get(features, "login_flag",
                             _safe_get(features, "Succesful_login", 0)),
        request_rate=_safe_get(features, "request_rate",
                               _safe_get(features, "paket_rate", 0.0)),
        entropy_score=_safe_get(features, "entropy_score",
                                _safe_get(features, "OSSEC_alert_level", 0.0)),
        block_hash=block_hash,
        prediction_details=json.dumps(result["all_probabilities"])
    )
    db.add(log_entry)
    db.commit()
    return log_entry


@router.post("/predict", response_model=PredictResponse)
async def predict_traffic(
    request: PredictRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Run ML prediction on provided traffic features."""
    features = request.dict()
    predictor = get_predictor()

    try:
        result = predictor(features)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

    # Generate device ID
    tg = get_traffic_gen()
    device_id = tg["generate_device_id"]()

    # If threat detected, add to blockchain
    block_hash = None
    if result["is_threat"]:
        bc = get_blockchain()
        block = bc.add_block(
            device_id=device_id,
            attack_type=result["label"],
            confidence=result["confidence"],
            data=features
        )
        block_hash = block.hash

    # Log to database
    _log_detection(db, device_id, result, features, block_hash)

    return PredictResponse(
        prediction=result["label"],
        confidence=result["confidence"],
        is_threat=result["is_threat"],
        block_hash=block_hash,
        device_id=device_id,
        timestamp=datetime.utcnow().isoformat(),
        all_probabilities=result["all_probabilities"],
        features=features,
        dataset=result.get("dataset", "synthetic")
    )


@router.post("/simulate", response_model=PredictResponse)
async def simulate_attack(
    request: SimulateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Simulate an attack by generating dataset-appropriate traffic and running prediction."""
    tg = get_traffic_gen()

    # Get the active dataset so we generate matching features
    try:
        from ml_model.predict import get_active_dataset
        active_dataset = get_active_dataset()
    except Exception:
        active_dataset = "synthetic"

    # Generate traffic matching the active dataset's feature schema
    features = tg["generate_traffic_for_dataset"](active_dataset, request.attack_type)
    device_id = tg["generate_device_id"]()

    predictor = get_predictor()
    try:
        result = predictor(features)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed for dataset '{active_dataset}': {str(e)}"
        )

    # If threat detected, add to blockchain
    block_hash = None
    if result["is_threat"]:
        bc = get_blockchain()
        block = bc.add_block(
            device_id=device_id,
            attack_type=result["label"],
            confidence=result["confidence"],
            data=features
        )
        block_hash = block.hash

    # Log to database (handles variable feature schemas)
    _log_detection(db, device_id, result, features, block_hash)

    return PredictResponse(
        prediction=result["label"],
        confidence=result["confidence"],
        is_threat=result["is_threat"],
        block_hash=block_hash,
        device_id=device_id,
        timestamp=datetime.utcnow().isoformat(),
        all_probabilities=result["all_probabilities"],
        features=features,
        dataset=result.get("dataset", active_dataset)
    )
