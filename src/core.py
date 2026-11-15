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


def derive_key_pbkdf2(password: str, salt: bytes, iterations: int) -> bytes:
    """Derive AES-256 key from password using PBKDF2-HMAC-SHA256."""
    return hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        iterations,
        dklen=SEED_KEY_LEN,
    )


def derive_key_scrypt(
    password: str,
    salt: bytes,
    n: int = 16384,
    r: int = 8,
    p: int = 1,
) -> bytes:
    """Derive AES-256 key from password using scrypt."""
    return hashlib.scrypt(
        password.encode('utf-8'),
        salt=salt,
        n=n,
        r=r,
        p=p,
        dklen=SEED_KEY_LEN,
    )


def verify_checksum(key: bytes, encrypted_seed: bytes, expected: bytes) -> bool:
    """Verify HMAC-SHA256 checksum of decrypted seed."""
    mac = hmac.new(key, encrypted_seed, hashlib.sha256).digest()
    return hmac.compare_digest(mac[:16], expected[:16])


def parse_wallet_file(wallet_path: Path) -> Optional[WalletEntry]:
    """Parse Electrum wallet JSON and extract encrypted seed entry."""
    try:
        with open(wallet_path, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
    except (json.JSONDecodeError, OSError):
        return None

    # Standard Electrum wallet storage layout
    keystore = data.get('keystore', {})
    encrypted_seed = keystore.get('xprv') or keystore.get('seed')
    if not encrypted_seed:
        return None

    # Extract salt from wallet.dat style storage
    seed_bytes = bytes.fromhex(encrypted_seed) if isinstance(encrypted_seed, str) else b''
    if len(seed_bytes) < SEED_SALT_LEN + 16:
        return None

    salt = seed_bytes[:SEED_SALT_LEN]
    payload = seed_bytes[SEED_SALT_LEN:-16]
    checksum = seed_bytes[-16:]

    return WalletEntry(
        encrypted_seed=payload,
        salt=salt,
        iterations=SEED_KDF_ITERATIONS,
        cipher='AES-256-CBC',
        checksum=checksum,
    )


def load_wordlist(wordlist_path: Path) -> Iterator[str]:
    """Lazily yield password candidates from a wordlist file."""
    with open(wordlist_path, 'r', encoding='utf-8', errors='replace') as fh:
        for line in fh:
            candidate = line.rstrip('\n')
            if candidate:
                yield candidate


def attempt_recovery(entry: WalletEntry, password: str, kdf: str = 'pbkdf2') -> bool:
    """Try a single password against a wallet entry. Return True on match."""
    if kdf == 'pbkdf2':
        key = derive_key_pbkdf2(password, entry.salt, entry.iterations)
    elif kdf == 'scrypt':
        key = derive_key_scrypt(password, entry.salt)
    else:
        raise ValueError(f'Unknown KDF: {kdf}')
    return verify_checksum(key, entry.encrypted_seed, entry.checksum)


def run_recovery(
    wallet_path: Path,
    wordlist_path: Path,
    kdf: str = 'pbkdf2',
    max_attempts: Optional[int] = None,
) -> Optional[str]:
    """Full recovery pipeline. Returns the matching password or None."""
    entry = parse_wallet_file(wallet_path)
    if entry is None:
        raise ValueError(f'Could not parse wallet file: {wallet_path}')

    for idx, candidate in enumerate(load_wordlist(wordlist_path)):
        if max_attempts is not None and idx >= max_attempts:
            break
        if attempt_recovery(entry, candidate, kdf=kdf):
            return candidate

    return None
