"""An alt-pop band: a bass in straight eighths, two electrics, a strummed acoustic, an upright piano and a tight kit with claps.

The one idea, played by everybody: in the verses the kick says one, two, three and nobody plays the four. In the choruses the four is there."""
import numpy as np

from soundings.instruments import big_kit
from soundings.instruments.guitar import acoustic, electric
from soundings import SR, instruments
from soundings.sound import band, bell, both, comp, fx, room, shelf
from soundings.instruments import small_kit
from .score import SCORE, STOPS

s, SECONDS = SCORE, SCORE.N / SR
CHORUS = ("c1", "c2", "c3")
FIFTH = {"F": [41, 48, 53], "Eb": [51, 58, 63], "Bb": [46, 53, 58], "C": [48, 55, 60], "Dm": [50, 57, 62]}
WIDE = {"F": [53, 60, 65, 69], "Eb": [55, 58, 63, 67], "Bb": [53, 58, 62, 65], "C": [55, 60, 64, 67], "Dm": [57, 62, 65, 69]}
HOOK = [(0, 65, .9), (1, 69, .9), (2, 67, .9)]  # one, two, three
ANSWER = [(.5, 67, .5), (1, 72, .5), (1.5, 70, .5), (2, 67, .8)]  # and nobody
FOUND = [(2, 65, .5), (2.5, 69, .5), (3, 67, .5), (3.5, 72, .6)]  # the same three, and the fourth
count_up = lambda name, k: (name, k) in (("v1", 7), ("v2", 5))
thin = lambda name, k: name == "c1" and k in (4, 5)  # two bars where the guitars and piano only punch, so the first chorus has a second half
PUNCH = (0, 1.5, 3)
stopped = lambda bar, q: any(b == bar and a <= q < a + n for b, a, n in STOPS)
half = lambda bar: s.section(bar)[1] % 2


def electric_part(side):
    """Side 0 is muted and tight and drives the verses. Side 1 opens up in the choruses."""
    rng, st = np.random.default_rng(20 + side), []

    def hit(bar, q, notes, v, beats, palm=0., down=True):
        if not stopped(bar, q):
            st.append((s.at(bar, q) - .004 + rng.normal(0, .0026), notes, v * rng.uniform(.95, 1.04), s.long(bar, q, beats), palm, down))

    for bar in range(s.total):
        name, k = s.section(bar)
        c = s.bars[bar]
        low, wide = FIFTH[c], WIDE[c]
        nxt = s.bars[min(bar + 1, s.total - 1)]
        if name == "open":
            if side == 0:
                [hit(bar, e / 2, low[:2], (.8, .55, .7, .55)[e % 4], .45, .8) for e in range(8)]
        elif count_up(name, k):
            hit(bar, 0, low if side == 0 else wide, .9, .5)
            [hit(bar, q, low if side == 0 else wide, .85 + .07 * q, .4) for q in (1, 2, 3)]
        elif name in ("v1", "v2"):
            if side == 0 and (name == "v1" or k == 4):
                for e in range(7 if k % 4 == 0 else 8):
                    push = e == 7 and k in (2, 6) and name == "v1"  # she gets to the next chord early, so the guitar goes with her
                    hit(bar, e / 2, FIFTH[nxt] if push else low[:2], .9 if push else (.78, .5, .66, .52)[e % 4], .45, .2 if push else .86)
            if side == 1 and name == "v2" and k in (1, 3):  # with the house: no-bo-dy
                [hit(bar, q, wide, .8, .4) for q in ((1, 1.5, 2) if k == 1 else (2.5, 3, 3.5))]
        elif thin(name, k):
            [hit(bar, q, low if side == 0 else wide, .95, .5) for q in PUNCH]
        elif name in CHORUS:
            if side == 0:
                [hit(bar, e / 2, low, (1, .7, .85, .72, .95, .7, .85, .78)[e], .55) for e in range(8)]
            else:
                for q, v, d in ((0, 1, 1.4), (1.5, .75, .5), (2, .9, 1.4), (3.5, .8, .5)):
                    hit(bar, q, WIDE[nxt] if q == 3.5 and k in (0, 2, 4) else wide, v, d, 0, q % 1 == 0)
        elif name == "bridge":
            if k == 0 and side == 0:
                hit(bar, 0, low, .8, 3.6)
            if k >= 2 and side == 0:
                [hit(bar, e / 2, low[:2] if k == 2 else low, .45 + .06 * e / 2 + .25 * (k - 2), .45, .85 - .6 * (k - 2)) for e in range(8)]
        elif name == "tag":
            if k < 3:
                [hit(bar, e / 2, low if side == 0 else wide, (1, .7, .85, .72, .95, .7, .85, .78)[e], .6) for e in range(8) if side == 0 or e not in (1, 5)]
            else:
                hit(bar, 0, low if side == 0 else wide, 1, 3.4)
    di = electric.strings(st, s.N, 40 + side)
    y = electric.amp(di, 11, "brit", 150, 5, .3, 5) if side == 0 else electric.amp(di, 9, "chime", 200, 3, .6, 9)
    return fx(both(y), bell(300, -2.5, .9), comp(-22, 2, 12, 90))


