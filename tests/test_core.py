"""Unit tests for the core parsing module."""

import base64
import json
import unittest

from src.core import (
    ElectrumWalletParser,
    WalletType,
    WalletVerificationResult,
    verify_wallet_file,
)


class TestElectrumWalletParser(unittest.TestCase):
    """Tests for ElectrumWalletParser."""
    
    def test_parse_valid_standard_wallet(self):
        """Test parsing a valid standard wallet."""
        wallet_data = {
            "wallet_type": "standard",
            "keystore": {
                "type": "standard",
                "xprv": "xprv9s21ZrQH143K3gQbPjRZ3fNc6Hb4j5k"
            },
            "addresses": ["1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"]
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        self.assertTrue(parser.parse())
        
        result = parser.verify()
        self.assertTrue(result.is_valid)
        self.assertEqual(result.wallet_type, WalletType.STANDARD)
    
    def test_parse_valid_segwit_wallet(self):
        """Test parsing a segwit wallet."""
        wallet_data = {
            "wallet_type": "p2sh-segwit",
            "keystore": {
                "type": "p2sh-segwit"
            }
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        self.assertTrue(parser.parse())
        
        result = parser.verify()
        self.assertTrue(result.is_valid)
        self.assertEqual(result.wallet_type, WalletType.老)
    
    def test_parse_multisig_wallet(self):
        """Test parsing a multisig wallet."""
        wallet_data = {
            "wallet_type": "multisig 2 of 3",
            "keystore": {
                "type": "multisig"
            }
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        self.assertTrue(parser.parse())
        
        result = parser.verify()
        self.assertTrue(result.is_valid)
        self.assertEqual(result.wallet_type, WalletType.MULTISIG)
    
    def test_parse_base64_encoded_wallet(self):
        """Test parsing a base64-encoded wallet."""
        wallet_data = {
            "wallet_type": "standard",
            "keystore": {"type": "standard"}
        }
        encoded = base64.b64encode(json.dumps(wallet_data).encode())
        
        parser = ElectrumWalletParser(encoded)
        self.assertTrue(parser.parse())
        
        result = parser.verify()
        self.assertTrue(result.is_valid)
    
    def test_parse_invalid_json(self):
        """Test parsing invalid JSON."""
        parser = ElectrumWalletParser(b"{invalid json}")
        self.assertFalse(parser.parse())
        self.assertIsNotNone(parser.get_error())
    
    def test_get_encryption_info_unencrypted(self):
        """Test encryption detection for unencrypted wallet."""
        wallet_data = {
            "wallet_type": "standard",
            "keystore": {
                "type": "standard",
                "xprv": "xprv9s21ZrQH143K3gQbPjRZ3fNc6Hb4j5k"
            }
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        parser.parse()
        
        is_encrypted, enc_type = parser.get_encryption_info()
        self.assertFalse(is_encrypted)
    
    def test_get_encryption_info_encrypted(self):
        """Test encryption detection for encrypted wallet."""
        wallet_data = {
            "wallet_type": "standard",
            "keystore": {
                "type": "standard",
                "xprv": "encrypted:xprv...",
                "lock": True
            }
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        parser.parse()
        
        is_encrypted, enc_type = parser.get_encryption_info()
        self.assertTrue(is_encrypted)
    
    def test_get_addresses(self):
        """Test address extraction."""
        wallet_data = {
            "wallet_type": "standard",
            "keystore": {"type": "standard"},
            "addresses": {
                "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa": {},
                "12c6DSiU4Rq3P4ZxziKxzrL5LmMBrzjrJX": {}
            }
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        parser.parse()
        
        addresses = parser.get_addresses()
        self.assertEqual(len(addresses), 2)
        self.assertIn("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", addresses)
    
    def test_verify_nonexistent_file(self):
        """Test verification of nonexistent file."""
        result = verify_wallet_file("/tmp/nonexistent_wallet")
        self.assertFalse(result.is_valid)
        self.assertIn("File not found", result.error)
    
    def test_verify_invalid_wallet_type(self):
        """Test verification with missing required fields."""
        wallet_data = {
            "some_random_key": "value"
        }
        
        parser = ElectrumWalletParser(json.dumps(wallet_data).encode())
        parser.parse()
        
        result = parser.verify()
        self.assertFalse(result.is_valid)
        self.assertIsNotNone(result.error)


class TestWalletTypeIdentification(unittest.TestCase):
    """Tests for wallet type identification."""
    
    def test_standard_wallet(self):
        """Test standard wallet type identification."""
        parser = ElectrumWalletParser(b"{}")
        wallet_type = parser._identify_wallet_type("standard")
        self.assertEqual(wallet_type, WalletType.STANDARD)
    
    def test_segwit_wallet(self):
        """Test segwit wallet type identification."""
        parser = ElectrumWalletParser(b"{}")
        wallet_type = parser._identify_wallet_type("p2sh-segwit")
        self.assertEqual(wallet_type, WalletType.老)
    
    def test_multisig_wallet(self):
        """Test multisig wallet type identification."""
        parser = ElectrumWalletParser(b"{}")
        wallet_type = parser._identify_wallet_type("multisig 2 of 2")
        self.assertEqual(wallet_type, WalletType.MULTISIG)
    
    def test_unknown_wallet_type(self):
        """Test unknown wallet type identification."""
        parser = ElectrumWalletParser(b"{}")
        wallet_type = parser._identify_wallet_type("unknown_type")
        self.assertEqual(wallet_type, WalletType.OTHER)


if __name__ == "__main__":
    unittest.main()
