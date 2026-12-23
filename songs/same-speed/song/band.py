"""Quick hands over a slow tune. A picked guitar that never stops running, a heartbeat that is really the wheels, and a band that comes in behind it:
half as fast in the first chorus, at full speed once somebody has answered."""
import numpy as np

from paperband.instruments import big_kit
from paperband.instruments.guitar import acoustic, electric
from paperband import SR, instruments
from paperband.sound import band, bell, both, comp, fx, room, shelf
from paperband.instruments import small_kit
from .score import S, SCORE as s, STOPS

SECONDS = s.N / SR
CH = ("c1", "c2", "c3")
stopped = lambda bar, q: any(b == bar and a <= q < a + n for b, a, n in STOPS)
# shapes a tone below where they sound (capo on the second fret): open strings ring through the changes
HANDS = {"F#m": [(0, "022000")], "D": [(0, "x32030")], "A": [(0, "320033")], "A/C#": [(0, "x20033")], "E": [(0, "xx0232")], "Bm": [(0, "x02210")]}
BOTTOM = {"F#m": "6", "D": "5", "A": "6", "A/C#": "5", "E": "4", "Bm": "5"}


def fingers():
    """Eight to the bar, the thumb on the wheels' beat, one string changing its mind every second bar."""
    def play(bar):
        name, k = s.section(bar)
        low = BOTTOM[s.bars[bar]]
        if name == "tunnel" or (name == "v2" and k < 4):
            return None
        f = dict(open=.8 + .06 * k, v1=1, c1=1.12, v2=1.04, c2=1.15, c3=1.18, out=.92)[name]
        way = [(0, 34, low), (2, 22, "3"), (4, 27, "2"), (6, 21, "1"), (8, 31, low if k % 2 else "4"), (10, 22, "2"), (12, 27, "3"), (14, 23, "1")]
        if k % 2:
            way[5], way[6] = (10, 24, "1"), (12, 26, "2")
        if name in ("v1", "v2") and k == 7:
            way = way[:5]
        if name == "out" and k >= 6:
            way = way[:3] if k == 7 else way
        return [(six, v * f, path, 0) for six, v, path in way]
    return acoustic.picked(s, HANDS, play, seed=4, capo=2)


def second():
    """Another guitar, higher and later, only from the second verse: it answers on the off beats."""
    up = {"F#m": [(0, "x799xx")], "D": [(0, "xx0775")], "A": [(0, "xx7655")], "A/C#": [(0, "xx7655")], "E": [(0, "xx6454")], "Bm": [(0, "xx4432")]}

    def play(bar):
        name, k = s.section(bar)
        if name in ("v2", "c2", "c3") and not (name == "v2" and k == 7):
            f = .8 if name == "v2" else 1
            return [(1, 17 * f, "3", 0), (3, 20 * f, "2", 0), (7, 21 * f, "1", 0), (9, 17 * f, "3", 0), (11, 22 * f, "2", 0), (15, 20 * f, "1", 0)]
        return None
    return acoustic.picked(s, {**up, "F#m": [(0, "xx4222")]}, play, first=S("v2"), last=S("out"), seed=9)


def strum():
    """The gallop, from the second chorus on."""
    def play(bar):
        name, k = s.section(bar)
        if name in ("c2", "c3") or (name == "c1" and k >= 8):
            f = 1 if name != "c1" else .8
            return [(0, .8 * f, "D", True), (3, .4 * f, "u", True), (4, .62 * f, "d", True), (6, .45 * f, "u", True), (8, .72 * f, "D", True), (11, .4 * f, "u", True), (12, .64 * f, "d", True), (14, .5 * f, "u", True)]
        return None
    return acoustic.strum(s, HANDS, play, seed=12, capo=2)


RING = {"D": [50, 57, 62, 64], "A/C#": [49, 57, 61, 64], "F#m": [54, 57, 61, 66], "E": [52, 59, 64, 68], "Bm": [47, 54, 59, 62], "A": [45, 52, 57, 64]}


