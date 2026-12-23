"""Who sings. The driver is the hum he likes; the road is a bass man; three more stand above him in the stairwell.

The road is cut out of notes a made-up bass man really held (stairwell.doom); the three above him are the voices lane's people (soundings/voice/people.py). Who they are is WHERE."""
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d

from soundings.players import stairwell
from soundings.players.field import found, whole
from soundings.sound import SR, shelf, band, bell, comp, fx, put, room, silence, trim
from soundings import ledger
from soundings.voice import close, people
from .score import FOOT, KEY, LAST, SCORE as s, SHEET as page, STILL, TUNE, joints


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


def reply():
    """He answers when the lamp is mentioned, and when the belt light is: three steps down, to the note he always stands on."""
    rows = [[(s.at(s.S(k, b), q), n, d * s.U, "", v)] for k in ("v1", "v2") for b, q, n, d, v in ((3, .5, 50, .9, .8), (3, 1.5, 48, .9, .85), (3, 2.5, 45, 1.4, 1))]
    y = band(np.repeat(stairwell.doom(s, rows, _held(), 11, 620, name="reply")[:, None], 2, 1), 45, 2600)
    return y


def _held():
    """The long notes he was cut from: an ooh he is easy on, and a lower one."""
    y = whole("deepman").mean(1)
    return [(y[round(a * SR): round((a + 1.7) * SR)], p) for a, p in ((2.72, 44), (2.72, 44), (.55, 39))]


def man():
    rows = road_says()
    *rows, _ = rows
    y = band(band(np.repeat(stairwell.doom(s, rows, _held())[:, None], 2, 1), 45, 2400), 45, 2800).mean(1)  # his oohs have a hiss at 4 to 8 kHz, which was heard as "tss" on every beat
    # the last joint is only gone over by the front wheels, so he gets as far as "da": said, not sung, and shut off where the other half should be
    da = whole("deepdum")[round(.33 * SR): round(.6 * SR)]
    y = np.stack([y, y], 1)
    put(y, trim(da * .16 / np.abs(da).max(), .01, .06).astype("f"), joints()[-1][0] - .02)
    return y


# the three on the stairs above him: whose throats, how long, where they stand
WHERE = dict(low=(("x", "tenor", 1.1, -.85, .05, 0), ("x", "tenor", 1.16, -.45, .35, -2)), mid=(("x", "tenor", 1.0, .85, .05, 0), ("x", "tenor", 1.05, .5, .35, -2)), top=(("x", "treble", 1.06, .12, .15, 0), ("x", "tenor", .93, -.2, .4, -4)))


def stand(who):
    """One floor of the stairs: two people on one line, ah when it is held and ooh when it is thrown."""
    rows = [(s.at(b, q), n, s.long(b, q, d) * .98, "ooh" if d <= 1 else "ah", .75 + .25 * v) for b, q, n, d, v in page.notes(who, 53)]
    for t, n, d, *_ in rows:
        ledger.note(who, t, n, d)
    return people.sing(s.N, dict(x=rows), people.crew(WHERE[who]), room="corner", wet=-9, seed=len(who) + ord(who[0]))


def low():
    return stand("low")


def mid():
    return stand("mid")


def top():
    return stand("top")


def wander(rng, n, sec):
    """Never quite still: noise with nothing in it faster than sec."""
    x = gaussian_filter1d(rng.normal(size=n), sec * SR)
    return x / (x.std() + 1e-9)


def seat():
    """The other half of the name. Nobody in a stairwell: somebody in the seat, who finds enough breath to start it and not enough to finish."""
    out, t = silence(s.N), STILL + LAST
    air = trim(band(found("breathin", .05, .95, peak=.05), 450, 7000), .12, .1)
    put(out, air, t - .98, 0, .5)
    y, rng = _held()[0][0], np.random.default_rng(6)
    u = np.arange(round(.95 * SR)) / SR
    go = np.cumsum(2 ** ((41 - 44 - 1.1 * np.exp(-u / .07) - .9 * np.clip((u - .5) / .4, 0, 1) ** 2 + .5 * wander(rng, len(u), .018) + .35 * wander(rng, len(u), .06)) / 12)) + .3 * SR
    y = np.interp(go, np.arange(len(y)), y).astype("f")
    y = np.repeat(y[:, None], 2, 1)
    lips = np.interp(u, [0, .12, .3, .5, .95], [0, .1, .55, .15, 0]).astype("f")[:, None]  # they hardly part, and shut again
    y = band(y, 60, 420) * (1 - lips) + band(y, 60, 2200) * lips
    # it catches, starts again, and there isn't the breath for it
    y = y * np.interp(u, [0, .05, .1, .15, .3, .45, .62, .8, .95], [0, .3, .34, .12, .9, 1, .5, .14, 0]).astype("f")[:, None]
    y = y / (np.abs(y).max() + 1e-9)
    rough = np.interp(np.arange(len(y)), np.arange(len(u)), 1 + .3 * wander(rng, len(u), .009))[:, None]
    under = found("breathin", .25, .95)[: len(y)]  # the same air, all the way through it
    under = band(under, 350, 5000) / (np.abs(band(under, 350, 5000)).max() + 1e-9)
    under = under * np.interp(np.arange(len(under)) / SR, [0, .1, .5, .7], [.5, .8, 1, .2])[:, None]
    mixed = .1 * y * np.clip(rough, .2, 1.7)
    mixed[: len(under)] += .035 * under
    put(out, mixed.astype("f"), t - .1, 0, .5)
    rest = trim(band(found("breathin", .3, .6, peak=.02), 500, 6000)[::-1].copy(), .2, .3)  # what is left of the air goes with it
    put(out, rest, t + .3, 0, .5)
    return out


def driver():
    """Nobody is hurt: the driver lets go of a breath, on the left, once it is quiet enough to hear."""
    out = silence(s.N)
    put(out, trim(band(found("sigh", .8, 1.5, peak=.07), 300, 7000), .03, .4), STILL + KEY + 1.0, 0, -.4)
    return out


PLAYERS = dict(reply=reply, driver=driver, lead=lead, man=man, low=low, mid=mid, top=top, seat=seat)
