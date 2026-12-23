"""How notes are held (soundings/instruments/hold.py) and the long drum parts (soundings/instruments/grooves.py)."""
import numpy as np
import pytest

from soundings import SR
from soundings.instruments import grooves, hold
from soundings.score import Score

rng = lambda k=1: np.random.default_rng(k)
S = Score(150, [("a", 68)], ["C"] * 68, {"C": (36, [60, 64, 67])})


def tone(hz, seconds, partials=12):
    t = np.arange(round(seconds * SR)) / SR
    y = sum(np.sin(2 * np.pi * hz * k * t + k) / k for k in range(1, partials + 1)) * .1
    return np.stack([y, y], 1).astype("f")


def test_two_players_never_move_together_and_one_never_repeats():
    a, b = (hold.life("trumpet", 67, 4000, rng(k)) for k in (1, 2))
    assert a[0].shape == a[1].shape == (4000,) and a[2].shape == (4000, hold.PARTS)
    assert abs(np.corrcoef(a[2][:, 2], b[2][:, 2])[0, 1]) < .7
    assert 0.1 < a[0].std() < 4 and a[2][:, 1:8].std(0).min() > .1


def test_a_short_recording_goes_on_without_a_hole_or_a_loop():
    y = tone(220, 1.2) * (1 + .3 * np.random.default_rng(3).normal(size=round(1.2 * SR))).astype("f")[:, None]
    z = hold.go_on(y, 6 * SR, rng(), 220)
    e = np.sqrt((z[: 5 * SR].reshape(-1, SR // 20, 2) ** 2).mean((1, 2)))
    assert len(z) == 6 * SR and 20 * np.log10(e.max() / e.min()) < 6
    x = z[2 * SR: 6 * SR, 0]
    for lag in range(int(.3 * SR), 2 * SR, 1201):  # a loop would be the same noise again
        assert np.corrcoef(np.diff(x[:SR], 3), np.diff(x[lag: lag + SR], 3))[0, 1] < .8


def test_colour_moves_partials_and_leaves_the_rest():
    y, flat = tone(330, 2), np.zeros((2 * SR // hold.STEP + 3, hold.PARTS))
    assert np.abs(hold.colour(y, 330, flat)[2000: -2000] - y[2000: -2000]).max() < 2e-3
    third = flat.copy()
    third[:, 2] = -20
    a, b = (np.abs(np.fft.rfft(q[SR // 2: SR // 2 + SR, 0] * np.hanning(SR))) for q in (y, hold.colour(y, 330, third)))
    assert 16 < 20 * np.log10(a[990] / b[990]) < 23 and abs(20 * np.log10(a[330] / b[330])) < 1.5


@pytest.mark.parametrize("name", grooves.PARTS)
def test_a_groove_lasts_and_stays_itself(name):
    bars = {}
    play = grooves.groove(name, S, 2, 66)
    for b in range(S.total):
        play(b, lambda q, k, v, b=b: bars.setdefault(b, []).append((q, k, v)), None)
    assert min(bars) == 2 and max(bars) == 66
    kept = [sum((q, k) in ((1, "snare"), (3, "snare")) for q, k, _ in bars[b]) for b in range(2, 66)]
    assert np.mean(kept) > 1.2 and len({tuple(sorted(r)) for r in bars.values()}) > 3
    assert all(0 < v <= 1 for r in bars.values() for *_, v in r)
