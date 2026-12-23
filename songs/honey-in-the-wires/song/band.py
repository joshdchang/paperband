"""The band. One deep kick, a bass that sits on it, guitars out at the walls, and hands. Strings are only ever a warm floor."""
import numpy as np

from soundings import SR
from soundings import instruments
from soundings.instruments import keys, small_kit
from soundings.instruments.guitar import acoustic
from soundings.instruments.guitar.wall import wall as amplifiers
from soundings.sound import band, bell, comp, fx, put, shelf
from .score import RIFF, SCORE

at, S, N, U, chord, section, FORM = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.chord, SCORE.section, SCORE.form

# shape, then what one finger does inside the bar. Capo 3 and capo 8.
LOW = {"Cm7": [(0, "x02010"), (6, "x02013"), (11, "x02010")], "Abmaj7": [(0, "1x3210"), (6, "1x3213"), (13, "1x3210")], "Bb": [(0, "320003"), (6, "320033"), (12, "320003")], "Fm9": [(0, "xx0211"), (6, "xx0213"), (11, "xx0211")],
       "Abm6": [(0, "1x0111")], "Eb/G": [(0, "032010"), (6, "032013"), (11, "032010")], "Gm7": [(0, "022030"), (6, "022033"), (11, "022030")], "Bbsus": [(0, "3x0013")], "Eb": [(0, "x32010"), (6, "x32013"), (11, "x32010")]}
HIGH = {"Cm7": [(0, "022030"), (6, "022032"), (12, "022030")], "Abmaj7": [(0, "x32000"), (6, "x32003"), (12, "x32000")], "Bb": [(0, "xx0232"), (6, "xx0230"), (10, "xx0232")], "Fm9": [(0, "x02010"), (6, "x02013"), (12, "x02010")],
        "Abm6": [(0, "x31013")], "Eb/G": [(0, "x20033"), (6, "x20030"), (12, "x20033")], "Gm7": [(0, "x20202"), (8, "x20200")], "Bbsus": [(0, "xx0233")], "Eb": [(0, "320033"), (8, "320030")]}
# position in sixteenths, strength, strings (1 is the highest), ms late
PICK = [[(0, 46, "65", 0), (2, 24, "3", 4), (3, 30, "21", 6), (5, 18, "3", 4), (6, 32, "21", 4), (8, 30, "54", 0), (10, 27, "32", 4), (11, 20, "1", 6), (13, 22, "3", 4), (14, 30, "21", 4)],
        [(0, 44, "65", 0), (2, 25, "32", 4), (3, 22, "1", 6), (4, 16, "4", 4), (6, 33, "21", 4), (7, 16, "3", 4), (8, 30, "54", 0), (11, 30, "21", 4), (12, 18, "3", 4), (14, 27, "32", 4), (15, 18, "1", 6)]]
ROLL = [[(0, 34, "4", 2), (1, 20, "3", 4), (3, 30, "21", 8), (4, 18, "2", 4), (6, 30, "1", 6), (7, 18, "3", 4), (9, 26, "2", 6), (10, 30, "1", 4), (12, 20, "3", 4), (13, 24, "2", 6), (14, 28, "1", 4)],
        [(1, 26, "3", 4), (3, 32, "21", 8), (5, 20, "2", 4), (6, 28, "1", 4), (8, 22, "3", 4), (9, 26, "21", 6), (11, 30, "1", 4), (12, 18, "2", 4), (14, 28, "21", 4), (15, 18, "3", 4)]]


WHO = dict(intro=(.8, .8), v1=(.95, .9), p1=(1, 1), c1=(1, 1), t1=(1, 1), v2=(1, 1), p2=(1.05, 1.05), c2=(1.05, 1.05), t2=(1.1, 1.1), bridge=(.9, .9), c3=(1.1, 1.1), t3=(1.1, 1.1), out=(.85, .85))


def quiet(bar):
    """Nobody plays while the phone is being walked to, or after it has been answered."""
    name, k = section(bar)
    return name == "intro" and k < 7 or name == "out" and k >= 4


def low(part):
    a, z = ((S("intro", 7), S("v2")), (S("v2"), S("out", 4)))[part]
    play = lambda bar: None if quiet(bar) else pushed(PICK[bar % 2], WHO[section(bar)[0]][0])
    return acoustic.picked(SCORE, LOW, play, a, z, 732 + part, 3, "low", misses=True)


