"""Who sings. The driver is the hum he likes, low and half spoken; the road is a bass man; three more stand above him in the stairwell, and the high calls are theirs.

The road is cut out of notes a made-up bass man really held (stairwell.doom); the three above him are the voices lane's people (soundings/voice/people.py). Who they are is WHERE."""
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d

from soundings.players import stairwell
from soundings.players.field import found, whole
from soundings.sound import SR, shelf, band, bell, comp, fx, put, room, silence, trim
from soundings import ledger
from soundings.voice import airy, close, people
from .band import WIDE
from .score import FOOT, KEY, LAST, SCORE as s, SHEET as page, STILL, TUNE, joints


# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat). In the verses he is nearly talking: dark, mostly chest
HOW = dict(v1=(.25, .88, 2.2, .44, .01), pre1=(.27, .89, 2.1, .44, .01), c1=(.56, 1.05, 1.25, .34, 0), v2=(.27, .89, 2.1, .44, .01), c2=(.58, 1.05, 1.2, .34, 0), dark=(.18, .85, 2.6, .5, .014), c3=(.66, 1.08, 1.05, .32, 0))
HARD = dict(v1=(.72, .76, .86, .76), pre1=(.78, .8), c1=(1.1, .98, 1.1), v2=(.76, .8, .76, .78, .8), c2=(1.1, .92, 1.1, 1, .84, .72, .74, 1.12, 1.12), dark=(.6, .56, .6, .56, .6, .5), c3=(1.15, .98, 1.14, 1.04, 1.1, .96, 1.18, 1.14))
TALK = dict(v1=.7, pre1=.72, v2=.7, dark=.7)  # how much of a short note he bothers to hold


def _said(rows, k):
    """The same tune from somebody who isn't showing it to you: a short word is let go of early, a long one a little early too."""
    keep = TALK.get(k, .9)
    return [(t, p, d * (keep if d < .36 else 1 - (1 - keep) * .5), *rest) for t, p, d, *rest in rows]


AIR = dict(v1=.12, pre1=.11, c1=.08, v2=.12, c2=.08, dark=.14, c3=.07)  # how much of him is breath: most when he is nearest. At .5 it was heard as something being dragged


def lead():
    y = close.lead(s, [(k, _said(r, k)) for k, r in TUNE], HOW, vary=.6, reach=.03, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})
    at = [(s.at(s.S(k)) + o, v) for k, v in sorted(AIR.items(), key=lambda q: s.S(q[0])) for o, v in ((-.4, v), (s.at(s.S(k) + s.form[k][1]) - s.at(s.S(k)) - .5, v))]
    much = np.interp(np.arange(len(y)) / 48000, *zip(*at)).astype("f")[:, None]
    # and a throat is never even: a little grit where a note starts and where it is let go
    rng = np.random.default_rng(17)
    grit = 1 + (.04 * wander(rng, len(y), .004) + .08 * wander(rng, len(y), .05))[:, None].astype("f")
    return y * np.clip(grit, .5, 1.5) + airy.breath(y, 17) * much


def road_says():
    """What the bass man sings, as breaths: da-DUM on every joint from the third on, straight from the road's own times."""
    out, js, drop = [], joints(), s.at(s.S("lock", 2))
    for (t0, v0, a), (t1, v1, b) in zip(js[::2], js[1::2]):
        nxt = 1.6 if t1 >= FOOT + 1.9 else .8 / max(v1, .3)
        i = len(out)
        if abs(t1 - drop) < .1:  # once, when the floor drops, he forgets the road and holds on: a little late, and over the next joint
            out.append([(t0, 41, min(.2, t1 - t0 - .015), "da", .5), (t1 + .045, 41, 1.34, "DUM", 1.12)])
        elif abs(t1 - drop - .8) < .1:
            out.append([(t1 + .75 * .8, 41, .13, "da", .35)])
        elif s.lead + 1.4 < t0 < drop - .3:  # no two alike before that, and one joint he lets the road say by itself: eight the same were heard as somebody pressing a button
            long, hard = ((.4, .7), (.62, .85), (.34, .6), (.66, 1.0), (.5, .75), None, (.64, 1.0), (.36, .65), (.58, .9), (.44, .7))[i % 10] or (0, 0)
            out.append([(t0, 41, min(.2, t1 - t0 - .015), "da", .5 * hard), (t1, 41, long, "DUM", hard)] if long else [(t0, 41, .05, "da", .02)])
        elif t0 >= drop - .3:
            out.append([(t0, 41, min(.2, t1 - t0 - .015), "da", .5), (t1, 41, min((.42, .48, .4, .56, .45)[i % 5], .7 * nxt), "DUM", 1.0)])
    out.append([(js[-1][0], 41, .2, "da", .6)])  # the last joint: the front wheels go over it and the back ones don't
    return out


# the three beside him, by chord, low to high. Nobody sings the tune
BESIDE = {"F": (48, 57, 60), "Dm/F": (50, 57, 62), "Dm": (50, 57, 62), "Gm/D": (50, 58, 62), "Am/D": (48, 57, 60)}