tight = lambda: electric_part(0)
bright = lambda: electric_part(1)


def hook():
    """The count itself, on one guitar, in octaves: three notes in the verses, four in the choruses."""
    rng, st = np.random.default_rng(83), []

    def line(bar, notes, v=1.):
        st.extend((s.at(bar, q) + rng.normal(0, .0025), [p - 12, p], v, s.long(bar, q, d), 0, True) for q, p, d in notes)

    line(0, HOOK), line(1, ANSWER)
    line(s.S("v1", 3), [(1.5, 65, .4), (2, 69, .4), (2.5, 67, .9)], .8)
    for c in CHORUS:
        line(s.S(c, 3), FOUND, .9), line(s.S(c, 7), FOUND, .9)
    line(s.S("tag"), [(0, 65, .9), (1, 69, .9), (2, 67, .9), (3, 72, .9)]), line(s.S("tag", 1), [(0, 67, .9), (1, 70, .9), (2, 72, .9), (3, 75, .9)])
    y = fx(both(electric.amp(electric.strings(st, s.N, 91), 14, "brit", 220, 6, .4, 33)), bell(1500, 1.5), comp(-22, 3, 6, 110))
    return y


PICKS = [(0, 0), (.5, 2), (1, 3), (1.5, 2), (2, 1), (2.5, 3), (3, 2), (3.5, 1)]


def picked():
    """A clean guitar picking eighths: the second verse, and the bridge."""
    rng, st = np.random.default_rng(97), []
    for bar in range(s.total):
        name, k = s.section(bar)
        if (name == "v2" and k < 5) or (name == "bridge" and k < 3):
            for q, i in PICKS:
                if not stopped(bar, q):
                    early = q == 3.5 and s.bars[bar + 1]  # the last eighth belongs to the next chord
                    st.append((s.at(bar, q) + rng.normal(0, .003), [WIDE[early or s.bars[bar]][i] + 12], .62 if q % 1 == 0 else .5, s.long(bar, q, min(1.6, 3.5 - q if q < 3.5 else .5) or .5), .15, True))
    di = sum(electric.strings([x for j, x in enumerate(st) if j % 3 == w], s.N, 101 + w) for w in range(3))
    y = electric.amp(di, 5, "chime", 150, 2, .5, 44)
    t = np.arange(s.N) / SR
    wide = np.stack([np.interp(np.arange(s.N) - SR * (.0062 + .0018 * np.sin(2 * np.pi * .7 * t + ph)), np.arange(s.N), y) for ph in (0, 2.2)], 1).astype("f")
    return fx(.75 * both(y) + .7 * wide, bell(350, -2), shelf(5000, 2), comp(-26, 2.5, 10, 140))


