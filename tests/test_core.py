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
    
