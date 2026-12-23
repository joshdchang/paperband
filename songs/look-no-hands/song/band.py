"""The band. Alt pop: it drives in straight eighths and leaves the strings ringing. One function per player."""
import numpy as np
from paperband.instruments import big_kit
from paperband.instruments.guitar import electric
from paperband.instruments.guitar.acoustic import glide, picked
from paperband import SR, instruments
from paperband.sound import band, bell, both, comp, fx, put, silence
from paperband.instruments import small_kit
from .score import CHORDS, HOOK, SCORE as s

N = s.N
SEC = N / SR
FULL = ("chorus", "chorus2", "chorus3", "last")
HALF = ("chorus", "chorus2", "chorus3")


def bars(*names):
    for name in names:
        b, k = s.form[name]
        for i in range(k):
            yield name, i, b + i


def is_hook(i):
    """The two bars of every four where she says no hands. Nobody claps in them."""
    return i % 4 < 2


# ---- drums ------------------------------------------------------------------------------------------------------------------------------
GROW = dict(chorus=0, turn=0, chorus2=1, chorus3=2, last=2)


def kit():
    """Two feet and some hands. The feet never stop; on "no hands" the hands really do."""
    rng = np.random.default_rng(12)
    ev, soft = [], []
    hit = lambda bar, q, n, v: ev.append((s.at(bar, q) + rng.normal(0, .0022), n, float(np.clip(v * rng.uniform(.93, 1.05), 0, 1))))
    tap = lambda bar, q, n, v: soft.append((s.at(bar, q) + rng.normal(0, .0022), n, float(np.clip(v * rng.uniform(.92, 1.05), 0, 1))))
    # a soft kick on every beat, from the first word on
    for name, i, b in bars("verse", "verse2"):
        two = name == "verse2"
        for q in range(4):
            tap(b, q, "kick" if two or i >= 6 else "kick_soft", (.74 if q % 2 == 0 else .6) if two else (.62 if q % 2 == 0 else .5) + .012 * i)
        if i >= 6 or two:
            for e in range(8):
                tap(b, e / 2, "hat", (.46 if e % 2 == 0 else .28) * (.8 if not two else 1))
        if two or i >= 6:  # the screen door claps in bar 5, and that is what starts the clapping
            for q in (1, 3):
                tap(b, q, "clap_group" if two or i >= 7 else "clap", .62 if two else .42 + .03 * i)
    for name, i, b in bars("pre", "pre2"):
        big = name == "pre2"
        if i < 4:
            for q in range(4):
                tap(b, q, "kick", .7 + .05 * (i > 1))
            for e in range(8):
                tap(b, e / 2, "hat", (.42 + .03 * i) * (1 if e % 2 == 0 else .62))
                if big and i > 1:
                    hit(b, e / 2, "floor", .16 + .03 * i)
            for q in (1, 3):
                tap(b, q, "clap_group", .62)
        elif i == 4:
            for q in range(4):
                tap(b, q, "kick", .75)
                tap(b, q, "clap_group", .5 + .04 * q)
        else:
            for q in (0, 1, 2):
                tap(b, q, "kick", .8)
            for e in range(5):
                tap(b, e / 2, "clap_group", .56 + .07 * e)
    for name, i, b in bars(*FULL, "turn"):
        big, off = GROW[name], name != "turn" and is_hook(i)
        alone = name == "last" and i in (4, 5)  # and once, near the end, not even the feet
        for q, v in ((0, .95), (1, .8), (2, .9), (3, .8)):
            if alone and (i, q) != (4, 0) or i % 8 == 7 and q == 3 and name != "turn":
                continue
            hit(b, q, "kick", v)
            tap(b, q, "kick", v * .8)
        if off and i % 4 == 0:  # look (clap clap), and then no hands
            tap(b, 1, "clap_group", .95)
            tap(b, 1.5, "clap_group", .85)
        hands_on = not off or big == 2 and not alone
        if hands_on:
            for q in (1, 3):
                tap(b, q, "clap_group", .9)
                if big:
                    hit(b, q, "snare", .42 if big == 1 else .62)
            for e in range(8):
                tap(b, e / 2, "hat", .56 if e % 2 == 0 else .36)
                if big == 2:
                    tap(b, e / 2, "tambourine", .46 if e % 2 else .3)
        if big == 2 and i == 0:
            hit(b, 0, "crash", .7)
        if i % 8 == 7 and name != "turn":  # into the next eight, by hand
            for e in (4, 5, 6, 7):
                tap(b, e / 2, "clap_group", .6 + .07 * (e - 4))
                if big == 2:
                    hit(b, e / 2, "floor" if e > 5 else "tom1", .6)
    b = s.S("coast")
    hit(b, 0, "crash", .9)
    hit(b, 0, "kick", .9)
    # the hill starts to push: one foot, then the other, then hands
    r = s.S("roll")
    for q in range(32):
        bar, beat = r + q // 2, q % 2
        u = q / 32
        tap(bar, beat, "kick" if q > 11 else "kick_soft", .5 + .45 * u)
        if q >= 8 and q % 2:
            tap(bar, beat, "clap_group", .38 + .5 * u)
        if q >= 16:
            for h in (0, .5):
                hit(bar, beat + h, "floor", .2 + .5 * (u - .5) + .05 * (h == 0))
        if 24 <= q < 31:
            for h in (0, .5):
                hit(bar, beat + h, "snare", .2 + 1.1 * (u - .75))
    hit(s.S("end"), 0, "crash", .85)
    hit(s.S("end"), 0, "kick", .9)
    a, c = big_kit.play(ev, SEC, seed=4, length=dict(kick=.19, snare=.2)), small_kit.play(soft, SEC, seed=9)
    z = silence(N)
    get = lambda d, *k: sum((np.asarray(d[q], "f") if np.ndim(d[q]) == 2 else both(d[q]) for q in k if q in d), z)
    fit = lambda y: np.pad(y, ((0, max(0, N - len(y))), (0, 0)))[:N]
    c = {k: fit(np.asarray(v, "f")) for k, v in c.items()}
    return dict(kick=get(a, "kick") + 1.0 * get(c, "kick"), snare=get(a, "snare", "wires"), toms=get(a, "toms"), hat=get(a, "hat") + .8 * get(c, "hat"), cym=get(a, "cymbals"), over=get(a, "over"),
                clap=get(c, "clap"), tamb=get(c, "tambourine"))