def ring():
    """Two electric guitars holding whole chords, on the edge of fraying, wide. They swell in on the second bar of each chord."""
    out = np.zeros((s.N, 2), "f")
    for side in (0, 1):
        rng, st = np.random.default_rng(61 + side), []
        for bar in range(s.total):
            name, k = s.section(bar)
            if name not in CH or (name == "c1" and k < 8 and side):
                continue
            hits = ((0, .8, 3.9),) if name == "c1" else ((0, .9, 1.45), (1.5, .6, .5), (2, .8, 1.9)) if side == 0 else ((0, .8, 2.4), (2.5, .65, 1.4))
            for q, v, d in hits:
                st.append((s.at(bar, q) + rng.normal(0, .003), RING[s.bars[bar]], v, s.long(bar, q, d), 0, q % 1 == 0))
        y = electric.amp(electric.strings(st, s.N, 71 + side), 9 + 2 * side, "chime", 200, 3, .5, 21 + side)
        out += both(y) * np.sqrt([1 - (.85 if side else -.85), 1 + (.85 if side else -.85)]).astype("f")
    return fx(out, bell(420, -2), shelf(4500, 1), comp(-24, 2.5, 10, 130))


def glide():
    """The other person. A guitar with no attack that says her two notes from across the gap, whenever she leaves room."""
    two = lambda bar, q, up, pan, v: (bar, q, [(0, 66 + up), (1.5, 64 + up), (5, 64 + up)], pan, v)
    rows = [two(1, 0, 12, .5, -2), (3, 0, [(0, 71), (1.5, 73), (3.4, 76)], .5, -3)]
    for c in CH:
        rows += [(S(c, 6), 0, [(0, 71), (1.5, 73), (3, 76), (5, 76)], .45, 0)]
        if c != "c1":
            rows += [(S(c, 14), 2, [(0, 76), (1.5, 73), (3, 71), (5.5, 71)], .45, -1), (S(c, 0), 3, [(0, 78), (1.5, 76), (4, 76)], .5, -3), (S(c, 12), 2, [(0, 78), (1.5, 76), (4, 74)], .5, -3)]
    rows += [two(S("out", 4), 0, 12, .7, -2), (S("out", 6), 0, [(0, 73), (1.5, 71), (5, 69)], .85, -5)]
    rows.append((S("v2", 1), 2, [(0, 69), (1.5, 73), (4, 73)], .6, -4))  # held out across the gap
    return fx(acoustic.glide(s, rows), bell(2600, -4, .8), shelf(3500, -5))


def bass():
    """Waits for the first chorus. Long notes on the wheels' beat, then running."""
    rng, st = np.random.default_rng(7), []
    for bar in range(s.total):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        r = r + 12 if r < 29 else r
        nx = s.chord(min(bar + 1, s.total - 1))[0]
        nx = nx + 12 if nx < 29 else nx

        def play(q, n, beats, v):
            if not stopped(bar, q):
                st.append((s.at(bar, q) - .010 + rng.normal(0, .002), [n], v * rng.uniform(.95, 1.04), s.long(bar, q, beats), 0, True))
        if name == "c1":
            play(0, r, 1.45, .9), play(1.5, r, .45, .6), play(2, r, 1.45, .82), play(3.5, nx if k % 2 else r, .45, .6)
        elif name == "v2":
            if k < 7:
                play(0, r, 3.4, .75), play(3.5, r, .4, .5)
            else:
                play(0, r, 2.2, .75)
        elif name in ("c2", "c3"):
            for e in range(8):
                n = r + 12 if e == 5 and k % 2 == 0 and r < 36 else r
                play(e / 2, nx - 2 if e == 7 and k % 2 and nx != r and nx > r else n, .47, (.95, .66, .8, .7, .9, .66, .8, .74)[e])
        elif name == "tunnel" and 6 <= k:
            [play(q, r, .5, .4 + .07 * (k - 6)) for q in (0, 2)] if k < 8 else [play(e / 2, r, .45, (.5 + .11 * (k - 8)) * (1 if e % 2 == 0 else .8)) for e in range(8)]
        elif name == "out" and k in (0, 2, 4, 6):
            play(0, r, 7.4, .6)
    di = electric.strings(st, s.N, 8, "bass", "f", 1.)
    low, top = band(di, 32, 300, 2), electric.amp(di, 9, "fridge", 90, 2, .2, 55)
    y = low * .1 / (low[np.abs(low) > 1e-4].std() + 1e-9) + .32 * top
    return fx(both(y.astype("f")), bell(65, 2), bell(250, -2.5), comp(-20, 4, 9, 90))


