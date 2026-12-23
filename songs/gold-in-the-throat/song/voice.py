"""Who sings. Somebody high who can do the bird, and somebody lower who says the short things. Then a few more of them."""
import numpy as np

from soundings import SR
from soundings.measure import level
from soundings.sound import band, comp, db, fx, put, trim
from soundings.voice.singer import performance, sing, word
from .score import HOOKS, SAYS, SCORE, TUNE, hook, ohs

at, S, N = SCORE.at, SCORE.S, SCORE.N
BIRD = tuple(at(S(k), o) for k, o in HOOKS) + tuple(at(S("intro", b)) for b in (4, 6, 8))


def lines(name, how=None):
    return [r for k, r in (SCORE.tune(how) if how else TUNE) if k == name]


def span(rows):
    return rows[0][0][0] - .3, rows[-1][-1][0] + rows[-1][-1][2] + .4


def above(p, t):
    """The next chord note at least a third over the tune, or under it when over would be a squeak."""
    q = SCORE.above(p, t)
    return q if q <= 79 else next(p - d for d in range(3, 13) if (p - d) % 12 in SCORE.tones(SCORE.where(t + .1)[0]))


def is_bird(r):
    return any(abs(r[0][0] - b) < .05 for b in BIRD)


VOICE = dict(dark=.8, fat=.15, air=.7)  # chosen by ear: somebody listened to eleven of these without knowing which was which
HERS = dict(mouth=1.15, steps=(2, 4, 9, 11))  # which notes have a whole tone over them in A, for a grace note
# section: how bright, how open, loudness. The last chorus starts as quietly as the bridge ended.
HOW = dict(v1=(.55, .95, -23.4), p1=(.5, .92, -23.6), c1=(.85, 1, -22), t1=(.75, .95, -22.6), v2=(.62, .95, -23), p2=(.52, .92, -23.2), c2=(.8, .97, -22), t2=(.8, .95, -22.4), bridge=(.5, .9, -23.8), c3=(.95, 1, -21.6), out=(.5, .9, -24.2))


def lead():
    out = np.zeros((N, 2), "f")
    parts = [(k, lines(k), how) for k, how in HOW.items() if k != "c3"]
    parts += [("c3", lines("c3")[:2], (.55, .95, -23)), ("c3", lines("c3")[2:7], HOW["c3"]), ("c3", lines("c3")[7:8], (.6, .95, -23.4)), ("c3", lines("c3")[8:], (.5, .92, -25.5))]
    for name, rows, (bright, wide, vol) in parts:
        a, z = span(rows)
        b = performance(rows, a, z - a, 841, {"v1": .012, "v2": .008, "bridge": .02, "out": .016}.get(name, .004), **HERS, clean=float(name != "bridge"))
        y = sing(b, 341, bright=bright, open_=wide, **VOICE)
        y = fx(np.stack([y, y], 1), comp(-24, 3, 6, 90))
        put(out, trim(y * db(vol - level(y)), .02, .4).astype("f"), a)
    return out


def low():
    """Somebody else in the room, close to her and quiet, who finishes the thought while she is still letting go of it."""
    out = np.zeros((N, 2), "f")
    for name in SCORE.form:
        rows = lines(name, SAYS)
        vol = -24.5
        if name in ("c2", "c3"):
            rows = [[(t, p - 12, d, w, k) for t, p, d, w, k in r] for r in lines(name) if not is_bird(r)][slice(0, None) if name == "c2" else slice(1, 4)]
            vol = {"c2": -27, "c3": -26}[name]
        if not rows:
            continue
        a, z = span(rows)
        for j, (seed, pan, late) in enumerate(((517, -.35, .012), (633, .35, .026))):
            y = sing(performance(rows, a, z - a, seed, late, 1.4, **HERS), seed + 5, size=(.93, 1.0)[j], bright=.5, open_=.95, **VOICE)
            y = fx(np.stack([y, y], 1), comp(-24, 3, 6, 90))
            put(out, trim(y * db(vol - 2 - level(y)), .02, .3).astype("f"), a, 0, pan)
    return out


