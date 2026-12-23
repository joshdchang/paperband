"""The acoustic with body="wood", and the steel: what listeners caught once must not come back."""
import numpy as np
from scipy.signal import welch

from soundings import SR
from soundings.guitar import STANDARD, flattop
from soundings.guitar.family import KINDS, TUNED
from soundings.players import acoustic, electric, folk
from soundings.score import Score
from soundings.sound import band

GRIP = (None, 48, 52, 55, 60, 64)


def test_the_acoustic_has_no_hole_in_its_middle():
    """It had up to 13 dB less from 500 Hz than from 250. Four records he loves have 0 to 4."""
    y = acoustic.plucked([(.1 + .2 * i, s, GRIP[s], True, .3) for i, s in enumerate((1, 3, 4, 2, 5, 3, 1, 4, 3, 5))], [(0, GRIP)], STANDARD, 3, 1, life=0).mean(1)
    f, p = welch(y, SR, nperseg=8192)
    low, mid = (p[(f >= a) & (f < 2 * a)].sum() for a in (250, 500))
    assert 10 * np.log10(mid / low) > -6


def test_a_finger_put_down_on_a_ringing_string_is_heard_as_a_hammer(monkeypatch):
    got = {}
    monkeypatch.setattr(acoustic.flattop, "play", lambda touches, grips, tuning, n, seed, **k: got.update(k, touches=touches) or np.random.default_rng(1).normal(0, .01, (n, 2)).astype("f"))
    up = tuple(m + 2 if s == 4 else m for s, m in enumerate(GRIP))
    acoustic.plucked([(.1, 4, 60, True, .3), (.1, 1, 48, True, .3)], [(0, GRIP), (.5, up)], STANDARD, 2, 1, life=0)
    assert got["hammered"] == [(.5, 4)]
    assert sorted(e.string for e in got["touches"]) == [1, 4, 4]


def test_a_string_plucked_while_it_rings_is_not_started_again():
    """The old one began every note from nothing, so the second pluck sounded just like the first. A real string is still moving, and the finger stops it first."""
    one = lambda t: flattop.Touch(3, t, 1.5, .2, .0008, .008, .4, .006, 1., .1)
    play = lambda *t: flattop.play([one(x) for x in t], [(0, GRIP)], STANDARD, SR, 1, hand=0).mean(1)
    first, second, both = play(.1), play(.4), play(.1, .4)
    after = slice(round(.42 * SR), round(.6 * SR))
    size = lambda y: np.sqrt(np.mean(y[after] ** 2))
    assert abs(first[:round(.38 * SR)] - both[:round(.38 * SR)]).max() < 1e-5 * abs(first).max()
    assert size(both - second) > .05 * size(second)  # what was ringing changes the new note
    assert size(both - second) < .8 * size(first)    # and the finger took most of it away


