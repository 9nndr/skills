"""Put the skill root on sys.path so scripts work without an install."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
root = str(ROOT)
if root not in sys.path:
    sys.path.insert(0, root)
