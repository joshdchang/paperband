"""Playable open voicings, a shared musical clock and a readable score format."""

from dataclasses import dataclass
import json
import math
import re
from pathlib import Path
import numpy as np

# Standard tuning, no octave transposition. Relative fret numbers before capo.
SHAPES = {
    "G": "320003",
    "G6": "320000",
    "Gmaj7": "320002",
    "Gadd9": "300203",
    "G/B": "x20033",
    "Gsus4": "330013",
    "G/D": "xx0003",
    "G7": "320001",
    "G/F#": "2x0033",
    "D": "xx0232",
    "Dadd9": "x54230",
    "Dsus2": "xx0230",
    "D/F#": "2x0232",
    "D/A": "x00232",
    "Dmaj7": "xx0222",
    "Dsus4": "xx0233",
    "D7": "xx0212",
    "Dm": "xx0231",
    "Dm7": "xx0211",
    "A": "x02220",
    "Asus2": "x02200",
    "Asus4": "x02230",
    "Aadd9": "x02420",
    "A/C#": "x42220",
    "A7": "x02020",
    "A7sus4": "x02030",
    "Amaj7": "x02120",
    "Am": "x02210",
    "Am7": "x02010",
    "Am9": "x05500",
    "Em": "022000",
    "Em7": "022033",
    "Em9": "020032",
    "E": "022100",
    "E7": "020100",
    "E/G#": "4x2100",
    "Bm": "x24432",
    "Bm7": "x20202",
    "Bm11": "x20230",
    "B7": "x21202",
    "B": "x24442",
    "B/F#": "224442",
    "F#m": "244222",
    "F#m7": "2x2220",
    "F#7": "242322",
    "F": "1x3211",
    "Fmaj7": "xx3210",
    "Fadd9": "xx3213",
    "C": "x32010",
    "C/G": "332010",
    "Cadd9": "x32033",
    "Cmaj7": "x32000",
    "C/E": "032010",
    "Csus2": "x30033",
    "Cmaj9": "x20010",
    "C/B": "x22010",
    "Bb": "x13331",
    "Bbmaj7": "x13231",
    "C#m7": "x46454",
}
TUNING = (40, 45, 50, 55, 59, 64)
NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
FLATS = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"}
PATTERNS = {"flow", "drive", "hush", "rest", "stop", "ring"}
GROOVES = {"none", "bass", "pulse", "pocket", "lift", "break", "end"}
TOUCH = {"pick", "soft", "accent", "slur", "slide", "trail"}


def note(value):
    if isinstance(value, int):
        return value
    m = re.fullmatch(r"([A-G][b#]?)(-?[0-9])", str(value))
    if not m:
        raise ValueError(f"Pitch {value!r} needs an octave, e.g. B4")
    name, octave = m.groups()
    return 12 * (int(octave) + 1) + NAMES.index(FLATS.get(name, name))