def test_the_two_microphones_hear_a_guitar_and_not_a_pan():
    y = flattop.play([flattop.Touch(s, .1, 1.5, .2, .0008, .008, .4, .006, 1., .1) for s in (1, 3)], [(0, GRIP)], STANDARD, SR, 1)
    low, high = (np.corrcoef(band(y, a, b)[SR // 5:].T)[0, 1] for a, b in ((80, 250), (1500, 6000)))
    assert low > .95 > high  # a wave longer than a hand is the same at both, a short one is not


def test_a_waiting_finger_only_takes():
    """Held for long it used to feed the overtones over 12 kHz until they were 60 dB over the note."""
    held = [flattop.Touch(4, .05, 2, .2, .0004, .004, .5, .01), flattop.Touch(4, .6, 1, .17, .0005, .004, .7, .3)]
    y = flattop.play(held, [(0, GRIP)], STANDARD, SR, 1, hand=0, space=0).mean(1)
    assert abs(y[round(.45 * SR):round(.59 * SR)]).max() < .5 * abs(y[round(.05 * SR):round(.2 * SR)]).max()


def test_a_hammer_on_does_not_crack():
    up = tuple(m + 2 if s == 3 else m for s, m in enumerate(GRIP))
    first, down = flattop.Touch(3, .05, 2.5, .2, .0005, .005, .5, .01), flattop.Touch(3, .403, 1, .84, .0011, .008, .15, .0025, 0., 0.)
    plucked, both = (flattop.play(e, [(0, GRIP), (.4, up)], STANDARD, SR, 1, hammered=[(.4, 3)], hand=0, space=0).mean(1) for e in ([first], [first, down]))
    top = lambda y, a, b: abs(band(y, 2500, 9000)[round(a * SR):round(b * SR)]).max()
    assert max(top(plucked, .395, .5), top(both, .395, .5)) < .7 * top(both, .045, .15)


def test_the_left_hand_follows_the_right():
    """The notes wander off the page's time, and each must still be stopped at its own fret."""
    up = tuple(m + 2 if s == 4 else m for s, m in enumerate(GRIP))
    for late in (-.05, .05):
        moved = acoustic.followed([(.1, 4, 60), (.5 + late, 4, 62)], [(0, GRIP), (.5, GRIP), (.51, up)])
        assert [g for t, g in moved if t <= .5 + late][-1] == up


def test_the_hand_steps_back_under_a_singer_and_stays_near_the_beat():
    strokes = [(.25 * i, 3, 55, True, .3) for i in range(40)]
    alone, under = (acoustic.phrased(strokes, np.random.default_rng(3), hears=h) for h in ((), [(4, 3, .9)]))
    force = lambda rows, a, b: np.mean([r[4] for r in rows if a < r[0] < b])
    assert force(under, 4.5, 6.5) < .85 * force(alone, 4.5, 6.5)
    assert force(under, 1, 3) > force(alone, 1, 3)
    assert max(abs(a[0] - b[0]) for a, b in zip(strokes, alone)) <= .05


def test_the_steel_arrives_in_tune():
    y = electric.steel([[(.1, [(0, 64), (.9, 69)], 3.0, .8)]], 4 * SR, 5, shake=0, far=0).mean(1)
    a = y[round(2.2 * SR): round(3 * SR)]
    s = np.abs(np.fft.rfft(a * np.hanning(len(a)), 2 ** 19))
    f = np.arange(len(s)) * SR / 2 ** 19
    near = (f > 415) & (f < 466)
    assert abs(1200 * np.log2(f[near][s[near].argmax()] / 440)) < 15


def loudest(y, low, high):
    s = np.abs(np.fft.rfft(y * np.hanning(len(y)), 2 ** 19))
    f = np.arange(len(s)) * SR / 2 ** 19
    near = (f > low) & (f < high)
    return f[near][s[near].argmax()]


def test_every_relative_is_in_tune():
    for name, kind in KINDS.items():
        tuning = TUNED[name]
        for s in (0, len(tuning) - 1):
            y = flattop.play([flattop.Touch(s, .05, 1.5, .2, .0005)], [(0, tuple(m if i == s else None for i, m in enumerate(tuning)))], tuning, 2 * SR, 1, hand=0, space=0, kind=kind).mean(1)
            true = 440 * 2 ** ((tuning[s] - 69) / 12)
            assert abs(1200 * np.log2(loudest(y[SR // 5:], true * .94, true * 1.06) / true)) < 15, (name, s)


def test_a_twelve_string_has_the_octave_beside_its_low_strings():
    play = lambda kind: flattop.play([flattop.Touch(1, .05, 1.5, .2, .0005)], [(0, (None, 45, None, None, None, None))], STANDARD, SR, 1, hand=0, space=0, kind=KINDS[kind]).mean(1)
    size = lambda y, hz: np.sqrt(np.mean(band(y, hz * .94, hz * 1.06) ** 2))
    six, twelve = play("guitar"), play("twelve")
    assert size(twelve, 220) / size(twelve, 110) > 1.3 * size(six, 220) / size(six, 110)


def test_a_mandolins_tremolo_is_a_wrist_and_not_a_row_of_notes(monkeypatch):
    got = []
    monkeypatch.setattr(folk.flattop, "play", lambda touches, grips, tuning, n, seed, **k: got.extend(touches) or np.random.default_rng(1).normal(0, .01, (n, 2)).astype("f"))
    s = Score(80, [("v", 2)], ["C", "C"], {"C": (36, [60, 64, 67])}, lead=.3, tail=1)
    folk.mandolin(s, [(0, 0, 76, 6, .7, True)])
    gaps, force = np.diff([e.start for e in got])[1:], np.array([e.force for e in got])
    assert 9 < 1 / np.median(gaps) < 14 and np.std(gaps) / np.mean(gaps) > .07
    assert force[len(force) // 2:][:6].mean() > 1.8 * force[2:8].mean()  # it swells
