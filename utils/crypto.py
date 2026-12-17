# utils/crypto.py
"""Small cryptographic helpers shared by the whole project."""

import hashlib
import json


def calculate_hash(data) -> str:
    """SHA-256 of any JSON-serialisable object (keys sorted for determinism)."""
    encoded = json.dumps(data, sort_keys=True).encode()
    return hashlib.sha256(encoded).hexdigest()


def validate_proof(block_hash: str, difficulty: int) -> bool:
    """Proof-of-Work check: hash must start with `difficulty` zeros."""
    return block_hash.startswith("0" * difficulty)
