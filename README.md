# QASB-IDS — Quantum-Aware Secure Blockchain Intrusion Detection System

> A full-stack cybersecurity platform for **Industrial IoT (IIoT)** networks featuring real-time intrusion detection, post-quantum cryptography, and a tamper-proof blockchain audit trail.

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Training the ML Model](#training-the-ml-model)
- [API Reference](#api-reference)
- [ML Model Details](#ml-model-details)
- [Blockchain & PQC Security](#blockchain--pqc-security)
- [Datasets](#datasets)
- [Default Credentials](#default-credentials)

---

## Overview

**QASB-IDS v3.0** is an academic demonstration of a production-grade IDS pipeline. It combines:

- A **GRU + Random Forest hybrid** model that classifies network traffic into attack categories (DoS, Injection, Malware, Suspicious, Normal)
- A **SHA-3 hashed blockchain** that stores tamper-proof records of every detected threat
- **CRYSTALS-Dilithium** (NIST PQC standard) signatures on every blockchain block and JWT token
- A **React + Vite** dashboard for live monitoring, analytics, attack simulation, and model management

---

## Architecture

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   React + Vite   │────▶│    FastAPI        │────▶│   GRU + RF       │
│   (Frontend)     │◀────│    (Backend)      │◀────│   Hybrid Model   │
│   Port: 5173     │     │    Port: 8000     │     │   (Inference)    │
└──────────────────┘     └────────┬─────────┘     └──────────────────┘
                                  │
                     ┌────────────┼────────────┐
                     │            │            │
               ┌─────▼───┐  ┌────▼─────┐  ┌───▼──────────┐
               │ SQLite   │  │   PQC    │  │   Traffic    │
               │   DB     │  │Blockchain│  │  Simulator   │
               │          │  │SHA-3+Dil │  │              │
               └─────────┘  └──────────┘  └──────────────┘
```

**Data flow:**
1. Traffic features are submitted via the API or the built-in attack simulator
2. GRU extracts a 64-dim temporal embedding; Random Forest classifies it
3. Threats are mined into a SHA-3 + Dilithium-signed blockchain block
4. All predictions are logged to SQLite and streamed to the React dashboard

---

## Features

- **Real-Time Intrusion Detection** — GRU+RF hybrid model classifies IIoT traffic
- **Multi-Dataset Training** — SWaT testbed, X-IIoTID, and synthetic data
- **Live Model Switching** — Hot-swap the active model at runtime from the UI
- **PQC Blockchain Ledger** — SHA-3 hashing + CRYSTALS-Dilithium signed blocks
- **Merkle Tree Integrity** — Per-block and chain-wide Merkle root verification
- **Live Monitor Dashboard** — Auto-refreshes every 3 seconds
- **Attack Simulator** — Inject DoS, SQL Injection, Malware, and Suspicious traffic
- **Analytics** — Interactive Recharts visualizations for threat trends
- **PQC-Enhanced JWT Auth** — Dilithium signature embedded in every token
- **Data Export** — Download logs as CSV or JSON

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS, Recharts, Lucide Icons |
| Backend | Python 3.10+, FastAPI, SQLAlchemy, Uvicorn |
| ML Model | GRU + Random Forest (TensorFlow/Keras + scikit-learn) |
| Blockchain | SHA-3 (`sha3_256`), Merkle Trees, Proof-of-Work |
| PQC Security | CRYSTALS-Dilithium (simulated), SHAKE-256 |
| Auth | JWT (HS512) + PQC Dilithium signatures, bcrypt |
| Database | SQLite |

---

## Project Structure

```
QASB-IDS-WEB/
├── backend/
│   ├── main.py                  # FastAPI entry point
│   ├── requirements.txt         # Python dependencies
│   ├── core/
│   │   ├── config.py            # JWT + PQC configuration
│   │   └── security.py          # Password hashing, PQC-enhanced JWT
│   ├── models/
│   │   ├── database.py          # SQLAlchemy ORM models
│   │   └── schemas.py           # Pydantic request/response schemas
│   └── routes/
│       ├── auth.py              # Login, current user
│       ├── detection.py         # Predict + Simulate
│       ├── stats.py             # Dashboard statistics
│       ├── logs.py              # Blockchain log viewer (PQC fields)
│       ├── analytics.py         # Attack distribution, daily charts
│       └── settings.py          # Model retrain/switch, export, reset
│
├── ml_model/
│   ├── generate_data.py         # Synthetic dataset generator
│   ├── preprocess.py            # Multi-dataset feature scaling
│   ├── train.py                 # GRU+RF hybrid training pipeline
│   ├── predict.py               # Inference + runtime model switching
│   ├── evaluate.py              # Accuracy, F1, classification report
│   ├── swat_adapter.py          # SWaT dataset loader/preprocessor
│   ├── xiiotid_adapter.py       # X-IIoTID dataset loader/preprocessor
│   └── saved_model/             # Trained artifacts (*.h5, *.pkl, *.json)
│
├── blockchain/
│   ├── block.py                 # Block definition (SHA-3 + PQC sig)
│   ├── blockchain.py            # Chain with Merkle tree + batch ops
│   ├── pqc_crypto.py            # CRYSTALS-Dilithium implementation
│   └── pqc_keys/                # Persistent Dilithium key pairs
│
├── simulation/
│   └── traffic_generator.py     # Programmatic traffic simulation
│
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       ├── index.css
│       ├── api/axios.js          # Axios instance with auth interceptor
│       ├── context/AuthContext.jsx
│       ├── components/           # Navbar, Sidebar, StatCard, AlertBadge
│       └── pages/                # Dashboard, LiveMonitor, Logs, Analytics,
│                                 # Simulate, Settings, Login
│
├── .env.example                  # Environment variable template
├── QASB_IDS_Documentation.txt   # Full technical documentation
└── README.md
```

---

## Installation & Setup

### Prerequisites

- Python **3.10+**
- Node.js **18+** and npm
- *(Optional)* TensorFlow 2.x for GRU training

---

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/QASB-IDS-WEB.git
cd QASB-IDS-WEB
```

---

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env if you want to change the secret key or default credentials
```

---

### 3. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

---

### 4. Train the ML Model

```bash
cd ../ml_model

# Quick start — synthetic data (recommended first run)
python generate_data.py
python train.py --dataset synthetic

# Real-world datasets (requires dataset CSV files in datasets/)
python train.py --dataset swat     --sample-size 50000
python train.py --dataset xiiotid  --sample-size 50000

# Train everything
python train.py --dataset all --sample-size 50000
```

Trained artifacts are saved to `ml_model/saved_model/`.

---

### 5. Start the Backend

```bash
cd ../backend
uvicorn main:app --reload --port 8000
```

- API base: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`

---

### 6. Start the Frontend

```bash
cd ../frontend
npm install
npm run dev
```

Dashboard: `http://localhost:5173`

---

## Default Credentials

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `admin123` |

> Change these in your `.env` file before deploying.

---

## Training the ML Model

```bash
python train.py --dataset <name> [--sample-size <N>]
```

| Flag | Options | Default |
|------|---------|---------|
| `--dataset` | `synthetic`, `swat`, `xiiotid`, `all` | `synthetic` |
| `--sample-size` | Any integer (`0` = full dataset) | `0` |

Each training run saves four files per dataset:

```
{dataset}_gru.h5       — GRU feature extractor (Keras)
{dataset}_rf.pkl       — Random Forest classifier (pickle)
{dataset}_scaler.pkl   — StandardScaler for normalization
{dataset}_meta.json    — Metadata (accuracy, backend, feature count)
```

Evaluate a trained model:

```bash
python evaluate.py --dataset synthetic
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/login` | Authenticate — returns PQC-enhanced JWT |
| `GET` | `/api/auth/me` | Get current user info |
| `POST` | `/api/predict` | Run GRU+RF prediction on traffic features |
| `POST` | `/api/simulate` | Simulate a specific attack type |
| `GET` | `/api/stats` | Dashboard statistics |
| `GET` | `/api/logs` | Paginated blockchain logs with PQC signatures |
| `GET` | `/api/analytics` | Attack distribution and daily detection charts |
| `GET` | `/api/health` | System health (PQC status, Merkle root, model) |
| `GET` | `/api/models` | List all trained model artifacts |
| `POST` | `/api/retrain` | Trigger GRU+RF training on a dataset |
| `POST` | `/api/switch-model` | Hot-swap the active inference model |
| `POST` | `/api/reset-chain` | Reset the blockchain |
| `POST` | `/api/clear-logs` | Clear all detection logs |
| `POST` | `/api/export` | Export logs as CSV or JSON |

Full interactive docs available at `/docs` when the backend is running.

---

## ML Model Details

### Architecture

```
Input (batch, 1, N_features)
  → GRU(128, return_sequences=True, dropout=0.2)
  → GRU(64, dropout=0.2)
  → Dense(64, ReLU)  ← "gru_embedding" layer
  → Dropout(0.3)
  → Dense(N_classes, Softmax)
```

The 64-dim `gru_embedding` vector is extracted and fed into:

```
RandomForest(n_estimators=200, max_depth=20, n_jobs=-1)
```

**Fallback:** when TensorFlow is not installed, the system automatically falls back to a Random Forest-only classifier.

### Training Results

| Dataset | Features | Classes | Accuracy |
|---------|----------|---------|----------|
| Synthetic IIoT | 9 | 5 | **99.85%** |
| SWaT Testbed | 51 | 2 | **99.40%** |
| X-IIoTID | 58 | 10 | **96.00%** |

---

## Blockchain & PQC Security

### Block Structure

| Field | Description |
|-------|-------------|
| `index` | Sequential block number |
| `timestamp` | ISO 8601 creation time |
| `device_id` | Source IIoT device |
| `attack_type` | Detected attack class |
| `confidence` | ML model confidence (0–1) |
| `previous_hash` | SHA-3 hash of the prior block |
| `hash` | SHA-3 hash of this block |
| `nonce` | Proof-of-work nonce |
| `merkle_root` | Merkle root of block data fields |
| `pqc_signature` | CRYSTALS-Dilithium digital signature |

### PQC (CRYSTALS-Dilithium)

- **Key sizes**: private 512-bit, public 256-bit, signature 1024-bit
- **Hash**: SHA-3 / SHAKE-256
- **Applied to**: every blockchain block + every JWT token
- **Keys** are auto-generated on first run and persisted in `blockchain/pqc_keys/`

---

## Datasets

The large dataset CSV files are **not included** in this repository due to size. Download them separately and place them in `datasets/`:

| Dataset | Expected path | Size |
|---------|--------------|------|
| SWaT | `datasets/SWaT/merged.csv` | ~407 MB |
| X-IIoTID | `datasets/X-IIoTID dataset/X-IIoTID dataset.csv` | ~339 MB |

The synthetic dataset is generated automatically by `python generate_data.py` and requires no external files.

---

## License

This project is built for **academic and research purposes**.

---

**QASB-IDS v3.0** — GRU+RF | PQC CRYSTALS-Dilithium | SHA-3 Blockchain | Industrial IoT Security Research
