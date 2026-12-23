"""Two pairs of hands, one bass, a door, a teaspoon and a button. What they play is on the page, song.txt; only the opening is written here, because it has no bars in it."""
import numpy as np

from soundings import SR, ledger
from soundings.players import hands as game, trapdoor
from soundings.players.field import found
from soundings.sound import band, fx, put, room, shelf, trim
from .score import SCORE as s, SHEET as page

TUNE = {}  # not tuned: every time their hands leaned toward a note, somebody heard blocks of wood
ROUND = "TOROBOLO"
HARD = dict(T=.7, O=.45, R=.8, L=.75, B=.98)


def opening(first=.3, less=.9615, blows=25):
    """A round, a quicker round, a quicker round, and nothing in it but the game. Two people who have done this ten thousand times: dead even, no harder as it gets faster, softer if anything, never wild. Then one of them stops.
    At twenty-four blows a second a listener laughed, and at eleven, louder and looser, another did. This ends at nine. -> events, and when they miss."""
    rng, t, out = np.random.default_rng(11), s.lead, []
    for i in range(blows):
        w = ROUND[i % 8]
        out.append((t + rng.normal(0, .0012), w, HARD[w] * (1.1 if i % 8 == 4 else 1) * (.95 - .2 * (i / blows) ** 2)))
        t += first * less ** i
    return out, t


GAME, MISSED = opening()


def hands():
    move = dict(O=.45, A=.7, R=.78, L=.74, B=.95, K=.55, T=.62, M=.8)
    events = GAME + [(MISSED, "M", 1.0)] + [(s.at(e.bar, e.beat), e.what, e.hard or move[e.what]) for e in page.events("hands")]
    rng, last = np.random.default_rng(21), s.at(s.S("c4"))
    events = [(t + (abs(rng.normal(0, 1)) * -.022 * min(1, (t - last) / 9) if last < t < s.at(s.S("miss")) - .3 and w in "OA" else 0), w, v) for t, w, v in events]  # near the end one of them begins to run ahead
    got = game.play(events, s.N / SR, seed=3, tune=TUNE, wet=.45)
    soft = lambda y: (.3 * np.tanh(fx(y, shelf(3400, -8)) / .3)).astype("f")  # the hardest ones made a listener flinch
    return dict(clap=soft(got["meet"]), own=soft(got["own"]), body=got["body"])


def others():
    """The game gets bigger by what is being struck: palms on a table, one pair of hands far off down a hall, and at last everybody who ever played it."""
    row = lambda k: [(s.at(e.bar, e.beat), e.hard or .6) for e in page.events(k)]
    n, rng = s.N / SR, np.random.default_rng(12)
    palms = game.play([(t + rng.normal(0, .004), "T", v) for t, v in row("table")], n, seed=9, wet=.2)["body"]
    wood = sum(g * band(palms, f * .86, f * 1.16) for f, g in ((104, 3.0), (208, 2.4), (415, 1.2)))
    far = game.play([(t + .04, "O", v) for t, v in row("far")], n, seed=14, wet=.3)["own"]
    far = band(room(band(far, 250, 3200), 1.8, .9, 3000), 200, 3000)
    many = np.zeros((s.N, 2), "f")
    for k in range(7):
        side = (-1) ** k * (.35 + .08 * k)
        late = rng.uniform(-.012, .02)
        y = game.play([(max(0, t + late + rng.normal(0, .009)), "RLB"[int(rng.integers(3))], v * rng.uniform(.6, 1)) for t, v in row("many")], n, seed=30 + k, wet=.3, tune=TUNE)["meet"].mean(1)
        many += y[:, None] * np.sqrt([1 - side, 1 + side]).astype("f") * .5
    return dict(table=palms * .5 + wood, far=far, many=fx(many, shelf(4000, -6)))


def fold(m):
    return m + 12 if m < 25.5 else m  # below D the bottom of a speaker stops moving


def low():
    """One line for the whole song. An octave's fall takes half a second, anything else is a finger moving."""
    bends, out = page.events("bend"), []
    for e in page.events("bass"):
        t, p = s.at(e.bar, e.beat), fold(page.pitch(e, 30))
        long = s.long(e.bar, e.beat, e.beats)
        path = [(0, p, 0)]
        for b in bends:
            dt = s.at(b.bar, b.beat) - t
            if 0 < dt < long:
                q = fold(page.pitch(b, 30))
                path.append((dt, q, .55 if abs(q - path[-1][1]) > 9 else .2))
        out.append((t, path, long * .97, e.hard or .85))
    floor, grain = trapdoor.low(s.N / SR, out)
    return dict(bass=floor, grain=grain)


def door():
    return dict(kick=trapdoor.door(s.N / SR, [(s.at(e.bar, e.beat), e.hard or .8) for e in page.events("door")], deep=51.9))


def spoon():
    """A teaspoon on the rim of a cup (FSD50K 429494, CC0)."""
    out, rng = np.zeros((s.N, 2), "f"), np.random.default_rng(5)
    for i, e in enumerate(page.events("spoon")):
        at = (.282, .784, 1.224, 1.643, 2.037, 2.464, 2.89, 3.315)[int(rng.integers(8))]
        y = trim(found("spoon", at - .004, .3, semis=-7 + rng.normal(0, .15)), .002, .2)
        put(out, y / (np.abs(y).max() + 1e-9) * .3, s.at(e.bar, e.beat) - .004, -9 + 14 * ((e.hard or .5) - .55) + rng.normal(0, 1.2), .42)
    return out


def teeth():
    """A button against the back of the teeth."""
    out, rng = np.zeros((s.N, 2), "f"), np.random.default_rng(8)
    t = np.arange(round(.05 * SR)) / SR
    for e in page.events("teeth"):
        f = rng.uniform(.95, 1.05)
        y = sum(a * np.sin(2 * np.pi * h * f * t) * np.exp(-t / d) for h, a, d in ((1450, 1, .006), (2620, .7, .004), (4100, .35, .003)))
        put(out, band((y * (e.hard or .5) * .4).astype("f")[:, None].repeat(2, 1), 500, 9000), s.at(e.bar, e.beat), 0, -.2)
    return out + .5 * room(out, .25, .25, 7000)


PLAYERS = dict(hands=hands, others=others, low=low, door=door, spoon=spoon, teeth=teeth)
