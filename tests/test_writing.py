"""What the page, the singer in front of a band and the desk promise to somebody writing a song. Everything here broke at least once while the first page was being written."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from paperband import moves
from paperband.sheet import Sheet

ROOT = Path(__file__).parent.parent
CHORDS = {"C": (36, [55, 60, 64, 67]), "F": (29, [57, 60, 65, 69])}
PAGE = """
bpm 120
key C
form hook 4

== hook 1-2
chords   C|F
sing     5-------5-5-3---|--..5-3-........
words    SAY it a GAIN a GAIN!
kick     9.......5.......|%
cello    3---------------|4---------------
cello!   9               |3
crowd    ................|..........5-3-..
crowd:   a GAIN
strum    D...D...D...D...|%
strum~   0|-3
== hook 3-4 like hook 1-2
cello    off
crowd    ................|................
crowd:
"""


def sheet(tmp_path, text=PAGE):
    (tmp_path / "song.txt").write_text(text)
    return Sheet(tmp_path / "song.txt", CHORDS)


def test_what_is_in_one_column_happens_at_one_time(tmp_path):
    s = sheet(tmp_path)
    (_, line), (_, echo) = s.tune[:2]
    assert [w for *_, w, _ in line] == ["SAY", "it", "a", "GAIN"]
    assert [round((n[0] - s.score.at(0, 0)) / s.score.U, 2) for n in line] == [0, 2, 2.5, 3]
    assert line[0][1] - line[3][1] == 3 and line[3][2] == pytest.approx(1.5 * s.score.U, abs=.02), "5 to 3 is a minor third, and the last note is held over the bar line"
    assert [w for *_, w, _ in echo] == ["a", "GAIN!"]
    assert s.when("GAIN", 0)[:2] == (0, 3)
    crowd, = s.sings("crowd")
    assert crowd[0][0] == pytest.approx(s.score.at(1, 2.5))


def test_the_same_page_again_except_what_is_written(tmp_path):
    s = sheet(tmp_path)
    assert len(s.tune) == 4 and len(s.sings("crowd")) == 1
    cello = s.notes("cello", 48)
    assert [bar for bar, *_ in cello] == [0, 1] and cello[0][-1] > cello[1][-1], "the row under it says how hard"


@pytest.mark.parametrize("old, new", [("a GAIN a GAIN!", "a GAIN a GAIN! oh NO"), ("|--..5-3-........\n", "|--..5-3-.\n"), ("chords   C|F", "chords   C|Q")])
def test_a_mistake_on_the_page_says_where_it_is(tmp_path, old, new):
    with pytest.raises(SystemExit) as why:
        sheet(tmp_path, PAGE.replace(old, new, 1))
    assert str(why.value).startswith("song.txt") and "hook" in str(why.value)


def test_she_can_say_one_note_twice():
    """His favourite hooks repeat a note a quarter of the time. On one pitch, only her mouth closing says that it is a new word."""
    from paperband.voice import mouth, singer
    mouth.SAID.update(say="ei", it="ih", gain="ei")
    line = [[(.5, 65, .6, "SAY", 2), (1.1, 65, .4, "it", 0), (1.5, 65, .6, "GAIN", 2)]]
    f = singer.performance(line, 0, 2.5, 1, vary=.55, reach=.032).force
    at = lambda a, z: f[round(a * len(f) / 2.5): round(z * len(f) / 2.5)]
    assert at(1.4, 1.53).min() < .65 * at(1.2, 1.4).max()


def test_a_stop_keeps_something_in_the_air(tmp_path):
    from paperband import SR
    s = sheet(tmp_path)

    class Desk:
        score = s.score
    tone = np.sin(np.arange(s.score.N) * 2 * np.pi * 220 / SR).astype("f")[:, None].repeat(2, 1) * .1
    x = {"strum": tone, "lead": tone.copy()}
    moves.ring_out(x, Desk, (1, 2))
    a = round(s.score.at(1, 2.2) * SR)
    left = np.sqrt((x["moves"][a: a + SR // 4] ** 2).mean())
    assert .0005 < left < .05 and not x["moves"][: round(s.score.at(1, 1.5) * SR)].any()


def test_the_records_are_numbers_only():
    kept = json.loads((ROOT / "paperband/check/records.json").read_text())
    assert len(kept) >= 8
    for row in kept.values():
        assert len(row["balance"]) == len(row["punch"]) == 9 and all(isinstance(v, (int, float, list)) for v in row.values())


def test_the_starter_is_a_song(tmp_path):
    shutil.copytree(ROOT / "starter/song", tmp_path / "song", ignore=shutil.ignore_patterns("__pycache__"))  # as `paperband new` does
    for p in (tmp_path / "song").rglob("*"):
        if p.is_file():
            p.write_text(p.read_text().replace("@TITLE@", "Try").replace("@SLUG@", "try"))
    done = subprocess.run([sys.executable, "-c", "from song import band, voice, world, mix, page; from paperband.page import maker; from paperband import parts; maker.words(); print(mix.DESK.names)"],
                          cwd=tmp_path, env={"PYTHONPATH": f"{tmp_path}:{ROOT}", "PATH": "/usr/bin:/bin", "PAPERBAND_SONG": str(tmp_path), "HOME": str(Path.home()), "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-800:]