# ---- low strings ------------------------------------------------------------------------------------------------------------------------
def bass():
    """The bike is the bass. From the first chorus on there is one long clean note underneath it, more felt than heard, and no pick."""
    rows = []
    for name, i, b in bars(*FULL, "turn", "verse2", "pre2"):
        if name == "last" and i in (4, 5):
            continue
        low = s.chord(b)[0]
        rows.append((s.at(b), [low], .8, s.long(b, 0, 2.4 if name == "pre2" and i == 5 else 3.96), 0, True))
    for name in ("coast", "end"):
        rows.append((s.at(s.S(name)), [s.chord(s.S(name))[0]], .9, s.U * 5, 0, True))
    y = both(electric.strings(rows, N, 21, kind="bass", tag="p", tune=1.2, who="bass"))
    return fx(band(y, 32, 260), bell(62, 4, .7), comp(-26, 4, 12, 160))


# ---- guitars ----------------------------------------------------------------------------------------------------------------------------
RING = {"C": [48, 55, 60, 62, 67], "D": [50, 57, 62, 67], "E": [52, 59, 62, 67], "G/B": [47, 55, 62, 67], "F": [53, 60, 62, 67], "Am": [45, 57, 60, 62, 67], "Bm": [47, 54, 62, 66], "Em": [52, 59, 62, 67]}
HIGHER = {"C": [60, 64, 67, 74], "D": [62, 69, 74], "E": [59, 64, 67, 71], "G/B": [59, 62, 67, 74], "F": [60, 65, 69, 74], "Am": [60, 64, 69, 74], "Bm": [59, 62, 66, 74], "Em": [59, 64, 67, 71]}


PLUCK = (0, 2, 1, 3, 2, 1, 3, 2)


def pluck():
    """One clean guitar with the side of a hand on the strings, straight eighths the whole way: spokes. It comes back from the other side a beat and a half later."""
    rows, rng = [], np.random.default_rng(31)
    for name, i, b in bars("open", "verse", "pre", "chorus", "turn", "verse2", "pre2", "chorus2", "chorus3", "last"):
        if name == "open" and i < 2 or name == "last" and i in (4, 5) or name == "verse2" and i == 5:  # the swallows have that bar
            continue
        ch, loud = s.chord(b)[1], name in FULL or name == "turn"
        for e in range(5 if name.startswith("pre") and i == 5 else 8):
            k = PLUCK[(e + 3 * (i % 2)) % 8]
            v = (.8 if e % 2 == 0 else .6) * (1 if loud else .85) * rng.uniform(.9, 1.06) * (.55 + .12 * (i - 1) if name == "open" else 1)
            rows.append((s.at(b, e / 2) + rng.normal(0, .0025), [ch[k]], v, s.U * .46, .7 if loud else .9, e % 2 == 0))
    dry = electric.amp(electric.strings(rows, N, 40, tag="hard", who="pluck"), 2.5, "chime", tight=150, push=2, seed=3)
    out = silence(N)
    put(out, dry, 0, 0, -.45)
    for k, g, side in ((1.5, -6, .75), (3, -13, -.75), (4.5, -20, .75)):
        put(out, band(both(dry), 250, 4200).mean(1), k * s.U, g, side)
    return out


