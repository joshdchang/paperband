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


@pytest.mark.parametrize("name, low", [("cello", 50), ("viola", 62), ("violin", 62)])
def test_words_meant_alike_come_out_alike(name, low):
    keys = [low + k for k in (0, 2, 4, 7, 9, 12, 7, 4)]
    line = [word(.2 + .5 * i, k, .5, lean=True) for i, k in enumerate(keys)]
    y = onebow.tell(name, [line], 5.0, np.random.default_rng(2), 1.0, 1.0)[:, 0]
    loud = [10 * np.log10(np.mean(y[round((.25 + .5 * i) * SR): round((.6 + .5 * i) * SR)] ** 2)) for i in range(len(keys))]
    assert np.std(loud) < 3, np.round(loud, 1)  # 6.6 before a player listened to themselves


def test_a_bow_made_to_last_does_not_sink_where_it_is_joined():
    row = min(onebow.takes("viola"), key=lambda r: r["seconds"])
    y = onebow.string("viola", row["file"])
    long = onebow.longer(y, 6 * SR, 440 * 2 ** ((row["midi"] - 69) / 12))
    loud = [10 * np.log10(np.mean(long[i: i + 2400] ** 2)) for i in range(SR // 2, 6 * SR - 4800, 2400)]
    assert len(long) >= 6 * SR and np.median(loud) - min(loud) < 4


def test_a_folk_hand_plays_the_open_string_for_a_whole_bow_and_brushes_a_cut():
    line = [word(0, 74, .3, lean=True)._replace(word="+drone"), word(.3, 76, .3)]
    under = onebow.drones("violin", onebow.strokes(line, True)[0], 0, np.random.default_rng(0))
    assert [(w.key, round(w.long, 2)) for w in under] in ([(69, .58)], [(62, .58)])
    cut, tune = onebow.graced([word(0, 71, .3)._replace(word="+cut")], np.random.default_rng(0), 0)
    assert cut.key > tune.key and cut.long < .06 and cut.hard < tune.hard and tune.more