def strings():
    """A floor: root and fifth, low, from the second half of the first chorus. Alone under the first words in the tunnel."""
    notes = []
    for bar in range(0, s.total, 2):
        name, k = s.section(bar)
        r = s.chord(bar)[0]
        r = r + 12 if r < 36 else r
        if (name == "c1" and k >= 8) or name in ("c2", "c3"):
            notes += [(s.at(bar), r, s.long(bar, 0, 8.2), .5), (s.at(bar), r + 7 if s.bars[bar] != "A/C#" else r + 8, s.long(bar, 0, 8.2), .42)]
            if name == "c3":
                notes.append((s.at(bar), s.chord(bar)[1][1] + 12, s.long(bar, 0, 8.2), .4))
        elif name == "tunnel":
            notes.append((s.at(bar), 42 if k < 6 else r, s.long(bar, 0, 8 if k < 10 else 5.8), .4 + .03 * k))
        elif name == "out" and k < 7:
            notes += [(s.at(bar), r, s.long(bar, 0, 8.2), .36), (s.at(bar), s.chord(bar)[1][0], s.long(bar, 0, 8.2), .32)]
    return fx(instruments.play("strings", notes, SECONDS, seed=3), shelf(4000, -3))


def piano():
    """Soft, high, on her beats in the second and third choruses, and the heartbeat's top in the tunnel."""
    rng, notes = np.random.default_rng(3), []
    hit = lambda bar, q, ps, beats, v: notes.extend((s.at(bar, q) + .006 * j + rng.normal(0, .003), p, s.long(bar, q, beats), v * rng.uniform(.94, 1.05)) for j, p in enumerate(ps))
    for bar in range(s.total):
        name, k = s.section(bar)
        low, mid = s.chord(bar)
        if name in ("c2", "c3"):
            hit(bar, 0, [mid[0], mid[2], mid[1] + 12], 1.4, .55), hit(bar, 1.5, [mid[2]], .5, .4), hit(bar, 2, [mid[0], mid[1] + 12], 1.8, .48)
        elif name == "c1" and k % 2 == 0:
            hit(bar, 0, [low + 12, mid[0], mid[2]], 6, .5)
        elif name == "tunnel" and k >= 6 and not (k == 11):
            hit(bar, 0, [mid[0], mid[2]], .8, .34 + .05 * (k - 6)), hit(bar, 2, [mid[0], mid[2]], .8, .32 + .05 * (k - 6))
        elif name == "out" and k in (0, 2, 4):
            hit(bar, 0, [mid[0], mid[2], mid[1] + 12], 7, .4)
        elif name == "out" and k == 6:
            hit(bar, 0, [45, 57, 64, 73], 9, .42)
    return fx(instruments.play("piano_soft", notes, SECONDS, seed=1), bell(300, -2.5), bell(2500, 1.5))


