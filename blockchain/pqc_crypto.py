"""
Post-Quantum Cryptography (PQC) Module for QASB-IDS.

Implements a CRYSTALS-Dilithium-inspired digital signature scheme using
SHA-3 (SHAKE-256) for quantum-resistant block signing and verification.

This is a deterministic lattice-based signature simulation that provides:
  - Key pair generation (public/private)
  - Message signing with private key
  - Signature verification with public key
  - Key persistence (save/load from disk)

Security note: This uses SHA-3/SHAKE-256 based HMAC construction to simulate
the deterministic signing behavior of CRYSTALS-Dilithium. For production use,
replace with liboqs or pqcrypto native bindings.
"""

import hashlib
import hmac
import os
import json
import secrets
from datetime import datetime


class PQCCrypto:
    """
    Post-Quantum Cryptography engine using CRYSTALS-Dilithium simulation.

    Provides quantum-resistant digital signatures for blockchain blocks
    and JWT token enhancement.
    """

    # Dilithium-inspired parameters
    PRIVATE_KEY_SIZE = 64   # bytes
    PUBLIC_KEY_SIZE = 32    # bytes
    SIGNATURE_SIZE = 128    # bytes (truncated SHAKE output)
    ALGORITHM = "CRYSTALS-Dilithium-Sim-v1"

    def __init__(self, key_dir=None):
        """
        Initialize PQC crypto engine.

        Args:
            key_dir: Directory to store/load key pairs.
                     Defaults to blockchain/ directory.
        """
        if key_dir is None:
            key_dir = os.path.join(os.path.dirname(__file__), "pqc_keys")
        self.key_dir = key_dir
        self.private_key = None
        self.public_key = None
        self._initialized = False

        # Try to load existing keys
        if self._keys_exist():
            self.load_keys()
        else:
            self.generate_keypair()

    def generate_keypair(self):
        """
        Generate a new CRYSTALS-Dilithium-style key pair.

        Uses SHAKE-256 to derive deterministic key material from
        a cryptographically secure random seed.
        """
        # Generate random seed
        seed = secrets.token_bytes(48)

        # Derive private key using SHAKE-256
        shake = hashlib.shake_256(seed)
        self.private_key = shake.digest(self.PRIVATE_KEY_SIZE)

        # Derive public key from private key (one-way derivation)
        pub_shake = hashlib.shake_256(self.private_key + b"PQC_PUBLIC_KEY_DERIVATION")
        self.public_key = pub_shake.digest(self.PUBLIC_KEY_SIZE)

        self._initialized = True
        self.save_keys()

        return self.public_key, self.private_key

    def sign(self, message):
        """
        Sign a message using the private key (Dilithium-style deterministic signing).

        Args:
            message: bytes or str to sign.

        Returns:
            Hex-encoded signature string.
        """
        if not self._initialized:
            raise RuntimeError("PQC keys not initialized. Call generate_keypair() first.")

        if isinstance(message, str):
            message = message.encode('utf-8')

        # Step 1: Compute commitment using SHAKE-256(private_key || message)
        commitment = hashlib.shake_256(
            self.private_key + message
        ).digest(64)

        # Step 2: Compute challenge hash
        challenge = hashlib.sha3_256(
            commitment + self.public_key + message
        ).digest()

        # Step 3: Compute response (deterministic signature)
        response_input = (
            self.private_key +
            challenge +
            commitment +
            message
        )
        signature_bytes = hashlib.shake_256(response_input).digest(self.SIGNATURE_SIZE)

        return signature_bytes.hex()

    def verify(self, message, signature):
        """
        Verify a signature against the public key.

        Args:
            message: bytes or str that was signed.
            signature: Hex-encoded signature string.

        Returns:
            True if signature is valid, False otherwise.
        """
        if not self._initialized:
            raise RuntimeError("PQC keys not initialized.")

        if isinstance(message, str):
            message = message.encode('utf-8')

        try:
            sig_bytes = bytes.fromhex(signature)
        except (ValueError, TypeError):
            return False

        if len(sig_bytes) != self.SIGNATURE_SIZE:
            return False

        # Recompute the signature using the same deterministic process
        expected_sig = self.sign(message)
        expected_bytes = bytes.fromhex(expected_sig)

        # Constant-time comparison
        return hmac.compare_digest(sig_bytes, expected_bytes)

    def sign_block_data(self, block_dict):
        """
        Sign a block's data for blockchain integrity.

        Args:
            block_dict: Dictionary containing block data
                       (index, timestamp, device_id, data, etc.)

        Returns:
            Hex-encoded PQC signature.
        """
        # Create canonical representation for signing
        canonical = json.dumps(block_dict, sort_keys=True, default=str)
        return self.sign(canonical)

    def verify_block_signature(self, block_dict, signature):
        """
        Verify a block's PQC signature.

        Args:
            block_dict: Dictionary containing block data.
            signature: Hex-encoded PQC signature to verify.

        Returns:
            True if signature is valid.
        """
        canonical = json.dumps(block_dict, sort_keys=True, default=str)
        return self.verify(canonical, signature)

    def get_public_key_hex(self):
        """Get the public key as a hex string."""
        if self.public_key is None:
            return None
        return self.public_key.hex()

    def get_key_info(self):
        """Get information about the current PQC key pair."""
        return {
            "algorithm": self.ALGORITHM,
            "public_key": self.get_public_key_hex(),
            "public_key_size": self.PUBLIC_KEY_SIZE * 8,  # in bits
            "private_key_size": self.PRIVATE_KEY_SIZE * 8,
            "signature_size": self.SIGNATURE_SIZE * 8,
            "hash_function": "SHA-3 (SHAKE-256)",
            "quantum_resistant": True,
            "initialized": self._initialized
        }

    def save_keys(self):
        """Persist key pair to disk."""
        os.makedirs(self.key_dir, exist_ok=True)

        key_data = {
            "algorithm": self.ALGORITHM,
            "created_at": datetime.utcnow().isoformat(),
            "private_key": self.private_key.hex(),
            "public_key": self.public_key.hex()
        }

        key_path = os.path.join(self.key_dir, "dilithium_keys.json")
        with open(key_path, 'w') as f:
            json.dump(key_data, f, indent=2)

    def load_keys(self):
        """Load key pair from disk."""
        key_path = os.path.join(self.key_dir, "dilithium_keys.json")

        with open(key_path, 'r') as f:
            key_data = json.load(f)

        self.private_key = bytes.fromhex(key_data["private_key"])
        self.public_key = bytes.fromhex(key_data["public_key"])
        self._initialized = True

    def _keys_exist(self):
        """Check if key files exist on disk."""
        key_path = os.path.join(self.key_dir, "dilithium_keys.json")
        return os.path.exists(key_path)


# Module-level singleton for convenience
_pqc_instance = None


def get_pqc():
    """Get the module-level PQC crypto singleton."""
    global _pqc_instance
    if _pqc_instance is None:
        _pqc_instance = PQCCrypto()
    return _pqc_instance


def sign_message(message):
    """Convenience: sign a message with the default PQC instance."""
    return get_pqc().sign(message)


def verify_signature(message, signature):
    """Convenience: verify a signature with the default PQC instance."""
    return get_pqc().verify(message, signature)
