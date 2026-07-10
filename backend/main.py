"""
QASB-IDS — Quantum-Aware Secure Blockchain Intrusion Detection System
FastAPI Main Application Entry Point
"""

import os
import sys

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, BACKEND_DIR)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "ml_model"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import ALLOWED_ORIGINS, SERVER_START_TIME
from core.security import hash_password
from models.database import init_db, SessionLocal, User
from routes import auth, detection, stats, logs, analytics, settings

# Create FastAPI app
app = FastAPI(
    title="QASB-IDS API",
    description="Quantum-Aware Secure Blockchain Intrusion Detection System for Industrial IoT",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(detection.router)
app.include_router(stats.router)
app.include_router(logs.router)
app.include_router(analytics.router)
app.include_router(settings.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database and seed default data."""
    print("=" * 60)
    print("QASB-IDS Server Starting...")
    print("=" * 60)

    # Initialize database
    init_db()
    print("[OK] Database initialized")

    # Create default admin user if not exists
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == "admin").first()
        if not existing:
            admin_user = User(
                username="admin",
                hashed_password=hash_password("admin123"),
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print("[OK] Default admin user created (admin/admin123)")
        else:
            print("[OK] Admin user exists")
    finally:
        db.close()

    # Try to load ML model
    try:
        from ml_model.predict import load_model
        load_model()
        print("[OK] ML model loaded")
    except Exception as e:
        print(f"[WARN] ML model not loaded: {e}")
        print("  Run 'python ml_model/generate_data.py' and 'python ml_model/train.py' first")

    # Initialize blockchain
    try:
        from routes.detection import get_blockchain
        bc = get_blockchain()
        print(f"[OK] Blockchain initialized ({len(bc.chain)} blocks)")
    except Exception as e:
        print(f"[WARN] Blockchain init issue: {e}")

    print("=" * 60)
    print("QASB-IDS Server Ready!")
    print("  API Docs: http://localhost:8000/docs")
    print("  Frontend: http://localhost:5173")
    print("=" * 60)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "QASB-IDS API",
        "version": "1.0.0",
        "description": "Quantum-Aware Secure Blockchain Intrusion Detection System",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