def name(p):
    return NAMES[p % 12] + str(p // 12 - 1)


def bounded(label, n, lo, hi):
    if not (lo <= n <= hi):
        raise ValueError(f"{label} should be in {lo}..{hi}, got {n}")
    return n


def shape(chord, capo=0):
    if chord not in SHAPES:
        raise ValueError(f"Unknown shape {chord!r}. Supply six pitches in voicing.")
    return [
        p + capo + int(s) if s != "x" else -1 for p, s in zip(TUNING, SHAPES[chord])
    ]


def chord(data, capo):
    if isinstance(data, str):
        data = {"chord": data}
    b = {
        "section": "verse",
        "groove": "pocket",
        "energy": 0.67,
        "pattern": "flow",
        **data,
    }
    notes = list(b["voicing"]) if "voicing" in b else shape(b["chord"], capo)
    if (
        len(notes) != 6
        or sum(p != -1 for p in notes) < 2
        or any(
            p != -1 and (not isinstance(p, int) or not t + capo <= p <= t + capo + 15)
            for p, t in zip(notes, TUNING)
        )
    ):
        raise ValueError(f"Invalid guitar voicing in {b['chord']}")
    b["voicing"] = notes
    if "root" not in b:
        low = min(p for p in notes if p != -1)
        b["root"] = (low - 28) % 12 + 28
    bounded("root", note(b["root"]), 26, 46)
    b["root"] = note(b["root"])
    if b["pattern"] not in PATTERNS or b["groove"] not in GROOVES:
        raise ValueError(f"Unrecognized pattern or groove on {b['chord']}")
    bounded("energy", b["energy"], 0.0, 1.0)
    return b


def normalize(data):
    song = {
        "title": "Untitled",
        "bpm": 112.0,
        "capo": 0,
        "seed": 1,
        "feel": "folk",
        "intro": "none",
        "lead": "natural",
        "tail": 3.5,
        "bends": [],
        "swells": [],
        "mix": {},
        **data,
    }
    bpm = bounded("bpm", float(song["bpm"]), 66, 178)
    song["bpm"] = bpm
    capo = bounded("capo", int(song["capo"]), 0, 7)
    song["capo"] = capo
    song["seed"] = bounded("seed", int(song["seed"]), 0, 2**31 - 1)
    if song["feel"] not in {"pop", "folk"}:
        raise ValueError("Unknown feel")
    if song["intro"] not in {"none", "harbor"}:
        raise ValueError("Unknown intro")
    bounded("bars", len(song["bars"]), 1, 64)
    song["bars"] = [chord(b, capo) for b in song["bars"]]
    from .direction import check, GESTURES, LIVE

    check(song)
    touches = TOUCH | GESTURES if song.get("director") == "tide" else TOUCH
    if song.get("performance") == "live":
        touches |= LIVE
    notes = []
    span = len(song["bars"]) * 4
    for item in song.get("melody", []):
        if not isinstance(item, dict):
            beat, pitch, length, *more = item
            if len(more) > 2:
                raise ValueError("Too many note fields")
            item = dict(
                beat=beat,
                pitch=pitch,
                length=length,
                **dict(zip(("velocity", "touch"), more)),
            )
        n = {"velocity": 0.68, "touch": "pick", **item}
        bounded("beat", n["beat"], -2, span - 0.001)
        bounded("length", n["length"], 0.07, min(12, span + 3 - n["beat"]))
        bounded("velocity", n["velocity"], 0, 1)
        n["pitch"] = bounded("pitch", note(n["pitch"]), 50, 79)
        if n["touch"] not in touches:
            raise ValueError("Unknown articulation")
        if notes and n["beat"] - notes[-1]["beat"] < 0.08:
            raise ValueError(
                "Lead is monophonic. Sort it by onset and separate consecutive attacks."
            )
        notes.append(n)
    song["melody"] = notes
    bounded("tail", song["tail"], 0.5, 8.0)
    for b in song["bends"]:
        bounded("bend start", b["beat"], -2, span)
        bounded("bend length", b.get("length", 4), 1.0, 10.0)
        bounded("bend volume", b.get("db", -24), -55, -10)
        for k in ("from", "to"):
            bounded("bend pitch", note(b[k]), 58, 82)
    for b in song["swells"]:
        bounded("swell beat", b, 0, span - 1)
    for b, v in song.get("return_calls", []):
        bounded("call start", b, -2, span)
        bounded("call gain", v, -100.0, 6.0)
    bounded("target", song.get("target", -14.1), -36.0, -8.0)
    if "master_gains_db" in song:
        trims = song["master_gains_db"]
        if (
            not isinstance(trims, list)
            or len(trims) != 2
            or any(type(x) not in (int, float) for x in trims)
        ):
            raise ValueError("Master gains need two numeric dB values")
        bounded("pre-compression gain", trims[0], -60, 21)
        bounded("post-compression gain", trims[1], -60, 8)
    bounded("number of bends", len(song["bends"]), 0, 128)
    bounded("number of swells", len(song["swells"]), 0, 128)
    if song["lead"] not in (
        "natural",
        "piano",
        "wood",
        "finger",
        "plain",
        "pick",
        "electric",
    ):
        raise ValueError("Unsupported lead instrument")
    for name, line in song.get("strings", {}).items():
        if name not in ("violins", "cello"):
            raise ValueError("Unknown string section")
        bounded("bow count", len(line), 0, 256)
        lo, hi = (59, 81) if name == "violins" else (42, 68)
        for q, p, d, gain in line:
            bounded("bow start", q, 0, span - 0.1)
            bounded("bow pitch", note(p), lo, hi)
            bounded("bow length", d, 0.17, 5.55 * song["bpm"] / 60)
            bounded("bow gain", gain, -72, -12)
    prev = -40
    for q, level in song.get("levels", []):
        bounded("mix gain", level, -70, 12)
        bounded("mix beat", q, -32, span + 4)
        if q <= prev:
            raise ValueError("Mix changes must be in time order")
        prev = q
    for b in song["bars"]:
        bounded("width", b.get("width", 1.0), 0.01, 2.0)
    clock(song)
    return song


def load(score):
    from .write import complete

    return normalize(complete(json.loads(Path(score).read_text())))


@dataclass(frozen=True)
class Clock:
    bpm: float
    origin: float
    positions: tuple
    residual: tuple

    def __call__(self, q):
        base = self.origin + q * (60.0 / self.bpm)
        return base + float(np.interp(q, self.positions, self.residual))


def clock(song):
    bpm = song["bpm"]
    bar_count = len(song["bars"])
    first = min([0] + [e["beat"] for e in song["melody"] + song["bends"]])
    start = 8.36 if song["intro"] == "harbor" else max(0.11, 0.10 - 60 / bpm * first)
    scale = 0.55 if song["feel"] == "pop" else 1.0
    knots = {0: 0.0, bar_count * 4: 0.047 * scale}
    # Changes of tempo are shared by all voices. Never add per-note random drift.
    for i, b in enumerate(song["bars"]):
        if i:
            if b["pattern"] == "ring":
                knots[4 * i] = 0.028 * scale
            elif b["section"] != song["bars"][i - 1]["section"]:
                knots[4 * i] = (0.008 if b["energy"] > 0.7 else 0.016) * scale
            else:
                knots[4 * i] = 0.006 * scale * math.sin(1.43 * i)
    for beat, ms in song.get("timing_ms", []):
        bounded("tempo anchor", beat, 0, bar_count * 4)
        knots[beat] = bounded("tempo offset", ms, -80, 130) * 0.001
    qs = sorted(knots)
    off = [knots[q] for q in qs]
    if np.any(np.abs(np.diff(off) / np.diff(qs)) > 0.09 * 60 / bpm):
        raise ValueError("Timing anchors change tempo too sharply")
    return Clock(bpm, start, tuple(qs), tuple(off))
