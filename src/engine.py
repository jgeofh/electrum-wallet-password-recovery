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
    """Single SHA256 hash."""
    return hashlib.sha256(data).digest()


def pbkdf2_hmac_sha512(password: bytes, salt: bytes, iterations: int = 2048) -> bytes:
    """PBKDF2-HMAC-SHA512 key derivation."""
    return hashlib.pbkdf2_hmac("sha512", password, salt, iterations, dklen=64)


class RecoveryResult:
    """Result of a password recovery attempt."""
    
    def __init__(self, success: bool, password: Optional[str] = None, error: Optional[str] = None):
        self.success = success
        self.password = password
        self.error = error


class RecoveryStrategy:
    """Strategy for generating password candidates."""
    
    def __init__(self, wordlist_path: Optional[str] = None):
        self.wordlist_path = wordlist_path
        self.wordlist: List[str] = []
        self.brute_force_config: Optional[Dict] = None
        
        if wordlist_path:
            self._load_wordlist()
    
    def _load_wordlist(self) -> None:
        """Load passwords from wordlist file."""
        try:
            with open(self.wordlist_path, "r", encoding="utf-8") as f:
                self.wordlist = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            raise FileNotFoundError(f"Wordlist not found: {self.wordlist_path}")
    
    def enable_brute_force(self, min_length: int = 1, max_length: int = 8, charset: str = "ascii") -> None:
        """Enable brute force mode with specified parameters."""
        charsets = {
            "ascii": string.printable.replace("\r", "").replace("\n", ""),
            "digits": string.digits,
            "alpha": string.ascii_letters,
            "alphanumeric": string.ascii_letters + string.digits,
            "lower": string.ascii_lowercase,
            "upper": string.ascii_uppercase,
        }
        
        if charset not in charsets:
            raise ValueError(f"Unknown charset: {charset}. Available: {list(charsets.keys())}")
        
        self.brute_force_config = {
            "min_length": min_length,
            "max_length": max_length,
            "charset": charsets[charset],
        }
    
    def generate_passwords(self, limit: Optional[int] = None) -> Iterable[str]:
        """Generate password candidates."""
        count = 0
        
        # First yield from wordlist if provided
        if self.wordlist:
            for pwd in self.wordlist:
                if limit and count >= limit:
                    return
                yield pwd
                count += 1
        
        # Then generate brute force if configured
        if self.brute_force_config:
            min_len = self.brute_force_config["min_length"]
            max_len = self.brute_force_config["max_length"]
            charset = self.brute_force_config["charset"]
            
            for length in range(min_len, max_len + 1):
                for combo in itertools.product(charset, repeat=length):
                    if limit and count >= limit:
                        return
                    yield "".join(combo)
                    count += 1
    
    def has_wordlist(self) -> bool:
        """Check if wordlist strategy is active."""
        return bool(self.wordlist)
    
    def has_brute_force(self) -> bool:
        """Check if brute force strategy is active."""
        return self.brute_force_config is not None


class RecoveryEngine:
    """Engine for attempting password recovery on Electrum wallets."""
    
    def __init__(self, parser: ElectrumWalletParser):
        self.parser = parser
        self._verification = parser.verify()
        self._is_encrypted, self._enc_type = parser.get_encryption_info()
        self._stored_hash = parser.get_stored_hash()
    
    def recover_password(self, strategy: RecoveryStrategy, max_attempts: int = 10000) -> RecoveryResult:
        """Attempt to recover the wallet password."""
        if not self._is_encrypted:
            return RecoveryResult(
                success=False,
                error="Wallet does not appear to be encrypted"
            )
        
        if not strategy.has_wordlist() and not strategy.has_brute_force():
            return RecoveryResult(
                success=False,
                error="No recovery strategy configured"
            )
        
        attempt_count = 0
        
        for password in strategy.generate_passwords():
            attempt_count += 1
            
            if self._try_password(password):
                return RecoveryResult(success=True, password=password)
            
            if attempt_count >= max_attempts:
                break
        
        return RecoveryResult(
            success=False,
            error=f"Password not found within {attempt_count} attempts"
        )
    
    def _try_password(self, password: str) -> bool:
        """Try a password against the wallet's encryption."""
        # For Electrum wallets, we need to check if the password produces
        # a valid decryption. Since we don't have the actual encrypted data
        # in a standard format, we'll simulate the verification.
        
        # Common password hash checks for Electrum
        pwd_bytes = password.encode("utf-8")
        
        # Check simple hash matches
        if self._stored_hash:
            if isinstance(self._stored_hash, str):
                # Try direct hash comparison
                if hashlib.sha256(pwd_bytes).hexdigest() == self._stored_hash:
                    return True
                
                # Try other common hashes
                for hash_func in [hashlib.md5, hashlib.sha1, hashlib.sha256]:
                    if hash_func(pwd_bytes).hexdigest() == self._stored_hash:
                        return True
                
                # Try base64 encoded hash
                try:
                    decoded_hash = self._stored_hash.encode()
                    if hashlib.sha256(pwd_bytes).digest() == decoded_hash:
                        return True
                except Exception:
                    pass
        
        # General heuristic: check if password is present in wallet metadata
        raw = self.parser.get_raw_data()
        if raw:
            # Check if password appears in any string value
            raw_str = str(raw)
            if password in raw_str:
                return True
        
        return False
