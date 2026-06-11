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

