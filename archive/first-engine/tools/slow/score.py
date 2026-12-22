"""The rhythm players, string section and singers read this one chart."""

from dataclasses import dataclass
from pathlib import Path
import numpy as np

SR = 48000
DIR = Path(__file__).resolve().parents[2] / "build" / "slow"


@dataclass(frozen=True)
class Note:
    word: str
    phones: str
    q: float
    end: float
    pitch: float
    v: float
    phrase: int


@dataclass(frozen=True)
class Bar:
    name: str
    section: str
    energy: float
    pitches: tuple
    bass: int


X = None
shapes = {
    "Dm": (38, 38, 45, 53, 57, 57, 62),
    "Dm7": (38, 38, 45, 53, 57, 60, 62),
    "Dm9": (38, 38, 45, 53, 55, 60, 64),
    "F6": (29, 41, 45, 50, 57, 60, 62),
    "F/A": (33, X, 45, 53, 57, 60, 62),
    "Bbmaj7": (34, X, 46, 50, 57, 57, 62),
    "Bbadd9": (34, X, 46, 50, 58, 60, 62),
    "Cadd9": (36, X, 48, 52, 55, 60, 62),
    "C/E": (28, 40, 48, 52, 55, 60, 62),
    "Gm": (31, 43, 50, 50, 58, 62, 62),
    "Gm9": (31, 43, 50, 53, 58, 57, 62),
    "A7sus4": (33, X, 45, 52, 55, 57, 62),
    "A7": (33, X, 45, 52, 55, 61, 64),
}
bars = []
tempi = []


def section(name, changes, energies, bpm):
    assert len(changes.split()) == len(energies) == len(bpm)
    for chord, e, t in zip(changes.split(), energies, bpm):
        b, *p = shapes[chord]
        bars.append(Bar(chord, name, e / 100, tuple(p), b))
        tempi.append(t)


section("intro", "Dm9 Bbmaj7", [29, 34], [101, 102])
section(
    "verse1",
    "Dm7 F/A Bbmaj7 Dm Cadd9 Bbmaj7",
    [34, 30, 32, 37, 34, 27],
    [104, 104, 104, 104, 104, 102],
)
section(
    "chorus1",
    "Dm7 Bbmaj7 F6 Cadd9 Dm7 Bbadd9 Gm9 Dm",
    [32, 48, 38, 42, 47, 51, 37, 35],
    [104, 104, 104, 104, 104, 104, 103, 101],
)
section("turn", "Bbmaj7 F/A Cadd9 Dm7", [54, 49, 52, 47], [105, 105, 105, 103])
section(
    "verse2",
    "Dm F/A Bbmaj7 Dm7 Cadd9 Bbadd9 Gm9 A7sus4",
    [45, 39, 47, 42, 52, 55, 54, 21],
    [104, 104, 104, 104, 104, 104, 104, 100],
)
section(
    "chorus2",
    "Dm7 Bbmaj7 F6 Cadd9 Dm7 Bbadd9 Gm9 Dm",
    [61, 87, 74, 78, 82, 85, 77, 62],
    [104, 105, 105, 105, 105, 105, 104, 103],
)
section("turn2", "Bbmaj7 F/A Cadd9 Dm7", [76, 69, 73, 63], [105, 105, 105, 103])
section(
    "bridge",
    "Gm9 Dm7 C/E F6 Gm Bbmaj7 A7sus4 A7",
    [26, 38, 47, 56, 72, 87, 92, 23],
    [101, 102, 104, 104, 105, 105, 104, 96],
)
section(
    "last",
    "Dm Bbmaj7 F6 Cadd9 Dm7 Bbadd9 Gm9 Dm",
    [29, 100, 89, 92, 95, 98, 77, 43],
    [103, 105, 105, 105, 105, 105, 103, 100],
)
section(
    "outro",
    "Bbmaj7 F/A Cadd9 Dm7 Bbmaj7 Dm9",
    [70, 62, 59, 44, 27, 18],
    [104, 104, 103, 101, 98, 91],
)
assert len(bars) == 62

# Tempo changes are performed once, at the barline, by every track together.
acc = np.r_[0.285, 0.285 + np.cumsum(240 / np.array(tempi))]


def at(q):
    if np.isscalar(q):
        i = max(0, min(61, int(q // 4)))
        return float(acc[i] + (q - i * 4) * 60 / tempi[i])
    q = np.asarray(q)
    i = np.clip(np.floor(q / 4).astype(int), 0, 61)
    return acc[i] + (q - 4 * i) * 60 / np.asarray(tempi)[i]


N = round(SR * (at(248) + 3.55))
