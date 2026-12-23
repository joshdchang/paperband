"""The loops written in Rust give what the plain formula gives, to the last bit."""
import numpy as np
import pytest

from soundings import SR, sound
from soundings.voice.throat import STEP, fine, overtones

RNG = np.random.default_rng(0)


@pytest.mark.parametrize("shape", [(3000,), (3000, 1), (3000, 2)])
@pytest.mark.parametrize("kind", ["f", "d"])
@pytest.mark.parametrize("when", [-.02, 0, .013, .19, .9])
def test_one_sound_into_another(shape, kind, when):
    x, before = RNG.normal(size=shape).astype(kind), RNG.normal(size=(10000, 2)).astype("f")
    i = round(when * SR)
    a, b = max(-i, 0), max(0, min(len(before) - i, len(x)))
    part = x.reshape(len(x), -1)[a:max(a, b)]
    want, got = before.copy(), before.copy()
    want[max(0, i): max(0, i) + len(part)] += part * (np.sqrt([1.4, .6]) * 10 ** (-7.3 / 20)).astype("f")
    sound.put(got, x, when, -7.3, -.4)
    assert np.array_equal(want, got)
    if shape != (3000,):
        want, got = before.copy(), before.copy()
        want[max(0, i): max(0, i) + len(part)] += .37 * part
        sound.add(got, x, when, .37)
        assert np.array_equal(want, got)


def test_a_control_as_fine_as_the_sound():
    x = RNG.normal(size=333)
    want = np.interp(np.arange(333 * STEP) / STEP, np.arange(333), x).astype("f")
    assert np.array_equal(fine(x), want)
    assert np.array_equal(fine(x, STEP, 100, np.empty(50 * STEP, "f")), want[100 * STEP: 150 * STEP])


def test_silence_is_not_worked_out_and_nothing_else_changes():
    n = 1000
    breath = np.where((np.arange(n) > 250) & (np.arange(n) < 611), 1., 0.)
    phase = np.cumsum(np.full(n * STEP, .05))
    parts = [(np.abs(RNG.normal(size=n)) * (np.arange(n) < 500 + 100 * k), RNG.normal(size=n)) for k in range(4)]
    whole = np.zeros(n * STEP, "f")
    for k, (loud, turn) in enumerate(parts, 1):
        whole += fine(loud) * np.sin(k * phase + fine(turn))
    assert np.array_equal(whole * fine(breath), overtones(phase, parts, breath) * fine(breath))
