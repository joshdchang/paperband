"""How the singer phrases a page: what must be true whatever the numbers become."""
import numpy as np

from paperband.person import as_written
from paperband.person.engine import cells
from paperband.person.phrasing import Way, perform
from paperband.person.words import say

HOOK = [(0, 62, .25, "come", 0), (.25, 62, .5, "ON", 2), (1, 62, .25, "the", 0), (1.25, 67, 1, "LIGHTS", 2), (2.5, 62, .25, "come", 0), (2.75, 59, .75, "ON", 2)]
at = lambda t0, row: [(t + t0, *r) for t, *r in row]
TUNE = [("v1", [(0, 59, .12, "the", 0), (.12, 59, .37, "STREET", 2), (.5, 59, .12, "came", 0), (.62, 57, 1.1, "OUT", 2)]), ("h1", at(4, HOOK[:2])), ("h1", at(4, HOOK[2:])), ("h1", at(12, HOOK[:2])), ("h1", at(12, HOOK[2:]))]


def voiced(line):
    return sum(n.end - n.start for n in line.notes) / (line.end - line.start)


def sing(**meant):
    return perform(as_written(TUNE), meant)


def test_a_breath_is_one_sound():
    for way in (0, 1):
        assert all(voiced(q) > .88 for q in sing(h1=Way(way), v1=Way(way)))  # all of it but the ts of LIGHTS and STREET


def test_short_rests_are_sung_over_and_long_ones_are_breaths():
    lines = [q for q in sing(h1=Way(1)) if q.section == "h1"]
    assert [len(q.notes) for q in lines] == [6, 6]


def test_nothing_overlaps_and_nothing_is_lost():
    for way in (0, .5, 1):
        lines = sing(h1=Way(way), v1=Way(way))
        notes = [n for q in lines for n in q.notes]
        assert [n.word for n in notes] == [w for _, r in TUNE for _, _, _, w, _ in r]
        assert all(a.end <= b.start + 1e-9 for a, b in zip(notes, notes[1:]))


def test_the_same_words_again_are_sung_differently():
    a, b = [q for q in sing(h1=Way(1)) if q.section == "h1"]
    starts = lambda q: np.array([n.start - q.start for n in q.notes])
    assert np.abs(starts(a) - starts(b)).max() > .004


def test_he_leans_on_the_words_that_matter():
    for q in sing(h1=Way(1), v1=Way(0)):
        little, big = ([24 * np.log10(n.hard) for n in q.notes if bool(n.lean) == lean] for lean in (False, True))
        assert np.median(big) - np.median(little) > 2.5


def test_nobody_belts():
    """No note is pushed, what happens inside one is left to him, and "lights" has time for its ts."""
    lines = [q for q in sing(h1=Way(1)) if q.section == "h1"]
    for q in lines:
        assert max(n.hard for n in q.notes) <= 1
        i = [n.word for n in q.notes].index("LIGHTS")
        assert not any(n.bend for n in q.notes)
        a, b = cells(q, say([n.word for n in q.notes], [n.lean for n in q.notes]))[i: i + 2]
        assert b.mouth - a.end > .1  # and the engine leaves it there