HANDS = {"F": [(0, "133211")], "Eb": [(0, "xx1343")], "Bb": [(0, "x13331")], "C": [(0, "x32010")], "Dm": [(0, "xx0231")]}


def strum():
    def play(bar):
        name, k = s.section(bar)
        if thin(name, k):
            return [(int(q * 4), .85, "D", False) for q in PUNCH]
        if name in CHORUS or (name == "tag" and k < 3):
            return [(0, .85, "D", True), (4, .7, "d", False), (6, .55, "u", True), (8, .8, "D", True), (10, .5, "u", True), (12, .75, "d", False), (14, .6, "u", True)]
        if name == "tag":
            return [(0, .9, "D", True)]
        if count_up(name, k):
            return [(0, .7, "d", False), (4, .75, "D", False), (8, .8, "D", False), (12, .85, "D", False)]
        return None
    return acoustic.strum(s, HANDS, play, seed=12)


def piano():
    rng, notes = np.random.default_rng(3), []

    def chord(bar, q, which, beats, hard):
        t = s.at(bar, q) + rng.normal(0, .003)
        notes.extend((t + .005 * j, m, s.long(bar, q, beats), hard * rng.uniform(.94, 1.05)) for j, m in enumerate(which))

    for bar in range(s.total):
        name, k = s.section(bar)
        low, mid = s.chord(bar)
        deep = low + 12
        if thin(name, k):
            [chord(bar, q, [deep, *mid], .5, .74) for q in PUNCH]
        elif name == "v2" and 2 <= k < 5:  # something new in the second verse: the piano between the beats
            [chord(bar, q + .5, [m + 12 for m in mid], .35, .5) for q in range(3)]
        elif name in CHORUS:
            for q in range(4):
                chord(bar, q, [m + 12 for m in mid] if q % 2 == 0 and (k, q) != (7, 2) else mid, .8, .72 if q % 2 == 0 else .58)
                chord(bar, q + .5, mid, .4, .5)
            chord(bar, 0, [deep, deep + 12], 3.8, .62)
        elif name == "bridge" and k < 3:
            chord(bar, 0, [deep, *mid], 3.8, .6), chord(bar, 2, [mid[-1] + 12], 1.6, .42)
        elif name == "bridge":
            [chord(bar, e / 2, mid, .4, .45 + .06 * e) for e in range(7)]
        elif name == "tag" and k < 3:
            [chord(bar, q, [deep, *mid], .8, .74) for q in range(4)]
        elif name == "tag":
            chord(bar, 0, [deep, *mid, 77], 3.4, .8)
    return fx(instruments.play("piano_upright", notes, SECONDS, seed=1), bell(320, -3), bell(2500, 2), comp(-22, 3, 8, 90))


def bells():
    """The clock's own voice, only when the count comes out right."""
    notes = [(s.at(s.S(c, k), q), p + 12, .5, .6) for c in ("c2", "c3") for k in (3, 7) for q, p, _ in FOUND]
    notes += [(s.at(s.S("tag"), q), p + 12, .6, .7) for q, p in enumerate((65, 69, 67, 72))] + [(s.at(s.S("tag", 1), q), p + 12, .6, .7) for q, p in enumerate((67, 70, 72, 75))]
    return instruments.play("glockenspiel", notes, SECONDS, seed=4)


