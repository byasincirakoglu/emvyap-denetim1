"""Namecheap (cPanel) siteyi bu dosyadan başlatır. Bilgisayarda app.py kullanılır."""

import os
import sys
from pathlib import Path

os.environ["EMV_HTTPS"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import app as application  # noqa: E402, F401
