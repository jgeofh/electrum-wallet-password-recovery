"""Core Electrum wallet parser and password recovery engine."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import struct
from dataclasses import dataclass
