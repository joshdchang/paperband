"""The pool, after closing. Everything here is a recording of the thing itself, and nearly everything has a job in the band:
rungs are the bells, the board is the last fill, the splash is the crash cymbal, the sprinkler is the hi-hat, hands on water are the snare's shadow."""
import numpy as np
from scipy.signal import butter, sosfilt

from soundings import ledger
from soundings.players import whales as W
from soundings.players.field import found
from soundings.sound import SR, band, bell, comp, db, fx, put, room, shelf, silence, trim
from .score import SCORE

s = SCORE
CH = ("chorus", "chorus2", "chorus3")
DIVES = [s.S("dive"), *(s.S(c) for c in CH)]  # bars that begin with a splash
# (beat of the opening, note). Four rungs say "I, swear, there's, a". The next note is the word "whale", and the whale sings it.
CLIMB = [(0, 57), (2, 59), (4, 62), (6, 64)]


def bend(x, semis):
    k = np.arange(0, len(x) - 2, 2 ** (semis / 12))
    return np.stack([np.interp(k, np.arange(len(x)), c) for c in x.T], 1).astype("f")


def rung(midi, hard, rng):
    """A gate made of pipes gives the note, a struck tube the knock, and a hand on a real ladder the reason."""
    ring = bend(found("399247"), midi + 12 - 79.12)
    ring = band(ring, 200, 9000)
    ring = ring / (np.abs(ring).max() + 1e-9)
    knock = bend(found("435223", 0, 1.2), midi + 12 - 79.53)
    knock = fx(knock, bell(499 * 2 ** ((midi + 12 - 79.53) / 12), -14, 4), bell(2139 * 2 ** ((midi + 12 - 79.53) / 12), -7, 3)) / 1.02
    a = float(rng.choice([1.60, 2.38, 3.15, 3.98, 4.85, 5.64, 7.53]))
    hand = band(found("767343", a, .16), 120, 7000)
    hand = trim(hand / (np.abs(hand).max() + 1e-9), .002, .08)
    out = np.zeros((round(2.6 * SR), 2), "f")
    put(out, ring, 0, -2 + 20 * np.log10(hard))
    put(out, knock, 0, -11 + 28 * np.log10(hard))
    put(out, hand, -.012, -7 + 14 * np.log10(hard))
    return trim(out, .0005, .5)


def rungs():
    out, rng = silence(s.N), np.random.default_rng(12)

    def hit(bar, q, m, v, pan=0.0, gain=0.0):
        ledger.note("rungs", s.at(bar, q), m + 12, .5)
        put(out, rung(m, v, rng), s.at(bar, q) + rng.normal(0, .003), gain - 15, pan)
    for j, (q, m) in enumerate(CLIMB):
        hit(0, q, m, .62 + .03 * j, (-.25, .25)[j % 2])
    for sec in ("lift", "lift2", "floor", "end"):
        b = s.S(sec) + (8 if sec == "floor" else 0)
        for j, (q, m) in enumerate(((0, 59), (1.5, 62), (3, 64), (4.5, 66))):
            hit(b, q, m, .7 + .06 * j, (-.35, .35)[j % 2])
        if sec != "end":
            for j, (q, m) in enumerate(((8, 62), (9.5, 64), (11, 66), (12.5, 69), (14, 71)) if sec != "floor" else ()):
                hit(b, q, m, .6 + .05 * j, (.35, -.35)[j % 2], -2)
    return fx(out, shelf(7000, -2))


def board():
    """Two feet on a real five-metre board, and then what is left of it shaking against its bolt."""
    x = found("529794")
    foot, spring = x[round(.200 * SR): round(.40 * SR)], x[round(.515 * SR): round(.70 * SR)]
    foot, spring = (trim(q / np.abs(q).max(), .001, .09) for q in (foot, spring))
    out = silence(s.N)
    def jump(t, gain, shakes=13):
        gap, g, at = .135, 0.0, 0.0
        put(out, fx(spring, bell(90, 5)), t, gain)
        put(out, foot, t, gain - 5)
        for j in range(shakes):  # it starts slow and wide and ends as a buzz
            at += gap
            gap *= .875
            g -= 1.9
            put(out, band(spring if j % 2 else foot, 110, 5200), t + at, gain - 4 + g, (-.15, .15)[j % 2])
    jump(s.at(0, 7), -2, 3)  # no time to think about it: the water is one beat away
    for sec, k in (("lift", 4), ("lift2", 4), ("floor", 10), ("end", 2)):
        z = s.S(sec, k)
        if sec != "end":
            for j, q in enumerate((-3, -2, -1)):
                put(out, foot, s.at(z, q), -13 + 2.5 * j)
        else:
            put(out, foot, s.at(z, -1), -9)
        jump(s.at(z), -2)
    return out


