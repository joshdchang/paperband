"""Who sings. The driver is the hum he likes; the road is a bass man; three more stand above him in the stairwell.

The four in the stairwell say real syllables. Who they are is one line, FOLK, so that better people can be put in without touching a part."""
import os

import numpy as np

from soundings.players import nonsense, stairwell
from soundings.players.field import found, whole
from soundings.sound import SR, shelf, band, bell, comp, fx, put, room, silence, trim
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
    return close.lead(s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)}, gestures=None if os.environ.get("PLAIN") else Gestures())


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
    return stand("low", -.8)


def mid():
    return stand("mid", .8)


def top():
    return stand("top", .1)


def seat():
    """The other half of the name. Nobody in a stairwell: somebody in the seat, who finds enough breath to start it and not enough to finish."""
    out, t = silence(s.N), STILL + LAST
    air = trim(band(found("breathin", .05, .95, peak=.05), 450, 7000), .12, .1)
    put(out, air, t - .98, 0, .5)
    y = _held()[0][0]
    u = np.arange(round(.95 * SR)) / SR
    go = np.cumsum(2 ** ((41 - 44 - 1.1 * np.exp(-u / .07) - .9 * np.clip((u - .5) / .4, 0, 1) ** 2 + .12 * np.sin(2 * np.pi * 6.3 * u)) / 12)) + .3 * SR
    y = np.interp(go, np.arange(len(y)), y).astype("f")
    y = np.repeat(y[:, None], 2, 1)
    lips = np.interp(u, [0, .12, .3, .5, .95], [0, .1, .55, .15, 0]).astype("f")[:, None]  # they hardly part, and shut again
    y = band(y, 60, 420) * (1 - lips) + band(y, 60, 2200) * lips
    # it catches, starts again, and there isn't the breath for it
    y = y * np.interp(u, [0, .05, .1, .15, .3, .45, .62, .8, .95], [0, .3, .34, .12, .9, 1, .5, .14, 0]).astype("f")[:, None]
    put(out, y * .15 / (np.abs(y).max() + 1e-9), t - .1, 0, .5)
    rest = trim(band(found("breathin", .3, .6, peak=.02), 500, 6000)[::-1].copy(), .2, .3)  # what is left of the air goes with it
    put(out, rest, t + .3, 0, .5)
    return out


def driver():
    """Nobody is hurt: the driver lets go of a breath, on the left, once it is quiet enough to hear."""
    out = silence(s.N)
    put(out, trim(band(found("sigh", .8, 1.5, peak=.07), 300, 7000), .03, .4), STILL + KEY + 1.0, 0, -.4)
    return out


PLAYERS = dict(driver=driver, lead=lead, man=man, low=low, mid=mid, top=top, seat=seat)
