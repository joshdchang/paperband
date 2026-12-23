"""A steel bar on a dobro, a glass tube on an electric guitar, and the hand that makes them say words."""
import numpy as np
import pytest

from soundings import SR
from soundings.instruments import play
from soundings.instruments.guitar import dobro
from soundings.instruments.guitar.telling import rows_of
from soundings.instruments.sings import KNOWN, Word


def pitch(y, a, b):
    x = y.mean(1)[int(a * SR): int(b * SR)]
    x = x - x.mean()
    r = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * len(x))) ** 2)
    lo, hi = SR // 700, SR // 100
    return 69 + 12 * np.log2(SR / (lo + np.argmax(r[lo:hi])) / 440)


@pytest.mark.parametrize("name", ["dobro", "slide_guitar"])
def test_the_bar_goes_where_it_is_sent(name):
    y = play(name, [(.1, 57, .7, .7), (.8, 60, 1.2, .7, "slide")], 2.4, seed=2)
    assert abs(pitch(y, .3, .7) - 57) < .3
    assert abs(pitch(y, 1.4, 1.9) - 60) < .4


def test_a_note_on_a_dobro_is_stopped_by_the_hand():
    y = dobro.play(3 * SR, [(.1, 62, .8, .7)], 1, space=0, others=0)
    size = lambda a, b: np.sqrt((y[int(a * SR): int(b * SR)] ** 2).mean())
    assert size(1.3, 1.6) < .05 * size(.4, .8)


def word(at, key, shut=.62, **more):
    return Word(at, key, .3, .7, "la", more.pop("lean", False), False, .02, shut, 0, False, False, 0, **more)


def test_a_small_word_is_reached_on_the_same_pick_and_not_across_a_hard_consonant():
    count = lambda shut: sum(len(rows_of([[word(0, 60), word(.3, 62, shut)]], np.random.default_rng(k), join=1)[1]) for k in range(5))
    assert count(.62) == 5 and count(.06) == 10


def test_the_climb_is_not_the_same_every_time():
    rows, _ = rows_of([[word(k, 64, lean=True, climbs=True)] for k in range(6)], np.random.default_rng(1))
    far = sorted(path[1][1] - path[0][1] for lane in rows for _, path, *_ in lane)
    assert far[0] < 3 < 5 < far[-1]


def test_all_four_sing():
    assert {"pedal_steel", "slide_guitar", "electric_guitar", "dobro"} <= set(KNOWN)