def high(part):
    a, z = ((S("intro", 7), S("v2")), (S("v2"), S("out", 4)))[part]
    play = lambda bar: None if quiet(bar) else pushed(ROLL[bar % 2], WHO[section(bar)[0]][1]) if section(bar)[0] != "bridge" or section(bar)[1] >= 6 else None
    return acoustic.picked(SCORE, HIGH, play, a, z, 611 + part, 8, "high", misses=True)


def pushed(pattern, f):
    return [(six, v * f, path, late) for six, v, path, late in pattern]


# a wrist: position in sixteenths, how hard, which way, ringing or choked
DRIVE = [[(0, .95, "D", 1), (3, .42, "u", 1), (4, .8, "d", 0), (6, .55, "D", 1), (7, .5, "u", 1), (8, .82, "D", 1), (11, .45, "u", 1), (12, .82, "d", 0), (14, .62, "D", 1), (15, .52, "u", 1)],
         [(0, .95, "D", 1), (2, .4, "D", 1), (3, .5, "u", 1), (4, .8, "d", 0), (7, .55, "u", 1), (8, .78, "D", 1), (10, .5, "D", 1), (11, .55, "u", 1), (12, .85, "d", 0), (13, .3, "u", 1), (14, .7, "D", 1), (15, .55, "u", 1)]]
TICK = [[(0, .5, "d", 0), (3, .24, "u", 0), (4, .42, "d", 0), (7, .24, "u", 0), (8, .48, "d", 0), (11, .24, "u", 0), (12, .42, "d", 0), (14, .3, "d", 0), (15, .26, "u", 0)]]


