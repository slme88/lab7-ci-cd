"""Подготовка путей: пакет user_backend лежит в backend/src."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "backend" / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
