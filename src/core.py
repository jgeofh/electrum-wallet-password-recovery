"""Core Electrum wallet parser and password recovery engine."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional


# Electrum wallet storage constants
ELECTRUM_MAGIC = b'\x04\x00\xbf\xff'
SEED_KDF_ITERATIONS = 100000
SEED_SALT_LEN = 32
SEED_KEY_LEN = 32


@dataclass
class WalletEntry:
    """Parsed entry from an Electrum wallet file."""
    encrypted_seed: bytes
    salt: bytes
    iterations: int
    cipher: str  # AES-256-CBC or AES-256-GCM
    checksum: bytes


