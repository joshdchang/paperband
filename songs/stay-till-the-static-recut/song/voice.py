"""Who sings. One woman close by: a voice with a mouth, and inside it the hum from the first version, which a blind listener picked over four
others, twice, without knowing it was the same one twice. She has words until the words say hum. Then the others."""
from dataclasses import replace

import numpy as np

from paperband.sound import band, db, put, trim
from paperband import ledger
from paperband.measure import level
from paperband.sound import bell, comp, fx, shelf
from paperband.voice.throat import RATE, blur
from paperband.voice import hum, singer
from .score import HANDOVER, HUM, HUMMED, SCORE as s, TUNE

VARY = .4
# section: how bright, how open, how much hum is in it, how much of it is an octave down, how late.
# He found the voice in Gold in the Throat grating: high, hollow, nothing under 250 Hz. So here the hum he likes leads, and the mouth only says which vowel.
HOW = {"v1": (.16, .86, 2.9, .13, .012), "c1": (.24, .9, 2.4, .15, .002), "name": (.16, .86, 2.9, .13, .008), "v2": (.16, .86, 2.9, .14, .006), "lamps": (.28, .9, 2.0, .16, .004), "c2": (.32, .92, 1.9, .18, .0), "they hum": (.32, .93, 1.8, .22, .004),
       "bridge": (.14, .84, 3.0, .15, .02), "steps": (.14, .84, 3.0, .13, .01), "c3": (.36, .93, 1.7, .24, -.002), "everyone": (.34, .93, 1.8, .4, .0)}


def lines(name):
    return [r for k, r in TUNE if k == name]


def span(rows):
    return rows[0][0][0] - .3, rows[-1][-1][0] + rows[-1][-1][2] + .6


def shutting(b, a, z, t):
    """The mouth closes at a and stays closed until z."""
    on = 1 / (1 + np.exp(-(t - a) / .03)) * 1 / (1 + np.exp((t - z) / .03))
    return replace(b, lips=blur(np.maximum(b.lips, on), .012))


def she(rows, a, z, bright, wide, low, chest, late, seed=841, vary=VARY, shut=()):
    b = singer.performance(rows, a, z - a, seed, late, mouth=1.05, clean=1.0, vary=vary)
    t = np.arange(len(b.pitch)) / RATE + a
    for p, q in shut:
        b = shutting(b, p, q, t)
    y = singer.sing(b, 341, bright=bright, open_=wide, dark=1.15, fat=.3, air=.7)
    h = hum.close(b, low=chest, wide=.55, clear=.18, edge=.05, air=.4)[: len(y)]
    y = y[: len(h)]
    # how loud each of them is right now, so that a shut mouth is the hum he knows and an open one is a voice
    lips = np.interp(np.arange(len(y)) / 48000, np.arange(len(b.lips)) / RATE, blur(b.lips, .03)).astype("f")[:, None]
    return np.stack([y, y], 1) / y.std() * (1 - .7 * lips) + low * (1 - .25 * lips) * h / h.std()


def even(y, vol):
    y = fx(y.astype("f"), comp(-24, 3, 6, 90))
    return trim(y * db(vol - level(y)), .02, .3).astype("f")


def lead():
    out = np.zeros((s.N, 2), "f")
    crest = [r for k, r in HUM if k == "they hum"][2:]
    for name, (bright, wide, low, chest, late) in HOW.items():
        rows = lines(name) or crest
        rows = [[*r[:1], (*r[1][:2], r[1][2] * .9, *r[1][3:])] if r is HANDOVER else r for r in rows]
        a, z = span(rows)
        shut = [(r[2][0] - .05, r[-1][0] + r[-1][2] + (.5 if name == "c1" else -.75)) for r in rows if any(r is h for h in HUMMED)]
        for r in rows:
            for t, p, d, *_ in r:
                ledger.note("lead", t, p, d)
        y = she(rows, a, z, bright, wide, low, chest, late, shut=shut)
        put(out, even(y, -22), a)
    return fx(out, bell(300, -1, .8), bell(820, -2, .7), shelf(2600, -3.5))


