"""Unit tests for the electrum-passrecover core engine."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core import (
    WalletEntry,
    attempt_recovery,
    derive_key_pbkdf2,
    derive_key_scrypt,
    load_wordlist,
    parse_wallet_file,
    run_recovery,
    SEED_KDF_ITERATIONS,
    SEED_SALT_LEN,
    SEED_KEY_LEN,
)


