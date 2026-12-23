"""Who plays. Drums, bass and the held guitars are on the page. The two tapped guitars are not: they ring plain hunt on six, twice as fast as the bells, and this file says which note each
place has under each chord. Three of the six belong to each guitar, the way a handbell ringer holds two bells: the left has 1, 3 and 6, the right has 2, 4 and 5. ME is on the left and YOU is on the right."""
import numpy as np

from soundings.players import clean, ensemble as p
from soundings.sound import silence
from .method import ME, ROUNDS, YOU, hunt
from .score import SCORE as s, SHEET as page

HUNT = hunt()[1:]
BELLS = {1: 64, 2: 62, 3: 60, 4: 59, 5: 57, 6: 55}  # E D C B A G: what hangs in the tower
#        1   2   3   4   5   6      the same six ropes, tied to other notes
NOTES = {"C": (76, 74, 71, 67, 64, 60), "C/E": (76, 72, 71, 67, 64, 60), "F": (76, 72, 69, 67, 64, 60), "Am": (76, 72, 71, 69, 64, 60), "G": (74, 71, 69, 67, 62, 59)}
# A bell says a second note under its own: a minor third over it. Those are the notes the right-hand guitar has until the first chorus, E flat and B flat against a band in C, and then it comes home.
SOUR = {"C": (72, 67, 63), "C/E": (74, 70, 67), "F": (75, 70, 67), "Am": (75, 72, 67)}  # places 2, 4, 5
LEFT = (1, 3, 6)
STRING = {1: 5, 3: 4, 6: 3, 2: 5, 4: 4, 5: 3}


def lines(section):
    first, n = s.form[section]
    return [first + k for k in range(0, n, 3)]


def where(bar, beat):
    """A beat counted from the start of a line, as the bar it falls in and the beat there."""
    for m in (4, 4, 5):
        if beat < m - 1e-6:
            return bar, beat
        bar, beat = bar + 1, beat - m
    return bar, beat


