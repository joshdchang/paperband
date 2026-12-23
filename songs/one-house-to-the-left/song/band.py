"""Who plays. Drums, bass and the held guitars are on the page. The two tapped guitars are not: they ring plain hunt on six, twice as fast as the bells, and this file says which note each
place has under each chord. Three of the six belong to each guitar, the way a handbell ringer holds two bells: the left has 1, 3 and 6, the right has 2, 4 and 5. ME is on the left and YOU is on the right."""
import numpy as np

from soundings.players import clean, ensemble as p
from soundings.sound import silence
from .method import ME, YOU, hunt
from .score import SCORE as s, SHEET as page

HUNT = hunt()[1:]
BELLS = {1: 69, 2: 67, 3: 65, 4: 64, 5: 62, 6: 60}  # A G F E D C: what hangs in the tower
#        1   2   3   4   5   6      the same six ropes, tied to other notes
NOTES = {"F": (81, 79, 76, 72, 69, 65), "F/A": (81, 77, 76, 72, 69, 65), "Bb": (81, 77, 74, 72, 69, 65), "Dm": (81, 77, 76, 74, 69, 65), "C": (79, 76, 74, 72, 67, 64), "Gm": (81, 77, 74, 70, 67, 65)}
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
    """[(seconds, bell, midi, how hard, first of its row?)] for the whole song."""
    out = []
    for section, hard in dict(rounds=.95, v1=.6, c1=.8, v2=.62, c2=.85, cross=.8, days=.66, c3=.95).items():
        for j, bar in enumerate(lines(section)):
            for r in range(4):
                row = HUNT[(4 * j + r) % 12]
                if section == "rounds":
                    if j == 0:
                        continue
                    row = tuple(range(1, 7))
                for i, k in enumerate(row):
                    beat = (i + 6 * r + r // 2) * .5
                    b, q = where(bar, beat)
                    if section == "days" and j == 0 and beat < 6.5:
                        continue
                    if section == "cross" and b - s.S("cross") >= 15 and b - s.S("cross") == 17:
                        continue
                    if section == "v2" and b - s.S("v2") == 8:
                        continue
                    if section == "c3" and j == 0:
                        continue
                    if section == "cross" and j >= 3:
                        v = .55  # somebody else is talking
                    else:
                        v = 1
                    out.append((s.at(b, q), k, NOTES[s.bars[b]][k - 1], v * hard * (1.12 if i == 0 else .9 if i % 2 else 1), i == 0))
    return out


def player(mine, seed):
    """Both hands on the neck. The hand hurries a little through a row and waits in the gap; a finger that has just been down comes off as a pull and not a second tap."""
    rng, out, late = np.random.default_rng(seed), [], 0.
    sung = [(t, d) for _, r in page.tune for t, _, d, *_ in r]
    for t, k, m, v, _ in weave():
        if k not in mine:
            continue
        late = .7 * late + rng.normal(0, .0035)
        under = any(a - .05 < t < a + d for a, d in sung)
        out.append((t + late, m, 1.5, float(np.clip(v * ((.62 if s.section(s.where(t)[0])[0][0] == "c" else .8) if under else 1.08) * rng.uniform(.82, 1.12), .2, 1.1)), STRING[k], "tap" if rng.random() < .6 else "pull"))
    return out


def bedroom():
    """One clean guitar, picked, in a small room: it says back what the tower said, the same six notes. At the heart it and the other one have a note each."""
    b, out = s.S("rounds"), []
    for i in range(6):
        out.append((*where(b, 6 + i), BELLS[i + 1], 3.2, .8 - .03 * i))
    for i, k in enumerate((1, 2, 3, 0, 5, 6)):  # and at the very end, with a house missing from the row: the one between them
        if k:
            out.append((*where(s.S("last"), 6 + i), BELLS[k], 4.5 if k == 6 else 3., .62 - .04 * i))
    return [(s.at(a, q), m, d, v, {69: 5, 67: 5, 65: 4, 64: 4, 62: 3, 60: 3}[m] if m not in (67, 64, 60) else {67: 4, 64: 3, 60: 2}[m], "pick") for a, q, m, d, v in out]


def dodge():
    """The two of them, one string each, for as long as they are next door: rows 46 to 49."""
    from .method import ROWS
    left, right = [], []
    for row in (47, 48, 49):
        line, half = (row - 1) // 2 - 22, (row - 1) % 2
        for i, k in enumerate(ROWS[row]):
            if k in (ME, YOU):
                b, q = where(s.S("dodge") + 3 * line, i + 6 * half)
                (left if k == ME else right).append((s.at(b, q), {ME: 77, YOU: 74}[k], 2.4, .7, 4, "pick"))
    return left, right


def left():
    return p.side(clean.tapped(s.N, player(LEFT, 11) + bedroom() + dodge()[0], 11, "left"), -.62)


def right():
    return p.side(clean.tapped(s.N, player((2, 4, 5), 12) + dodge()[1], 12, "right", pickup="bridge", blend=.45), .62)


# What the band has to say once the two of them have gone by each other: one tune, on one guitar, in octaves. (beat of the line, note, beats)
AFTER = (((0, 77, 1.5), (1.5, 76, .5), (2, 74, 1.5), (3.5, 72, 1.5), (5, 74, 1), (6, 77, 2), (8, 81, 1.5), (9.5, 79, .5), (10, 77, 2)),
         ((0, 81, 1.5), (1.5, 79, .5), (2, 77, 1.5), (3.5, 74, 1.5), (5, 76, 1), (6, 77, 1), (7, 79, 1), (8, 76, 2), (10, 72, 2)),
         ((0, 74, 1.5), (1.5, 77, 1.5), (3, 81, 1), (4, 84, 2), (6, 81, 1), (7, 77, 1), (8, 79, 4.5)))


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


RING = {"F": [41, 48, 53, 57, 60, 67], "F/A": [45, 53, 57, 60, 65, 67], "Bb": [46, 53, 58, 62, 65, 69], "Dm": [50, 57, 62, 65, 69, 76], "C": [48, 55, 60, 62, 67, 72], "Gm": [43, 50, 58, 62, 65, 69]}


def ring():
    return p.ring(s, RING, page.ring("ring"), drive=8, cab="chime", push=2, bite=.35)


def bass():
    return p.bass(s, page.bass("bass"), player="pick", kick=p.feet(s, page.drums()), sub=.35)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.55, ghosts=.6)


PLAYERS = dict(left=left, right=right, tune=tune, ring=ring, bass=bass, drums=drums)
