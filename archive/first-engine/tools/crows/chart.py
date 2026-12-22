from pathlib import Path

import numpy as np

from soundings import ROOT, SR
from tools.halflight.desk import Reel

TITLE = "What Did You Tell the Crows?"
OUT = Path.home() / "Downloads" / "What-Did-You-Tell-the-Crows"
DIR = ROOT / "build" / "crows"
BPM = 152
Q = 60 / BPM
HEAD = 0.116
# 4 beats per bar. The gaps in the hand and the negative pickups in the
# melody are as important as the notes. No tempo changes or tape intro.
SECTIONS = {
    0: ("Wire", "F F B C"),
    4: ("Six fifteen", "F E D C F E D C"),
    12: ("Sideways", "B B F E D L C C"),
    20: ("What did you tell", "D C F A D C F A"),
    28: ("They know", "B E A K B C F F"),
    36: ("Black sun", "F E D C F E D C"),
    44: ("Two notes", "B B F E D L C C"),
    52: ("What did you tell", "D C F A D C F A"),
    60: ("They know", "B E A K B C F F"),
    68: ("Mouth shut", "D M A K B G C C"),
    76: ("The whole lot", "D C F A D C F A"),
    84: ("Last call", "B E A K B C F F"),
}
CH = []
for i, (_, bars) in SECTIONS.items():
    assert len(CH) == i
    CH += bars.split()
s = Reel("crows", len(CH) * 4, BPM, HEAD, 1.43, 614)
s.dir = DIR


def at(i, u=0):
    return s.at(4 * i + u)


def ride(y, points):
    return s.ride(y, [(4 * i, v) for i, v in points])


def cut(x, a, b):
    return s.cut(x, 4 * a, 4 * b)


def frame(i, u=0):
    return round(at(i, u) * SR)


# capo 2, capo 4. Muted sixth string on the two C sharp chords.
SH = {
    "F": ("F#m7", 30, "022030", "xx0231"),
    "f": ("F#m", 30, "022000", "xx0231"),
    "h": ("F#m9", 30, "024030", "xx0210"),
    "E": ("E6", 40, "xx0202", "x32010"),
    "e": ("E", 40, "xx0232", "x32013"),
    "D": ("Dmaj7", 38, "x32000", "x13231"),
    "d": ("D6/9", 38, "x32230", "x10011"),
    "C": ("C#7", 37, "x21202", "x02020"),
    "c": ("C#7b9", 37, "x21212", "x02320"),
    "S": ("C#sus4", 37, "x24400", "x02230"),
    "B": ("Bm7", 35, "x02010", "355333"),
    "b": ("Bm9", 35, "x02410", "353335"),
    "A": ("A", 33, "320003", "133211"),
    "a": ("A6", 33, "320000", "xx0211"),
    "L": ("D#dim7", 39, "x4535x", "x2313x"),
    "M": ("Dm6", 38, "x31213", "x13023"),
    "K": ("F#7/A#", 34, "4x2430", "2x0212"),
    "G": ("G#7", 32, "242322", "020100"),
    "r": ("B7", 35, "x02020", "320001"),
}
MOVES = {
    0: [(10, "f")],
    1: [(6, "h")],
    3: [(7, "c")],
    5: [(10, "e")],
    7: [(5, "c")],
    8: [(8, "h")],
    10: [(6, "d")],
    12: [(10, "b")],
    15: [(6, "e")],
    18: [(7, "C")],
    19: [(4, "c")],
    23: [(8, "a")],
    25: [(10, "c")],
    29: [(4, "e")],
    32: [(8, "b")],
    33: [(8, "c")],
    34: [(8, "h")],
    35: [(4, "f")],
    37: [(6, "e")],
    40: [(8, "h")],
    42: [(6, "d")],
    43: [(6, "c")],
    44: [(10, "b")],
    47: [(6, "e")],
    50: [(8, "C")],
    51: [(4, "c")],
    55: [(9, "a")],
    57: [(8, "c")],
    61: [(6, "e")],
    64: [(9, "b")],
    65: [(8, "c")],
    66: [(6, "h")],
    67: [(5, "f")],
    70: [(9, "a")],
    74: [(7, "C")],
    75: [(4, "c")],
    79: [(9, "a")],
    81: [(10, "c")],
    85: [(5, "e")],
    88: [(8, "b")],
    89: [(8, "c")],
    90: [(6, "h")],
    91: [(6, "f")],
}
for b in [18, 50, 74]:
    CH[b] = "S"
CUTS = [
    (3.52, 3.755),
    (7.42, 7.925),
    (11.39, 11.94),
    (15.62, 15.924),
    (19.385, 19.885),
    (23.51, 23.863),
    (27.295, 27.97),
    (31.69, 31.904),
    (35.38, 35.94),
    (39.56, 39.82),
    (43.54, 43.914),
    (47.59, 47.917),
    (51.34, 51.963),
    (55.518, 55.87),
    (59.27, 59.953),
    (63.68, 63.916),
    (67.33, 67.953),
    (71.83, 71.986),
    (75.375, 76.466),
    (79.53, 79.842),
    (83.27, 83.937),
    (87.709, 87.925),
    (91.437, 92.76),
]


def gate(y, amount=-55, edges=CUTS, release=0.028):
    for a, b in edges:
        i, j = frame(a), min(len(y), frame(b))
        r = round(release * SR)
        fade = 10 ** (amount / 20)
        y[i - r : i] *= (fade + (1 - fade) * np.cos(np.linspace(0, np.pi / 2, r)) ** 2)[:, None]
        y[i:j] *= fade
        if j < len(y):
            n = min(len(y) - j, round(0.014 * SR))
            y[j : j + n] *= (fade + (1 - fade) * np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]
    return y