PAIRS = dict(same=[(611, .8, .014, .97), (977, -.8, .024, 1.03)], above=[(433, .55, .02, .98), (257, -.55, .03, .94)],
             crowd=[(71, .9, .03, .9), (72, -.9, -.004, 1.06), (73, .5, .04, 1.1), (74, -.5, .012, .93)])


def people(plan):
    """plan: section -> [(kind, dB, which lines)]"""
    out = np.zeros((N, 2), "f")
    for name, jobs in plan.items():
        for kind, vol, rows in jobs:
            if not rows:
                continue
            a, z = span(rows)
            for j, (seed, pan, late, size) in enumerate(PAIRS[kind]):
                down = -12 if kind == "crowd" and j % 2 else 0
                part = [[(t, (above(p, t) if kind == "above" else p) + down, d, w if kind != "crowd" else w.replace("^", ""), k) for t, p, d, w, k in r] for r in rows]
                y = sing(performance(part, a, z - a, seed, late, 1.8, **HERS), seed, size=size, bright=dict(same=.85, above=.5, crowd=.75)[kind], open_=.95, **VOICE)
                put(out, trim(y * db(vol - 24 - level(np.stack([y, y], 1))), .02, .3).astype("f"), a, 0, pan)
    return fx(band(out, 140, 11000), comp(-28, 3, 8, 110))


def sides():
    b = lambda n: [r for r in lines(n) if is_bird(r)]
    h = lambda n: [r for r in lines(n) if not is_bird(r)]
    return people(dict(c1=[("same", -4, b("c1"))], t1=[("same", -4, lines("t1"))], c2=[("same", -2, b("c2")), ("same", -5, h("c2"))], t2=[("same", -2, lines("t2"))], bridge=[("same", -6, lines("bridge")[-1:])], c3=[("same", -1, b("c3")[1:]), ("same", -3, h("c3")[1:4])]))


def over():
    """A third voice only where the words say nobody."""
    def nobody(n):
        return [r[next(j for j, q in enumerate(r) if word(q[3]) == "no"):] for r in lines(n) if any(word(q[3]) == "no" for q in r)]
    return people(dict(c1=[("above", -7, nobody("c1")[2:])], c2=[("above", -3, nobody("c2"))], c3=[("above", -1, nobody("c3")[1:3])]))


def crowd():
    """Everybody who has learned his phrase by now. In the last chorus they have his other one as well."""
    b = lambda n: [r for r in lines(n) if is_bird(r)]
    tail = lambda n, o: [r for _, r in SCORE.tune({n: [hook(o, "OH", "oh oh OH")]})]
    under = [r for _, r in SCORE.tune({"c3": ohs(48)})]
    return people(dict(c1=[("crowd", -8, b("c1")[2:])], t1=[("crowd", -5, lines("t1"))], c2=[("crowd", -4, b("c2"))], t2=[("crowd", -1, lines("t2"))], bridge=[("crowd", -2, [r for o in (32, 40) for r in tail("bridge", o)][:1])], c3=[("crowd", -1, b("c3")[2:]), ("crowd", 1, under)]))


def hum():
    """Before there are any words, somebody quietly trying to do what he does."""
    rows = [r for bar in (4, 6, 8) for _, r in SCORE.tune({"intro": [hook(4 * bar, "OO", "oo oo OO")]})]
    a, z = span(rows)
    y = sing(performance(rows, a, z - a, 77, .03), 78, bright=.25, open_=.7, **VOICE)
    e = np.interp(np.arange(len(y)) / SR + a, [at(S("intro", 4)), at(S("intro", 6)), at(S("intro", 8))], [.55, .8, 1]).astype("f")
    out = np.zeros((N, 2), "f")
    put(out, np.stack([y * e, y * e], 1), a)
    return out


PLAYERS = dict(lead=lead, deep=low, sides=sides, over=over, crowd=crowd, hum=hum)
