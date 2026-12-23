"""The guests (soundings/instruments): in tune, never the same note twice, and they do what the player's hand does."""
import numpy as np
import pytest

from banks.tools.measure import cents_off
from soundings import SR, instruments
from soundings.instruments import crowd, small_kit

LOW, HIGH = dict(synth_bass=33, tape_flutes=62), dict(synth_bass=45)


def loud(y, a, b):
    return 10 * np.log10((y[round(a * SR): round(b * SR)] ** 2).mean() + 1e-12)


@pytest.mark.parametrize("name", ["harmonium", "accordion", "piano_felt", "tape_flutes", "tape_strings", "synth_bass", "synth_poly", "harmonica", "horns"])
def test_in_tune_and_no_note_twice(name):
    for m in (LOW.get(name, 60), HIGH.get(name, 74)):
        y = instruments.play(name, [(.1, m, 1.8, .6), (2.4, m, 1.8, .6)], 4.6, 3)
        assert np.isfinite(y).all() and loud(y, .4, 1.4) > -45
        assert abs(cents_off(y[round(.1 * SR): round(1.9 * SR)], SR, m, start=.5, length=1.2)) < 25  # half of what the ear forgives in reeds
        a, b = (y[round(t * SR): round((t + 1.5) * SR)].mean(1) for t in (.2, 2.5))
        assert np.abs(a - b).max() > .05 * np.abs(a).max()


def test_same_seed_same_sound():
    row = [(.1, 60, .8, .6), (1, 67, .8, .7)]
    for name in ("harmonium", "synth_poly", "piano_felt"):
        assert np.array_equal(instruments.play(name, row, 2.2, 5), instruments.play(name, row, 2.2, 5))


def test_the_bellows_swell():
    y = instruments.play("harmonium", [(0, 60, 6, .7), (0, 67, 6, .7)], 6, 1, bellows=[(0, .15), (5, 1)])
    assert loud(y, 4.5, 5.5) > loud(y, .8, 1.8) + 6


def test_the_pedal_lets_a_note_ring():
    row = [(.1, 60, .4, .6)]
    held, let_go = (instruments.play("piano_felt", row, 3, 1, pedal=p) for p in ([(0, 2.8)], []))
    assert loud(held, 1.2, 1.8) > loud(let_go, 1.2, 1.8) + 15


def test_the_filter_opens():
    bright = lambda y: (lambda p: p[4000:].sum() / p.sum())(np.abs(np.fft.rfft(y[SR: 2 * SR].mean(1), 2 * SR)) ** 2)
    shut, wide = (instruments.play("synth_poly", [(0, 60, 2.4, .7)], 2.6, 1, filter=[(0, v)]) for v in (.2, .9))
    assert bright(wide) > 4 * bright(shut)


def test_a_tape_runs_out():
    y = instruments.play("tape_strings", [(0, 60, 12, .7)], 12, 1)
    assert loud(y, 6, 7) > loud(y, 9, 11) + 40


def test_people_come_back_on_their_own_and_never_the_same():
    got = small_kit.play([(.2, "stomps", .8), (1.2, "stomps", .8), (.7, "claps_all", .8), (.2, "kick_soft", .8)], 2.2, 3)
    assert set(got) == {"stomps", "claps_all", "kick"}
    a, b = (got["stomps"][round(t * SR): round((t + .4) * SR)].mean(1) for t in (.2, 1.2))
    assert np.abs(a - b).max() > .2 * np.abs(a).max()
    assert crowd.crowd("stomps", [(.2, .8)], 1, 3).shape == (SR, 2)
