"""Several instruments heard as one singer: every word on its note, and nothing between the lines."""
from types import SimpleNamespace

import numpy as np
import pytest

from soundings import SR
from soundings.voice.told import told

LINE = [(1.0, 50, .3, "i", 0), (1.3, 54, .6, "LEFT", 2), (1.9, 50, .3, "the", 0), (2.2, 57, 1.2, "LIGHT", 2)]
TUNE = [("v1", LINE), ("v1", [(t + 5, *rest) for t, *rest in LINE])]
SONG = SimpleNamespace(N=10 * SR)
NEAR = dict(body=.7, size=.12)


@pytest.fixture(scope="module")
def sung():
    return told(SONG, TUNE, NEAR)


def test_nothing_sounds_between_the_lines(sung):
    assert sung.shape == (SONG.N, 2) and np.isfinite(sung).all()
    assert np.abs(sung[round(5.0 * SR): round(5.6 * SR)]).max() < .02 * np.abs(sung).max()


def test_a_long_word_is_on_its_note(sung):
    y = sung[round(2.4 * SR): round(3.2 * SR)].mean(1)
    f = np.fft.rfftfreq(8 * len(y), 1 / SR)
    near = (f > 150) & (f < 300)
    peak = f[near][np.abs(np.fft.rfft(y * np.hanning(len(y)), 8 * len(y)))[near].argmax()]
    assert abs(12 * np.log2(peak / 440) + 69 - 57) < .3


def test_a_take_comes_out_the_same_twice(sung):
    assert np.array_equal(sung, told(SONG, TUNE, NEAR))
