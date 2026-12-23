"""Four people. A heart, a bass that waits, a picked guitar that starts at the bottom of the pool, and two scuffed electrics out at the walls."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from soundings import ledger
from soundings.instruments import big_kit
from soundings.instruments.guitar import acoustic, electric
from soundings import SR, instruments
from soundings.sound import band, bell, both, comp, fx, put, shelf
from soundings.instruments import small_kit
from .score import SCORE, STOPS, TUNE  # noqa: F401

s, SECONDS = SCORE, SCORE.N / SR
CH = ("chorus", "chorus2", "chorus3")
AIR = {s.S(a, k) for a, ks in (("lift", (4, 5)), ("lift2", (4, 5)), ("floor", (10, 11))) for k in ks} | {b for b in range(s.S("end"), s.total)}

HANDS = {"D": [(0, "xx0232"), (6, "xx0230"), (10, "xx0232")], "Bm": [(0, "x20232"), (6, "x20230"), (11, "x20232")], "G": [(0, "320032"), (7, "320030"), (12, "320032")], "Em": [(0, "022030"), (6, "022032"), (12, "022030")],
         "A": [(0, "x02230"), (8, "x02200"), (12, "x02230")], "Amaj": [(0, "x02020"), (8, "x02022"), (12, "x02020")], "D/F#": [(0, "2x0232"), (8, "2x0230")], "Gm": [(0, "3x0333"), (8, "3x0331")]}
WIDE = {"D": [50, 57, 62, 66], "Bm": [47, 57, 62, 66], "G": [43, 50, 59, 62, 66], "Em": [40, 52, 59, 62, 66], "A": [45, 52, 57, 62, 64], "Amaj": [45, 52, 57, 61, 64], "D/F#": [42, 57, 62, 66], "Gm": [43, 50, 58, 62, 67]}
# threes against fours, like the hands on the ladder: position in sixteenths, strength, strings (1 is the highest), ms late
PICK = [[(0, 42, "54", 0), (2, 24, "3", 4), (4, 27, "2", 4), (6, 34, "41", 3), (8, 22, "3", 4), (10, 27, "2", 4), (12, 33, "41", 3), (14, 24, "3", 4)],
        [(0, 38, "52", 0), (2, 25, "3", 4), (3, 18, "2", 4), (6, 34, "41", 3), (8, 22, "3", 4), (10, 28, "2", 4), (11, 17, "3", 4), (12, 33, "41", 3), (14, 26, "2", 4), (15, 18, "3", 4)]]


def fingers(bar):
    name, k = s.section(bar)
    if bar in AIR or name == "flood" or name == "verse2" and k < 4:  # the second verse starts on the bass and her, and the guitar comes back halfway
        return None
    if name == "open":
        return [(q, v * .62, st, l) for q, v, st, l in PICK[0]] if k >= 1 else None
    if name == "dive":
        return [(q, v * 1.15, st, l) for q, v, st, l in PICK[k % 2]]
    if name == "floor":
        return [r for r in PICK[0] if r[0] in (0, 6, 12)] if k < 8 else PICK[k % 2]
    return PICK[k % 2]


def stretch(ab):
    """One stretch of it, between two places where the hand is off the strings anyway."""
    ledger.clear()
    return acoustic.picked(s, HANDS, fingers, *ab, seed=4 + ab[0]), ledger.taken()


def picked():
    cuts = [0, s.S("lift", 4), s.S("lift2", 4), s.S("floor", 10), s.S("flood")]
    out = np.zeros((s.N, 2), "f")
    with ProcessPoolExecutor(4) as crew:  # four hands at once: the string model is slow
        for y, notes in crew.map(stretch, zip(cuts, cuts[1:])):
            out += y
            for n in notes:
                ledger.note(*n)
    return out


def scuff(side):
    """Electric, barely breaking up, eighth notes with a lazy wrist. Two people who do not quite agree, left and right."""
    rng, st = np.random.default_rng(50 + side), []
    A = (((0, 1, True), (1.5, .66, False), (2, .84, True), (3, .72, True), (3.5, .62, False)), ((0, .95, True), (1, .6, True), (1.5, .7, False), (2.5, .66, False), (3, .8, True), (3.5, .6, False)))[side]
    for bar in range(s.total):
        name, k = s.section(bar)
        if bar in AIR:
            continue
        n = WIDE[s.bars[bar]]
        go = lambda q, v, down, d=9.0, palm=0.0, notes=None: st.append((s.at(bar, q) + rng.normal(0, .004) + (.004 if side else 0), notes or n, v * rng.uniform(.93, 1.05), s.long(bar, q, d) if d < 9 else 9, palm, down))
        if name == "flood" and k >= 4:  # the band lets go one hand at a time and leaves everybody singing
            go(0, .8 - .08 * (k - 4), True)
        elif name in CH or name == "flood":
            for q, v, down in A:
                go(q, v, down)
        elif name == "verse" or name == "dive" and k >= 1:  # the flat of the hand on the strings, once the splash has cleared
            if side == 0:
                [go(e / 2, (.62, .36, .5, .55, .38, .5, .62, .42)[e], True, .45, .92, n[:2]) for e in range(8)]
            elif name == "verse" and k >= 4 and k % 2:
                go(1.5, .5, True, .4); go(3, .45, False, .4)
        elif name == "verse2":
            if side == 0:
                [go(e / 2, (.7, .45, .55, .62, .45, .55, .7, .5)[e], True, .5, .85, n[:2]) for e in range(8)]
            elif k % 2 == 1:
                go(1.5, .6, True, .4); go(3, .55, False, .4)
        elif name in ("lift", "lift2") and (name == "lift2" or side):
            for q in (0, 1.5, 3) if k % 2 == 0 else (.5, 2, 3):
                go(q, .6 + .08 * k, True, 1.3, .25)
    y = electric.amp(electric.strings(st, s.N, 60 + side, tag="soft" if side else "hard"), 13 if side else 15, ("chime", "brit")[1 - side], 170, 5, .3, 7 + side)
    y = both(y)
    return fx(y, bell(320, -3, .9), bell(1400, 1.5), shelf(5200, -2.5), comp(-22, 2, 12, 110))


def scuffl():
    return scuff(0)


def scuffr():
    return scuff(1)


def answer():
    """One clean guitar with the hook in it. It only speaks when nobody else is."""
    rng, st = np.random.default_rng(23), []
    climb = [(0, 57, .5), (.5, 59, .5), (1, 62, .5), (1.5, 64, .5), (2, 69, 3), (5, 66, .5), (5.5, 64, .5), (6, 62, 2)]
    for sec, off, v in (("chorus2", 56, .8), ("flood", 0, 1), ("flood", 8, .9), ("flood", 16, 1), ("flood", 24, .9)):
        for q, p, d in climb:
            if sec == "flood" and off == 24:
                p = {69: 70, 66: 67, 64: 62, 62: 58}.get(p, p)
            st.append((s.at(s.S(sec), off + q) + rng.normal(0, .003), [p, p + 12], v * (.95 if q in (0, 2) else .8), s.long(s.S(sec), off + q, d), 0, True))
    for c in CH[1:]:  # a high drop of water after the first line
        for q, p, d in ((29.5, 74, 1), (30.5, 73, .5), (31, 69, 1)):
            st.append((s.at(s.S(c), q) + rng.normal(0, .003), [p], .65, s.long(s.S(c), q, d), 0, True))
    y = electric.amp(electric.strings(st, s.N, 77), 10, "chime", 220, 4, .5, 31)
    y = fx(both(y), bell(1800, 2), comp(-24, 3, 6, 120))
    late = np.zeros_like(y)
    put(late, y, .75 * s.U, -9, .6)
    put(late, y, 1.5 * s.U, -14, -.6)
    return y + band(late, 300, 3600)


def bass():
    """Not until she is all the way in. Then it sits on the kick and holds."""
    notes = []
    for bar in range(s.total):
        name, k = s.section(bar)
        low, nxt = s.chord(bar)[0], s.chord(bar + 1)[0]
        if name == "flood" and k >= 4:
            notes += [(s.at(bar), low, s.long(bar, 0, 3.9), .8)]
        elif name in CH or name == "flood":
            busy = name in ("chorus3", "flood")
            rows = [(0, low, 1.45, .92), (1.5, low, .95, .74), (2.5, low, 1.0, .8), (3.5, nxt if nxt != low else low, .45, .72)]
            if busy:
                rows = [(e / 2, low if e < 7 else nxt, .48, (.95, .7, .82, .74)[e % 4]) for e in range(8)]
            notes += [(s.at(bar, q), p, s.long(bar, q, d), v) for q, p, d, v in rows]
        elif name == "verse2":
            notes += [(s.at(bar), low, s.long(bar, 0, 2.8), .72), (s.at(bar, 3), low + (12 if low < 34 else 0), s.long(bar, 3, .8), .55)]
        elif name == "floor" and k < 8 and k % 2 == 0:
            notes += [(s.at(bar), low, s.long(bar, 0, 6.5), .55)]
    return fx(instruments.play("bass_electric", notes, SECONDS, seed=2), bell(75, 1.5), bell(250, -2.5), bell(900, 2), comp(-20, 4, 9, 80))


def drums():
    """A heart to begin with: one on every beat and a softer one leaning into it. It never stops for long after that."""
    rng, soft, hard = np.random.default_rng(4), [], []
    hum = lambda v: float(np.clip(v * rng.uniform(.95, 1.05), .05, 1))
    for bar in range(s.total):
        name, k = s.section(bar)
        n = s.form[name][1]
        K = lambda q, v, to=soft, what="kick_soft": to.append((s.at(bar, q) + rng.normal(0, .0022), what, hum(v)))
        if bar in AIR:
            continue
        if name in ("dive", "verse", "verse2"):
            for q in range(4):
                K(q, (.72, .6, .66, .6)[q] + (0 if name == "verse" else .06) + (.2 if name == "dive" and k == 0 and q == 0 else 0))
            K(3.5, .42)
            if k % 2:
                K(1.5, .4)
        elif name in ("lift", "lift2"):
            for q in (0, 1.5, 3) if k % 2 == 0 else (.5, 2, 3):
                K(q, .7 + .05 * k)
            for e in range(4 if k == 3 else 0):
                K(2 + e / 2, .5 + .1 * e, hard, "floor")
        elif name == "floor" and k < 8:
            K(0, .5)
            K(.5, .34)
        elif name == "floor":
            for q in (0, 1.5, 3) if k % 2 == 0 else (.5, 2, 3):
                K(q, .7)
        elif name == "flood" and k >= 4:
            for q in range(4):
                K(q, (.85, .6, .75, .6)[q] - .06 * (k - 4))
            if k == 4:
                K(0, .8, hard, "crash")
        elif name in CH or name == "flood":
            big = name in ("chorus3", "flood")
            for q in range(4):
                K(q, .95 if q != 2 else .8, soft, "kick")
            K(1.5, .7, soft, "kick")
            if name != "chorus" or k % 2:
                K(3.5, .7, soft, "kick")
            K(2, .93, hard, "snare")
            if big and k % 4 == 3:
                for j, v in enumerate((.6, .7, .8, .95)):
                    K(3 + j / 4, v, hard, ("snare", "snare", "tom1", "floor")[j])
            elif k % 4 == 3:
                K(3.5, .55, hard, "snare")
            for e in range(8):
                K(e / 2, (.55, .4, .5, .45)[e % 4] if not big else (.7, .5, .65, .55)[e % 4], hard, "ride" if big else "hat")
            if k in (0, 8):
                K(0, .8 if name == "chorus" else .92, hard, "crash")
            if big and k in (4, 12):
                K(0, .85, hard, "crash2")
    a, b = small_kit.play(soft, SECONDS, seed=5), big_kit.play(hard, SECONDS, seed=6)
    z = lambda d, k: d.get(k, np.zeros((s.N, 2), "f"))[: s.N]
    kick = fx(z(a, "kick"), bell(58, 3, 1.1), bell(330, -5, .8), bell(3200, 4, .8), comp(-16, 3, 8, 70))
    snare = fx(z(b, "snare") + .5 * z(b, "wires") + z(b, "toms"), bell(195, 3, 1.1), bell(520, -4, 1.2), bell(4200, 3, .7), comp(-18, 3, 5, 80))
    top = fx(band(z(b, "over") * .8 + z(b, "hat") + .6 * z(b, "cymbals"), 300, 15000), bell(420, -3), shelf(9000, -1), comp(-24, 2.5, 4, 110))
    return dict(kick=kick, snare=snare, top=top)


def vibes():
    """Light on the ceiling. Only where it is dark."""
    rng, notes = np.random.default_rng(9), []
    for bar in range(s.total):
        name, k = s.section(bar)
        mid = s.chord(bar)[1]
        if name == "floor" and k < 8:
            for j, (q, i) in enumerate(((0, 2), (1.5, 1), (3, 3))):
                notes.append((s.at(bar, q) + rng.normal(0, .005), mid[i] + 12, s.long(bar, q, 3), .42 - .04 * j))
        elif name in ("chorus2", "chorus3", "flood"):
            for q, i in ((.5, 3), (2, 2), (3.5, 1)):
                notes.append((s.at(bar, q) + rng.normal(0, .005), mid[i] + 12, s.long(bar, q, 2), .5))
    return fx(instruments.play("vibraphone", notes, SECONDS, seed=3), bell(350, -2))


PLAYERS = dict(picked=picked, scuffl=scuffl, scuffr=scuffr, answer=answer, bass=bass, drums=drums, vibes=vibes)
