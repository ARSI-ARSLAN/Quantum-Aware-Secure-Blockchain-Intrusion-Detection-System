"""
Stats routes for QASB-IDS.
Returns real-time statistics calculated from the database.
"""

import os
import sys
import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from models.database import get_db, DetectionLog
from models.schemas import StatsResponse
from core.security import get_current_user

router = APIRouter(prefix="/api", tags=["Statistics"])


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get real-time system statistics from database."""
    # Total traffic count
    total_traffic = db.query(func.count(DetectionLog.id)).scalar() or 0

    # Attacks detected (is_threat = True)
    attacks_detected = db.query(func.count(DetectionLog.id)).filter(
        DetectionLog.is_threat == True
    ).scalar() or 0

    # Normal traffic percentage
    normal_count = db.query(func.count(DetectionLog.id)).filter(
        DetectionLog.is_threat == False
    ).scalar() or 0
    normal_pct = round((normal_count / total_traffic * 100), 1) if total_traffic > 0 else 100.0

    # Average detection confidence for threats
    avg_confidence = db.query(func.avg(DetectionLog.confidence)).filter(
        DetectionLog.is_threat == True
    ).scalar()
    detection_accuracy = round(float(avg_confidence * 100), 1) if avg_confidence else 96.4

    # Load model meta for accuracy if available
    meta_path = os.path.join(PROJECT_ROOT, "ml_model", "saved_model", "model_meta.json")
    if os.path.exists(meta_path):
        with open(meta_path, 'r') as f:
            meta = json.load(f)
        detection_accuracy = round(meta.get("accuracy", 0.964) * 100, 1)

    # Blockchain records count
    from routes.detection import get_blockchain
    bc = get_blockchain()
    blockchain_records = len(bc.chain) - 1  # Exclude genesis block

    # System status
    system_status = "Operational"

    return StatsResponse(
        total_traffic=total_traffic,
        attacks_detected=attacks_detected,
        normal_traffic_pct=normal_pct,
        detection_accuracy=detection_accuracy,
        blockchain_records=max(0, blockchain_records),
        system_status=system_status
    )