def wrist(seed):
    def pattern(bar):
        """(strokes, how hard, the sixteenth where the hand comes down)"""
        name, k = section(bar)
        if name in ("p1", "p2"):
            return DRIVE[k % 2], (.52, .6, .7, .85)[k] * (1 if name == "p1" else 1.1), 16 if k < 3 else 9
        if name[0] == "c" or name in ("t1", "t2", "t3"):
            return DRIVE[(bar + seed) % 2], dict(c1=.92, t1=.95, c2=1, t2=1.02, c3=1.05, t3=1.1)[name] + (.05 if name in ("c3", "t2") and k >= FORM[name][1] // 2 else 0), 16
        if name == "v1" and k >= 8 or name == "v2":
            return TICK[0], 1.0, 16
        if name == "bridge" and k >= 8:
            return (TICK[0], 1.6 + .1 * (k - 8), 16) if k < 10 else (DRIVE[k % 2], .8 + .15 * (k - 10), 16 if k == 10 else 7)
        if name == "out" and k < 2:
            return DRIVE[k % 2], .7 - .15 * k, 16

    def play(bar):
        if not (got := pattern(bar)):
            return None
        strokes, push, stop = got
        return [(six, v * push, way if way != "u" else "u4" if v > .5 else "u3", rings) for six, v, way, rings in strokes if six < stop] + ([(stop, 0, "x", 0)] if stop < 16 else [])
    return acoustic.strum(SCORE, LOW, play, seed, 3, "strum", loud=(at(S("c1")), at(S("t1"))))


def riff():
    """The answer, on one string of the same recorded guitar, a low octave under it, with whoever is singing it."""
    out = np.zeros((N, 2), "f")
    rng = np.random.default_rng(44)
    for name, f, reps in (("t1", 1.0, 1), ("t2", 1.1, 2), ("t3", 1.1, 1)):
        for rep in range(reps):
            for q, p, d in RIFF:
                for side in (-1, 1):
                    t = at(S(name, 4 * rep), q) + rng.normal(0, .005) + (.007 if side > 0 else 0)
                    for note, s, g in ((p, 5, 1.0), (p - 12, 3, .55)):
                        y = acoustic.steel(s, 2 if q % 1 == .5 else 1, note)[: round((d * U + .5) * SR)]
                        y = y * np.interp(np.arange(len(y)) / SR, [0, d * U, d * U + .5], [1, .8, 0]).astype("f")
                        put(out, y, t, 20 * np.log10(f * g * (1 if q % 1 == .5 else .8)) - 26, .82 * side)
    return fx(band(out, 160, 13000), bell(420, -2), bell(2200, 1.5), comp(-28, 2.5, 12, 140))


# The phone, played on two strings: E flat and G wherever the chord will have them, as fast as a clapper. (section, bar, beat, beats, how hard)
RINGS = [("intro", 1, 2.6, 2.2, .45), ("intro", 7, 1.2, 2.6, .5), ("p1", 1, 1, 2.6, .8), ("c1", 1, 1.5, 2, .7), ("c1", 5, 2.6, 1.3, .75), ("c1", 7, .5, 3.4, .8), ("t1", 1, 1.6, 2, .85), ("t1", 3, 2.4, 1.6, .9), ("p2", 1, 1, 2.6, .9), ("c2", 1, 1.5, 2, .85), ("c2", 5, 2.6, 1.3, .9), ("c2", 7, .5, 3.4, .95),
         ("t2", 1, 1.6, 2, .95), ("t2", 3, 2.4, 1.6, 1), ("t2", 5, 1.6, 2, 1), ("t2", 7, 2.4, 1.6, 1), ("bridge", 7, 2.2, 1.7, .5), ("c3", 1, 1.5, 2, .9), ("c3", 3, 1.6, 1.6, .95), ("c3", 5, 2.6, 1.3, .95), ("c3", 7, .5, 3, 1),
         ("c3", 9, 1.5, 2, 1), ("c3", 11, 1.6, 1.6, 1), ("c3", 13, 2.6, 1.3, 1), ("c3", 15, .5, 3.4, 1), ("t3", 0, 0, 3.6, 1), ("t3", 1, 1.4, 2.4, 1), ("t3", 2, .4, 3.4, 1), ("t3", 3, 2, 2, 1)]


def pair(bar):
    """The two notes of the bell, bent as little as the chord allows."""
    low, mid = chord(bar)
    have = {low % 12, *(m % 12 for m in mid)}
    fit = lambda want: min((n for n in range(want - 4, want + 5) if n % 12 in have), key=lambda n: (abs(n - want), n))
    a, b = fit(75), fit(79)
    return (a, b) if b > a else (fit(75) - 0, next(n for n in range(a + 2, a + 9) if n % 12 in have))


def ring():
    """Two hands, two strings, fourteen strokes a second."""
    out = np.zeros((N, 2), "f")
    rng = np.random.default_rng(12)
    for sec, k, beat, beats, f in RINGS:
        notes, t0, long = pair(S(sec, k)), at(S(sec, k), beat), beats * U
        step = .07
        n = int(long / step)
        for j in range(n):
            u = j / max(1, n - 1)
            v = f * (.35 + .65 * np.sin(np.pi * min(1, .12 + .88 * u) ** .8 * .92)) * rng.uniform(.88, 1.1)
            y = acoustic.steel(5, 1 if v < .55 else 2, notes[j % 2])
            y = y[: round((.16 if j < n - 2 else 1.4) * SR)].copy()
            y *= np.linspace(1, 0, len(y), dtype="f") ** (.6 if j < n - 2 else 1.6)
            put(out, y, t0 + j * step + rng.normal(0, .002), 20 * np.log10(v) - 26, .75 if j % 2 else -.75)
    return fx(band(out, 420, 12000), bell(2600, 1.5), shelf(7000, -2), comp(-26, 2.5, 8, 120))


def wall():
    def play(bar):
        name, k = section(bar)
        if name in ("c2", "t2", "c3", "t3") or name == "bridge" and k == 10:
            return [(0, 2.5, 1), (2.5, 1.5, .8)] if name == "t3" or name == "c3" and k >= 8 else [(0, 4, 1)]
    return amplifiers(SCORE, play)


# (section, bar, beat, [(beats in, note)], side, level)
GLIDES = [("intro", 1, 0, [(0, 67), (1.6, 72), (5, 72), (6.2, 70), (8.5, 70)], -.5, -1), ("intro", 7, 1, [(0, 67), (1.4, 75), (4, 75), (5, 70)], .5, -2), ("v1", 3, 2.5, [(0, 70), (1.2, 75), (3, 75)], -.5, -4), ("v1", 7, 1.5, [(0, 65), (1.2, 70), (2.5, 70)], .5, -4), ("t1", 0, 2, [(0, 70), (1.4, 79), (4, 79), (5.5, 75)], .5, 1), ("t1", 2, 2, [(0, 72), (1.4, 77), (3.2, 77), (4.4, 74), (6, 74)], -.5, 1),
        ("v2", 5, 1, [(0, 65), (1.4, 70), (3, 70)], .5, -3), ("t2", 0, 0, [(0, 72), (1.6, 79), (3.6, 79), (5, 75)], -.5, 2), ("t2", 2, 0, [(0, 75), (1.5, 79), (4, 79), (5.4, 77), (7.5, 74)], .5, 2), ("t2", 4, 0, [(0, 72), (3.4, 72), (4.4, 79), (7, 79)], -.6, 3), ("t2", 6, 0, [(0, 79), (3.5, 79), (4.5, 77), (7, 77)], .6, 3),
        ("bridge", 1, 1, [(0, 67), (1.6, 72), (4, 72), (5, 70)], .4, 0), ("bridge", 4, 0, [(0, 70), (1.6, 75), (3.6, 75), (4.4, 74), (6, 74)], -.4, 0), ("bridge", 9, 1, [(0, 70), (3, 74), (4, 75), (6.5, 79), (8, 77)], .3, 3), ("c3", 1, 2, [(0, 70), (1, 75), (2, 75)], .6, 0), ("c3", 3, 2, [(0, 70), (1, 77), (2, 77)], -.6, 0),
        ("c3", 8, 0, [(0, 75), (3.6, 75), (4.4, 79), (7, 79)], .6, 1), ("c3", 10, 0, [(0, 79), (3.5, 79), (4.5, 77), (7, 77)], -.6, 1), ("c3", 14, 0, [(0, 75), (3.6, 75), (4.6, 79), (8, 79)], .6, 2), ("t3", 0, 0, [(0, 72), (2.6, 72), (3.8, 79), (7, 79)], -.6, 3), ("t3", 2, 0, [(0, 79), (3.5, 82), (4.5, 77), (8, 77)], .6, 3), ("out", 1, 2, [(0, 70), (1.4, 75), (4, 75), (5, 72)], -.4, -3)]


def slide():
    """High and far off, like something under water."""
    return acoustic.glide(SCORE, [(S(sec, k), *row) for sec, k, *row in GLIDES], "slide")


def soft():
    """Piano, a few soft mallets, and a section that only holds the floor up."""
    p, v, w = [], [], []
    rng = np.random.default_rng(5)
    for bar in range(SCORE.total):
        name, k = section(bar)
        root, mid = chord(bar)
        deep = root + 12 if root < 36 else root
        key = lambda q, notes, d, f, roll=.01: p.extend((at(bar, q) + roll * j + rng.normal(0, .004), n, d * U, f * (1.08 if j == len(notes) - 1 else .92)) for j, n in enumerate(notes))
        if name in ("p1", "p2"):
            key(0, [deep, mid[1], mid[3]], 3.8, .4 + .05 * k)
        if name[0] == "c" or name in ("t1", "t2", "t3"):
            big = dict(c1=0, t1=0, c2=.05, t2=.06, c3=.08, t3=.1)[name]
            key(0, [deep, deep + 12, *mid[1:]], 1.4, .6 + big)
            for q, f in ((1.5, .42), (2.5, .5), (3.5, .4)):
                if name[0] != "c" or k % 8 != 5 or q < 3:  # she is already singing the next chord
                    key(q, mid[1:], .9, f + big)
        if name == "bridge":
            key(0, [deep, mid[1], mid[3]], 3.9, .42 if k < 8 else .5)
        if name == "out" and k < 4:
            key(0, [deep, mid[1], mid[2]], 3.9, .4, .03)
        if name in ("v2", "bridge", "p2", "t2", "c2", "c3", "t3") or name == "intro" and k in (1, 2, 7, 8) or name == "out" and k < 5:
            w += [(at(bar) - .12, m, (4 if (name, k) != ("intro", 2) else 5) * U + .16, .4) for m in (deep, *mid[:3])]
    for name, f, reps in (("t1", .5, 1), ("t2", .56, 2), ("t3", .6, 1)):
        for rep in range(reps):
            for q, n, d in RIFF:
                v.append((at(S(name, 4 * rep), q) + rng.normal(0, .005), n + 12, d * U, f * (1 if q % 1 == .5 else .8)))
                p.append((at(S(name, 4 * rep), q) + rng.normal(0, .005), n, d * U + .3, f * .95))
    for sec, k, notes in (("v1", 1, (79, 75, 70)), ("v1", 3, (74, 72, 67)), ("v1", 7, (77, 74, 70)), ("v2", 5, (77, 74, 70)), ("bridge", 2, (79, 75, 72)), ("bridge", 5, (77, 74, 70))):
        v += [(at(S(sec, k), 2 + .5 * j), n, 1.3 * U, f) for j, (n, f) in enumerate(zip(notes, (.42, .34, .38)))]
    sec = N / SR
    return dict(piano=instruments.play("piano_soft", p, sec, seed=3), vibes=band(instruments.play("vibraphone", v, sec, seed=8), 240, 7000), pad=instruments.play("pad", w, sec, seed=6))


def bass():
    """It arrives with the first chorus coming, and from then on it is glued to the kick."""
    rows = []
    for bar in range(SCORE.total):
        name, k = section(bar)
        r = chord(bar)[0]
        near = chord(bar + 1)[0]
        lead = near + (2 if near < r else -1 if (near - 1) % 12 in (2, 7, 0) else -2)
        if name in ("p1", "p2"):
            plan = [(0, r, 3.8 if k < 3 else 2.3, .62 + .03 * k)] if name == "p1" else [(0, r, 1.6, .66), (1.75, r, .22, .5), (2, r, 1.6, .64), (3.75, r, .22, .5)][: 4 if k < 3 else 2]
        elif name == "v2":
            plan = [(0, r, 1.65, .66), (1.75, r, .22, .48), (2, r, 1.4, .62), (3.5, lead, .45, .5)]
        elif name[0] == "c" or name in ("t1", "t2", "t3"):
            plan = [(0, r, .7, .8), (.75, r, .22, .56), (1, r, .7, .7), (1.75, r, .22, .56), (2, r, .7, .78), (2.75, r, .22, .56), (3, r, .45, .7), (3.5, lead, .45, .66)] if name in ("c2", "t2", "c3", "t3") else [(0, r, 1.65, .78), (1.75, r, .22, .54), (2, r, 1.4, .74), (3.5, lead, .45, .6)]
        elif name == "bridge" and k >= 8:
            plan = [(0, r, 3.8 if k < 11 else 1.8, .5 + .06 * (k - 8))]
        elif name == "out" and k < 4:
            plan = [(0, r, 3.8, .6 - .04 * k)]
        else:
            continue
        rows += [(at(bar, q) + .003, n, d * U, v) for q, n, d, v in plan]
    y = keys.recorded("bass_electric", rows, N / SR, seed=2)
    return fx(y, bell(70, 2), bell(230, -2), bell(800, 1), shelf(2000, -4), comp(-24, 3.5, 14, 110))


def drums():
    """BOOM, and just before the next one, ba. It takes over from the footsteps and is not taken away until the bridge."""
    rng = np.random.default_rng(9)
    kick, hits = np.zeros((N, 2), "f"), []

    def boom(bar, beat, v):
        put(kick, small_kit.thump(int(rng.integers(5)), round(min(1, v) * 8) / 8), at(bar, beat) + rng.normal(0, .0015), 20 * np.log10(max(.05, v)))

    def hit(bar, beat, name, v, late=0.0):
        hits.append((at(bar, beat) + late + rng.normal(0, .003), name, min(1, v * rng.uniform(.93, 1.06))))

    def hands(bar, beat, v, people=5):
        for j in range(people):
            hit(bar, beat, ("clap_group", "clap", "snap", "clap_group", "clap")[j % 5], v * rng.uniform(.75, 1), .004 + abs(rng.normal(0, .011)))
    for bar in range(SCORE.total):
        name, k = section(bar)
        full = name[0] == "c" or name in ("t1", "t2", "t3")
        late = name in ("c2", "t2", "c3", "t3")
        if name == "v1" and k >= 4 or name in ("p1", "p2") and k < 3 or name == "v2" or full or name == "bridge" and k in (8, 9, 10) or name == "out" and k < 3:
            f = {"v1": .72 + .02 * (k - 4), "p1": .86 + .04 * k, "bridge": .6 + .16 * (k - 8), "out": .8 - .12 * k}.get(name, 1)
            for q in range(4):
                boom(bar, q, f * (1 if q % 2 == 0 else .93))
                if name == "v1" and k < 8 and q % 2 == 0 or name == "bridge" and k == 8:
                    continue
                boom(bar, q + .75, f * (.4 if name in ("v1", "bridge", "out") else .46))
        if name in ("p1", "p2") and k == 3 or name == "bridge" and k == 11:
            for q in (0, 1, 2) if name != "bridge" else (0, 1):
                boom(bar, q, 1)
                boom(bar, q + .75, .46) if q < 2 and (name != "bridge" or q < 1) else None
        if name == "v1" and k >= 8 or name == "v2":
            for q in range(16):
                hit(bar, q / 4, "shaker" if q % 4 < 2 else "shaker_up", (.6, .28, .46, .32)[q % 4], .003)
        if name == "v2":
            for q in (1, 3):
                hands(bar, q, .42, 3)
        if name in ("p1", "p2"):
            if k in (1, 2) or name == "p2" and k == 0:
                for q in (1, 3):
                    hands(bar, q, .42 + .08 * k, 4)
            if k == 2:
                for j, q in enumerate((2.5, 3, 3.25, 3.5, 3.75)):
                    hit(bar, q, "tom", .34 + .07 * j)
            if k == 3:
                for j, q in enumerate((.25, .5, 1, 1.25, 1.5)):
                    hit(bar, q, "tom", .5 + .06 * j)
                hands(bar, 1, .72)
        if full:
            more = name == "t3" or name == "c3" and k >= 8
            for q in (1, 3):
                hands(bar, q, .78 if late else .7, 5)
                hit(bar, q, "snare_low", .74 if late else .5, .004)
                hit(bar, q, "tambourine", .58 if late else .46, .006)
            for q in range(16):
                hit(bar, q / 4, "shaker" if q % 4 < 2 else "shaker_up", (.62, .3, .5, .36)[q % 4], .003)
            if late:
                for q in (.5, 1.5, 2.5, 3.5):
                    hit(bar, q, "tambourine", .34)
                for q, v in ((.75, .34), (1.5, .28), (2.75, .36), (3.5, .3), (3.75, .42)):
                    hit(bar, q, "tom", v * (1.15 if more else 1))
            if k == 0 or name == "c3" and k == 8 or name == "t2" and k == 4:
                hit(bar, 0, "mallet", .8)
            if k == FORM[name][1] - 1 and name != "t3" or name in ("c3", "t2") and k == FORM[name][1] // 2 - 1:
                for j, q in enumerate((2.5, 3, 3.25, 3.5, 3.75)):
                    hit(bar, q, "tom", .42 + .08 * j)
        if name == "bridge":
            if k in (8, 9, 10):
                for q in (1, 3):
                    hands(bar, q, .38 + .1 * (k - 8), 4)
            if k == 10:
                for j in range(8):
                    hit(bar, 2 + j / 4, "tom", .3 + .06 * j)
            if k == 11:
                for j in range(7):
                    hit(bar, j / 4, "tom", .62 + .04 * j)
                hands(bar, 1, .8)
        if name == "out" and k < 2:
            for q in (1, 3):
                hands(bar, q, .4 - .1 * k, 3)
    stems = small_kit.play(hits, N / SR, seed=31)
    zero = np.zeros((N, 2), "f")
    return dict(kick=fx(band(kick, 28, 7000), bell(50, 1.5), bell(260, -4, .8), bell(3000, 2), comp(-12, 2, 12, 80)), **{k: stems.get(k, zero) for k in ("snare", "shaker", "tambourine", "clap", "tom", "mallet")})


PLAYERS = dict(low0=lambda: low(0), low1=lambda: low(1), high0=lambda: high(0), high1=lambda: high(1), strumL=lambda: wrist(12), strumR=lambda: wrist(29),
               riff=riff, ring=ring, wall=wall, slide=slide, soft=soft, bass=bass, drums=drums)
