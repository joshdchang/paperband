"""How the singer phrases a page: what must be true whatever the numbers become."""
import numpy as np

from soundings.person import as_written
from soundings.person.engine import cells
from soundings.person.phrasing import Way, perform
from soundings.person.words import say

HOOK = [(0, 62, .25, "come", 0), (.25, 62, .5, "ON", 2), (1, 62, .25, "the", 0), (1.25, 67, 1, "LIGHTS", 2), (2.5, 62, .25, "come", 0), (2.75, 59, .75, "ON", 2)]
at = lambda t0, row: [(t + t0, *r) for t, *r in row]
TUNE = [("v1", [(0, 59, .12, "the", 0), (.12, 59, .37, "STREET", 2), (.5, 59, .12, "came", 0), (.62, 57, 1.1, "OUT", 2)]), ("h1", at(4, HOOK[:2])), ("h1", at(4, HOOK[2:])), ("h1", at(12, HOOK[:2])), ("h1", at(12, HOOK[2:]))]


def voiced(line):
    return sum(n.end - n.start for n in line.notes) / (line.end - line.start)


def sing(**meant):
    return perform(as_written(TUNE), meant)


def test_a_chorus_is_one_sound_and_a_verse_has_holes():
    sung, told = sing(h1=Way(1)), sing(h1=Way(0))
    assert voiced([q for q in sung if q.section == "h1"][0]) > .9  # all of it but the ts of LIGHTS
    assert all(voiced(q) < .95 for q in told if len(q.notes) > 2)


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
    lengths = lambda q: np.array([n.end - n.start for n in q.notes])
    assert np.abs(lengths(a) - lengths(b)).max() > .1


def test_a_verse_hangs_one_word_and_keeps_its_words_whole():
    lines = perform(as_written([("v1", [(0, 59, .12, "the", 0), (.12, 59, .37, "TALK", 2), (.49, 59, .3, "ing", 0), (1, 59, 1, "TOWN", 2)]), ("v1", [(4, 59, .3, "my", 0), (4.3, 59, 1, "LOVE", 2)])]), {"v1": Way(0)})
    assert lines[0].notes[1].end == lines[0].notes[2].start
    assert lines[0].end - lines[0].notes[-1].start < lines[1].end - lines[1].notes[-1].start < 1


def test_nobody_belts():
    """No note is pushed, none is overshot or shaken, and "lights" has time for its ts."""
    lines = [q for q in sing(h1=Way(1)) if q.section == "h1"]
    for q in lines:
        assert max(n.hard for n in q.notes) <= 1
        i = [n.word for n in q.notes].index("LIGHTS")
        assert max(y for _, y in q.notes[i].bend) < .35
        a, b = cells(q, say([n.word for n in q.notes], [n.lean for n in q.notes]))[i: i + 2]
        assert b.mouth - a.end > .1  # and the engine leaves it there
