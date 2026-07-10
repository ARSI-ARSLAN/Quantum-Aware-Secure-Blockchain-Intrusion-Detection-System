"""
Settings routes for QASB-IDS.
Handles model retraining (GRU+RF), model switching, blockchain reset, export, and health.
"""

import os
import sys
import io
import csv
import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from models.database import get_db, DetectionLog
from models.schemas import (ExportRequest, HealthResponse, RetrainRequest,
                            SwitchModelRequest, ModelsListResponse)
from core.security import get_current_user
from core.config import SERVER_START_TIME

router = APIRouter(prefix="/api", tags=["Settings"])


@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """System health check endpoint."""
    uptime = str(datetime.utcnow() - SERVER_START_TIME)

    # Check model status
    model_status = "not_loaded"
    active_dataset = "synthetic"
    try:
        from ml_model.predict import get_model_info, get_active_dataset
        active_dataset = get_active_dataset()
        info = get_model_info()
        if info.get("accuracy", 0) > 0:
            model_status = "loaded"
    except Exception:
        meta_path = os.path.join(PROJECT_ROOT, "ml_model", "saved_model", "model_meta.json")
        if os.path.exists(meta_path):
            model_status = "loaded"

    # Check blockchain + PQC
    from routes.detection import get_blockchain
    bc = get_blockchain()
    bc_valid = bc.is_chain_valid()
    total_blocks = len(bc.chain)
    merkle_root = bc.compute_merkle_root()
    pqc_stats = bc.get_stats().get("pqc_security", {})

    # DB records
    db_records = db.query(func.count(DetectionLog.id)).scalar() or 0

    return HealthResponse(
        status="ok",
        uptime=uptime,
        model=model_status,
        blockchain_valid=bc_valid,
        total_blocks=total_blocks,
        db_records=db_records,
        active_dataset=active_dataset,
        merkle_root=merkle_root,
        pqc_security=pqc_stats
    )


@router.post("/retrain")
async def retrain_model(
    request: RetrainRequest = RetrainRequest(),
    current_user: dict = Depends(get_current_user)
):
    """
    Retrain the ML model on the specified dataset.

    Supported datasets: synthetic, swat, xiiotid
    """
    dataset = request.dataset.lower().strip()
    sample_size = request.sample_size

    if dataset not in ["synthetic", "swat", "xiiotid"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid dataset: {dataset}. Choose from: synthetic, swat, xiiotid"
        )

    try:
        sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml_model"))

        if dataset == "synthetic":
            # Generate fresh synthetic data first
            from ml_model.generate_data import generate_dataset
            generate_dataset(total_samples=10000,
                            output_dir=os.path.join(PROJECT_ROOT, "ml_model"))

        from ml_model.train import train_on_dataset
        result = train_on_dataset(dataset, sample_size=sample_size if sample_size > 0 else None)

        # Reload predictor if this is the active dataset
        from ml_model.predict import get_active_dataset
        if get_active_dataset() == dataset:
            from routes.detection import reload_predictor
            reload_predictor()

        return {
            "status": "success",
            "message": f"GRU+RF model trained on {dataset} dataset",
            "dataset": dataset,
            "accuracy": result["accuracy"],
            "backend": result["backend"],
            "trained_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@router.post("/switch-model")
async def switch_active_model(
    request: SwitchModelRequest,
    current_user: dict = Depends(get_current_user)
):
    """Switch the active model to one trained on a different dataset."""
    dataset = request.dataset.lower().strip()

    if dataset not in ["synthetic", "swat", "xiiotid"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid dataset: {dataset}. Choose from: synthetic, swat, xiiotid"
        )

    try:
        sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml_model"))
        from ml_model.predict import switch_model
        info = switch_model(dataset)

        # Reload the predictor in detection route
        from routes.detection import reload_predictor
        reload_predictor()

        return {
            "status": "success",
            "message": f"Switched to {dataset} model",
            **info
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Switch failed: {str(e)}")


@router.get("/models", response_model=ModelsListResponse)
async def list_models(current_user: dict = Depends(get_current_user)):
    """List all available trained models with their metadata."""
    try:
        sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml_model"))
        from ml_model.predict import list_available_models, get_active_dataset

        models = list_available_models()
        active = get_active_dataset()

        return ModelsListResponse(
            models=models,
            active_dataset=active
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")


@router.post("/reset-chain")
async def reset_chain(current_user: dict = Depends(get_current_user)):
    """Reset the blockchain and reinitialize."""
    try:
        from routes.detection import get_blockchain, reset_blockchain_instance
        bc = get_blockchain()
        bc.reset_chain()
        reset_blockchain_instance()
        return {
            "status": "success",
            "message": "Blockchain reset successfully",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reset failed: {str(e)}")


@router.post("/clear-logs")
async def clear_logs(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Clear all detection logs from the database."""
    try:
        db.query(DetectionLog).delete()
        db.commit()
        return {
            "status": "success",
            "message": "All logs cleared",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Clear failed: {str(e)}")


@router.post("/export")
async def export_data(
    request: ExportRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Export detection logs in CSV or JSON format."""
    logs = db.query(DetectionLog).order_by(DetectionLog.timestamp.desc()).all()

    if request.format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "id", "timestamp", "device_id", "attack_type", "confidence",
            "is_threat", "packet_size", "duration", "protocol", "src_port",
            "dst_port", "failed_attempts", "login_flag", "request_rate",
            "entropy_score", "block_hash"
        ])
        for log in logs:
            writer.writerow([
                log.id, log.timestamp.isoformat() if log.timestamp else "",
                log.device_id, log.attack_type, log.confidence,
                log.is_threat, log.packet_size, log.duration, log.protocol,
                log.src_port, log.dst_port, log.failed_attempts,
                log.login_flag, log.request_rate, log.entropy_score,
                log.block_hash or ""
            ])
        output.seek(0)
        return StreamingResponse(
            io.BytesIO(output.getvalue().encode()),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=qasb_ids_export.csv"}
        )

    elif request.format == "json":
        data = []
        for log in logs:
            data.append({
                "id": log.id,
                "timestamp": log.timestamp.isoformat() if log.timestamp else "",
                "device_id": log.device_id,
                "attack_type": log.attack_type,
                "confidence": log.confidence,
                "is_threat": log.is_threat,
                "packet_size": log.packet_size,
                "duration": log.duration,
                "protocol": log.protocol,
                "src_port": log.src_port,
                "dst_port": log.dst_port,
                "failed_attempts": log.failed_attempts,
                "login_flag": log.login_flag,
                "request_rate": log.request_rate,
                "entropy_score": log.entropy_score,
                "block_hash": log.block_hash
            })
        content = json.dumps(data, indent=2)
        return StreamingResponse(
            io.BytesIO(content.encode()),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=qasb_ids_export.json"}
        )

    else:
        # PDF fallback — return JSON with a note
        raise HTTPException(status_code=400, detail="Supported formats: csv, json")