def splash():
    body, deep = found("637823"), found("529794", .70, 3.2)
    body = body / np.abs(body).max()
    deep = trim(deep / np.abs(deep).max(), .01, 1.2)
    out = silence(s.N)
    for bar in DIVES:
        t = s.at(bar)
        put(out, trim(body[: round(4 * SR)], .001, 1.5), t - .575, 1.5 if bar == DIVES[0] else 0)
        if bar == DIVES[0]:  # and this time we go under with her
            put(out, deep, t + .22, -4)
    t = s.at(s.S("floor"))  # going down instead of coming up
    put(out, band(trim(body[: round(2 * SR)], .001, 1.0), 60, 900), t - .575, -5)
    put(out, deep, t + .1, -8)
    return out


TICKS = [.050, .218, .388, .558, .736, .918, 1.106, 1.292, 1.478, 1.660, 1.842, 2.024, 2.206, 2.388, 2.940, 3.122, 3.310, 3.494, 3.676, 3.862]


def sprinkler():
    """An old Rain Bird, one tick at a time, put on the eighth notes. At the end of its arc it runs back, which is the oldest drum roll there is."""
    x = fx(band(found("675573"), 1500, 11000), shelf(5000, 2))
    x = x / np.abs(x[: 6 * SR]).max()
    out, rng = silence(s.N), np.random.default_rng(3)

    def tick(bar, q, v, pan=.3):
        a = TICKS[int(rng.integers(len(TICKS)))]
        y = trim(x[round((a - .012) * SR): round((a + .115) * SR)], .003, .06)
        put(out, y, s.at(bar, q) + rng.normal(0, .003) - .010, 20 * np.log10(v), pan)
    for bar in range(s.total):
        name, k = s.section(bar)
        n = s.form[name][1]
        if name == "open" or name == "end" and k < 1:
            far = .42 if name == "end" else .55 - .06 * k
            for e in range(8 if name == "end" or k < 1 else 7):
                tick(bar, e / 2, far * (1 if e % 2 == 0 else .7), .55)
        elif name in ("dive", "verse", "verse2", "flood"):
            for e in range(8):
                tick(bar, e / 2, (.75, .5, .95, .55)[e % 4] * (.7 if name in ("dive", "verse") and k < 8 else 1))
        elif name in ("lift", "lift2") and k < 2:
            for e in range(8):
                tick(bar, e / 2, (.8, .55, 1, .6)[e % 4])
        elif name in CH:
            for e in range(8):
                tick(bar, e / 2, (.45, .85, .55, .9)[e % 4] if name != "chorus" else (.4, .75, .5, .8)[e % 4])
    roll = x[round(5.96 * SR): round(9.6 * SR)]
    for sec, k in (("lift", 2),):  # once, the arm runs back across two bars, louder as it comes round. The second time it is whales
        a, z = s.at(s.S(sec, k)), s.at(s.S(sec, k + 2))
        y = roll[: round((z - a) * SR)].copy()
        y *= np.linspace(.25, 1.5, len(y), dtype="f")[:, None]
        pan = np.linspace(-.7, .5, len(y))
        put(out, trim(y * np.sqrt(np.stack([1 - pan, 1 + pan], 1)).astype("f"), .1, .01), a, -6)
    return out


def slaps():
    """A hand flat on the water, under every backbeat, and by itself while she is down there."""
    x = band(found("679390"), 90, 13000)
    hits = [trim(x[round((a - .006) * SR): round((a + .20) * SR)], .002, .09) for a in (.596, 1.070, 1.534, 1.306)]
    hits = [h / np.abs(h).max() for h in hits]
    out, rng = silence(s.N), np.random.default_rng(8)
    for bar in range(s.total):
        name, k = s.section(bar)
        if name in CH or name in ("verse", "verse2", "flood") or name == "dive" and k >= 2:
            soft = name[0] in "dv"
            put(out, fx(hits[int(rng.integers(3))], bell(210, 5, .9)), s.at(bar, 2) + rng.normal(.001, .002), -3 if soft else 0, .05)
            if name == "verse2" and k % 2:
                put(out, hits[3], s.at(bar, 3.5), -10, -.3)
    return out


def place():
    """A pool with everybody still in it, until her head goes under."""
    x = found("529787", 20, 22)
    x = x / (np.percentile(np.abs(x), 99.5) + 1e-9)
    near, far = band(x, 180, 6500), band(room(band(x, 220, 2600), 2.8, 1.0, 2600), 200, 2600)
    t, top, hush = np.arange(len(x)) / SR, s.at(5, 2), s.at(2)
    k = np.clip(t / top, 0, 1)[:, None].astype("f")
    y = near * (1 - k) ** 1.4 * .5 + far * 1.3 * np.interp(t, [0, .3 * top, top], [.35, .8, .30])[:, None].astype("f")
    y *= np.interp(t, [0, .5, hush, hush + .12, hush + .5], [.4, 1, 1, .15, 0])[:, None].astype("f")
    out = silence(s.N)
    put(out, y[: round((hush + .6) * SR)], 0, -13)
    air = band(x[round(9 * SR): round(17 * SR)], 250, 2400)
    for a, z, gain in [(s.at(s.S(q, k)), s.at(s.S(q, k + 2)), -30) for q, k in (("lift", 4), ("lift2", 4), ("floor", 10))]:
        put(out, trim(air[: round((z - a) * SR)], .5, .02), a, gain)
    a = s.at(s.S("end"))
    put(out, trim(far[: round((s.N / SR - a) * SR)], 1.5, 3.0), a, -23)
    return out


