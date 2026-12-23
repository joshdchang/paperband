"""One player and one bow: words share a bow until a mouth shuts, and every note is a note somebody could sing back."""
import numpy as np
import pytest

from banks.tools.measure import cents_off
from soundings import SR
from soundings.instruments import onebow
from soundings.instruments.sings import Word


def word(at, key, long, open_=.82, lean=False, more=False, stops=False, rest=0.0, hard=.5):
    return Word(at, key, long, hard, "", lean, more, 0.0, open_, 0.0, False, stops, rest)


def test_a_bow_is_turned_by_a_shut_mouth_and_by_the_same_note_said_again():
    line = [word(0, 57, .3), word(.3, 59, .3), word(.6, 62, .6, open_=.06, lean=True), word(1.2, 61, .3), word(1.5, 61, .3, open_=.34)]
    bows, _ = onebow.strokes(line, True)
    assert [len(b.notes) for b in bows] == [2, 2, 1]
    assert [b.down for b in bows] == [True, False, True]
    assert bows[-1].last and not bows[0].last


def test_a_vowel_going_on_to_another_note_never_turns_the_bow():
    bows, _ = onebow.strokes([word(0, 57, .4), word(.4, 59, .4, more=True, open_=0), word(.8, 57, .4, more=True, open_=0)], True)
    assert len(bows) == 1


@pytest.mark.parametrize("name, keys", [("cello", (50, 57, 62)), ("viola", (55, 62, 69)), ("violin", (62, 69, 74))])
def test_the_words_are_in_tune_and_come_out_the_same_twice(name, keys):
    line = [word(.2 + .7 * i, k, .7, lean=i == 1) for i, k in enumerate(keys)]
    play = lambda: onebow.tell(name, [line], 3.0, np.random.default_rng(1), 1.0, 1.0)
    y = play()
    assert y.shape == (3 * SR, 2) and np.isfinite(y).all() and np.array_equal(y, play())
    for i, k in enumerate(keys):
        assert abs(cents_off(y[round((.2 + .7 * i) * SR): round((.9 + .7 * i) * SR)], SR, k, start=.15, length=.45)) < 35


@pytest.mark.parametrize("name", ["cello", "viola", "violin"])
def test_every_recorded_bow_is_listed_once(name):
    files = [r["file"] for r in onebow.takes(name)]
    assert len(files) == len(set(files)) > 100
