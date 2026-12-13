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


def make_encrypted_wallet(password: str, kdf: str = 'pbkdf2') -> dict:
    """Fabricate a minimal Electrum-style wallet JSON for testing."""
    salt = os.urandom(SEED_SALT_LEN)
    if kdf == 'pbkdf2':
        key = derive_key_pbkdf2(password, salt, SEED_KDF_ITERATIONS)
    else:
        key = derive_key_scrypt(password, salt)

    payload = os.urandom(48)  # fake 48-byte encrypted seed
    mac = hmac.new(key, payload, hashlib.sha256).digest()[:16]

    seed_bytes = salt + payload + mac
    return {
        'keystore': {
            'xprv': seed_bytes.hex(),
        }
    }


def write_wallet_json(data: dict, path: Path) -> None:
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh)


def write_wordlist(candidates: list[str], path: Path) -> None:
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(candidates) + '\n')


class TestDeriveKeyPbkdf2:
    def test_deterministic(self):
        salt = b'testsalt' * 4
        k1 = derive_key_pbkdf2('hunter2', salt, 1000)
        k2 = derive_key_pbkdf2('hunter2', salt, 1000)
        assert k1 == k2

    def test_length(self):
        salt = os.urandom(32)
        key = derive_key_pbkdf2('password', salt, 100)
        assert len(key) == SEED_KEY_LEN

    def test_different_passwords_differ(self):
        salt = os.urandom(32)
        k1 = derive_key_pbkdf2('abc', salt, 100)
        k2 = derive_key_pbkdf2('xyz', salt, 100)
        assert k1 != k2


class TestDeriveKeyScrypt:
    def test_deterministic(self):
        salt = b'scryptsalt12345678901234567890ab'
        k1 = derive_key_scrypt('passphrase', salt)
        k2 = derive_key_scrypt('passphrase', salt)
        assert k1 == k2

    def test_length(self):
        salt = os.urandom(32)
        key = derive_key_scrypt('pass', salt)
        assert len(key) == SEED_KEY_LEN


class TestParseWalletFile:
    def test_valid_wallet(self, tmp_path):
        data = make_encrypted_wallet('correct_horse')
        wpath = tmp_path / 'wallet.dat'
        write_wallet_json(data, wpath)
        entry = parse_wallet_file(wpath)
        assert entry is not None
        assert isinstance(entry.salt, bytes)
        assert len(entry.salt) == SEED_SALT_LEN

    def test_missing_keystore_returns_none(self, tmp_path):
        wpath = tmp_path / 'wallet.dat'
        write_wallet_json({}, wpath)
        entry = parse_wallet_file(wpath)
        assert entry is None

    def test_invalid_json_returns_none(self, tmp_path):
        wpath = tmp_path / 'wallet.dat'
        wpath.write_text('not json', encoding='utf-8')
        entry = parse_wallet_file(wpath)
        assert entry is None


class TestAttemptRecovery:
    def test_correct_password_returns_true(self):
        salt = os.urandom(SEED_SALT_LEN)
        password = 'battery_horse'
        key = derive_key_pbkdf2(password, salt, SEED_KDF_ITERATIONS)
        payload = os.urandom(48)
        mac = hmac.new(key, payload, hashlib.sha256).digest()[:16]
        entry = WalletEntry(
            encrypted_seed=payload,
            salt=salt,
            iterations=SEED_KDF_ITERATIONS,
            cipher='AES-256-CBC',
            checksum=mac,
        )
        assert attempt_recovery(entry, password) is True

    def test_wrong_password_returns_false(self):
        salt = os.urandom(SEED_SALT_LEN)
        key = derive_key_pbkdf2('correct', salt, SEED_KDF_ITERATIONS)
        payload = os.urandom(48)
        mac = hmac.new(key, payload, hashlib.sha256).digest()[:16]
        entry = WalletEntry(
            encrypted_seed=payload,
            salt=salt,
            iterations=SEED_KDF_ITERATIONS,
            cipher='AES-256-CBC',
            checksum=mac,
        )
        assert attempt_recovery(entry, 'wrong_password') is False


class TestRunRecovery:
    def test_finds_correct_password(self, tmp_path):
        target = 'my_electrum_pass'
        data = make_encrypted_wallet(target)
        wpath = tmp_path / 'wallet.dat'
        write_wallet_json(data, wpath)
        wlist = tmp_path / 'words.txt'
        write_wordlist(['wrong1', 'wrong2', target, 'wrong3'], wlist)
        result = run_recovery(wpath, wlist)
        assert result == target

    def test_returns_none_when_not_found(self, tmp_path):
        data = make_encrypted_wallet('secret123')
        wpath = tmp_path / 'wallet.dat'
        write_wallet_json(data, wpath)
        wlist = tmp_path / 'words.txt'
        write_wordlist(['abc', 'def', 'ghi'], wlist)
        result = run_recovery(wpath, wlist)
        assert result is None
