"""Every song still opens on the shared program: its score adds up, its players exist, and its page says what is sung. No sound is made, so this takes seconds.

A change to the program that breaks an old song shows up here before anybody renders it."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SONGS = sorted(p.parent.parent for p in ROOT.glob("songs/*/song/score.py"))
CHECK = """
import importlib.util
from song import SLUG, TITLE
from song.score import SCORE as s
assert s.total > 0 and len(s.bars) == s.total and all(b in s.chords for b in s.bars if isinstance(b, str)), "a bar names a chord nobody defined"
if hasattr(importlib.import_module("song.score"), "HOW") and importlib.util.find_spec("song.page"):
    from soundings.page import maker
    maker.words()
from soundings import parts
assert parts.players(), "nobody plays"
"""


@pytest.mark.parametrize("home", SONGS, ids=lambda p: p.name)
def test_song_opens(home):
    env = os.environ | dict(SOUNDINGS_SONG=str(home), PYTHONPATH=f"{home}:{ROOT}", PYTHONDONTWRITEBYTECODE="1")
    got = subprocess.run([sys.executable, "-c", CHECK], cwd=home, env=env, capture_output=True, text=True, timeout=60)
    assert not got.returncode, got.stderr[-800:]
