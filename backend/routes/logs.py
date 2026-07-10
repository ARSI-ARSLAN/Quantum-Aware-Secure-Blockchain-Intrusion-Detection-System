"""
Blockchain logs routes for QASB-IDS.
Returns paginated blockchain blocks.
"""

import os
import sys
import math

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from models.database import get_db
from models.schemas import LogsResponse, LogEntry
from core.security import get_current_user

router = APIRouter(prefix="/api", tags=["Logs"])


@router.get("/logs", response_model=LogsResponse)
async def get_logs(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """Get paginated blockchain logs."""
    from routes.detection import get_blockchain
    bc = get_blockchain()

    all_blocks = bc.get_all_blocks()
    # Reverse to show newest first, skip genesis block
    all_blocks = list(reversed(all_blocks[1:])) if len(all_blocks) > 1 else []

    total = len(all_blocks)
    total_pages = math.ceil(total / limit) if total > 0 else 1

    # Paginate
    start = (page - 1) * limit
    end = start + limit
    page_blocks = all_blocks[start:end]

    # Convert to log entries
    logs = []
    for block in page_blocks:
        # Validate individual block hash
        from blockchain.block import Block
        b = Block.from_dict(block)
        is_valid = b.hash == b.calculate_hash()

        logs.append(LogEntry(
            index=block["index"],
            timestamp=block["timestamp"],
            device_id=block["device_id"],
            attack_type=block["attack_type"],
            confidence=block["confidence"],
            hash=block["hash"],
            previous_hash=block["previous_hash"],
            is_valid=is_valid,
            data=block.get("data"),
            pqc_signature=block.get("pqc_signature"),
            merkle_root=block.get("merkle_root")
        ))

    return LogsResponse(
        logs=logs,
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages
    )
