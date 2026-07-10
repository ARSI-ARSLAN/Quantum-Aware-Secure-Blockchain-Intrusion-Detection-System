"""
Pydantic schemas for QASB-IDS API request/response models.
"""

from pydantic import BaseModel
from typing import Optional, Dict, List, Any
from datetime import datetime


# Auth schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Detection schemas
class PredictRequest(BaseModel):
    packet_size: int
    duration: float
    protocol: int
    src_port: int
    dst_port: int
    failed_attempts: int
    login_flag: int
    request_rate: float
    entropy_score: float


class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    is_threat: bool
    block_hash: Optional[str] = None
    device_id: str
    timestamp: str
    all_probabilities: Optional[Dict[str, float]] = None
    features: Optional[Dict[str, Any]] = None
    dataset: Optional[str] = None


class SimulateRequest(BaseModel):
    attack_type: str = "normal"


# Stats schemas
class StatsResponse(BaseModel):
    total_traffic: int
    attacks_detected: int
    normal_traffic_pct: float
    detection_accuracy: float
    blockchain_records: int
    system_status: str


# Log schemas
class LogEntry(BaseModel):
    index: int
    timestamp: str
    device_id: str
    attack_type: str
    confidence: float
    hash: str
    previous_hash: str
    is_valid: bool
    data: Optional[Dict[str, Any]] = None
    pqc_signature: Optional[str] = None
    merkle_root: Optional[str] = None


class LogsResponse(BaseModel):
    logs: List[LogEntry]
    total: int
    page: int
    limit: int
    total_pages: int


# Analytics schemas
class AnalyticsResponse(BaseModel):
    attack_distribution: Dict[str, int]
    daily_detections: List[Dict[str, Any]]
    protocol_usage: Dict[str, int]
    accuracy_over_time: List[Dict[str, Any]]
    false_positive_rate: float


# Settings schemas
class ExportRequest(BaseModel):
    format: str = "json"  # "csv", "json", or "pdf"


class HealthResponse(BaseModel):
    status: str
    uptime: str
    model: str
    blockchain_valid: bool
    total_blocks: int
    db_records: int
    active_dataset: Optional[str] = None
    merkle_root: Optional[str] = None
    pqc_security: Optional[Dict[str, Any]] = None


# Model management schemas
class RetrainRequest(BaseModel):
    dataset: str = "synthetic"
    sample_size: int = 50000


class SwitchModelRequest(BaseModel):
    dataset: str


class ModelInfoResponse(BaseModel):
    dataset: str
    accuracy: float
    loss: float
    backend: str
    trained_at: str
    samples: int
    num_features: int
    num_classes: int
    is_active: bool
    status: str


class ModelsListResponse(BaseModel):
    models: List[ModelInfoResponse]
    active_dataset: str
