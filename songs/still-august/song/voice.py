"""Who carries the tune, until Josh sings it: one saxophone at a whisper, saying the words on the page and not only the notes, at the pitch he will sing them (C3 to C4).

She is in the water, talking up at somebody on a dock: low, close, dark and breathing. Josh, 23 Dec 2026, of this player: "i really like the whispered saxaphone overall. i think this will fit reallyw ell in our vocl reptoire".
Alone in the choruses too: with a pedal steel behind it, at either of two levels, a blind listener twice took the pair for "a clean electric guitar" and "a demo", and preferred the breath by itself. The steel only answers, from down the shore.
All of it is one stem, lead, on the voice bus: without it there is a hole the size of one voice, and nobody in the band has her line."""
import numpy as np

from paperband import SR, instruments
from paperband.sound import band, bell, comp, db, fx, put, room, shelf, trim
from paperband.voice.lead import sung_by
from . import water
from .score import SCORE as s, SHEET as page, TUNE

T = (s.N + .25) / SR


def words(*sections):
    """[breath] of [(seconds, midi, seconds long, word, leaned on)], the marks taken off."""
    late = lambda k: .012 if k[0] in "vd" else .003
    return [[(t + late(k), p, d, w.strip("^!<_=/").lower(), bool(lean)) for t, p, d, w, lean, *_ in r] for k, r in TUNE if k in sections]


def loud(y, vol):
    a = np.abs(y).max(1) > .02 * np.abs(y).max()
    return y * np.float32(db(vol) / (y[a].std() + 1e-9))


def only(y, rows):
    """Nothing at all between her lines: a recording's own hiss would be turned up with them."""
    g = np.zeros(s.N // 480 + 2, "f")
    at = np.arange(len(g)) * .01
    for r in rows:
        g = np.maximum(g, np.interp(at, [r[0][0] - .12, r[0][0] - .06, r[-1][0] + r[-1][2] + .5, r[-1][0] + r[-1][2] + 1.3], [0, 1, 1, 0]))
    return y * np.interp(np.arange(s.N) / 480, np.arange(len(g)), g).astype("f")[:, None]


def near(y, wide=.35):
    """A piano as wide as a person."""
    m = y.mean(1, keepdims=True)
    return m + wide * (y - m)


WHO = "saxophone"  # by name: when it learns something, so does this song
HARD = dict(v1=.36, c1=.42, v2=.42, c2=.46, down=.36, c3=.54)  # never past a whisper: blown harder it was "brassy, nasal", and the band is what gets bigger
TOUCH = {("c1", 0): .85, ("c1", 3): .75, ("c1", 4): .9, ("c2", 3): .8, ("c3", 3): .85, ("c3", 6): .85}  # a thing asked twice is not asked the same way: the band brings the size, she comes in under it


def spent(y):
    """Nobody has breath for ever. The word a line ends on comes in under itself, is given up unevenly, no two alike, and gets darker as it goes; held level it was "someone holding a keyboard key down".
    The last lake is all the breath she has: it arrives, swells once a little late, and goes under the water."""
    rng, t, g, dark = np.random.default_rng(3), np.arange(s.N // 240 + 2) / 200, np.zeros(s.N // 240 + 2), np.zeros(s.N // 240 + 2)
    for _, r in TUNE:
        (at, _, long, *_), last = r[-1], r is TUNE[-1][1]
        if long < .7:
            continue
        shape = [0, -1.5, .5, -1, -3.2, -3.8, -7, -11, -18] if last else np.interp(np.linspace(0, 1, 9), [0, .15, rng.uniform(.25, .4), rng.uniform(.55, .7), 1], [-3.5, -.5, rng.uniform(0, 1), rng.uniform(-5, -3), rng.uniform(-14, -10)])
        on = (t >= at - .02) & (t < at + long + 1)
        g[on] = np.interp(t[on], at + long * np.array([0, .12, .3, .42, .55, .68, .8, .92, 1.05]), shape)
        dark[on] = np.interp(t[on], at + long * np.array([.35, .95]), [0, .8 if last else .5])
    k = np.hanning(17)
    g, dark = (np.interp(np.arange(s.N) / SR, t, np.convolve(q, k / k.sum(), "same")).astype("f")[:, None] for q in (g, dark))
    return (y * (1 - dark) + band(y, 60, 900) * dark) * db(g)


def lead():
    out = np.zeros((s.N, 2), "f")
    for sections, vol in ((("v1", "v2", "down"), -21), (("c1", "c2", "c3"), -20)):
        y = loud(near(sung_by(WHO, s, [r for r in TUNE if r[0] in sections], {k: dict(hard=HARD[k]) for k in sections}, touch=TOUCH, seed=6), .5), vol)
        out += only(y.astype("f"), words(*sections))
    y = spent(fx(out, comp(-14, 2, 12, 140)))
    return y + .08 * room(band(y, 200, 5000), .5, .5, 4500)


def answers():
    """What comes back when the line lets go: the others, from under the water, on a piano and bells. It belongs to the band and never has her notes."""
    notes = [(t + .02, p + 12, d + .4, .6 if lean else .48) for r in page.sings("all") for t, p, d, w, lean, *_ in r]
    y = instruments.play("piano_felt", notes, T, 4) + .8 * instruments.play("vibraphone", [(t, p + 12, d, v * .7) for t, p, d, v in notes], T, 5)
    return water.under(y.astype("f"), .25)


PLAYERS = dict(lead=lead, answers=answers)
