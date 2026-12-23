"""A recording whose blocks were scrambled at their edges comes back whole, and one that was whole comes back as it was."""
import numpy as np
import pytest

from soundings import SR
from soundings.person.clicks import BLOCK, mended, where


def _sung(seconds=8, seed=4):
    t, rng = np.arange(seconds * SR) / SR, np.random.default_rng(seed)
    turn = np.cumsum(150 * 2 ** (.4 * np.sin(2 * np.pi * .7 * t) / 12)) / SR
    y = .08 * sum(np.sin(2 * np.pi * k * turn + k) / k ** 1.3 for k in range(1, 30))
    return ((y + rng.normal(0, .0006, len(t))) * (1 - .9 * (np.sin(2 * np.pi * .4 * t) > .8))).astype("f")


def _scrambled(y, at=355, seed=0):
    q, rng = y.copy(), np.random.default_rng(seed)
    for b in range(0, len(y) - BLOCK, BLOCK):
        q[b + at: b + at + 32] = q[b + at: b + at + 32].reshape(4, 8)[rng.permutation(4)].ravel()
    return q


@pytest.mark.parametrize("at", [40, 355, 470])
def test_the_slivers_are_found_and_filled(at):
    y = _sung()
    bad = _scrambled(y, at)
    a, z = where(bad)
    assert at - 12 <= a <= at + 6 and at + 30 <= z <= at + 48  # all of it, and not much more
    good, places = mended(bad), [k for b in range(3 * BLOCK, len(y) - BLOCK, BLOCK) for k in range(b + a, b + z)]
    kinks = lambda x: np.sqrt((np.diff(x, 2, prepend=0, append=0)[places] ** 2).mean())
    off = lambda x: np.sqrt(((x - y)[places] ** 2).mean())
    assert kinks(bad) > 2 * kinks(y) and .7 * kinks(y) < kinks(good) < 1.15 * kinks(y)
    assert off(good) < .8 * off(bad)
    assert where(good) is None and np.array_equal(np.delete(good, places)[3 * BLOCK:], np.delete(y, places)[3 * BLOCK:])


def test_a_whole_recording_is_left_alone():
    y = _sung()
    assert where(y) is None and mended(y) is y