def bass():
    rng, st = np.random.default_rng(7), []
    root = lambda bar: (r := s.chord(min(bar, s.total - 1))[0]) + (12 if r < 28 else 0)
    for bar in range(s.total):
        name, k = s.section(bar)
        r, nx = root(bar), root(bar + 1)

        def play(q, n, beats, v):
            if not stopped(bar, q):
                st.append((s.at(bar, q) - .005 + rng.normal(0, .0022), [n], v * rng.uniform(.95, 1.04), s.long(bar, q, beats), 0, True))
        if name == "end" or (name == "bridge" and k < 2):
            if name == "bridge":
                play(0, r, 3.7, .75)
        elif name == "open":
            [play(q, r, .8, .95) for q in (0, 1, 2)]
        elif count_up(name, k):
            play(0, r, .5, .9), [play(q, r, .45, .95) for q in (1, 2, 3)]
        elif name in ("v1", "v2"):
            for e in range(6):  # one, two, three: the bass leaves the four alone as well
                play(e / 2, r + 12 if name == "v2" and e in (3, 5) else r, .42, (.95, .7, .85, .72)[e % 4])
            if k in (2, 6):
                play(3.5, nx, .45, .9)
        elif name == "tag" and k == 3:
            play(0, r, 3.4, 1)
        else:
            for e in range(8):
                walk = {6: nx - 2 if nx > r else nx + 3, 7: nx - 1 if nx > r else nx + 2}.get(e) if nx != r and k % 2 and name in CHORUS else None
                play(e / 2, walk or (r + 12 if e in (3, 6) and name in CHORUS and not k % 2 else r), .46, (.98, .74, .88, .78)[e % 4])
    di = electric.strings(st, s.N, 8, "bass", "ff", 1.)
    low, dirt = band(di, 34, 280, 2), electric.amp(di, 14, "fridge", 90, 3, .4, 55)
    y = low * .1 / (low[np.abs(low) > 1e-4].std() + 1e-9) + .5 * dirt
    return fx(both(y.astype("f")), bell(75, 1.5), bell(250, -2.5), bell(900, 2), comp(-20, 4, 9, 80))


