"""CLI entry point for electrum-passrecover."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import run_recovery


EXIT_FOUND = 0
EXIT_NOT_FOUND = 1
EXIT_ERROR = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='electrum-passrecover',
        description='Offline Electrum wallet password recovery utility',
        formatter_class=argparse.RawDescriptionHelpFormatter,