def drums():
    rng, ev, small = np.random.default_rng(4), [], []
    for bar in range(s.total):
        name, k = s.section(bar)

        def add(where, q, what, v, late=0.):
            if not stopped(bar, q):
                where.append((s.at(bar, q) + late + rng.normal(0, .002), what, float(np.clip(v * rng.uniform(.94, 1.05), .05, 1))))
        H, X = (lambda q, n, v, late=0.: add(ev, q, n, v, late)), (lambda q, n, v, late=0.: add(small, q, n, v, late))

        def heart(v, soft=.5):  # the same two knocks as the wheels
            for q in (0, 2):
                H(q, "kick", v), H(q + 1.5, "kick", v * soft)
        if name == "v1":
            heart(.66 + .02 * k, .45)
            if k >= 4:
                [H(e / 2, "foot", .3) for e in (2, 6)]
        elif name == "v2":
            heart(.74, .5)
            if k >= 4:
                H(2, "edge", .45, .003)
                [H(e / 2, "hat", .42 if e % 2 == 0 else .28) for e in range(8)]
        elif name == "c1":
            heart(.86, .55)
            H(2, "snare", .72 if k < 8 else .82, .004)
            [H(e / 2, "hat" if k < 8 else "hat_loose", (.52, .34)[e % 2]) for e in range(8)]
            if k >= 8:
                [H(q, "floor", .5) for q in (1, 1.5, 3, 3.5)]
                [X(q + .5, "shaker", .45) for q in range(4)]
            if k in (0, 8):
                H(0, "crash", .62)
            if k == 11:
                [H(q, "floor", .5 + .06 * j) for j, q in enumerate((2, 2.5, 3, 3.5))]
        elif name in ("c2", "c3"):
            big = name == "c3"
            heart(.95, .62)
            [H(q, "snare", .86 + .04 * big, .003) for q in (1, 3)]
            [H(e / 2, "hat_open" if big and e % 2 else "hat_loose", (.5, .36)[e % 2]) for e in range(8)]
            if big and k % 4 != 3:  # not all the time
                [X(q, "tambourine", .45) for q in (1, 3)]
            if k % 8 == 0 or (big and k % 4 == 0):
                H(0, "crash", .8 + .1 * big)
            if k % 8 == 7:
                [H(2 + j / 2, n, .6 + .08 * j) for j, n in enumerate(("tom1", "tom1", "tom2", "floor"))]
            if big and k >= 8:
                [H(q, "floor", .5) for q in (.5, 1.5, 2.5, 3.5)]
        elif name == "tunnel" and k >= 4:
            v = .42 + .075 * (k - 4)
            heart(v, .62)
            if k >= 8:
                [H(e / 2, "floor", (.34 + .12 * (k - 8)) * (1 if e % 2 == 0 else .72)) for e in range(8)]
            if k == 11:
                [H(e / 4, "snare", .4 + .06 * e) for e in range(8)]
        elif name == "out" and k < 6:
            H(0, "kick", .6 - .06 * k), H(1.5, "kick", .26 - .03 * k), H(2, "kick", .5 - .05 * k)
    big, little = big_kit.play(ev, SECONDS, 5), small_kit.play(small, SECONDS, seed=31)
    z = lambda got, k: got.get(k, np.zeros((s.N, 2), "f"))[: s.N]
    for bar, a, n in STOPS:
        i, j, m = round((s.at(bar, a) - .02) * SR), min(s.N, round(s.at(bar, a + n) * SR)), round(.1 * SR)
        g = np.zeros(j - i, "f")
        g[:m] = np.linspace(1, 0, m) ** 1.5
        for k in ("over", "cymbals", "hat", "wires"):
            big[k][i:j] *= g[:, None]
    kick = fx(z(big, "kick"), bell(56, 6, 1.1), bell(330, -8, .8), bell(3600, 3, .8), comp(-16, 4, 8, 70))
    snare = fx(z(big, "snare") + .5 * z(big, "wires"), bell(185, 4, 1.1), bell(520, -4, 1.2), bell(4200, 2, .7), comp(-18, 4, 5, 90))
    toms = fx(z(big, "toms"), bell(95, 5), bell(420, -6, .8), shelf(5000, -2), comp(-18, 3, 8, 90))
    over = fx(band(z(big, "over"), 220, 14000), bell(420, -3), comp(-24, 3, 4, 110))
    hats = fx(band(z(big, "hat") + z(big, "cymbals"), 400, 13000), comp(-24, 2, 3, 80))
    air = fx(room(band(z(big, "snare") + .8 * z(big, "toms"), 160, 7000), 1.1, .9, 4500), comp(-30, 5, 4, 120))
    return dict(kick=kick, snare=snare, toms=toms, over=over, hats=hats, air=air, shakes=fx(z(little, "shaker") + .8 * z(little, "tambourine"), comp(-36, 3, 1, 60), shelf(9000, -3)))


PLAYERS = dict(fingers=fingers, second=second, strum=strum, ring=ring, glide=glide, bass=bass, strings=strings, piano=piano, drums=drums)
