"""GuitarSet takes as strokes: which strings, when, against which beat.

A stroke is one movement of the hand. Notes on different strings that start
close together belong to it. The beat is the click the players heard, so an
offset here is the player against a perfectly even pulse.
"""

from dataclasses import dataclass, field
from pathlib import Path
import json
import zipfile
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "assets/guitarset"
PLAYERS = ("00", "01", "02", "03", "04", "05")
# The annotated onsets sit on a 256-sample frame grid at 44.1 kHz.
FRAME = 256 / 44100
# Longest silence between neighbouring strings of one stroke, seconds.
# The histogram of these gaps empties out by 45 ms (see README).
JOIN = 0.045


@dataclass
class Note:
    string: int
    onset: float
    pitch: float
    duration: float
    level: float = np.nan


@dataclass
class Stroke:
    notes: list
    time: float = 0.0  # centre of the stroke, seconds
    grid: float = 0.0  # planned place, in beats from the start of the take
    offset: float = 0.0  # time against that place, seconds
    down: bool | None = None  # None when the order of the strings is not clear
    grip: tuple = ()  # strings the hand sounded while holding this chord

    @property
    def strings(self):
        return tuple(sorted(n.string for n in self.notes))


@dataclass
class Take:
    name: str
    player: str
    song: str
    style: str
    solo: bool
    bpm: float
    seconds: float
    notes: list
    chords: list
    per: int = 4  # places in a beat: 4 straight, 3 swung
    lag: float = 0.0  # steady distance behind the click, seconds
    strokes: list = field(default_factory=list)


def group(notes):
    out = []
    for n in sorted(notes, key=lambda n: n.onset):
        if out and n.onset - out[-1][-1].onset < JOIN and all(n.string != m.string for m in out[-1]):
            out[-1].append(n)
        else:
            out.append([n])
    return out


def direction(notes):
    if len(notes) < 2:
        return None
    s = np.array([n.string for n in notes], float)
    t = np.array([n.onset for n in notes])
    slope = np.polyfit(s, t, 1)[0]
    # One frame of rounding between the outer strings says nothing.
    if abs(slope) * np.ptp(s) < 1.01 * FRAME:
        return None
    return bool(slope > 0)


def read(z, member):
    name = Path(member).stem
    player, song, kind = name.split("_")
    style, bpm, _ = song.split("-")
    j = json.loads(z.read(member))
    notes = []
    chords = []
    for a in j["annotations"]:
        if a["namespace"] == "note_midi":
            k = int(a["annotation_metadata"]["data_source"])
            notes += [Note(k, d["time"], d["value"], d["duration"]) for d in a["data"]]
        elif a["namespace"] == "chord":
            chords = [(d["time"], d["duration"], d["value"]) for d in a["data"]]
    return Take(
        name, player, song, style.rstrip("123"), kind == "solo", float(bpm), j["file_metadata"]["duration"], sorted(notes, key=lambda n: n.onset), chords
    )


def settle(t, beat, per):
    """The take's steady lag behind the click, and what is left after it."""
    step = beat / per
    lags = np.arange(-0.045, 0.0451, 0.001)
    lags = lags[np.abs(lags) < step / 2]
    left = [np.abs((u := (t - g) / step) - np.round(u)).mean() for g in lags]
    i = int(np.argmin(left))
    return lags[i], left[i]


def place(take, per):
    beat = 60 / take.bpm
    strokes = [Stroke(g) for g in group(take.notes)]
    t = np.array([np.mean([n.onset for n in s.notes]) for s in strokes])
    take.per = per
    take.lag = settle(t, beat, per)[0]
    for s, x in zip(strokes, t):
        s.time = float(x)
        s.down = direction(s.notes)
        s.grid = round((x - take.lag) / beat * per) / per
        s.offset = x - s.grid * beat
    for s in strokes:
        here = next(((a, a + d) for a, d, _ in take.chords if a <= s.grid * beat + 0.02 < a + d), (0, take.seconds))
        a, b = max(here[0], s.time - 2 * beat), min(here[1], s.time + 2 * beat)
        s.grip = tuple(sorted({k for r in strokes if a - 0.05 <= r.time < b - 0.05 for k in r.strings} | set(s.strings)))
    take.strokes = strokes


def load(solo=False):
    with zipfile.ZipFile(DATA / "annotation.zip") as z:
        members = sorted(m for m in z.namelist() if m.endswith("_solo.jams" if solo else "_comp.jams"))
        takes = [read(z, m) for m in members]
    # Straight or swung belongs to the song, so its six takes vote together.
    for song in {t.song for t in takes}:
        same = [t for t in takes if t.song == song]
        miss = {}
        for per in (3, 4):
            left = [settle(np.array([np.mean([n.onset for n in g]) for g in group(t.notes)]), 60 / t.bpm, per)[1] for t in same]
            miss[per] = np.mean(left)
        for t in same:
            place(t, min(miss, key=miss.get))
    return takes
