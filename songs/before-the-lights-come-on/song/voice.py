"""Who sings. She moves the way he does when he hums (soundings/voice/gesture.py: how he gets onto a note, what he does on it, how he lets go, measured from fifty-seven takes; no sound of his is in
it). The street is everybody else who came outside: they have the quick line. All of them are only vowels until somebody real sings it."""
import numpy as np

from soundings.sound import band, room
from soundings.voice import close
from soundings.voice.gesture import Gestures
from .score import SCORE as s, SHEET as page, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = {"v1": (.26, .9, 2.4, .16, .004), "pre1": (.34, .93, 2.0, .18, .002), "h1": (.44, .95, 1.7, .2, .002), "v2": (.3, .91, 2.2, .16, .002), "pre2": (.4, .95, 1.8, .2, 0), "h2": (.46, .96, 1.6, .24, -.002), "after2": (.36, .95, 2.0, .22, 0),
       "bridge": (.18, .87, 2.8, .16, .01), "flicker": (.4, .95, 1.8, .2, 0), "h3": (.48, .97, 1.6, .26, -.003), "h4": (.46, .96, 1.7, .28, -.004), "last": (.24, .9, 2.5, .16, .006)}
# How hard, line by line: 1 is singing out, .5 is saying it to herself. The first chorus dares, the second can't wait, the last one doesn't care who hears.
HARD = dict(v1=(.72, .78, .84, .7), pre1=(.8, .9), h1=(.82, .84, .95, .8, .84, 1, .8), v2=(.78, .8, .86, .8, .84, .76), pre2=(.86, .95), h2=(.95, .95, 1.02, .9, .98, 1.05, 1), after2=(.9, .82, .92, .94), bridge=(.6, .62, .66, .7, .74, .84),
            h3=(1, 1, 1.05, .95, 1, 1.06, 1.02), h4=(.96, .92, 1, .92, 1.02, 1.04, 1.06, .98), last=(.62, .6, .66))
STREET = close.CROWD + [(77, .25, .045, 1.08, -12), (78, -.25, .035, .9, 0), (79, .95, .06, 1.12, -12), (80, -.95, .05, .97, 0)]


def lead():
    return close.lead(s, TUNE, {k: v for k, v in HOW.items() if any(n == k for n, _ in TUNE)}, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}, gestures=Gestures())


def doubles():
    """Herself twice more, one each side, when it is too big for one of her. Other takes of his, so they never move quite together."""
    rows = [(k, [(t + (.012 if j % 2 else -.004), *r) for j, (t, *r) in enumerate(row)]) for k, row in TUNE]
    keep = [(k, r) for k, r in rows if k in ("h1", "h2", "after2", "h3", "h4")]
    how = {k: (HOW[k][0] + .1, HOW[k][1], 1.1, .1, HOW[k][4] + .012) for k in dict(keep)}
    out = 0
    for seed, side in ((907, -.85), (1311, .85)):
        y = band(close.lead(s, keep, how, seed=seed, vary=.8, reach=.032, gestures=Gestures()), 190, 12000)
        out = out + y.mean(1, keepdims=True) * np.sqrt([1 - side, 1 + side]).astype("f")
    return out


def hums():
    """Her in the kitchen before any of it, lips shut, humming along with the fridge. One small hard room."""
    rows = page.sings("hums")
    y = close.lead(s, [("hums", r) for r in rows], {"hums": (.06, .72, 3.4, .2, .01)}, seed=52, vary=.55, reach=.032, touch={("hums", 0): .6}, gestures=Gestures())
    y = band(y, 120, 2600)
    return y + .5 * room(y, .5, .5, 3200)


def street():
    """Everybody outside. They pick up the guitar's line in the first chorus and keep it."""
    rows = page.sings("street")
    late = [r for r in rows if s.section(s.where(r[0][0] + .05)[0])[0] in ("h3", "h4")]
    y = close.many(s, rows, STREET, .45, 1.0) + close.many(s, late, close.CROWD[:4], .45, 1.0, move=s.above, vol=-27)
    return .8 * y + .5 * room(band(y, 200, 4200), 1.8, 1.0, 4200)


def joiners():
    """Two of them are already holding her note when she lets go of it."""
    want = {"v1": (0, 3), "v2": (3,), "pre1": (0,), "pre2": (1,), "h1": (6,), "bridge": (1, 3), "h4": (7,)}
    return close.joiners(s, TUNE, lambda name, k: k in want.get(name, ()), 2.0)


PLAYERS = dict(lead=lead, doubles=doubles, hums=hums, street=street, joiners=joiners)
