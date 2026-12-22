"""Ears: measure how far rendered acoustic guitar is from recorded acoustic guitar."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "lab" / "ears"
BUILD = ROOT / "build" / "ears"
os.environ.setdefault("HF_HOME", str(ROOT / ".hf-ears"))
os.environ.setdefault("OMP_NUM_THREADS", "4")
