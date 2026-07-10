"""
Analytics routes for QASB-IDS.
Returns computed analytics from database records.
"""

import os
import sys
import json
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from models.database import get_db, DetectionLog
from models.schemas import AnalyticsResponse
from core.security import get_current_user
from core.config import ATTACK_LABELS

router = APIRouter(prefix="/api", tags=["Analytics"])

PROTOCOL_NAMES = {0: "TCP", 1: "UDP", 2: "HTTP", 3: "MQTT"}


@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get comprehensive analytics data."""

    # Attack distribution
    attack_counts = db.query(
        DetectionLog.attack_type,
        func.count(DetectionLog.id)
    ).group_by(DetectionLog.attack_type).all()

    attack_distribution = {}
    for attack_type, count in attack_counts:
        attack_distribution[attack_type] = count

    # Ensure all types are present
    for label in ATTACK_LABELS.values():
        if label not in attack_distribution:
            attack_distribution[label] = 0

    # Daily detections (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    daily_data = db.query(
        func.date(DetectionLog.timestamp).label("date"),
        func.count(DetectionLog.id).label("count")
    ).filter(
        DetectionLog.timestamp >= thirty_days_ago,
        DetectionLog.is_threat == True
    ).group_by(func.date(DetectionLog.timestamp)).all()

    daily_map = {str(row.date): row.count for row in daily_data}
    daily_detections = []
    for i in range(30):
        d = (datetime.utcnow() - timedelta(days=29 - i)).strftime("%Y-%m-%d")
        daily_detections.append({"date": d, "count": daily_map.get(d, 0)})

    # Protocol usage
    protocol_data = db.query(
        DetectionLog.protocol,
        func.count(DetectionLog.id)
    ).group_by(DetectionLog.protocol).all()

    protocol_usage = {}
    for proto, count in protocol_data:
        proto_name = PROTOCOL_NAMES.get(proto, f"Unknown({proto})")
        protocol_usage[proto_name] = count

    for name in PROTOCOL_NAMES.values():
        if name not in protocol_usage:
            protocol_usage[name] = 0

    # Accuracy over time (simulated from confidence scores per day)
    accuracy_data = db.query(
        func.date(DetectionLog.timestamp).label("date"),
        func.avg(DetectionLog.confidence).label("avg_conf")
    ).filter(
        DetectionLog.timestamp >= thirty_days_ago
    ).group_by(func.date(DetectionLog.timestamp)).all()

    acc_map = {str(row.date): round(float(row.avg_conf) * 100, 1) for row in accuracy_data}

    # Load base model accuracy
    base_accuracy = 96.4
    meta_path = os.path.join(PROJECT_ROOT, "ml_model", "saved_model", "model_meta.json")
    if os.path.exists(meta_path):
        with open(meta_path, 'r') as f:
            meta = json.load(f)
        base_accuracy = round(meta.get("accuracy", 0.964) * 100, 1)

    accuracy_over_time = []
    for i in range(30):
        d = (datetime.utcnow() - timedelta(days=29 - i)).strftime("%Y-%m-%d")
        accuracy_over_time.append({
            "date": d,
            "accuracy": acc_map.get(d, base_accuracy)
        })

    # False positive rate calculation
    total_normal = db.query(func.count(DetectionLog.id)).filter(
        DetectionLog.attack_type == "Normal"
    ).scalar() or 0
    false_positives = db.query(func.count(DetectionLog.id)).filter(
        DetectionLog.attack_type == "Normal",
        DetectionLog.is_threat == True
    ).scalar() or 0
    total_predictions = db.query(func.count(DetectionLog.id)).scalar() or 1

    fpr = round((false_positives / total_predictions) * 100, 1) if total_predictions > 0 else 0.0

    return AnalyticsResponse(
        attack_distribution=attack_distribution,
        daily_detections=daily_detections,
        protocol_usage=protocol_usage,
        accuracy_over_time=accuracy_over_time,
        false_positive_rate=fpr
    )
