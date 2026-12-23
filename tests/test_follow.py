"""A try at a line comes off the singing page with the song's words under it and at the song's own time."""
import json

import numpy as np
import soundfile as sf

from paperband import SR
from paperband.person.follow import lines_of, tries

UNIT = lambda at, *rows: {"from": at, "len": 4.0, "lines": [[[at + 1 + i, 60 + i, .5, w] for i, w in enumerate(r.split())] for r in rows]}
SONG = dict(name="song", parts=[["Verse", [UNIT(10, "At a quar- ter")]], ["Stay", [UNIT(20, "Stay till")]]])


def _record(folder, name, unit, turns, sung_at, long=14, late=.1):
    y = np.zeros(long * SR, "f")
    for t in sung_at:
        y[round(t * SR): round((t + .2) * SR)] = .3
    sf.write(folder / f"{name}.wav", y, SR)
    (folder / f"{name}.json").write_text(json.dumps(dict(loop="song", late=late, headphones=True, unit=unit, turns=turns)))
    return folder / f"{name}.wav"


def test_every_try_lands_on_the_songs_clock(tmp_path):
    a = _record(tmp_path, "a", 1, [[4.0, 20, 4.0]], [5.1])
    b = _record(tmp_path, "b", 0, [[1.0, 10, 4.0], [9.0, 10, 4.0]], [2.1, 10.1])
    (first, two), (second, one) = tries([a, b], SONG)
    assert ["".join(n.word for n in l.notes) for l in first + second] == ["ataquarter", "staytill"]
    assert len(two) == 2 and len(one) == 1
    for take, note in [(t, first[0].notes[0]) for t in two] + [(one[0], second[0].notes[0])]:
        assert abs(take.start + np.flatnonzero(take.y)[0] / SR - note.start) < .002  # what the phone added is gone


def test_a_try_nobody_sang_is_left_out(tmp_path):
    a = _record(tmp_path, "a", 0, [[1.0, 10, 4.0], [9.0, 10, 4.0]], [10.1])
    assert len(tries([a], SONG)[0][1]) == 1


def test_the_lines_are_an_octave_under_the_hum():
    assert [n.pitch for n in lines_of(SONG)[0].notes] == [48, 49, 50, 51]
