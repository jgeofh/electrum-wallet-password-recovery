"""Password recovery engine for Electrum wallets."""

import hashlib
import itertools
import string
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional

from .core import ElectrumWalletParser


def sha256d(data: bytes) -> bytes:
    """Double SHA256 hash."""
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def sha256(data: bytes) -> bytes:
