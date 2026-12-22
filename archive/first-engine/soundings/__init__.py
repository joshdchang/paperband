"""Soundings. An offline, score-driven production instrument."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SR = 48_000
__version__ = "0.5.0"
