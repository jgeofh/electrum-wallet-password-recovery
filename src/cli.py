"""Command-line interface for electrum-passrecover."""

import argparse
import json
import sys
from pathlib import Path

from .core import ElectrumWalletParser, WalletVerificationResult, verify_wallet_file
from .engine import RecoveryEngine, RecoveryStrategy


def print_result(result: WalletVerificationResult) -> None:
    """Pretty-print a wallet verification result."""
    print(f"\nWallet Verification:")
    print(f"  Valid: {result.is_valid}")
    if result.wallet_type:
