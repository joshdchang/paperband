"""The acoustic with body="wood", and the steel: what listeners caught once must not come back."""
import numpy as np
from scipy.signal import welch

from soundings import SR
from soundings.guitar import STANDARD
from soundings.players import acoustic, electric

GRIP = (None, 48, 52, 55, 60, 64)


def test_the_acoustic_has_no_hole_in_its_middle():
    """It had up to 13 dB less from 500 Hz than from 250. Four records he loves have 0 to 4."""
    y = acoustic.plucked([(.1 + .2 * i, s, GRIP[s], True, .3) for i, s in enumerate((1, 3, 4, 2, 5, 3, 1, 4, 3, 5))], [(0, GRIP)], STANDARD, 3, 1, life=0).mean(1)
    f, p = welch(y, SR, nperseg=8192)
    low, mid = (p[(f >= a) & (f < 2 * a)].sum() for a in (250, 500))
    assert 10 * np.log10(mid / low) > -6


def test_a_finger_put_down_on_a_ringing_string_is_heard_as_a_hammer(monkeypatch):
    got = []
    monkeypatch.setattr(acoustic, "wood", lambda plucks, grips, tuning, n, seed: got.extend(plucks) or np.random.default_rng(1).normal(0, .01, n).astype("f"))
    up = tuple(m + 2 if s == 4 else m for s, m in enumerate(GRIP))
    acoustic.plucked([(.1, 4, 60, True, .3), (.1, 1, 48, True, .3)], [(0, GRIP), (.5, up)], STANDARD, 2, 1, life=0)
    assert [(p.string, p.note) for p in got if p.legato] == [(4, 62)]


def test_the_hand_steps_back_under_a_singer_and_stays_near_the_beat():
    strokes = [(.25 * i, 3, 55, True, .3) for i in range(40)]
    alone, under = (acoustic.phrased(strokes, np.random.default_rng(3), hears=h) for h in ((), [(4, 3, .9)]))
    force = lambda rows, a, b: np.mean([r[4] for r in rows if a < r[0] < b])
    assert force(under, 4.5, 6.5) < .85 * force(alone, 4.5, 6.5)
    assert force(under, 1, 3) > force(alone, 1, 3)
    assert max(abs(a[0] - b[0]) for a, b in zip(strokes, alone)) <= .027


def test_the_steel_arrives_in_tune():
    y = electric.steel([[(.1, [(0, 64), (.9, 69)], 3.0, .8)]], 4 * SR, 5, shake=0, far=0).mean(1)
    a = y[round(2.2 * SR): round(3 * SR)]
    s = np.abs(np.fft.rfft(a * np.hanning(len(a)), 2 ** 19))
    f = np.arange(len(s)) * SR / 2 ** 19
    near = (f > 415) & (f < 466)
    assert abs(1200 * np.log2(f[near][s[near].argmax()] / 440)) < 15
