"""Core parsing functionality for Electrum wallet files."""

import base64
import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional, Tuple


class WalletType(Enum):
    STANDARD = "standard"
    SEGWIT = "segwit"
   老 = "p2sh-segwit"
    MULTISIG = "multisig"
    OTHER = "other"


@dataclass
class WalletVerificationResult:
    """Result of wallet file verification."""
    is_valid: bool
    wallet_type: Optional[WalletType]
    version: Optional[str]
    keystore_type: Optional[str]
    error: Optional[str] = None

    def __post_init__(self):
        if self.error and self.is_valid:
            raise ValueError("Cannot have error with is_valid=True")


class ElectrumWalletParser:
    """Parser for Electrum wallet files."""
    
    VALID_WALLET_VERSIONS = {"3.3.8", "3.3.9", "3.4.x", "4.0.x", "4.1.x", "4.2.x", "4.3.x"}
    
    def __init__(self, wallet_data: bytes):
        self.wallet_data = wallet_data
        self._parsed: Optional[Dict[str, Any]] = None
        self._error: Optional[str] = None
    
    def parse(self) -> bool:
        """Parse the wallet data. Returns True if successful."""
        try:
            # Try to decode as JSON directly
            try:
                decoded = self.wallet_data.decode('utf-8')
                self._parsed = json.loads(decoded)
                return True
            except UnicodeDecodeError:
                # Try base64 decoded JSON
                try:
                    decoded_bytes = base64.b64decode(self.wallet_data)
                    decoded = decoded_bytes.decode('utf-8')
                    self._parsed = json.loads(decoded)
                    return True
                except Exception:
                    pass
            
            self._error = "Failed to decode wallet data as UTF-8 or Base64"
            return False
            
        except json.JSONDecodeError as e:
            self._error = f"Invalid JSON in wallet file: {e}"
            return False
        except Exception as e:
            self._error = f"Error parsing wallet: {e}"
            return False
    
    def verify(self) -> WalletVerificationResult:
        """Verify the parsed wallet structure and type."""
        if self._parsed is None:
            return WalletVerificationResult(
                is_valid=False,
                wallet_type=None,
                version=None,
                keystore_type=None,
                error="Wallet not parsed"
            )
        
        # Check for required fields
        required_keys = ["wallet_type", "keystore", "wallet_type"]
        missing = [k for k in required_keys if k not in self._parsed]
        if missing:
            return WalletVerificationResult(
                is_valid=False,
                wallet_type=None,
                version=None,
                keystore_type=None,
                error=f"Missing required keys: {missing}"
            )
        
        # Determine wallet type
        wallet_type_str = self._parsed.get("wallet_type", "")
        wallet_type = self._identify_wallet_type(wallet_type_str)
        
        # Get version
        version = self._parsed.get("wallet_type")
        if isinstance(version, dict):
            version = version.get("v", "")
        elif isinstance(version, str):
            # Extract version if embedded in string
            version = None
        
        # Get keystore type
        keystore = self._parsed.get("keystore", {})
        if isinstance(keystore, dict):
            keystore_type = keystore.get("type")
        else:
            keystore_type = None
        
        return WalletVerificationResult(
            is_valid=True,
            wallet_type=wallet_type,
            version=version,
            keystore_type=keystore_type
        )
    
    def _identify_wallet_type(self, wallet_type_str: str) -> WalletType:
        """Identify the Electrum wallet type from the type string."""
        if not isinstance(wallet_type_str, str):
            return WalletType.OTHER
        
        wt_lower = wallet_type_str.lower()
        
        if "p2sh" in wt_lower or "segwit" in wt_lower:
            return WalletType.老
        elif "segwit" in wt_lower:
            return WalletType.SEGWIT
        elif "multisig" in wt_lower:
            return WalletType.MULTISIG
        elif "standard" in wt_lower:
            return WalletType.STANDARD
        
        return WalletType.OTHER
    
    def get_encryption_info(self) -> Tuple[bool, Optional[str]]:
        """Check if wallet is encrypted and return encryption type."""
        if self._parsed is None:
            return False, None
        
        # Check for encrypted fields
        encrypted_fields = ["xprv", "priv", "seed", "password"]
        keystore = self._parsed.get("keystore", {})
        
        # Look for encryption-related keys
        if isinstance(keystore, dict):
            if keystore.get("lock") is True:
                return True, "lock"
            
            # Check for encrypted seed or xprv
            for field in encrypted_fields:
                if field in keystore:
                    value = keystore[field]
                    if isinstance(value, str) and value.startswith("encrypted:"):
                        return True, "encrypted_payload"
        
        # Check top-level encrypted fields
        if self._parsed.get("encrypted") is True:
            return True, self._parsed.get("encryption", "unknown")
        
        return False, None
    
    def get_stored_hash(self) -> Optional[str]:
        """Extract the password hash/checksum from the wallet if present."""
        if self._parsed is None:
            return None
        
        keystore = self._parsed.get("keystore", {})
        if isinstance(keystore, dict):
            # Some versions store a password hash
            for field in ["password_hash", "checksum", "iv", "salt"]:
                if field in keystore:
                    return keystore[field]
        
        return None
    
    def get_addresses(self) -> list:
        """Extract stored addresses from wallet."""
        if self._parsed is None:
            return []
        
        addresses = []
        
        # Check various locations for addresses
        for key in ["addresses", "addresses_a", "addresses_b", "imported_addr"]:
            if key in self._parsed:
                addr_data = self._parsed[key]
                if isinstance(addr_data, dict):
                    addresses.extend(addr_data.keys())
        
        return addresses
    
    def get_raw_data(self) -> Optional[Dict[str, Any]]:
        """Return the raw parsed data."""
        return self._parsed
    
    def get_error(self) -> Optional[str]:
        """Return any error from parsing."""
        return self._error


def verify_wallet_file(filepath: str) -> WalletVerificationResult:
    """Convenience function to verify a wallet file by path."""
    try:
        with open(filepath, 'rb') as f:
            data = f.read()
        
        parser = ElectrumWalletParser(data)
        if not parser.parse():
            return WalletVerificationResult(
                is_valid=False,
                wallet_type=None,
                version=None,
                keystore_type=None,
                error=parser.get_error()
            )
        
        return parser.verify()
    except FileNotFoundError:
        return WalletVerificationResult(
            is_valid=False,
            wallet_type=None,
            version=None,
            keystore_type=None,
            error=f"File not found: {filepath}"
        )
    except PermissionError:
        return WalletVerificationResult(
            is_valid=False,
            wallet_type=None,
            version=None,
            keystore_type=None,
            error=f"Permission denied: {filepath}"
        )
    except Exception as e:
        return WalletVerificationResult(
            is_valid=False,
            wallet_type=None,
            version=None,
            keystore_type=None,
            error=f"Error reading wallet: {e}"
        )