def weave():
    """[(seconds, bell, midi, how hard, which of its row)] for the whole song: everything the pattern asks for. player() decides what a hand would leave out."""
    out = []
    for section, hard in dict(rounds=.6, v1=.62, c1=.85, v2=.64, c2=.9, cross=.8, days=.66, c3=1.).items():
        for j, bar in enumerate(lines(section)):
            if (section, j) in (("rounds", 0), ("c3", 0), ("cross", 5)):  # somebody else is talking
                continue
            for r in range(4):
                row = ROUNDS if section == "rounds" else HUNT[(4 * j + r) % 12]
                for i, k in enumerate(row):
                    beat = (i + 6 * r + r // 2) * .5
                    b, q = where(bar, beat)
                    if section == "days" and j == 0 and beat < 6.5 or section == "v2" and b - s.S("v2") == 8 or section == "cross" and 0 < j < 5 and i % 3:
                        continue
                    note = NOTES[s.bars[b]][k - 1]
                    if section == "v1" and k in (2, 4, 5) and s.bars[b] in SOUR:
                        note = SOUR[s.bars[b]][(2, 4, 5).index(k)]
                    if section == "rounds" and (k not in LEFT or r > 1):  # the one who is home, while the bells ring again
                        continue
                    out.append((s.at(b, q), k, note, hard * (1.12 if i == 0 else .9 if i % 2 else 1), i))
    for k in ("unpack", "still"):  # everybody at once, and then the six of them in order: the only bars in the song where the two guitars and the tower agree where one is
        for b in (s.S(k), s.S(k, 1)):
            have = NOTES[s.bars[b]]
            out += [(s.at(b, 0) + .012 * (6 - n), n, have[n - 1], 1.1, 0) for n in ROUNDS] + [(s.at(b, 1 + .5 * i), n, have[n - 1], .85, 0) for i, n in enumerate(ROUNDS)]
    return sorted(out)


def player(mine, seed):
    """Both hands on the neck, and somebody listening to her: they stop before she starts, touch only the first of a row while she talks, move while she holds a word, and answer when she has finished.
    The hand hurries a little through a row and waits in the gap; a finger that has just been down comes off as a pull and not a second tap."""
    rng, out, late = np.random.default_rng(seed), [], 0.
    sung = [(r[0][0], r[-1][0] + r[-1][2], r) for _, r in page.tune]
    for t, k, m, v, i in weave():
        if k not in mine:
            continue
        where_ = s.section(s.where(t + .01)[0])[0]
        late = .7 * late + rng.normal(0, .0035)
        how = "tap" if rng.random() < .6 else "pull"
        if where_ in ("unpack", "still"):
            how = "pick"
        elif where_ != "rounds":
            if any(a - .4 < t < a - .02 for a, _, _ in sung):  # a breath before she speaks
                continue
            line = next((r for a, z, r in sung if a - .02 <= t < z), None)
            if line:
                note = next((n for n in line if n[0] - .02 <= t < n[0] + n[2]), None)
                held = note and note[2] > .3 and t > note[0] + .16
                if i not in (0, 3) and not held:
                    continue
                v *= .72
            elif any(z <= t < z + 1.7 for _, z, _ in sung):
                v *= 1.15
            elif i % 2 and rng.random() < .3:
                continue
        out.append((t + late, m, 1.5, float(np.clip(v * rng.uniform(.82, 1.12), .2, 1.1)), STRING[k], how))
    return out


def bedroom():
    """One clean guitar, picked, in a small room: it says back what the tower said, the same six notes. At the heart it and the other one have a note each."""
    b, out = s.S("rounds"), []
    for i in range(6):
        out.append((*where(b, 6 + i), BELLS[i + 1], 3.2, .8 - .03 * i))
    for i, k in enumerate((1, 2, 3, 0, 5, 6)):  # and at the very end, with a house missing from the row: the one between them
        if k:
            out.append((*where(s.S("last"), 6 + i), BELLS[k], 4.5 if k == 6 else 3., .62 - .04 * i))
    return [(s.at(a, q), m, d, v, {64: 5, 62: 4, 60: 4, 59: 3, 57: 3, 55: 2}[m], "pick") for a, q, m, d, v in out]


def elsewhere():
    """The other guitar, who says the same six back and gets the bells' other notes: a minor third over each."""
    return [(s.at(*where(s.S("rounds", 3), 6 + i)), BELLS[i + 1] + 3, 3.2, .74 - .03 * i, (5, 4, 4, 3, 3, 2)[i], "pick") for i in range(6)]


def dodge():
    """The two of them, one string each, for as long as they are next door: rows 46 to 49."""
    from .method import ROWS
    left, right = [], []
    for row, start, half in ((47, s.S("dodge", 3), 0), (48, s.S("dodge", 3), 1), (49, s.S("part"), 0)):
        for i, k in enumerate(ROWS[row]):
            if k in (ME, YOU):
                b, q = where(start, i + 6 * half)
                (left if k == ME else right).append((s.at(b, q), {ME: 72, YOU: 69}[k], 2.4, .7, 4, "pick"))
    return left, right


def left():
    return p.side(clean.tapped(s.N, player(LEFT, 11) + bedroom() + dodge()[0], 11, "left"), -.62)


def right():
    return p.side(clean.tapped(s.N, player((2, 4, 5), 12) + elsewhere() + dodge()[1], 12, "right", pickup="bridge", blend=.45), .62)


# What the band has to say once the two of them have gone by each other: one tune, on one guitar, in octaves. (beat of the line, note, beats)
AFTER = (((0, 72, 1.5), (1.5, 71, .5), (2, 69, 1.5), (3.5, 67, 1.5), (5, 69, 1), (6, 72, 2), (8, 76, 1.5), (9.5, 74, .5), (10, 72, 2)),
         ((0, 76, 1.5), (1.5, 74, .5), (2, 72, 1.5), (3.5, 69, 1.5), (5, 71, 1), (6, 72, 1), (7, 74, 1), (8, 71, 2), (10, 67, 2)),
         ((0, 69, 1.5), (1.5, 72, 1.5), (3, 76, 1), (4, 79, 2), (6, 76, 1), (7, 72, 1), (8, 74, 4.5)))


AFTER += (((4, 76, 1.5), (5.5, 74, .5), (6, 72, 2), (8, 76, 1), (9, 77, 1), (10, 79, 2.5)),)
STEPS = (0, 2, 4, 5, 7, 9, 11)


def under(m):
    """A third below, in the key."""
    k = STEPS.index(m % 12) - 2
    return 12 * (m // 12 + k // 7) + STEPS[k % 7]


def tune():
    """Shoved hard, two strings at once with a dead one in between, the pick going through all three. The second time through somebody joins in a third under it, from the other side."""
    rng, notes, second = np.random.default_rng(21), [], []
    for j, (line, bar) in enumerate(zip(AFTER, lines("cross")[1:])):
        for q, m, d in line:
            b, at = where(bar, q)
            t, long = s.at(b, at) + rng.normal(0, .006), d * 60 / 172
            v = float(rng.uniform(.85, 1.05))
            notes += [(t, m - 12, long, v, 3, "pick"), (t + .006, m, long, v * .9, 5, "pick")]
            if j:
                second.append((t + rng.normal(.008, .008), under(m), long, v * .9, 4, "pick"))
    return p.side(clean.tapped(s.N, notes, 21, "tune", drive=7), .2) + .7 * p.side(clean.tapped(s.N, second, 22, "tune", pickup="neck", drive=7), -.45)


RING = {1: 5, 3: 4, 6: 3, 2: 5, 4: 4, 5: 3}


def lines(section):
    first, n = s.form[section]
    return [first + k for k in range(0, n, 3)]


def where(bar, beat):
    """A beat counted from the start of a line, as the bar it falls in and the beat there."""
    for m in (4, 4, 5):
        if beat < m - 1e-6:
            return bar, beat
        bar, beat = bar + 1, beat - m
    return bar, beat


def weave():
    """[(seconds, bell, midi, how hard, which of its row)] for the whole song: everything the pattern asks for. player() decides what a hand would leave out."""
    out = []
    for section, hard in dict(rounds=.6, v1=.62, c1=.85, v2=.64, c2=.9, cross=.8, days=.66, c3=1.).items():
        for j, bar in enumerate(lines(section)):
            if (section, j) in (("rounds", 0), ("c3", 0), ("cross", 5)):  # somebody else is talking
                continue
            for r in range(4):
                row = ROUNDS if section == "rounds" else HUNT[(4 * j + r) % 12]
                for i, k in enumerate(row):
                    beat = (i + 6 * r + r // 2) * .5
                    b, q = where(bar, beat)
                    if section == "days" and j == 0 and beat < 6.5 or section == "v2" and b - s.S("v2") == 8 or section == "cross" and 0 < j < 5 and i % 3:
                        continue
                    note = NOTES[s.bars[b]][k - 1]
                    if section == "v1" and k in (2, 4, 5) and s.bars[b] in SOUR:
                        note = SOUR[s.bars[b]][(2, 4, 5).index(k)]
                    if section == "rounds" and (k not in LEFT or r > 1):  # the one who is home, while the bells ring again
                        continue
                    out.append((s.at(b, q), k, note, hard * (1.12 if i == 0 else .9 if i % 2 else 1), i))
    for k in ("unpack", "still"):  # everybody at once, and then the six of them in order: the only bars in the song where the two guitars and the tower agree where one is
        for b in (s.S(k), s.S(k, 1)):
            have = NOTES[s.bars[b]]
            out += [(s.at(b, 0) + .012 * (6 - n), n, have[n - 1], 1.1, 0) for n in ROUNDS] + [(s.at(b, 1 + .5 * i), n, have[n - 1], .85, 0) for i, n in enumerate(ROUNDS)]
    return sorted(out)


def player(mine, seed):
    """Both hands on the neck, and somebody listening to her: they stop before she starts, touch only the first of a row while she talks, move while she holds a word, and answer when she has finished.
    The hand hurries a little through a row and waits in the gap; a finger that has just been down comes off as a pull and not a second tap."""
    rng, out, late = np.random.default_rng(seed), [], 0.
    sung = [(r[0][0], r[-1][0] + r[-1][2], r) for _, r in page.tune]
    for t, k, m, v, i in weave():
        if k not in mine:
            continue
        where_ = s.section(s.where(t + .01)[0])[0]
        late = .7 * late + rng.normal(0, .0035)
        how = "tap" if rng.random() < .6 else "pull"
        if where_ in ("unpack", "still"):
            how = "pick"
        elif where_ != "rounds":
            if any(a - .4 < t < a - .02 for a, _, _ in sung):  # a breath before she speaks
                continue
            line = next((r for a, z, r in sung if a - .02 <= t < z), None)
            if line:
                note = next((n for n in line if n[0] - .02 <= t < n[0] + n[2]), None)
                held = note and note[2] > .3 and t > note[0] + .16
                if i not in (0, 3) and not held:
                    continue
                v *= .72
            elif any(z <= t < z + 1.7 for _, z, _ in sung):
                v *= 1.15
            elif i % 2 and rng.random() < .3:
                continue
        out.append((t + late, m, 1.5, float(np.clip(v * rng.uniform(.82, 1.12), .2, 1.1)), STRING[k], how))
    return out


def bedroom():
    """One clean guitar, picked, in a small room: it says back what the tower said, the same six notes. At the heart it and the other one have a note each."""
    b, out = s.S("rounds"), []
    for i in range(6):
        out.append((*where(b, 6 + i), BELLS[i + 1], 3.2, .8 - .03 * i))
    for i, k in enumerate((1, 2, 3, 0, 5, 6)):  # and at the very end, with a house missing from the row: the one between them
        if k:
            out.append((*where(s.S("last"), 6 + i), BELLS[k], 4.5 if k == 6 else 3., .62 - .04 * i))
    return [(s.at(a, q), m, d, v, {64: 5, 62: 4, 60: 4, 59: 3, 57: 3, 55: 2}[m], "pick") for a, q, m, d, v in out]


def dodge():
    """The two of them, one string each, for as long as they are next door: rows 46 to 49."""
    from .method import ROWS
    left, right = [], []
    for row, start, half in ((47, s.S("dodge", 3), 0), (48, s.S("dodge", 3), 1), (49, s.S("part"), 0)):
        for i, k in enumerate(ROWS[row]):
            if k in (ME, YOU):
                b, q = where(start, i + 6 * half)
                (left if k == ME else right).append((s.at(b, q), {ME: 72, YOU: 69}[k], 2.4, .7, 4, "pick"))
    return left, right


def left():
    return p.side(clean.tapped(s.N, player(LEFT, 11) + bedroom() + dodge()[0], 11, "left"), -.62)


def right():
    return p.side(clean.tapped(s.N, player((2, 4, 5), 12) + elsewhere() + dodge()[1], 12, "right", pickup="bridge", blend=.45), .62)


# What the band has to say once the two of them have gone by each other: one tune, on one guitar, in octaves. (beat of the line, note, beats)
AFTER = (((0, 72, 1.5), (1.5, 71, .5), (2, 69, 1.5), (3.5, 67, 1.5), (5, 69, 1), (6, 72, 2), (8, 76, 1.5), (9.5, 74, .5), (10, 72, 2)),
         ((0, 76, 1.5), (1.5, 74, .5), (2, 72, 1.5), (3.5, 69, 1.5), (5, 71, 1), (6, 72, 1), (7, 74, 1), (8, 71, 2), (10, 67, 2)),
         ((0, 69, 1.5), (1.5, 72, 1.5), (3, 76, 1), (4, 79, 2), (6, 76, 1), (7, 72, 1), (8, 74, 4.5)))


def tune():
    """Shoved hard, two strings at once with a dead one in between, the pick going through all three."""
    rng, notes = np.random.default_rng(21), []
    for line, bar in zip(AFTER, lines("cross")[3:]):
        for q, m, d in line:
            b, at = where(bar, q)
            t, long = s.at(b, at) + rng.normal(0, .006), d * 60 / 172
            v = float(rng.uniform(.85, 1.05))
            notes += [(t, m - 12, long, v, 3, "pick"), (t + .006, m, long, v * .9, 5, "pick")]
    return p.side(clean.tapped(s.N, notes, 21, "tune", drive=7), .12)


RING = {"C": [48, 55, 60, 64, 67, 72], "C/E": [40, 48, 55, 60, 64, 67], "F": [41, 48, 53, 57, 60, 67], "Am": [45, 52, 57, 60, 64, 71], "G": [43, 50, 55, 57, 62, 67]}


def ring():
    return p.ring(s, RING, page.ring("ring"), drive=8, cab="chime", push=2, bite=.35)


def bass():
    return p.bass(s, page.bass("bass"), player="pick", kick=p.feet(s, page.drums()), sub=.35)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.55, ghosts=.6)


PLAYERS = dict(left=left, right=right, tune=tune, ring=ring, bass=bass, drums=drums)