CROWD = [(71, .85, .018, .92, 0), (72, -.85, -.004, 1.06, -12), (73, .45, .03, 1.1, 0), (74, -.45, .012, .95, 0), (75, .65, .024, .9, -12), (76, -.65, .006, 1.0, 0)]


def many(rows, who, bright, shut=0.0, low=.5, up=None, over=()):
    """rows sung by several. up: which of them take the note above. over: (time, dB) as they come nearer."""
    out = np.zeros((s.N, 2), "f")
    a, z = span(rows)
    for j, (seed, pan, late, size, down) in enumerate(who):
        high = up and j in up
        part = [[(t, (s.above(p, t) if high else p) + (0 if high else down), d, w, k) for t, p, d, w, k in r] for r in rows]
        b = singer.performance(part, a, z - a, seed, late, 1.8, mouth=1.0, vary=.8)
        b = replace(b, lips=np.maximum(b.lips, shut))
        y = singer.sing(b, seed, size=size, bright=bright, open_=.95, dark=1.1, fat=.3, air=.5)
        h = hum.sing(b, seed + 5, size=size, wide=.7, clear=.2)[: len(y)]
        y = y[: len(h)] / y.std() + low * h / h.std()
        put(out, even(np.stack([y, y], 1), -24 - (2 if high else 0)), a, 0, pan)
        if j < 3 or high:
            for r in part:
                for t, p, d, *_ in r:
                    ledger.note("crowd", t, p, d)
    if over:
        out *= db(np.interp(np.arange(s.N) / 48000, *zip(*over))).astype("f")[:, None]
    return out


def others():
    """They have the rest of the line the moment she stops, mouths shut, and open them one phrase at a time."""
    take = HANDOVER[1:]
    a = s.S("they hum")
    rows = [r for k, r in HUM if k == "they hum"]
    out = many([take, *rows[:1]], CROWD[:4], .25, shut=.86, low=1.4, over=[(take[0][0], -3), (s.at(a), 0)])
    out += many(rows[1:2], CROWD, .3, shut=.4, low=1.2)
    return out + many(rows[2:], CROWD, .42, low=1.0, up=(2,))


def everybody():
    rows = [r for k, r in HUM if k == "everyone"]
    return many(rows[:2], CROWD, .48, low=.95) + many(rows[2:], CROWD, .55, low=.9, up=(2,))


def joiners():
    """Other voices arriving while she is still letting go of the word. A note above her, one that is also in the next bar's chord."""
    out = np.zeros((s.N, 2), "f")
    rows = []
    for name in ("c1", "c2", "c3"):
        L = lines(name)
        for j, r in enumerate(L[:5]):
            if name == "c1" and j != 2:
                continue
            t, p, d, *_ = r[-1]
            bar = s.where(t + .1)[0]
            both = s.tones(bar) & s.tones(bar + 1)
            up = next((p + q for q in range(3, 11) if (p + q) % 12 in both), None)
            if up is None or up > 77:
                continue
            until = L[j + 1][0][0] - .1 if j == 2 else t + d + 1.5 * s.U
            rows.append((name, [(t + .07, up, until - t - .07, "OH", 2)]))
            rows.append((name, [(t + .16, p, until - t - .16, "OH", 2)]))
    for j, (name, r) in enumerate(rows):
        seed, pan, late, size, _ = CROWD[j % 4]
        a, z = span([r])
        b = singer.performance([r], a, z - a, seed, late, 1.4, vary=.6)
        b = replace(b, force=b.force * np.clip((np.arange(len(b.force)) / RATE - .3) / .55, .12, 1))
        y = singer.sing(b, seed, size=size, bright=.28, open_=.88, dark=1.1, fat=.3, air=.6)
        h = hum.sing(b, seed + 5, size=size, wide=.6)[: len(y)]
        y = y[: len(h)] / y.std() + 1.2 * h / h.std()
        put(out, even(np.stack([y, y], 1), -24 - (0 if j % 2 == 0 else 3)), a, 0, pan * .8)
        ledger.note("joiners", r[0][0], r[0][1], r[0][2])
    return fx(band(out, 150, 9000), shelf(4200, -1.5))


PLAYERS = dict(lead=lead, others=others, everybody=everybody, joiners=joiners)
