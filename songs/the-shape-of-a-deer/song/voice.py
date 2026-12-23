"""Who sings. The driver is the hum he likes; the road is a bass man; three more stand above him in the stairwell.

The four in the stairwell say real syllables. Who they are is one line, FOLK, so that better people can be put in without touching a part."""
import os

import numpy as np

from soundings.players import stairwell
from soundings.sound import band, bell, comp, fx, put, room, silence, trim
from soundings.voice import close
from .score import FOOT, SCORE as s, SHEET as page, STILL, TUNE, joints

FOLK = stairwell.WHO
HUM = os.environ.get("HUM")  # HUM=1 renders the four with the humming voice, quickly, while the singers' queue is long

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(v2=(.32, .93, 2.0, .22, .002), c2=(.48, .97, 1.55, .24, 0), dark=(.16, .88, 2.5, .16, .006), v1=(.28, .92, 2.1, .2, .003), pre1=(.34, .94, 1.9, .22, .002), c1=(.46, .97, 1.6, .24, 0), c3=(.5, .98, 1.5, .24, 0))
HARD = dict(v1=(.8, .85, .8, .9), pre1=(.9, .85), c1=(1, .92, 1.08), v2=(.86, .9, .84, .92, .95), c2=(1, .92, 1.08, .96, 1, .95, 1.1, 1.08), dark=(.62, .58, .66, .6, .62, .5), c3=(1.02, .95, 1.1, 1, 1.04, 1, 1.15, 1.1))


def lead():
    from soundings.voice.gesture import Gestures
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}, gestures=Gestures())


def road_says():
    """What the bass man sings, as breaths: da-DUM on every joint from the third on, straight from the road's own times."""
    out, js, third = [], joints(), 0
    for (t0, v0, a), (t1, v1, b) in zip(js[::2], js[1::2]):
        nxt = 1.6 if t1 >= FOOT + 1.9 else .8 / max(v1, .3)
        i = len(out)
        if t0 > s.lead + 2.2:  # the first two are only tyres
            out.append([(t0, 41, min(.2, t1 - t0 - .015), "da", .5), (t1, 41, min(.42, .6 * nxt) if i % 4 != 3 else .5, "DUM", 1.0)])
    out.append([(js[-1][0], 41, .2, "da", .6)])  # the last joint: the front wheels go over it and the back ones don't
    return out


def man():
    rows = road_says()
    if HUM:
        return close.many(s, rows, who=[(71, 0, 0, 1.25, 0)], bright=.34, low=1.3, vol=-22)
    y = stairwell.part(s, "bass", rows, folk=FOLK, name="man")
    return np.stack([y, y], 1)


SYL = dict(low=("doo", "ooh"), mid=("shoo", "ooh"), top=("loo", "ooh"))


def stand(who, pan):
    """One of the three above him: short notes have a consonant of their own, long ones open their mouth."""
    rows = []
    last = None
    for b, q, n, d, v in page.notes(who, 53 if who != "top" else 53):
        t, long = s.at(b, q), s.long(b, q, d)
        short, held = SYL[who]
        if last is not None and t - last < .03:
            rows[-1].append((t, n, long, "~", v))
        else:
            rows.append([(t, n, long * (.9 if d <= 1 else .97), short if d <= 1 else held, v)])
        last = t + long
    if HUM:
        return close.many(s, [[(t, n, d, "OH" if w == "~" else "DOO" if d < .5 else "OH", 2) for t, n, d, w, v in r] for r in rows], who=[(72 + len(who) + ord(who[0]), pan, 0, 1.05 if who != "top" else .92, 0)], bright=.4, low=.8, vol=-24)
    y = stairwell.part(s, who, rows, folk=FOLK, name=who)
    return np.stack([y, y], 1) * np.sqrt([1 - pan, 1 + pan]).astype("f")


def low():
    return stand("low", -.55)


def mid():
    return stand("mid", .55)


def top():
    return stand("top", .1)


def seat():
    """The other half of the name. Nobody in a stairwell: somebody in the seat."""
    row = [[(STILL + 12.6, 41, .55, "DUM", .5)]]
    y = close.many(s, row, who=[(71, 0, 0, 1.25, 0)], bright=.2, low=1.5, vol=-26) if HUM else np.repeat(stairwell.part(s, "bass", row, folk=FOLK, name="seat", takes=1, seed=4)[:, None], 2, 1)
    return y * np.sqrt([.45, 1.55]).astype("f")


PLAYERS = dict(lead=lead, man=man, low=low, mid=mid, top=top, seat=seat)
