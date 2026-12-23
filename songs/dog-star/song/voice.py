"""Who sings. One person right up against the microphone; the same person twice more at the sides when it gets loud, the way these records do it;
and four friends who only shout the good bits."""
from dataclasses import replace
import numpy as np
from paperband.instruments.guitar import electric as G
from paperband.measure import level
from paperband.sound import band, comp, db, fx, put, trim
from paperband.voice.throat import performance, sing
from .score import GANG, SCORE, TUNE

N, above = SCORE.N, SCORE.above
# section: brightness, openness, loudness
HOW = dict(v1=(.75, .95, -23), p1=(.85, 1, -22.5), c1=(1.1, 1, -21.6), v2=(.85, .95, -22.6), p2=(1, 1, -22), c2=(1.15, 1, -21.4), ohs=(1.1, 1, -22), bridge=(.6, .92, -23.2), c3=(1.2, 1, -21.2), c4=(1.25, 1, -21))


def lines(name, rows=TUNE):
    return [r for k, r in rows if k == name]


def span(rows):
    return min(r[0][0] for r in rows) - .3, max(r[-1][0] + r[-1][2] for r in rows) + .4


def grit(y, amount, seed):
    """A little of the voice through a very small amplifier. It is what an engineer does when the guitars are winning."""
    d = G.amp(y, 13, "small", 260, 3, .4, seed); return y + amount * d * (y.std() / (d.std() + 1e-9))


def lead():
    out = np.zeros((N, 2), "f")
    for name, (bright, wide, vol) in HOW.items():
        rows = lines(name); a, z = span(rows); b = performance(rows, a, z - a, 841, .004); y = sing(b, 341, bright=bright, open_=wide); low = sing(replace(b, force=b.force ** .8), 147, octave=-1, size=.95, bright=.3, open_=.85)
        y = grit(y + .16 * low, .16 if name in ("v1", "v2", "bridge") else .24, 3); y = np.stack([y, y], 1); y = fx(y, comp(-24, 3.5, 3, 80)); put(out, trim(y * db(vol - level(y)), .02, .3).astype("f"), a)
    return out


def people(plan, rows_of, move=lambda n: n[1], bright=.9, low=()):
    out = np.zeros((N, 2), "f")
    for name, (vol, crew) in plan.items():
        rows = rows_of(name)
        if not rows: continue
        a, z = span(rows)
        for seed, pan, late, size, shift in crew:
            part = [[(t, move((t, p, d, w, k)) + shift, d, w, k) for t, p, d, w, k in r] for r in rows]
            if name in low and shift == 0 and seed == 72: part = [[(t, p - 12, d, w, k) for t, p, d, w, k in r] for r in part]  # by the end most of them have given up on the high one
            y = sing(performance(part, a, z - a, seed, late, 1.7), seed, size=size, bright=bright, open_=.98); y = grit(y, .2, seed); put(out, trim(y * db(vol - 24 - level(np.stack([y, y], 1))), .02, .3).astype("f"), a, 0, pan)
    return fx(band(out, 150, 12000), comp(-28, 3, 5, 100))


def twins():
    pair = [(611, .85, .010, .97, 0), (977, -.85, .018, 1.03, 0)]
    return people({k: (v, pair) for k, v in dict(p1=-5, c1=-1, p2=-3, c2=0, ohs=0, c3=0, c4=0).items()}, lines, bright=1.0)


def over():
    """The harmony above. Not in the song: its file had the same name as the overhead cymbals' and was lost under it before the mix he was given.
    It is not in PLAYERS, so the song stays as he heard it. Putting it in means another name, and a line for it in mix.py."""
    pair = [(433, .6, .016, .98, 0), (257, -.6, .024, .94, 0)]; want = ("EIGHT", "SAVED", "you're", "I", "COME")
    pick = lambda name: [r for r in lines(name) if name == "ohs" or r[0][3] in want]
    return people(dict(c2=(-2, pair), ohs=(-2, pair), c3=(0, pair)), pick, lambda n: above(n[1], n[0]), .6)


def gang():
    """Four people round two microphones, two of them an octave down, nobody quite together."""
    crew = [(71, .75, .016, .92, 0), (72, -.75, -.006, 1.05, 0), (73, .4, .030, 1.12, -12), (74, -.4, .010, .9, -12)]; got = SCORE.tune(GANG)
    return people({k: (v, crew) for k, v in dict(c1=-1, c2=0, ohs=1, bridge=-2, c3=1, c4=2).items()}, lambda name: lines(name, got), bright=.75, low=("c4", "c3", "ohs"))


PLAYERS = dict(lead=lead, twins=twins, gang=gang)
