"""One clock and two independent fretting hands. Shape changes in sixteenths."""

from pathlib import Path

import numpy as np
import soundfile as sf

from soundings import ROOT, SR
from soundings.dsp import auto, db
from tools.tide.model import level

SONG = "Come On, Thunder"
FILE = "Come-On-Thunder"
BUILD = ROOT / "build/thunder"
RAW = BUILD / "raw"
PART = BUILD / "players"
TRACKS = BUILD / "Tracks"
OUT = Path.home() / "Downloads" / FILE
BPM = 104
Q = 60 / BPM
HEAD = 0.32


def at(i, u=0):
    return HEAD + (4 * i + u) * Q


def ix(i, u=0):
    return round(at(i, u) * SR)


N = ix(76) + round(4.75 * SR)
SECONDS = N / SR


def blank():
    return np.zeros((N, 2), "f")


def ride(x, pairs):
    return auto(x, [(at(i), v) for i, v in pairs])


def match(x, first, end, wanted):
    x *= db(wanted - level(x[ix(first) : ix(end)]))
    return x


def write(folder, name, y):
    assert np.isfinite(y).all() and np.max(abs(y)) > 0.0001
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (name + ".wav")
    draft = folder / (name + ".partial.wav")
    sf.write(draft, y, SR, subtype="FLOAT")
    assert sf.info(draft).frames == len(y)
    draft.replace(path)
    print(name, round(20 * np.log10(y.std()), 1), round(float(np.max(abs(y))), 3), flush=True)


def read(folder, name):
    y, sr = sf.read(folder / (name + ".wav"), dtype="float32", always_2d=True)
    assert sr == SR
    return y


# First hand in drop D, second hand in standard tuning, capo 2. Concert chords.
SHAPE = {
    # chord, main hand, second hand, bass note
    "D": ("D", "000232", "x32010", 38),
    "D2": ("Dsus2", "000230", "x32030", 38),
    "D9": ("Dadd9", "004230", "x32030", 38),
    "Ds": ("Dsus4", "000233", "x33011", 38),
    "D6": ("D6", "000202", "x32210", 38),
    "D7": ("Dmaj7", "000222", "x32000", 38),
    "F": ("D/F#", "400232", "032010", 30),
    "F9": ("Dadd9/F#", "400230", "032030", 30),
    "B": ("Bm7", "x20202", "x02010", 35),
    "B4": ("Bm11", "x20230", "x02030", 35),
    "Bh": ("Bm7", "x24232", "x02013", 35),
    "G": ("G", "5x0003", "133211", 31),
    "G2": ("Gadd9", "5x0203", "1x3213", 31),
    "G7": ("Gmaj7", "5x0002", "1x3210", 31),
    "G9": ("Gmaj9", "5x0202", "1x3010", 31),
    "A": ("A", "x02220", "320003", 33),
    "A4": ("Asus4", "x02230", "320013", 33),
    "A6": ("A6", "x02222", "320000", 33),
    "Ac": ("A/C#", "x42220", "x20003", 37),
    "As": ("Aadd9", "x02420", "320203", 33),
    "E": ("Em7", "222030", "xx0211", 40),
    "E9": ("Em9", "222032", "xx0210", 40),
    "E7": ("E7", "222130", "xx0212", 40),
    "Xs": ("E/G#", "6x2454", "2x0232", 32),
    "X": ("E/G#", "6x6450", "2x0232", 32),
    "Da": ("D/A", "x00232", "332010", 33),
    "A7": ("A7", "x02020", "320001", 33),
    "Fm": ("F#m7", "442222", "020000", 30),
    "C": ("Cmaj7", "x32000", "x13231", 36),
    "Gb": ("G/B", "x20033", "x03211", 35),
    "C9": ("Cadd9", "x32033", "x13311", 36),
    "Ge": ("G6", "5x0000", "1x3231", 31),
    "A9": ("A9sus4", "x00000", "3x0211", 33),
}
# A letter followed by @ changes a finger under the next stroke.
SECTIONS = {
    0: ("Surface", "D9 B G7 A4"),
    4: ("Guitars", "D2 D7 B4 G2"),
    8: ("Verse 1", "D D7 B G7 F A E9 A4"),
    16: ("On break", "G7 F9 X A4"),
    20: ("Chorus 1", "G9 Ac D B E G2 Da A4"),
    28: ("Guitar reply", "D9 G7"),
    30: ("Verse 2", "D D7 B4 G2 F Ac E9 A4"),
    38: ("The map", "G7 F X A4"),
    42: ("Chorus 2", "G9 A B Fm E9 G2 Da A4"),
    50: ("Over the roofs", "G2 A6 B4 D"),
    54: ("One minute", "B A6 G7 F E C9 Gb A4"),
    62: ("Last chorus", "G7 Ac D B E9 G Da A4"),
    70: ("One more", "G7 A6"),
    72: ("Afternoon", "G9 F E9 D9"),
}
CHORDS = []
for b, (_, chart) in SECTIONS.items():
    assert len(CHORDS) == b
    CHORDS += chart.split()
