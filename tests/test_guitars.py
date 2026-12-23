"""The recorded guitar and the steel: what listeners caught once must not come back."""
import json

import numpy as np
import pytest
from scipy.signal import welch

from soundings import BANKS, SR
from soundings.guitar import STANDARD, Pluck, flattop
from soundings.players import acoustic, electric

pytestmark = pytest.mark.skipif(not (BANKS / "flattop" / "index.json").exists(), reason="soundings banks get flattop")
GRIP = (None, 48, 52, 55, 60, 64)


def tone(y):
    f, p = welch(y, SR, nperseg=8192)
    return [10 * np.log10(p[(f >= a) & (f < 2 * a)].sum()) for a in (125, 250, 500, 1000, 2000, 4000, 8000)]


def test_every_note_is_in_tune():
    rows = json.loads((BANKS / "flattop" / "index.json").read_text())
    assert len(rows) == 375 and max(abs(r["cents"]) for r in rows.values()) < 30


def test_never_the_same_take_twice(monkeypatch):
    used, real = [], flattop.note
    monkeypatch.setattr(flattop, "note", lambda *a: used.append(a[:3]) or real(*a))
    monkeypatch.setattr(flattop, "shine", lambda *a: (-10, -20))  # it reads the same recording again, to measure it
    flattop.render([Pluck(3, 57, True, .3, .1 + .25 * i, .33 + .25 * i, .02, 0) for i in range(8)], [(0, GRIP)], STANDARD, 2 * SR + 9600, 1, ring=0)
    assert len(used) == 8 and all(a != b for a, b in zip(used, used[1:]))


def test_soft_and_hard_are_one_guitar_and_not_hollow():
    """A run of strengths either side of a layer's edge must not jump in brightness, and the middle must be there: ours had 13 dB less from 500 Hz than from 250, records about none."""
    def one(force):
        return flattop.render([Pluck(s, m, True, force, .1 + .01 * s, 2, .05, 0) for s, m in enumerate(GRIP) if m], [(0, GRIP)], STANDARD, 2 * SR, 3)
    rows = np.array([tone(one(f)) for f in (.14, .17, .2, .3, .5, .64, .68)])
    bright = rows[:, 4] - rows[:, 1:3].max(1)
    assert np.abs(np.diff(bright)).max() < 6 and bright[-1] > bright[0]
    assert np.all(rows[:, 2] - rows[:, 1] > -8)


def test_a_finger_put_down_on_a_ringing_string_is_heard_as_a_hammer(monkeypatch):
    got = []
    monkeypatch.setattr(flattop, "render", lambda plucks, *a, **k: got.extend(plucks) or np.random.default_rng(1).normal(0, .01, a[2]).astype("f"))
    up = tuple(m + 2 if s == 4 else m for s, m in enumerate(GRIP))
    acoustic.plucked([(.1, 4, 60, True, .3), (.1, 1, 48, True, .3)], [(0, GRIP), (.5, up)], STANDARD, 2, 1, life=0)
    assert [(p.string, p.note) for p in got if p.legato] == [(4, 62)]


def test_the_steel_arrives_in_tune():
    y = electric.steel([[(.1, [(0, 64), (.9, 69)], 3.0, .8)]], 4 * SR, 5, shake=0, far=0).mean(1)
    a = y[round(2.2 * SR): round(3 * SR)]
    s = np.abs(np.fft.rfft(a * np.hanning(len(a)), 2 ** 19))
    f = np.arange(len(s)) * SR / 2 ** 19
    near = (f > 415) & (f < 466)
    assert abs(1200 * np.log2(f[near][s[near].argmax()] / 440)) < 15
