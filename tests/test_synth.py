"""The synthesiser (paperband/instruments/synth.py): nothing folds back, every patch is in tune, and the hands that drive it do what they say."""
import numpy as np
import pytest

from banks.tools.measure import cents_off
from paperband import SR
from paperband.instruments import synth
from paperband.score import Score

BARE = synth.Patch((("saw", 0, 0, 1),), drift=0, loose=0, cutoff=19000, track=0, env=0, touch=0, res=0, drive=0, poles=2, amp=(.002, .1, 1, .05))


def loud(y, a, b):
    return 10 * np.log10((y[round(a * SR): round(b * SR)] ** 2).mean() + 1e-12)


def pitch(y, a, b):
    """Hz of a low, plain sound, by its zero crossings."""
    x = y[round(a * SR): round(b * SR)].mean(1)
    up = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]
    return (len(up) - 1) * SR / (up[-1] - up[0])


def test_nothing_folds_back():
    y = synth.play([(.1, 100, 2, .8)], 2.3, 1, BARE)[SR // 2: SR // 2 + SR, 0]
    power, f0 = np.abs(np.fft.rfft(y * np.blackman(SR))) ** 2, 440 * 2 ** (31 / 12)
    f = np.arange(len(power))
    partial = np.abs(f / f0 - np.round(f / f0)) * f0 < 12
    assert 10 * np.log10(power[20:][~partial[20:]].sum() / power[partial].sum()) < -90


@pytest.mark.parametrize("name", synth.PATCHES)
def test_in_tune_and_never_twice_the_same(name):
    p = synth.PATCHES[name]
    m = 36 if p.voices == 1 and p.cutoff < 1000 else 67
    y = synth.play([(.1, m, 1.8, .7), (3, m, 1.8, .7)], 5.4, 2, name)
    assert np.isfinite(y).all() and np.abs(y).max() < 1 and abs(cents_off(y[SR // 10: 2 * SR], SR, m, start=.5, length=1.2)) < 12
    a, b = (y[round(t * SR): round((t + 1) * SR), 0] for t in (.3, 3.2))
    assert np.abs(a - b).max() > .05 * np.abs(a).max()


def test_notes_that_touch_slide_and_notes_that_do_not_are_struck():
    slid = synth.play([(.1, 33, 1, .8), (1.1, 45, 1, .8)], 2.4, 1, "sub", glide=.3)
    struck = synth.play([(.1, 33, .7, .8), (1.1, 45, 1, .8)], 2.4, 1, "sub", glide=.3, fall=(0, 1))
    assert 60 < pitch(slid, 1.1, 1.2) < 100 and abs(pitch(slid, 1.7, 2.0) - 110) < 2
    assert abs(pitch(struck, 1.12, 1.3) - 110) < 3


def test_the_gate_shuts():
    y = synth.play([(0, 60, 2, .8)], 2, 1, "glitter", after="", gate=[(0, .5, .85), (1, .5, .85)])
    assert loud(y, .6, .9) < loud(y, 1.1, 1.4) - 50


def test_steps_and_arp_follow_the_page():
    s = Score(120, [("a", 2)], ["C", "C"], {"C": (36, [60, 64, 67])}, lead=.5)
    row = synth.steps(s, "x.o-|9...", 0, 2)
    assert [round(t, 3) for t, *_ in row] == [.5, 1.5, 2.5] and row[1][1] > 1.8 * row[0][1] and row[0][2] > row[1][2]
    held = [(s.at(0), m, 4, .7) for m in (60, 64, 67)]
    way = lambda w, o=1: [m for _, m, *_ in synth.arp(held, synth.steps(s, "xxxxxxxx", 0, 1), w, o)]
    assert way("up") == [60, 64, 67, 60, 64, 67, 60, 64] and way("updown")[:5] == [60, 64, 67, 64, 60] and way("0213")[:4] == [60, 67, 64, 72] and way("up", 2)[3] == 72


def test_breathing_comes_back():
    x = np.ones((SR, 2), "f")
    y = synth.breathe(x, [.5], 9, .2)
    assert y[round(.45 * SR), 0] > .99 and y[round(.505 * SR), 0] < .4 and y[round(.75 * SR), 0] > .99


def test_an_unknown_setting_is_named():
    with pytest.raises(TypeError, match="cutof"):
        synth.play([(0, 60, 1, .5)], 1, cutof=3)