def ringr():
    """Open chords, struck once and left alone: how wide the road is."""
    rows, rng = [], np.random.default_rng(32)
    for name, i, b in bars(*FULL, "turn"):
        ch, big = s.bars[b], GROW[name]
        if name == "last" and i in (4, 5):
            continue
        if name == "turn" or not is_hook(i) or big == 2:
            for q, v, d in ((0, .9, 4),) if big < 2 else ((0, .95, 2), (2, .75, 2)):
                rows.append((s.at(b, q) + rng.normal(0, .003), HIGHER[ch], v, s.U * d, 0, True))
    for name in ("coast", "end"):
        rows.append((s.at(s.S(name)), HIGHER["F"] if name == "coast" else HIGHER["C"], 1, s.U * 9, 0, True))
    a, b = (electric.amp(electric.strings(rows, N, seed, tag="hard", who="ringr"), 4, "chime", tight=190, push=3, seed=seed) for seed in (41, 42))
    return np.stack([a, b], 1) + .35 * np.stack([b, a], 1)


HANDS = {"Em": "022030", "C": "x32030", "D": "xx0230", "G/B": "x20030", "Am": "x02210", "Bm": "x24430", "F": "xx3210", "Fl": "1x3211", "E": "022030", "G": "320030"}
GRIP = {k: [(0, v)] for k, v in HANDS.items()}
GRIP["C"] = [(0, "x32030"), (8, "x32010")]
GRIP["D"] = [(0, "xx0230"), (8, "xx0232")]
GRIP["Am"] = [(0, "x02230"), (8, "x02210")]


def pick():
    """An acoustic, only on the hill: the first thing all evening with nothing plugged in."""
    LOWS = {"Em": "6", "E": "6", "C": "5", "D": "4", "G/B": "5", "Am": "5", "Bm": "5", "F": "4", "Fl": "6", "G": "6"}

    def play(bar):
        name, i = s.section(bar)
        ch = s.bars[bar]
        if name == "hill":
            return [(0, 26, LOWS[ch], 0), (2, 17, "3", 4), (4, 20, "2", 0), (6, 16, "1", 5), (8, 23, "4", 0), (10, 17, "3", 4), (12, 20, "2", 0), (14, 15, "1", 6)] if i < 7 else [(0, 28, "4321", 0)]
        if name == "roll" and i < 15:
            up = i
            return [(2 * e, (28 if e == 0 else 21) + up, LOWS[ch] if e == 0 else ("3", "2", "1")[(e + i) % 3], 0) for e in range(4)]
        return None
    return picked(s, GRIP, play, s.S("hill"), s.S("chorus3"), seed=8)


def lead_tune(which, b, up=12, early=0):
    """The hook, for anybody who isn't singing it."""
    p = [(q - (early if q == 0 else 0), m) for q, m in HOOK[which]]
    ends = [q for q, _ in p[1:]] + [7.6]
    return [(s.at(b, q), m + up, s.long(b, q, z - q), .7 if q in (-.5, 0, 2.5, 4, 5.5) else .5) for (q, m), z in zip(p, ends)]


def spark():
    """One clean guitar, high, that knows the hook. It answers in the turn and stands beside her in the last one."""
    rows, z = [], lambda b, notes: [(t, [m], v, d, 0, True) for t, m, d, v in notes]
    b = s.S("turn")
    rows += z(b, lead_tune("a", b, 0)) + z(b, lead_tune("b", b + 2, 0))
    for name, i, b in bars("chorus3", "last"):
        if i % 4 == 0 and (name, i) != ("last", 4):
            rows += z(b, lead_tune("a" if i % 8 == 0 else "b", b, 12, .5 if (name, i) == ("last", 0) else 0))
    y = electric.strings(sorted(rows, key=lambda r: r[0]), N, 77, tag="hard", who="spark")
    y = both(electric.amp(y, 8, "chime", tight=250, push=4, seed=5))
    late = silence(N)
    for i, g in enumerate((-8, -13, -18), 1):
        put(late, y.mean(1), .75 * s.U * i, g, (.75, -.75)[i % 2])
    return y + band(late, 300, 4500)


