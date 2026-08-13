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
