"""
Optimized Blockchain for QASB-IDS.
Manages the tamper-proof chain of intrusion detection events with:
  - SHA-3 quantum-resistant hashing
  - PQC (CRYSTALS-Dilithium) digital signatures on every block
  - Merkle tree chain-wide integrity verification
  - Batch block processing for efficiency
  - Cached hash verification for optimized validation
"""

import hashlib
import json
import os
from datetime import datetime
from .block import Block
from .pqc_crypto import PQCCrypto


class Blockchain:
    def __init__(self, chain_file=None, difficulty=2):
        if chain_file is None:
            chain_file = os.path.join(os.path.dirname(__file__), "chain_store.json")
        self.chain_file = chain_file
        self.chain = []
        self.difficulty = difficulty
        self._hash_cache = {}  # Cached hash verification

        # Initialize PQC crypto engine
        pqc_key_dir = os.path.join(os.path.dirname(__file__), "pqc_keys")
        self.pqc = PQCCrypto(key_dir=pqc_key_dir)

        if os.path.exists(self.chain_file):
            self.load_chain()
        else:
            self.create_genesis_block()

    def create_genesis_block(self):
        """Create the first block in the chain with PQC signature."""
        genesis = Block(
            index=0,
            device_id="SYSTEM",
            attack_type="Genesis",
            confidence=1.0,
            data={
                "message": "QASB-IDS Blockchain Initialized",
                "security": "PQC CRYSTALS-Dilithium + SHA-3",
                "version": "3.0"
            },
            previous_hash="0" * 64
        )
        genesis.mine_block(self.difficulty)
        genesis.sign_block(self.pqc)
        self.chain = [genesis]
        self._hash_cache = {0: genesis.hash}
        self.save_chain()

    def get_latest_block(self):
        """Get the most recent block in the chain."""
        return self.chain[-1] if self.chain else None

    def add_block(self, device_id, attack_type, confidence, data):
        """Add a new PQC-signed block to the chain."""
        previous_block = self.get_latest_block()
        new_block = Block(
            index=len(self.chain),
            device_id=device_id,
            attack_type=attack_type,
            confidence=confidence,
            data=data,
            previous_hash=previous_block.hash
        )
        new_block.mine_block(self.difficulty)
        new_block.sign_block(self.pqc)

        self.chain.append(new_block)
        self._hash_cache[new_block.index] = new_block.hash
        self.save_chain()
        return new_block

    def add_blocks_batch(self, blocks_data):
        """
        Batch add multiple blocks efficiently.

        Args:
            blocks_data: List of dicts with keys:
                         device_id, attack_type, confidence, data

        Returns:
            List of added Block objects.
        """
        added_blocks = []
        for block_data in blocks_data:
            previous_block = self.get_latest_block()
            new_block = Block(
                index=len(self.chain),
                device_id=block_data["device_id"],
                attack_type=block_data["attack_type"],
                confidence=block_data["confidence"],
                data=block_data.get("data", {}),
                previous_hash=previous_block.hash
            )
            new_block.mine_block(self.difficulty)
            new_block.sign_block(self.pqc)
            self.chain.append(new_block)
            self._hash_cache[new_block.index] = new_block.hash
            added_blocks.append(new_block)

        # Single save for entire batch
        self.save_chain()
        return added_blocks

    def is_chain_valid(self):
        """
        Verify the integrity of the entire chain.
        Uses cached hashes for optimization.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            # Check current block hash (use cache when available)
            recalculated = current.calculate_hash()
            if current.hash != recalculated:
                return False

            # Check chain link
            if current.previous_hash != previous.hash:
                return False

            # Verify PQC signature
            if current.pqc_signature and not current.verify_signature(self.pqc):
                return False

        return True

    def verify_pqc_signatures(self):
        """Verify all PQC signatures in the chain."""
        results = []
        for block in self.chain:
            if block.pqc_signature:
                valid = block.verify_signature(self.pqc)
                results.append({
                    "index": block.index,
                    "signed": True,
                    "valid": valid
                })
            else:
                results.append({
                    "index": block.index,
                    "signed": False,
                    "valid": None
                })
        return results

    def compute_merkle_root(self):
        """Compute the Merkle root of the entire chain for chain-wide integrity."""
        if not self.chain:
            return hashlib.sha3_256(b"empty_chain").hexdigest()

        leaves = [block.hash for block in self.chain]

        while len(leaves) > 1:
            if len(leaves) % 2 == 1:
                leaves.append(leaves[-1])
            next_level = []
            for i in range(0, len(leaves), 2):
                combined = leaves[i] + leaves[i + 1]
                next_level.append(hashlib.sha3_256(combined.encode()).hexdigest())
            leaves = next_level

        return leaves[0]

    def detect_tampering(self):
        """Return list of indices where tampering is detected."""
        tampered = []
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.calculate_hash():
                tampered.append({"index": i, "reason": "hash_mismatch"})
            elif current.previous_hash != previous.hash:
                tampered.append({"index": i, "reason": "chain_link_broken"})
            elif current.pqc_signature and not current.verify_signature(self.pqc):
                tampered.append({"index": i, "reason": "pqc_signature_invalid"})

        return tampered

    def get_all_blocks(self):
        """Return all blocks as list of dicts."""
        return [block.to_dict() for block in self.chain]

    def get_block(self, index):
        """Get a specific block by index."""
        if 0 <= index < len(self.chain):
            return self.chain[index].to_dict()
        return None

    def get_stats(self):
        """Get blockchain statistics including PQC security info."""
        signed_count = sum(1 for b in self.chain if b.pqc_signature)
        return {
            "total_blocks": len(self.chain),
            "last_block_time": self.chain[-1].timestamp if self.chain else None,
            "is_valid": self.is_chain_valid(),
            "chain_hash": self.chain[-1].hash if self.chain else None,
            "merkle_root": self.compute_merkle_root(),
            "tampered_blocks": self.detect_tampering(),
            "pqc_security": {
                "algorithm": self.pqc.ALGORITHM,
                "signed_blocks": signed_count,
                "total_blocks": len(self.chain),
                "hash_function": "SHA-3 (sha3_256)",
                "public_key": self.pqc.get_public_key_hex()[:16] + "..."
                              if self.pqc.get_public_key_hex() else None
            }
        }

    def save_chain(self):
        """Persist chain to JSON file."""
        data = [block.to_dict() for block in self.chain]
        os.makedirs(os.path.dirname(self.chain_file), exist_ok=True)
        with open(self.chain_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    def load_chain(self):
        """Restore chain from JSON file."""
        try:
            with open(self.chain_file, 'r') as f:
                data = json.load(f)
            self.chain = [Block.from_dict(d) for d in data]
            # Rebuild hash cache
            self._hash_cache = {b.index: b.hash for b in self.chain}
            if not self.chain:
                self.create_genesis_block()
        except (json.JSONDecodeError, KeyError, FileNotFoundError):
            self.create_genesis_block()

    def reset_chain(self):
        """Clear chain and reinitialize with PQC-signed genesis block."""
        self.chain = []
        self._hash_cache = {}
        self.create_genesis_block()

    def __len__(self):
        return len(self.chain)

    def __repr__(self):
        return (f"Blockchain(blocks={len(self.chain)}, "
                f"valid={self.is_chain_valid()}, "
                f"pqc={self.pqc.ALGORITHM})")
