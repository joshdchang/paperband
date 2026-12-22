"""One hook in four six-second passes. Each passage gets the same loudness target."""

from copy import deepcopy
import numpy as np
import soundfile as sf
from tools.tide.model import SR, at, zeros, put, db, level, trim, limit
from tools.tide.render import audio
from . import DEST
from .lyric import phrase
from .score import cues, vocals


def solo(regular):
    lines = deepcopy(vocals()[2]["lines"][:3])
    notes = [n for line in lines for n in line["notes"]]
    first = notes[0][0]
    if regular:
        interval = (notes[-1][0] + notes[-1][2] - first) / len(notes)
        for i, note in enumerate(notes):
            note[0] = first + i * interval
            note[2] = interval * 0.91
    x = zeros(6 * SR)
    for j, line in enumerate(lines):
        start = 0.15 + at(line["notes"][0][0]) - at(first)
        put(x, phrase(line, np.random.default_rng(700 + j)), start)
    return x


def band(i):
    start = round((cues()[i]["notes"][0][0] - 0.15) * SR)
    x = zeros(6 * SR)
    frames = round(5.78 * SR)
    x[:frames] = trim(
        sf.read(DEST / "Full-melody.wav", start=start, frames=frames, dtype="float32")[
            0
        ],
        0.095,
        0.27,
    )
    return x


def build():
    parts = [solo(True), solo(False), band(7), band(38)]
    matched = [limit(x * db(-17.25 - level(x)), -1.95) for x in parts]
    print("Pass levels", [round(level(p), 2) for p in matched])
    audio(DEST, "One-Hook-Four-Ways", np.concatenate(matched), 256)


if __name__ == "__main__":
    build()