assert len(CHORDS) == 76
TUNE = [(38, 45, 50, 55, 59, 64), (42, 47, 52, 57, 61, 66)]
# Walk one top voice against the bass, retaining the open strings through changes.
MOVES = {
    3: [(10, "A")],
    4: [(4, "D"), (12, "Ds"), (14, "D")],
    5: [(10, "D6")],
    6: [(6, "B"), (12, "B4")],
    7: [(6, "G7"), (12, "Ge")],
    8: [(6, "D2"), (10, "D")],
    9: [(12, "D6")],
    10: [(6, "B4"), (10, "B")],
    11: [(6, "G2"), (12, "G7")],
    12: [(10, "F9")],
    13: [(6, "A4"), (12, "A")],
    14: [(12, "E")],
    15: [(8, "A")],
    16: [(12, "G2")],
    19: [(6, "A")],
    20: [(10, "G2")],
    22: [(6, "D2"), (10, "D")],
    23: [(10, "B4")],
    24: [(6, "E9"), (12, "E")],
    25: [(12, "G7")],
    27: [(8, "A")],
    28: [(6, "D"), (12, "D6")],
    29: [(6, "G2"), (10, "Ge")],
    30: [(6, "D2"), (12, "D")],
    31: [(10, "D6")],
    32: [(10, "B")],
    33: [(6, "G7")],
    34: [(6, "F9"), (12, "F")],
    36: [(10, "E")],
    37: [(8, "A")],
    38: [(8, "G2")],
    39: [(10, "F9")],
    41: [(8, "A")],
    42: [(10, "G2")],
    43: [(6, "A6"), (12, "A")],
    44: [(10, "B4")],
    46: [(6, "E"), (12, "E9")],
    47: [(10, "G7")],
    49: [(8, "A")],
    50: [(6, "G7"), (10, "Ge")],
    51: [(10, "A")],
    52: [(6, "B"), (10, "B4")],
    53: [(6, "Ds"), (10, "D"), (12, "D2")],
    55: [(10, "A")],
    56: [(12, "Ge")],
    57: [(8, "F9")],
    58: [(7, "E9")],
    61: [(6, "A")],
    62: [(10, "G2")],
    64: [(6, "Ds"), (10, "D"), (14, "D2")],
    65: [(8, "B4")],
    66: [(6, "E"), (12, "E9")],
    67: [(6, "G2"), (10, "G7")],
    69: [(6, "A"), (12, "A6")],
    70: [(10, "G2")],
    71: [(8, "A")],
    72: [(10, "G7")],
    73: [(10, "F9")],
    74: [(8, "E")],
    75: [(7, "D")],
}


def grip(i, h=0):
    return [(u, SHAPE[k][1 + h]) for u, k in [(0, CHORDS[i]), *MOVES.get(i, [])]]


def frets(s, h=0):
    return tuple(p + int(f) if f != "x" else None for p, f in zip(TUNE[h], s, strict=True))
