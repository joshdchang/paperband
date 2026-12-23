"""A stem is played again when, and only when, something it was made from has changed (paperband/made.py). A wrong "as it was" would be an old sound in a new mix."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
PAGE = """key D
bpm 100
form v 2

== v 1-2
chords  D|D
kick    9.....6.........|9.....6.........
bass    1---5---|1---5---
sing    1.2.3.4.|........
words   one two three four
"""
BAND = '''
"""Two people."""
import numpy as np
from paperband.sound import fade
from .score import PAGE, SCORE as s

LOUD = .5
SOFT = dict(bass=.2)


def tone(f, n, level=SOFT["bass"]):
    return fade(np.sin(np.arange(n) / 48000 * 6.283 * f) * level, .01, .01)


def kick():
    out = np.zeros(s.N)
    for e in PAGE.events("kick"):
        a = round(s.at(e.bar, e.beat) * 48000)
        out[a: a + 2000] += LOUD * np.linspace(1, 0, 2000)
    return out


def bass():
    out = np.zeros(s.N)
    for e in PAGE.events("bass"):
        a = round(s.at(e.bar, e.beat) * 48000)
        out[a: a + 9000] += tone(PAGE.pitch(e, 38), 9000)
    return out


def held(level):
    return lambda: np.full(s.N, level)


PLAYERS = dict(kick=kick, bass=bass, hum=held(.1))
'''


def test_only_what_changed_is_played_again(tmp_path):
    song = tmp_path / "song"
    song.mkdir()
    (song / "__init__.py").write_text('TITLE, SLUG = "Test", "test"\n')
    (song / "score.py").write_text('from pathlib import Path\nfrom paperband.sheet import Sheet\nPAGE = Sheet(Path(__file__).with_name("song.txt"), {"D": (38, [62, 66, 69])}, tail=.2)\nSCORE = PAGE.score\n')
    (song / "song.txt").write_text(PAGE)
    (song / "band.py").write_text(BAND)
    env = os.environ | dict(PAPERBAND_SONG=str(tmp_path), PYTHONPATH=f"{tmp_path}:{ROOT}", PYTHONDONTWRITEBYTECODE="1", PAPERBAND_CREW="3")

    def played():
        got = subprocess.run([sys.executable, "-m", "paperband.parts"], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
        assert not got.returncode, got.stdout + got.stderr
        return {row.split()[0] for row in got.stdout.splitlines() if " peak " in row}

    def change(name, old, new):
        text = (song / name).read_text()
        assert old in text
        (song / name).write_text(text.replace(old, new, 1))
        return played()
    assert played() == {"kick", "bass", "hum"}
    assert played() == set()
    assert change("band.py", '"""Two people."""', '"""Two people, and a remark."""  # nobody hears this') == set()
    assert change("song.txt", "9.....6...", "9...6.....") == {"kick"}
    assert change("song.txt", "one two", "won too") == set()  # nobody here sings
    assert change("band.py", "LOUD = .5", "LOUD = .6") == {"kick"}
    assert change("band.py", "bass=.2", "bass=.3") == {"bass"}  # through a default
    assert change("band.py", "held(.1)", "held(.2)") == {"hum"}  # through what a function was given when it was made
    assert change("song.txt", "bpm 100", "bpm 101") == {"kick", "bass", "hum"}
    (tmp_path / "build/parts/bass.wav").unlink()
    assert played() == {"bass"}
