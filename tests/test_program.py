"""The parts of the program that have broken before."""
import json
from pathlib import Path

import numpy as np

from soundings.find import gather
from soundings.voice import mouth, singer

ROOT = Path(__file__).parent.parent


def test_marks_are_not_part_of_the_word():
    """"GAIN<" once had no vowel, and "~_" was sung as a new word instead of carrying the last one on."""
    for w in ("GAIN!", "GAIN<", "GAIN_", "GAIN^", "GAIN=", "/GAIN", "gain,"):
        assert mouth.word(w) == "gain"
    assert mouth.word("~_") == "~"


def test_new_options_leave_old_songs_alone():
    """An option on the shared singer has to change nothing until a song asks for it."""
    line = [[(0.5, 62, .4, "SAY", 2), (.9, 60, .2, "it", 0), (1.1, 65, 1.2, "OH", 2)]]
    mouth.SAID.update(say="ei", it="ih", oh="oh")
    plain, asked, near = (singer.performance(line, 0, 3, 1, vary=.4, **k) for k in ({}, dict(shake="little", reach=.075), dict(reach=.03)))
    assert np.array_equal(plain.force, asked.force) and np.array_equal(plain.pitch, asked.pitch)
    assert not np.allclose(plain.pitch, near.pitch)


def test_the_list_of_recordings_is_open_and_finds_whole_words(capsys):
    assert len(gather.listed()) > 20000
    gather.find("lapping")
    said = capsys.readouterr().out
    assert "Water Lapping" in said and "Clapping" not in said


def test_every_pack_is_in_the_book():
    book = json.loads((ROOT / "banks/manifest.json").read_text())
    named = {row.split("`")[1] for row in (ROOT / "banks/README.md").read_text().splitlines() if row.startswith("| `") and row.count("|") > 3}
    assert not (gone := {n for n in named if "/" not in n and (ROOT / "banks" / n).is_dir()} - set(book)), f"in the README but never packed: {gone}"
