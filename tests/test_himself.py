"""What he sang is lined up by where his voice is, and a note he chose stays his."""
import numpy as np
import pytest

from soundings import SR
from soundings.person import Line, Note
from soundings.person.himself import _late, _octave, his_tune
from soundings.person.takes import Heard, Said, Take

LINE = [Line("Verse", 0, (Note(11.0, 11.4, 50, "at", False), Note(11.4, 12.2, 53, "six", True), Note(12.6, 13.4, 48, "o", True)))]


def _voice(late, octave=0, seconds=6):
    t = np.arange(seconds * SR) / SR + 10
    y = np.random.default_rng(1).normal(0, .001, len(t))
    for n in LINE[0].notes:
        on = (t >= n.start + late) & (t < n.end - .04 + late)
        hz = 440 * 2 ** ((n.pitch + octave - 69) / 12)
        y[on] += .1 * sum(np.sin(2 * np.pi * hz * k * t[on]) / k for k in range(1, 9))
    return Take("a-1", y.astype("f"), 10.0)


@pytest.mark.parametrize("late", [0, .16, .52, .92])
def test_how_late_a_try_is(late):
    found, fit = _late((_voice(late), LINE))
    assert abs(found - late) < .06 and fit > .7


@pytest.mark.parametrize("octave", [0, 12, -12])
def test_the_octave_he_sings_in(octave):
    assert _octave((_voice(.3, octave), LINE)) == octave


def test_a_note_he_chose_becomes_the_note_and_a_missed_one_does_not():
    said = [Said(n, 0, n.start, n.end, .9, off) for n, off in zip(LINE[0].notes, (.6, 3.8, 0.0))]
    h = his_tune(Heard(Take("a", np.zeros(9, "f"), 10.0), said, "", wrong=[(0, 11, "off its note by +0.6"), (1, 11.4, "off its note by +3.8")]), scale={0, 2, 4, 5, 7, 9, 11})
    assert [s.note.pitch for s in h.said] == [50, 57, 48]
    assert [w[0] for w in h.wrong] == [0]