def corner():
    """Street corner, not stairwell: three more men in the car with him, close and dry. None of them does what the bass man does: a second voice on every joint was heard as 'bah, bah' by five people running. They hum, each with breaths of his own, until the driver talks; then they answer the road, round and soft."""
    a, k, rows = s.S("away"), s.S("lock"), dict(two=[], three=[], four=[])
    rows["two"] += [(s.at(a + 4, .5), 48, s.at(a + 7, .3) - s.at(a + 4, .5), "ooh", .5), (s.at(a + 7, 1.2), 48, s.at(k + 1, .4) - s.at(a + 7, 1.2), "ooh", .7),
                    (s.at(k + 1, 1.3), 48, s.at(k + 1, 3.7) - s.at(k + 1, 1.3), "ooh", .8), (s.at(k + 2, .1), 50, s.at(k + 3, 1.2) - s.at(k + 2, .1), "ooh", .95), (s.at(k + 3, 1.9), 50, s.long(k + 3, 1.9, 1.7), "ooh", .75)]
    rows["three"].append((s.at(a + 6, .75), 57, s.long(a + 6, .75, 3.0), "ooh", .5))
    for b in range(k, k + s.form["lock"][1]):
        lo, mid, hi = BESIDE[s.bars[b]]
        rows["three"].append((s.at(b, .75), mid, s.long(b, .75, 2.8 - .3 * (b % 2)), "ooh", .75))
        if b > k:
            rows["four"].append((s.at(b, 1), hi, s.long(b, 1, 2.3 + .3 * (b % 2)), "ooh", .65))
    for n in ("v1", "pre1", "on1", "v2"):
        for b in range(s.S(n), s.S(n) + s.form[n][1]):
            lo, mid, hi = BESIDE[s.bars[b]]
            for q in (0, 2):
                last = q == 2 and (b - s.S(n)) % 2 == 1  # every other bar they hold on to the last one
                says, long = "ooh", .56 if last else .4
                rows["two"].append((s.at(b, q + 1), lo, long, says, .8))
                rows["three"].append((s.at(b, q + 1), mid, long, says, .8))
                rows["four"].append((s.at(b, q + 1), hi, long, says, .7))
    for r in rows.values():
        for t, n, d, *_ in r:
            ledger.note("corner", t, n, d)
    who = people.crew((("two", "deep", .93, .8, 0, 1), ("three", "tenor", 1.08, -.75, 0, 0), ("four", "tenor", .95, .35, .1, -1)))
    return band(people.sing(s.N, rows, who, room="corner", wet=-22, seed=12), 60, 2600)


def everybody():
    """Sixteen people who have been behind the stairwell door all night. They come in on the first word of the last chorus, all of them, and at the end of the middle you can hear that they are there."""
    c, z, rows = s.S("clouds"), s.S("c3"), []
    for b in [*range(c + 8, c + 12), *range(z, z + s.form["c3"][1])]:
        notes = WIDE.get(s.bars[b]) or s.chords[s.bars[b]][1]
        rows += [(s.at(b), n, s.long(b, 0, 4) * .97, "ah", .62 if b < z else 1.0) for n in (*notes, 72 if s.bars[b] == "F" else notes[-2] + 12)]
    for t, n, d, *_ in rows:
        ledger.note("everybody", t, n, d)
    return people.sing(s.N, dict(all=rows), people.crowd(16, 5), room="square", wet=-9, seed=8)


def _held():
    """The long notes he was cut from: an ooh he is easy on, and a lower one."""
    y = whole("deepman").mean(1)
    return [(y[round(a * SR): round((a + 1.7) * SR)], p) for a, p in ((2.72, 44), (2.72, 44), (.55, 39))]


def man():
    rows = road_says()
    *rows, _ = rows
    y = np.repeat(stairwell.doom(s, rows, _held())[:, None], 2, 1)
    o = s.at(s.S("lock", 2))
    # the back wheel turns out to be a mouth: shut, then humming, then open, over a dozen joints, and never on one of them. When the car brakes it shuts again, and he is a road
    lips = np.interp(np.arange(s.N) / 48000, [s.lead + 1.4, s.lead + 3.2, s.lead + 5.4, o - .1, o + .1, FOOT + .1, FOOT + 1.1], [0, .4, .5, .53, 1, 1, .1]).astype("f")[:, None]
    shut, hums, opened = band(y, 45, 150), band(y, 45, 480), band(y, 45, 2400)
    y = band(np.where(lips < .5, shut * (1 - 2 * lips) + hums * 2 * lips, hums * (2 - 2 * lips) + opened * (2 * lips - 1)), 45, 2800).mean(1)  # his oohs have a hiss at 4 to 8 kHz, which was heard as "tss" on every beat
    # the last joint is only gone over by the front wheels, so he gets as far as "da", under his breath. Said out loud it was a punchline
    da = stairwell.doom(s, [[(joints()[-1][0], 41, .17, "", .4)]], _held(), 21)
    y = y + band(np.repeat(da[:, None], 2, 1), 45, 900).mean(1)
    y = np.stack([y, y], 1)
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


PLAYERS = dict(corner=corner, everybody=everybody, driver=driver, lead=lead, man=man, low=low, mid=mid, top=top, seat=seat)
