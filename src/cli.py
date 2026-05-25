"""CLI entry point for electrum-passrecover."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import run_recovery


