"""The place a singer stands in: silent when he hasn't sung, wide, and still there when he stops."""
import numpy as np

from soundings import SR
from soundings.voice.space import around, mist


def him(at=1.0, long=1.5, seconds=5):
    t = np.arange(seconds * SR) / SR
    y = sum(np.sin(2 * np.pi * 220 * k * t) / k for k in range(1, 12)) * ((t > at) & (t < at + long)) * .1
    return np.stack([y, y], 1).astype("f")


def loud(x, a, b):
    return np.sqrt((x[round(a * SR): round(b * SR)] ** 2).mean() + 1e-20)


def test_nothing_before_him_and_something_after():
    y = around(him(), beat=.5)
    assert loud(y, 0, .9) < 1e-4
    assert loud(y, 2.8, 3.4) > .05 * loud(y, 1.2, 2.3)


def test_he_is_in_the_middle_and_the_place_is_at_the_sides():
    x = him()
    y = around(x, beat=.5)
    side = lambda z: np.sqrt(((z[:, 0] - z[:, 1]) ** 2).mean() / ((z[:, 0] + z[:, 1]) ** 2).mean())
    assert side(x) < 1e-6 and side(y) > .5


def test_a_mist_is_as_loud_as_one_and_not_the_thing_itself():
    x = him()
    y = mist(x)
    assert abs(y[np.abs(y) > 1e-4].std() - 1) < .1
    assert abs(np.corrcoef(y[:, 0], x[:, 0])[0, 1]) < .4
