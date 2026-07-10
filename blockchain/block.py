"""
Block class for QASB-IDS Blockchain.
Each block stores an intrusion detection event with:
  - SHA-3 (sha3_256) quantum-resistant hash integrity
  - CRYSTALS-Dilithium PQC digital signature
  - Merkle root for data integrity verification
"""

import hashlib
import json
from datetime import datetime


class Block:
    def __init__(self, index, device_id, attack_type, confidence, data,
                 previous_hash, nonce=0, timestamp=None, block_hash=None,
                 pqc_signature=None, merkle_root=None):
        self.index = index
        self.timestamp = timestamp or datetime.utcnow().isoformat()
        self.device_id = device_id
        self.attack_type = attack_type
        self.confidence = confidence
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.merkle_root = merkle_root or self._compute_merkle_root()
        self.pqc_signature = pqc_signature  # CRYSTALS-Dilithium signature
        self.hash = block_hash or self.calculate_hash()

    def calculate_hash(self):
        """Calculate SHA-3 (sha3_256) quantum-resistant hash of block contents."""
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "device_id": self.device_id,
            "attack_type": self.attack_type,
            "confidence": self.confidence,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "merkle_root": self.merkle_root
        }, sort_keys=True, default=str)
        return hashlib.sha3_256(block_string.encode()).hexdigest()

    def _compute_merkle_root(self):
        """Compute Merkle root hash of block data fields for integrity verification."""
        # Collect all data leaves
        leaves = []
        if isinstance(self.data, dict):
            for key in sorted(self.data.keys()):
                leaf = f"{key}:{self.data[key]}"
                leaves.append(hashlib.sha3_256(leaf.encode()).hexdigest())
        else:
            leaves.append(hashlib.sha3_256(str(self.data).encode()).hexdigest())

        # Add core block metadata as leaves
        leaves.append(hashlib.sha3_256(str(self.index).encode()).hexdigest())
        leaves.append(hashlib.sha3_256(str(self.device_id).encode()).hexdigest())
        leaves.append(hashlib.sha3_256(str(self.attack_type).encode()).hexdigest())

        if not leaves:
            return hashlib.sha3_256(b"empty").hexdigest()

        # Build Merkle tree bottom-up
        while len(leaves) > 1:
            if len(leaves) % 2 == 1:
                leaves.append(leaves[-1])  # duplicate last leaf if odd
            next_level = []
            for i in range(0, len(leaves), 2):
                combined = leaves[i] + leaves[i + 1]
                next_level.append(hashlib.sha3_256(combined.encode()).hexdigest())
            leaves = next_level

        return leaves[0]

    def get_signable_data(self):
        """Get the canonical data dict used for PQC signing."""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "device_id": self.device_id,
            "attack_type": self.attack_type,
            "confidence": self.confidence,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "hash": self.hash
        }

    def sign_block(self, pqc_crypto):
        """Sign this block using PQC CRYSTALS-Dilithium."""
        signable = self.get_signable_data()
        self.pqc_signature = pqc_crypto.sign_block_data(signable)
        return self.pqc_signature

    def verify_signature(self, pqc_crypto):
        """Verify this block's PQC signature."""
        if not self.pqc_signature:
            return False
        signable = self.get_signable_data()
        return pqc_crypto.verify_block_signature(signable, self.pqc_signature)

    def mine_block(self, difficulty=2):
        """Optimized proof of work — find hash with leading zeros using SHA-3."""
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()
        return self.hash

    def to_dict(self):
        """Serialize block to dictionary."""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "device_id": self.device_id,
            "attack_type": self.attack_type,
            "confidence": self.confidence,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
            "nonce": self.nonce,
            "merkle_root": self.merkle_root,
            "pqc_signature": self.pqc_signature
        }

    @classmethod
    def from_dict(cls, d):
        """Deserialize block from dictionary."""
        return cls(
            index=d["index"],
            device_id=d["device_id"],
            attack_type=d["attack_type"],
            confidence=d["confidence"],
            data=d["data"],
            previous_hash=d["previous_hash"],
            nonce=d.get("nonce", 0),
            timestamp=d.get("timestamp"),
            block_hash=d.get("hash"),
            pqc_signature=d.get("pqc_signature"),
            merkle_root=d.get("merkle_root")
        )

    def __repr__(self):
        signed = "signed" if self.pqc_signature else "unsigned"
        return f"Block(#{self.index}, {self.attack_type}, {signed}, hash={self.hash[:8]}...)"