def drums():
    rng, ev, small = np.random.default_rng(4), [], []

    def put_(where, bar, q, name, v, late=0.):
        if not stopped(bar, q):
            where.append((s.at(bar, q) + late + rng.normal(0, .002), name, float(np.clip(v * rng.uniform(.95, 1.04), .05, 1))))

    for bar in range(s.total):
        name, k = s.section(bar)
        H = lambda q, n, v, late=0.: put_(ev, bar, q, n, v, late)
        C = lambda q, v, people=4: [put_(small, bar, q, ("clap_group", "clap")[j % 2], v * rng.uniform(.8, 1), .002 + abs(rng.normal(0, .007))) for j in range(people)]
        T = lambda q, v: put_(small, bar, q, "tambourine", v, .003)
        X = lambda q, v: put_(small, bar, q, "shaker", v, .002)
        if name == "open":
            [H(q, "kick", .95) for q in range(3)], C(1, .8)
            [H(e / 2, "hat", .6 if e % 2 == 0 else .38) for e in range(8 if k == 0 else 6)]
            if k == 1:
                H(3, "snare", .8), H(3.5, "snare", .95)
        elif count_up(name, k):  # the whole band counts with her
            H(0, "kick", .9)
            [(H(q, "kick", 1), H(q, "crack", .85 + .05 * q), C(q, .8)) for q in (1, 2, 3)]
            [H(3 + j / 4, "crack", .6 + .1 * j) for j in (2, 3)]
        elif name in ("v1", "v2"):
            [H(q, "kick", .95) for q in range(3)]
            H(1, "snare", .92, .002)
            if name == "v2":
                C(1, .75), H(2.5, "kick", .7)
            [H(e / 2, "hat", .66 if e % 2 == 0 else .42) for e in range(8) if e != 6]
            if name == "v2":
                H(1.5, "kick", .7), C(2.5, .5, 3)
            [X(e / 4, .5 if e % 4 == 0 else .3) for e in range(16) if k >= 4 or name == "v2"]
            if k == 0:
                H(0, "crash", .8)
        elif name in CHORUS or (name == "tag" and k < 3):
            if k % 4 == 0 or (name == "c1" and k == 6):
                H(0, "crash", .97)
            if k == 0 or name in ("c3", "tag") and k % 2 == 0:
                H(0, "crash2", .85)
            [H(q, "kick", .97) for q in range(4)]
            if k % 2:
                H(2.5, "kick", .75)
            [(H(q, "crack", .97, .002), C(q, .85, 5)) for q in (1, 3)]
            if thin(name, k):
                [H(q, "floor", .7) for q in (.5, 1, 2, 2.5, 3.5)]
            else:
                [H(q + .5, "hat_open", .8) for q in range(4)], [H(q, "hat", .55) for q in range(4)]
            [T(e / 4, .7 if e % 8 == 4 else .42 if e % 2 == 0 else .25) for e in range(16)]
            if k == 3:
                [H(3 + j / 4, n, .8 + .05 * j) for j, n in enumerate(("crack", "crack", "tom1", "floor")) if j]
            if k == 7 and name != "c3":
                H(3.5, "crack", .8), H(3.75, "crack", .9)
            if k == 7 and name == "c3":  # everybody comes in on one word
                [H(2 + j / 4, n, .75 + .03 * j) for j, n in enumerate(("crack", "crack", "tom1", "tom1", "tom2", "tom2", "floor", "floor"))]
        elif name == "tag":
            H(0, "kick", 1), H(0, "crash", 1), H(0, "crash2", .9), H(0, "crack", .9), C(0, .9)
        elif name == "bridge":
            if k < 2:
                H(0, "kick", .85), C(2, .5, 3)
                [X(e / 4, .45 if e % 4 == 0 else .25) for e in range(16)]
            else:
                [H(q, "kick", .75 + .1 * (k - 2)) for q in range(4)]
                n = 8 if k == 2 else 16
                [H(4 * j / n, "snare" if k == 2 else "crack", .4 + .25 * (k - 2) + .3 * j / n) for j in range(n)]
                [C(q, .5 + .2 * (k - 2), 3) for q in (1, 3)]
    big, little = big_kit.play(ev, SECONDS, 5), small_kit.play(small, SECONDS, seed=31)
    z = lambda got, k: got.get(k, np.zeros((s.N, 2), "f"))[: s.N]
    for bar, a, n in STOPS:  # hands on the cymbals
        i, j, m = round((s.at(bar, a) - .02) * SR), min(s.N, round(s.at(bar, a + n) * SR)), round(.08 * SR)
        g = np.zeros(j - i, "f")
        g[:m] = np.linspace(1, 0, m) ** 1.5
        for k in ("over", "cymbals", "hat", "wires"):
            big[k][i:j] *= g[:, None]
    kick = fx(z(big, "kick"), bell(60, 5, 1.1), bell(330, -8, .8), bell(3600, 7, .8), comp(-16, 4, 6, 60))
    snare = fx(z(big, "snare") + .55 * z(big, "wires"), bell(195, 3.5, 1.1), bell(520, -4, 1.2), bell(4200, 5, .7), shelf(7000, 3), comp(-18, 4, 5, 90))
    toms = fx(z(big, "toms"), bell(110, 4), bell(420, -6, .8), bell(3500, 5), comp(-18, 3, 8, 90))
    over = fx(band(z(big, "over"), 220, 17000), bell(420, -3), comp(-24, 3, 4, 110))
    hats = fx(band(z(big, "hat") + z(big, "cymbals"), 350, 17000), comp(-24, 2, 3, 80))
    air = fx(room(band(z(big, "snare") + .5 * z(big, "toms"), 200, 9000), .45, .6, 7000), comp(-30, 8, 2, 60))
    return dict(kick=kick, snare=snare, toms=toms, over=over, hats=hats, air=air, claps=fx(z(little, "clap"), comp(-26, 4, 1, 70), bell(1100, 1.5)),
                shakes=fx(z(little, "tambourine") + z(little, "shaker"), comp(-36, 3, 1, 60), shelf(9000, -2)))


PLAYERS = dict(tight=tight, bright=bright, hook=hook, picked=picked, strum=strum, piano=piano, bells=bells, bass=bass, drums=drums)