def swell():
    """Long bent notes that come up out of nothing underneath her held ones."""
    rows = []
    for name in ("chorus2", "chorus3"):
        b = s.S(name)
        rows += [(b + 7, 1, [(0, 74), (2, 76), (4, 79)], -.5, -3), (b + 14, 1, [(0, 77), (2, 79), (7, 81)], .5, -1), (b + 14, 1.5, [(0, 72), (3, 74), (7, 77)], -.5, -4)]
    b = s.S("coast")
    rows += [(b, 0, [(0, 77), (6, 77), (14, 72)], -.6, 0), (b, .3, [(0, 81), (5, 81), (13, 76)], .6, -2)]
    b = s.S("hill")
    rows += [(b + 4, 0, [(0, 72), (3, 77), (8, 77)], .55, -4), (b + 6, 0, [(0, 74), (2, 78), (7, 81)], -.5, -3), (b + 2, 2, [(0, 71), (2, 74), (5, 71)], -.55, -6)]
    b = s.S("verse")
    rows += [(b + 4, 0, [(0, 76), (4, 76), (8, 76), (12, 78)], .6, -7)]
    b = s.S("verse2")
    rows += [(b + 2, 0, [(0, 76), (4, 79), (8, 76)], -.6, -6), (b + 5, 0, [(0, 76), (3, 79), (8, 83)], .6, -4)]
    b = s.S("end")
    rows += [(b, 0, [(0, 79), (5, 79), (14, 76)], -.5, -3)]
    return glide(s, rows)


# ---- keys and floor ---------------------------------------------------------------------------------------------------------------------
def house():
    """An upright in a front room with the window open. It has the hook before anybody sings it, and on the hill it says it back."""
    rows = []
    b = s.S("open", 1)
    for j, (k, w) in enumerate(((b, "a"), (b + 2, "b"))):
        rows += [(t, m, d, .34 + .22 * v) for t, m, d, v in lead_tune(w, k, 0)] + [(t, m - 12, d, .2 + .2 * v) for t, m, d, v in lead_tune(w, k, 0)[-3:]]
        rows += [(s.at(k + i, 0) + .012 * n, m, 3.6 * s.U, .34) for i in range(2) for n, m in enumerate(((48, 55), (52, 59))[j])]
    h = s.S("hill")
    slow = s.long(h, 0, 1)
    for i, ch in enumerate(s.bars[h: h + 7]):
        low, mid = CHORDS[ch]
        low = low + 12 if low < 36 else low
        rows += [(s.at(h + i, 0) + .014 * n, m, 3.8 * slow, .34 if n else .4) for n, m in enumerate([low, *mid[1:3]])] + [(s.at(h + i, 2) + .01 * n, m, 1.9 * slow, .26) for n, m in enumerate(mid[1:3])]
    # somebody far off calling two notes, after "nobody's calling me in"
    rows += [(s.at(h + 3, 2.25), 74, .85 * slow, .42), (s.at(h + 3, 3), 71, 1.6 * slow, .36)]
    return np.asarray(instruments.play("piano_upright", rows, SEC, seed=5, who="house"), "f")


def blocks():
    """Piano in the big choruses: plain chords, hammered on the beat, low enough to be wood and not tinkle."""
    rows = []
    for name, i, b in bars("chorus3", "last"):
        low, mid = s.chord(b)
        for q in range(4):
            rows += [(s.at(b, q) + .004 * n, m, s.U * .9, .8 if q % 2 == 0 else .66) for n, m in enumerate([low if low > 35 else low + 12, *mid[:3]])]
    for name, i, b in bars("chorus2"):
        if i >= 8:
            low, mid = s.chord(b)
            rows += [(s.at(b, q) + .004 * n, m, s.U * 1.9, .66) for q in (0, 2) for n, m in enumerate([low if low > 35 else low + 12, *mid[:3]])]
    r = s.S("roll")
    for q in range(8, 31):
        bar, beat = r + q // 2, q % 2
        low, mid = s.chord(bar)
        rows += [(s.at(bar, beat) + .004 * n, m, s.long(bar, beat, .85), .34 + .4 * q / 31) for n, m in enumerate(mid[:3])]
    return np.asarray(instruments.play("piano_soft", rows, SEC, seed=6, who="blocks"), "f")


def floor():
    """Recorded strings held very still, as low as furniture. Air, not a feeling."""
    rows = []
    for name, (b0, k) in s.form.items():
        if name in ("open", "end"):
            continue
        b = b0
        while b < b0 + k:
            n = 1
            while b + n < b0 + k and s.bars[b + n] == s.bars[b]:
                n += 1
            if not (name.startswith("pre") and s.section(b)[1] == 5) and not (name == "roll" and s.section(b)[1] >= 14):
                d = s.at(b + n) - s.at(b)
                for m in s.chord(b)[1]:
                    rows.append((s.at(b), m, d * 1.02, .5))
            b += n
    rows += [(s.at(s.S("end")), m, 4.5, .5) for m in (48, 55, 62, 67)]
    return np.asarray(instruments.play("pad", rows, SEC, seed=2, who="floor"), "f")


PLAYERS = dict(kit=kit, bass=bass, pluck=pluck, ringr=ringr, pick=pick, spark=spark, swell=swell, house=house, blocks=blocks, floor=floor)
