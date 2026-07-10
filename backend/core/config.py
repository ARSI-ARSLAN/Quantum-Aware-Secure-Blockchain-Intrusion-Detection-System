"""
Application configuration and constants for QASB-IDS.
"""

import os
from datetime import datetime

# Base directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
ML_MODEL_DIR = os.path.join(PROJECT_ROOT, "ml_model")
BLOCKCHAIN_DIR = os.path.join(PROJECT_ROOT, "blockchain")
SIMULATION_DIR = os.path.join(PROJECT_ROOT, "simulation")

# JWT Settings
SECRET_KEY = os.getenv("SECRET_KEY", "qasb-ids-super-secret-key-2024-quantum-secure")
ALGORITHM = "HS512"  # Upgraded for quantum resistance
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# PQC Settings
PQC_ALGORITHM = "CRYSTALS-Dilithium-Sim-v1"
PQC_HASH_FUNCTION = "SHA-3 (SHAKE-256)"
BLOCKCHAIN_HASH = "sha3_256"

# Database
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'qasb_ids.db')}"

# Default admin credentials
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"

# Detection
DETECTION_THRESHOLD = 0.75
ATTACK_LABELS = {
    0: "Normal",
    1: "DoS Attack",
    2: "Injection Attack",
    3: "Malware",
    4: "Suspicious Activity"
}

# CORS
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000"
]

# Server start time (for uptime tracking)
SERVER_START_TIME = datetime.utcnow()

# API prefix
API_PREFIX = "/api"
