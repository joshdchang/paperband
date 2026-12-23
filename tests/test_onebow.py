"""One player and one bow: runs somebody really bowed, bent onto our line, with one steady arm through all of it."""
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from banks.tools.measure import cents_off
from paperband import SR
from paperband.check import alive
from paperband.instruments import onebow, sings
from paperband.instruments.sings import Word

NAMES = [("cello", 50), ("viola", 57), ("violin", 62)]


def word(at, key, long, open_=.82, lean=False, more=False, stops=False, rest=0.0, hard=.5, text=""):
    return Word(at, key, long, hard, text, lean, more, 0.0, open_, 0.0, False, stops, rest)


def line_on(low, steps=(0, 2, 4, 7, 9, 12, 7, 4), long=.5):
    return [word(.2 + long * i, low + k, long, lean=i % 2 == 1, hard=.65 if i % 2 else .4, rest=9.0 if i == len(steps) - 1 else 0.0) for i, k in enumerate(steps)]


@pytest.mark.parametrize("name, low", NAMES)
def test_the_words_are_in_tune_and_come_out_the_same_twice(name, low):
    line = line_on(low, (0, 5, 9), .7)
    play = lambda: onebow.tell(name, [line], 3.0, np.random.default_rng(1))
    y = play()
    assert y.shape == (3 * SR, 2) and np.isfinite(y).all() and np.array_equal(y, play())
    for w in line:
        assert abs(cents_off(y[round(w.at * SR): round((w.at + .7) * SR)], SR, w.key, start=.15, length=.45)) < 35


@pytest.mark.parametrize("name, low", NAMES)
def test_one_arm_goes_through_the_line(name, low):
    """What Josh heard as "robotic and pulsey" jumped 4.8 dB from note to note and moved 13.8 inside a long one. The lines he likes: 1.5, and 3.5 to 8."""
    y = onebow.tell(name, [line_on(low), [w._replace(at=w.at + 4.5) for w in line_on(low, (12, 9, 5), 1.0)]], 9.0, np.random.default_rng(2))
    m = alive.measure(*alive.traced(np.interp(np.arange(9 * alive.SR) / alive.SR, np.arange(len(y)) / SR, y[:, 0]).astype("f4")))
    assert np.median(m["jumps"]) < 3 and np.median(m["sinks"]) < 6.5 and np.median(m["moves"]) < 9, {k: np.round(v, 1) for k, v in m.items()}


def test_a_line_is_made_of_runs_and_not_of_notes():
    line, R = line_on(62), onebow.library("violin")[1]
    rows = onebow.matched(line, np.random.default_rng(0), "violin")
    assert len(onebow.runs(line, rows)) <= len(line) / 2
    assert all(abs(w.key - R[j, 4]) < 6.6 for w, j in zip(line, rows))
    again = onebow.matched(line, np.random.default_rng(0), "violin", used=rows)
    assert not set(rows) & set(again)  # nobody plays a thing the same way twice


def test_nothing_sounds_in_a_rest():
    line = [word(.2, 69, .6, rest=1.2), word(2.0, 71, .6, rest=9.0)]
    y = np.abs(onebow.tell("violin", [line], 3.5, np.random.default_rng(0))[:, 0])
    assert y[round(1.5 * SR): round(1.85 * SR)].max() < .01 * y.max()


def test_a_folk_hand_plays_the_open_string_under_marked_notes_and_brushes_a_cut():
    rng = np.random.default_rng(0)
    under = onebow.drones("violin", [word(0, 74, .3, lean=True, text="+drone"), word(.3, 76, .3, text="+drone"), word(.6, 75, .3)], 0, rng)
    assert [(w.key, round(w.long, 2)) for w in under] == [(69, .58)]
    assert [w.key for w in onebow.drones("violin", [word(0, 75, .5, text="+drone")], 0, rng)] == [68]  # no open string agrees, so a finger does
    assert onebow.cuts([word(0, 71, .3, text="+cut"), word(.3, 73, .3)], rng, 0) == {0: 2}


@pytest.mark.parametrize("who", ["fiddle", "viola", "solo_cello"])
def test_a_quick_part_and_its_marks_play(who):
    from paperband.instruments import play
    y = play(who, [(.2 + .14 * i, 62 + (0, 2, 4, 5)[i % 4], .12, .7, "cut drone" if i % 4 == 0 else "") for i in range(12)], 3)
    assert np.isfinite(y).all() and .02 < np.abs(y).max() < 1


def test_a_slide_is_heard_on_its_way():
    from paperband.instruments import play
    keys = {}
    for how in ("", "slide"):
        y = play("viola", [(.2, 61, .6, .6), (.8, 66, .8, .6, how)], 2.2, 1)[:, 0]
        _, pitch = alive.traced(np.interp(np.arange(2.2 * alive.SR) / alive.SR, np.arange(len(y)) / SR, y).astype("f4"))
        keys[how] = np.median(pitch[int(.85 * alive.SR / alive.HOP): int(.89 * alive.SR / alive.HOP)])
    assert 61.3 < keys["slide"] < 65.3 < keys[""], keys


def test_a_fiddle_comes_down_an_octave_where_it_would_tire_the_ear():
    keys = {}
    was = sings.KNOWN["fiddle"]
    sings.KNOWN["fiddle"] = replace(was, call=lambda lines, seconds, seed, **_: keys.setdefault(len(keys), [w.key for w in lines[0]]) and np.ones((round(seconds * SR), 2), "f"))
    try:
        tune = [("verse", [(0.0, 57, .5, "in", False), (.5, 66, .5, "RAIN", True)]), ("lift", [(2.0, 57, .5, "let", False), (2.5, 69, .5, "GO", True)]), ("end", [(4.0, 47, .5, "the", False), (4.5, 69, .5, "GATE", True)])]
        sings.lead(SimpleNamespace(N=8 * SR), tune, dict(verse=.5, lift=.8, end=.4), "fiddle")
        sings.lead(SimpleNamespace(N=8 * SR), tune, dict(lift=dict(hard=.8, up=12)), "fiddle")
    finally:
        sings.KNOWN["fiddle"] = was
    assert list(keys.values()) == [[69, 78], [57, 69], [59, 81], [69, 81]]
