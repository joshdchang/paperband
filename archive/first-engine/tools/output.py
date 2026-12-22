"""Render the Soundings release and level-matched comparison material."""

import json
import soundfile as sf
import numpy as np
import pyloudnorm as pl
from soundings import ROOT, SR
from soundings.dsp import db, trim, limit
from soundings.export import render, audio, compress
from soundings import acoustic, front, score, space, electric

OUT = ROOT / "build" / "Listening"
CACHE = ROOT / "build" / "web"


def matched(y, target=-19.0):
    y = np.array(y, dtype="f", copy=True)
    if y.ndim == 1:
        y = np.column_stack((y, y))
    y *= db(target - pl.Meter(SR).integrated_loudness(y))
    return limit(trim(y, 0.006, 0.066), -1.45)


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    for name in ("breakwater", "side-street", "from-the-steps"):
        s = json.loads((ROOT / "examples" / f"{name}.json").read_text())
        dest = OUT / s["title"]
        result = render(s, dest, stems=(name == "breakwater"))
        print(
            name,
            result["times_s"]["render"],
            result["times_s"]["with_export"],
            flush=True,
        )
    assets = OUT / "Studies"
    assets.mkdir(exist_ok=True)
    song = score.load(ROOT / "examples" / "breakwater.json")
    # Same guitar figure and same level, no shared mix processing.
    study = score.normalize(
        {
            "bars": [
                {"chord": c, "energy": v, "pattern": pattern, "groove": "none"}
                for c, v, pattern in [
                    ("G", 0.72, "flow"),
                    ("D/F#", 0.62, "flow"),
                    ("Em7", 0.64, "flow"),
                    ("Cadd9", 0.69, "flow"),
                    ("D", 0.5, "ring"),
                ]
            ],
            "seed": 102,
            "bpm": 106,
            "tail": 1.48,
        }
    )
    at = score.clock(study)
    n = round((at(20) + study["tail"]) * SR)
    for mode in ("plain", "strings", "natural"):
        y = matched(acoustic.render(study, at, n, mode=mode))
        audio(assets / f"Strum {mode}.wav", y, f"Strum {mode}")
    t = score.clock(song)
    start = round(t(6.51) * SR)
    stop = round(t(29.76) * SR)
    for mode in ("plain", "pick", "finger", "wood"):
        x = front.render(song, t, stop + SR, mode=mode)
        y = matched(trim(x[start:stop], 0.14, 0.27))
        audio(assets / f"Melody {mode}.wav", y, f"Melody {mode}")
    y = matched(trim(electric.render(song, t, stop + SR)[start:stop], 0.14, 0.27))
    audio(assets / "Melody electric.wav", y, "Melody electric")
    # The source test uses a common phrase with no performance processing.
    source = ROOT / "lab" / "front" / "sources.flac"
    if source.exists():
        x, r = sf.read(source, dtype="float32", always_2d=True)
        if x.shape[1] == 1:
            x = np.tile(x, (1, 2))
        assert r == SR
        for label, y in zip(["Electric", "Steel", "Pick", "Finger"], np.split(x, 4)):
            audio(assets / f"Source {label}.wav", matched(y, -20.0), "Source " + label)
    source = ROOT / "lab" / "groove" / "bass_5.wav"
    if source.exists():
        x, r = sf.read(source, dtype="float32", always_2d=True)
        if x.shape[1] == 1:
            x = np.tile(x, (1, 2))
        assert r == SR
        for label, y in zip(
            ["Round", "Yamaha finger", "Yamaha pick", "Black and Blue", "Fashion"],
            np.split(x, 5),
        ):
            audio(assets / f"Bass {label}.wav", matched(y, -20.0), "Bass " + label)
    e = score.normalize(
        {
            "bars": ["G", "D/F#", "G", "D", "D"],
            "bends": [
                {"beat": 0, "from": "B4", "to": "D5", "length": 5.2, "db": -19},
                {"beat": 9, "from": "F#5", "to": "E5", "length": 5.37, "db": -19},
            ],
        }
    )
    y = space.render(e, score.clock(e), int(11.34 * SR))
    audio(assets / "High guitar.wav", matched(y, -18.6), "High guitar")
    for f in assets.glob("*.wav"):
        compress(f, CACHE / f.with_suffix(".mp3").name, 192)
    for f in (OUT / "Breakwater" / "stems").glob("*.flac"):
        compress(f, CACHE / f.with_suffix(".mp3").name, 192)


if __name__ == "__main__":
    prepare()
