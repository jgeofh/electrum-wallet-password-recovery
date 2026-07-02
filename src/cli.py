"""Command-line interface for electrum-passrecover."""

import argparse
import json
import sys
from pathlib import Path

from .core import ElectrumWalletParser, WalletVerificationResult, verify_wallet_file
