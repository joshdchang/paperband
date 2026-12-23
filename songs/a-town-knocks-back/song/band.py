"""Who plays. Two bands: the bed (an inch away) and the town (sixty people, never far enough). What they play is on the page, song.txt; how far off the town is, is in mix.py."""

import numpy as np

from soundings.instruments import marching as m
from soundings.world.foley import cut
from soundings import instruments
from soundings.sound import band, bell, comp, fx, put, room, silence
from soundings.voice import close, whisper as w
from .score import SCORE as s, SHEET as page

CAPO = 1  # only for the hook contest: nobody plays a guitar in this song
SHAPE = {k: "x02230" for k in ("Dm7", "Bb", "F", "F/A", "C", "Csus", "Gm7", "Am7", "A", "Bbm", "Dm/C")}

# ---- the bed


def near(name, make, pan=0.0, seed=1):
    out, rng = silence(s.N), np.random.default_rng(seed)
    for e in page.events(name):
        v = int(e.what) / 9
        put(out, make(rng, v) * v ** 1.2, s.at(e.bar, e.beat) + rng.normal(.002, .003), 0, float(np.clip(pan + rng.normal(0, .05), -1, 1)))
    return out


def tap():
    """Two fingers on a pillow, right by the microphone. The last one, at the very end, is on the other side of the bed."""
    def one(rng, v):
        a = cut(("pat2", "pat1", "pat3")[rng.integers(3)], *((0, .16)), rng.normal(-5, .4), (.002, .06))
        b = cut("bedsheet", 7.09, 7.22, -3, (.002, .05))
        n = max(len(a), len(b))
        t = np.arange(round(.2 * 48000)) / 48000
        push = np.sin(2 * np.pi * (74 * t + 1.1 * (1 - np.exp(-t * 60)))) * np.exp(-t * 26)
        y = np.zeros(max(n, len(push)))
        y[:len(a)] += a
        y[:len(b)] += .25 * b
        y[:len(push)] += .8 * push
        return y.astype("f") * .5
    x = near("tap", one, .0)
    mid, last = round(s.at(s.S("stay")) * 48000), silence(s.N)
    last[mid:] = x[mid:]
    x[mid:] = 0
    return fx(band(x, 45, 9000), bell(180, 3, .8)) * np.array([.86, 1.12], "f") + fx(band(last, 60, 8000), bell(300, 2, .8)) * np.array([1.36, .38], "f")


def heel():
    """The heel of a hand on the mattress: the kick drum of a bed."""
    t = np.arange(round(.42 * 48000)) / 48000

    def one(rng, v):
        f = 47 + 46 * np.exp(-t * 42)
        y = np.sin(2 * np.pi * np.cumsum(f) / 48000) * np.exp(-t * 9.5) * np.minimum(1, t / .003)
        k = cut("skinpat", .06, .2, -4 + rng.normal(0, .3), (.002, .05))
        y[:len(k)] += .33 * k
        return y.astype("f") * .8
    return fx(band(near("heel", one, 0, 2), 34, 5000), comp(-16, 2.5, 8, 90))


def knuckle():
    """A knuckle on the wall behind the headboard, and the mattress giving."""
    def one(rng, v):
        i = rng.integers(3)
        a = cut(("sp1", "sp2", "sp3")[i], *((.02, .2), (.015, .2), (.0, .2))[i], -7 + rng.normal(0, .3), (.001, .08))
        b = cut(("pat6", "pat3")[rng.integers(2)], 0, .14, -1, (.002, .05))
        y = np.zeros(max(len(a), len(b)), "f")
        y[:len(a)] += a * .7
        y[:len(b)] += b * .6
        return y
    x = near("knuckle", one, -.12, 3)
    return fx(band(x, 130, 11000), comp(-18, 2, 6, 80)) + .16 * room(band(x, 300, 7000), .22, .3, 6000)


