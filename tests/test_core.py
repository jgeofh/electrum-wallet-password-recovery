"""Unit tests for the electrum-passrecover core engine."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import tempfile
from pathlib import Path

