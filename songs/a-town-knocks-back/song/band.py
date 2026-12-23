"""Who plays. Two bands: the bed (an inch away) and the town (sixty people, never far enough). What they play is on the page, song.txt; how far off the town is, is in mix.py."""
from functools import lru_cache

import numpy as np

from soundings.players import marching as m
from soundings.players.field import found
from soundings.players.foley import cut
from soundings.sound import band, bell, comp, fx, keys, put, room, silence, trim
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
        a = cut(("pat2", "pat1", "pat3")[rng.integers(3)], *((0, .16)), rng.normal(-9, .4), (.003, .07))
        b = cut("bedsheet", 7.09, 7.22, -3, (.002, .05))
        n = max(len(a), len(b))
        t = np.arange(round(.2 * 48000)) / 48000
        push = np.sin(2 * np.pi * (74 * t + 1.1 * (1 - np.exp(-t * 60)))) * np.exp(-t * 26)
        y = np.zeros(max(n, len(push)))
        y[:len(a)] += a
        y[:len(b)] += .25 * b
        y[:len(push)] += .55 * push
        return y.astype("f") * .5
    x = near("tap", one, .0)
    mid, last = round(s.at(s.S("stay")) * 48000), silence(s.N)
    last[mid:] = x[mid:]
    x[mid:] = 0
    return fx(band(x, 45, 4200), bell(180, 3, .8), bell(1200, -4, .8)) * np.array([.86, 1.12], "f") + fx(band(last, 60, 4600), bell(220, 2, .8), bell(1200, -3, .8)) * np.array([1.36, .38], "f")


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
    y = keys("sub_synth", rows, s.N / 48000)[:s.N]
    z = keys("bass_upright", rows, s.N / 48000, who="bass_up")[:s.N]
    n = min(len(y), len(z))
    out = silence(s.N)
    out[:n] = y[:n] / (y.std() + 1e-9) * .1 + z[:n] / (z.std() + 1e-9) * .062
    return fx(band(out, 32, 2600), comp(-18, 2.5, 15, 120))


KNOCK, ONCE = "nˈɑk twˈIs, ɪf jʊɹ əwˈAk.", "wˈʌns ɪf jʊɹ əslˈip."  # knock twice if you're awake; once if you're asleep
CUTS = [(.2, .62, .36, 0), (.62, 1.45, .78, 2), (1.5, 3.1, 2.14, 9)]  # from, to, where the vowel is, and the sixteenth it belongs on: he says it in the rhythm the town will play


def whispers():
    """Whatever has to be understood tonight is whispered. The first time in time; at the end just said."""
    out = silence(s.N)
    for e in page.events("whisper"):
        t = s.at(e.bar, e.beat)
        if e.what == "1" and e.bar < 4:
            y = w.say(KNOCK)
            for (a, z, vowel, on), bit in zip(CUTS, w.pieces(y, [c[:2] for c in CUTS])):
                put(out, bit, t + on * s.U / 4 - (vowel - a), 0, .22)
        else:
            put(out, w.say(KNOCK if e.what == "1" else ONCE), t - .38, 0, .22)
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
    return m.brass(s, page.notes("tune", 65, .72), dict(trumpet=2, trombone=5, horn=5), up=dict(trombone=-12, horn=-12), who="tune", tight=.014)


def low():
    return m.brass(s, page.notes("low", 41, .72), dict(tuba=4, old=3, trombone=2), seed=41, up=dict(trombone=12), who="low", wide=.6)


def feet():
    return m.feet(s, page)


def crowd():
    """The town sings the only part of the name it caught."""
    rng = np.random.default_rng(8)  # to be sung by voice/people.py's crowd as soon as banks/people is there
    who = [(300 + i, float(np.clip(rng.uniform(-1, 1), -.95, .95)), float(rng.normal(.02, .022)), float(rng.uniform(.86, 1.16)), (0, -12, -12)[i % 3]) for i in range(9)]
    return close.many(s, page.sings("crowd"), who, bright=.5, low=.5)


def other():
    """The other one's breath, the length of a sleeper's and a little too even. It stops where the singer says so."""
    out, rng = silence(s.N), np.random.default_rng(12)
    for e in page.events("other"):
        x = found("nose", *((.2, .5) if e.what == "i" else (.72, .62)), semis=-3 + rng.normal(0, .3), rms=.05 if e.what == "i" else .036)
        put(out, trim(x, .12, .2), s.at(e.bar, e.beat), 0, .5)
    return fx(band(out, 180, 7000), bell(900, 2, .7))


def breath():
    a, d = s.at(s.S("stay")), 4 * s.U
    return m.breathing(s.N, [(a + .5, a + 2 * d - .3)], hold=(a + 3 * d + 3.2 * s.U, a + 5 * d + .55))


PLAYERS = dict(tap=tap, heel=heel, knuckle=knuckle, nail=nail, bass=bass, whispers=whispers, hum=hum, snares=snares, tenors=tenors, basses=basses, cymbals=cymbals, tune=tune, low=low, feet=feet, crowd=crowd, other=other, breath=breath)