def nail():
    """Fingernails on the sheet."""
    def one(rng, v):
        t = (.585, 1.919, 3.133, 4.377)[rng.integers(4)]
        return cut("fingertap", t - .004, t + .05, rng.normal(3, .7), (.001, .03)) * .5
    return fx(band(near("nail", one, .3, 4), 900, 14000), bell(5200, 2, .7))


def bass():
    """You feel it in the mattress more than you hear it."""
    play = page.bass("bass")
    rows = [(s.at(b, q), n + 12 if n < 29 else n, d * s.U * .93, v) for b in range(s.total) for q, n, d, v in play(b)]
    y = instruments.play("sub_synth", rows, s.N / 48000)[:s.N]
    z = instruments.play("bass_upright", rows, s.N / 48000, who="bass_up")[:s.N]
    n = min(len(y), len(z))
    out = silence(s.N)
    out[:n] = y[:n] / (y.std() + 1e-9) * .1 + z[:n] / (z.std() + 1e-9) * .062
    return fx(band(out, 32, 2600), comp(-18, 2.5, 15, 120))


KNOCK = [(0, .25, "n ah k"), (2, .3, "t w ai s"), (6, .14, "ih f"), (7, .14, "y er"), (8, .14, "uh"), (9, .6, "w ei k")]
ONCE = [(0, .32, "w uh n s"), (2, .14, "ih f"), (3, .14, "y er"), (4, .14, "uh"), (5, .8, "s l ee p")]
LEAN = dict(ah=.9, ai=1, ei=.95, ee=.9)


def whispers():
    """Whatever has to be understood tonight is whispered."""
    out = silence(s.N)
    for e in page.events("whisper"):
        rows, d = (KNOCK, s.U / 4) if e.what == "1" else (ONCE, s.U / 4)
        rows = [(at * d, long, text, LEAN.get(next((v for v in LEAN if v in text.split()), ""), .5)) for at, long, text in rows]
        w.onto(out, s.at(e.bar, e.beat), rows, 0, .22, seed=5 + e.bar)
    return out


def hum():
    """Somebody humming with their mouth shut in the holes: three of the same person."""
    rows = page.sings("hum")
    who = [(171, .7, .012, .96, 0), (172, -.7, .02, 1.05, 0), (173, .1, .016, 1.02, -12)]
    return close.many(s, rows, who, bright=.16, low=2.2)


# ---- the town

def snares():
    return m.snares(s, page)


def tenors():
    return m.tenors(s, page)


def basses():
    return m.basses(s, page, tune=(36, 41, 45, 48, 53))


def cymbals():
    return m.cymbals(s, page)


def tune():
    return m.brass(s, page.notes("tune", 65, .72), dict(trumpet=6, trombone=4, horn=3), up=dict(trombone=-12, horn=-12), who="tune")


def low():
    return m.brass(s, page.notes("low", 41, .72), dict(tuba=4, old=3, trombone=2), seed=41, up=dict(trombone=12), who="low", wide=.6)


def feet():
    return m.feet(s, page)


def crowd():
    """The town sings the only part of the name it caught."""
    rows, rng = page.sings("crowd"), np.random.default_rng(8)
    who = [(300 + i, float(np.clip(rng.uniform(-1, 1), -.95, .95)), float(rng.normal(.02, .02)), float(rng.uniform(.88, 1.14)), (0, -12, -12)[i % 3]) for i in range(12)]
    return close.many(s, rows, who, bright=.55, low=.4)


def breath():
    a, d = s.at(s.S("stay")), 4 * s.U
    return m.breathing(s.N, [(a + .5, a + 2 * d - .3)], hold=(a + 3 * d + 3.2 * s.U, a + 5 * d + .2))


PLAYERS = dict(tap=tap, heel=heel, knuckle=knuckle, nail=nail, bass=bass, whispers=whispers, hum=hum, snares=snares, tenors=tenors, basses=basses, cymbals=cymbals, tune=tune, low=low, feet=feet, crowd=crowd, breath=breath)
