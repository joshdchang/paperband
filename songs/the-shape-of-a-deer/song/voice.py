"""Who sings. The driver is the hum he likes; the road is a bass man; three more stand above him in the stairwell.

The four in the stairwell say real syllables. Who they are is one line, FOLK, so that better people can be put in without touching a part."""
import os

import numpy as np

from soundings.instruments import nonsense, stairwell
from soundings.world.field import found, whole
from soundings import SR
from soundings.sound import band, bell, fx, put, shelf, silence, trim
from soundings.voice import close
from .score import FOOT, KEY, LAST, SCORE as s, SHEET as page, STILL, TUNE, joints

FOLK = stairwell.WHO
ENGINE = os.environ.get("ENGINE")  # ENGINE=1: the singing engine and its made-up people; otherwise the four are made from nothing
say = stairwell.part if ENGINE else nonsense.part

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


def _held():
    """The long notes he was cut from: an ooh he is easy on, and a lower one."""
    y = whole("deepman").mean(1)
    return [(y[round(a * SR): round((a + 1.7) * SR)], p) for a, p in ((2.72, 44), (2.72, 44), (.55, 39))]


def man():
    rows = road_says()
    y = band(np.repeat(stairwell.doom(s, rows, _held())[:, None], 2, 1), 45, 6500).mean(1)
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
    y = say(s, who, rows, folk=FOLK, name=who)
    y = np.stack([y, y], 1) * np.sqrt([1 - pan, 1 + pan]).astype("f")
    if ENGINE:
        return y
    # until real people stand here: the hummed voices he likes for the body of it, and the other for the edges of the syllables
    hum = close.many(s, [[(t, n, d, "~" if w == "~" else "DOO" if w in SYL[who][:1] else "ahh", 2) for t, n, d, w, v in r] for r in rows], who=[(72 + len(who) + ord(who[0]), pan, 0, .92 if who == "top" else 1.05, 0), (91 + ord(who[1]), pan * .4, .02, .98, 0)], bright=.42, low=.7, vol=-24)
    return hum + .45 * y


def low():
    return stand("low", -.55)


def mid():
    return stand("mid", .55)


def top():
    return stand("top", .1)


def seat():
    """The other half of the name. Nobody in a stairwell: somebody in the seat, who finds enough breath to start it and not enough to finish."""
    out, t = silence(s.N), STILL + LAST
    air = trim(band(found("breathin", .05, .95, peak=.05), 450, 7000), .12, .1)
    put(out, air, t - .98, 0, .5)
    y = whole("deepdum")
    y = fx(band(y, 55, 3000), bell(900, -4, .7), shelf(1800, -6))
    u = np.arange(len(y)) / SR
    y = y * np.interp(u, [0, .34, .42, .55, .8, 1.02], [0, .2, .55, 1, .5, 0]).astype("f")[:, None]
    put(out, y * .16 / (np.abs(y).max() + 1e-9), t - .345, 0, .5)
    return out


def driver():
    """Nobody is hurt: the driver lets go of a breath, on the left, once it is quiet enough to hear."""
    out = silence(s.N)
    put(out, trim(band(found("sigh", .8, 1.5, peak=.07), 300, 7000), .03, .4), STILL + KEY + 1.0, 0, -.4)
    return out


PLAYERS = dict(driver=driver, lead=lead, man=man, low=low, mid=mid, top=top, seat=seat)