def under():
    """What it sounds like with your head in the water. A real pool, from the bottom."""
    x = found("209459", 10, 60)
    x = band(x / (x.std() + 1e-9) * .05, 90, 2600)
    out = silence(s.N)
    for sec, gain in (("dive", 2), ("verse", -3), ("floor", 0)):
        a, z = s.edges(sec)
        if sec == "floor":
            z = s.at(s.S("floor", 10))
        put(out, trim(x[: round((z - a) * SR)], .05, 2.5 if sec != "dive" else .3), a, gain)
    return out


def whale():
    """It finishes her lines. Never more than a few notes, and never while she is still talking, until the end."""
    V, V2, F, E, D = s.S("verse"), s.S("verse2"), s.S("floor"), s.S("end"), s.S("dive")
    # "...whale, in the pool". The splash is its first note, and it lands where the choruses will. Then it asks, and she is the answer.
    L = [(D, [(0, 69), (6, 66), (7, 64), (8, 62)], 11.4, 0, 0), (D, [(12, 64), (13, 66), (14, 69)], 15.6, -3, .25)]
    L += [(V, [(16, 62), (18.5, 69)], 25, -6, -.3), (V, [(33, 66), (35, 64)], 39, -5, .3), (V2, [(24, 69), (26, 64)], 32, -5, -.3)]
    for c, v in zip(CH, (-3, -1.5, 0)):
        b = s.S(c)
        L += [(b, [(1.2, 69), (3, 74)], 4.4, v - 4, -.2),                 # as she lets go of "pool"
              (b, [(17.5, 66), (19, 69)], 20.6, v - 5, .2),
              (b, [(33, 59), (35.5, 62), (38, 59), (40, 57)], 43.5, v, 0),  # her "oh", an octave down
              (b, [(57, 69), (59, 74), (61.5, 66)], 63.6, v - 1, 0)]
    # under her own "whale" in the air before each chorus, an octave down: a floor to jump from
    L += [(s.S(q, k), [(0, 45), (3.5, 57)], 7.6, -3, 0) for q, k in (("lift", 4), ("lift2", 4), ("floor", 10))]
    # the bottom of the pool: the hook, at its own speed
    L += [(F, [(0, 57), (1, 59), (2, 62), (3, 69)], 8.6, 1, 0), (F, [(26, 69), (28, 66), (30, 62)], 33, 0, 0)]
    b = s.S("flood")
    L += [(b, [(0, 62), (1.5, 69), (4, 71), (6, 74)], 9.6, 0, 0), (b, [(10, 69), (12, 66)], 15.5, -1, -.2), (b, [(16, 71), (18, 74), (21, 71)], 23.6, 1, .1), (b, [(24, 70), (28, 67)], 32.5, 1, 0)]
    L += [(E, [(12, 69), (16, 66), (17, 64), (18, 62)], 20.6, -4, 0)]  # the same call as the first splash, further off, where the splash should be
    y = W.sing(s, L)
    # and the one everybody knows: once as she takes the first breath, then running up the ladder with her the second time
    for bar, q, i, g, pan in ((D, 14.6, 0, -23, -.35), *((s.S("lift2", 2), q, i, g, p) for q, i, g, p in ((0, 1, -21, -.7), (2, 0, -19.5, .7), (3.5, 2, -18, -.5), (5, 3, -16.5, .5), (6, 1, -15, -.3), (6.8, 2, -14, .3))), (s.S("flood"), 14.8, 3, -17, .6)):
        put(y, W.whoop(i), s.at(bar, q), g, pan)
    return y + .9 * room(band(y, 150, 4000), 4.2, 1.4, 3400)


def pod():
    level = dict(dive=.8, verse=.6, lift=.35, chorus=.55, verse2=.45, lift2=.35, chorus2=.75, floor=1.0, chorus3=.9, flood=1.0)
    air = [s.S(q, k + i) for q, k in (("lift", 4), ("lift2", 4), ("floor", 10)) for i in (0, 1)]

    def play(bar):  # when the band jumps, the pod is what is left holding the chord
        return 1.0 if bar in air else level.get(s.section(bar)[0], 0)
    return W.pod(s, play)


PLAYERS = dict(rungs=rungs, board=board, splash=splash, sprinkler=sprinkler, slaps=slaps, place=place, under=under, whale=whale, pod=pod)
