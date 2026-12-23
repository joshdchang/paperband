"""Real words on the hum's line, without the model: what it is asked for, and what is done with what it gives back."""
from types import SimpleNamespace

import numpy as np
import pytest

from paperband import SR
from paperband.voice import worded
from paperband.voice.gesture import KEPT, Gestures

TUNE = [("v1", [(1.0, 64, .5, "TAKE", 2), (1.5, 66, .5, "your", 0), (2.0, 69, 1.0, "HAT", 2)]), ("c1", [(3.1, 71, 1.0, "*LIE", 2), (4.1, 66, 1.0, "DOWN", 2)]), ("v2", [(30.0, 64, 1.0, "SAY", 2), (31.0, 62, .5, "some", 0)])]
HOW = {k: (.4, .95, 1.4, .2, .004) for k in ("v1", "c1", "v2")}
S = SimpleNamespace(N=35 * SR)


@pytest.fixture
def asked(monkeypatch):
    """The model, as somebody who sings one level tone from the first breath to the last."""
    got = []

    def takes(lines, who, seeds, steps, longest, rest, sounds=None):
        got.append((lines, seeds))
        t = np.arange(int((lines[-1].end - lines[0].start + .6) * SR)) / SR
        return [[SimpleNamespace(y=(.1 * np.sin(2 * np.pi * 220 * t)).astype("f"), start=lines[0].start - .3)]]
    monkeypatch.setattr(worded.engine, "takes", takes)
    monkeypatch.setattr(worded.vocal, "forward", lambda y, note, much: y)
    return got


def test_a_verse_runs_into_its_chorus_in_one_go_and_a_long_rest_ends_it(asked):
    worded.lead(S, TUNE, HOW, seeds=dict(v2=3))
    assert sorted(([q.section for q in lines], seeds) for lines, seeds in asked) == [(["v1", "c1"], (1,)), (["v2"], (3,))]


def test_a_song_can_say_where_a_new_go_starts(asked):
    worded.lead(S, TUNE, HOW, begins=("c1",))
    assert sorted([q.section for q in lines] for lines, _ in asked) == [["c1"], ["v1"], ["v2"]]


@pytest.mark.skipif(not KEPT.is_file(), reason="his humming is measured only on his own machine")
@pytest.mark.parametrize("who, down", [("tenor", 12), ("treble", 0)])
def test_he_is_asked_for_the_hums_own_pitch_in_his_octave(asked, who, down):
    worded.lead(S, TUNE, HOW, who=who, gestures=Gestures())
    first = min((lines for lines, _ in asked), key=lambda r: r[0].start)[0]
    assert [n.pitch for n in first.notes] == [64 - down, 66 - down, 69 - down]
    for n in first.notes:
        assert n.start < n.end and abs(np.interp((n.end - n.start) * .6, *zip(*n.bend))) < 1.2
    assert first.notes[2].word == "HAT" and [n.start for n in first.notes] == pytest.approx([1.0, 1.5, 2.0], abs=.12)


def test_every_moment_belongs_to_one_section():
    rows = worded.rooms(TUNE, 35)
    assert [k for k, *_ in rows] == ["v1", "c1", "v2"]
    assert rows[0][2] == pytest.approx(rows[1][1] + worded.FADE)


def test_the_change_from_verse_to_chorus_cannot_be_heard(asked):
    out = worded.lead(S, TUNE, HOW)
    at = int((3.1 - .25) * SR)
    e = np.sqrt((out[at - 4800: at + 4800, 0].reshape(-1, 960) ** 2).mean(1))
    assert e.min() > .5 * e.max()


def test_a_word_the_hum_leans_on_is_louder():
    y = np.full(2 * SR, .1, "f")
    x = worded.follow(y, 0, [(.1, .9, -20), (1.1, 1.9, -10)])
    assert 3 < 20 * np.log10(x[int(1.5 * SR)] / x[int(.5 * SR)]) < 8


def test_somebody_beside_the_lead_is_only_where_the_page_has_them(asked):
    out = worded.others(S, [[(5.0, 60, .5, "PUT", 2), (5.5, 62, .5, "it", 0)]], "treble", pan=.5)
    assert np.abs(out[: 4 * SR]).max() == 0 and np.abs(out[8 * SR:]).max() == 0
    assert level(out[:, 1]) > level(out[:, 0]) > 0


def level(x):
    return float(np.sqrt((x ** 2).mean()))
