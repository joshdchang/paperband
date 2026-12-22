"""A one-phrase recording session. The dry microphone track stays local."""

from pathlib import Path
import base64
import json

import numpy as np
import pedalboard as pb
import soundfile as sf

from tools.tide.answer import felt, sustain_note
from tools.tide.model import (
    SR,
    db,
    zeros,
    level,
    put,
    limit,
    trim,
    fx,
    comp,
    bell,
    shelf,
    band,
    room,
)
from tools.tide.render import audio, tap
from .study import DIR, B, at, phrases

DEST = DIR / "vocals"
DEST.mkdir(exist_ok=True)
positions, pitches, end, weights = phrases[0]
start = positions[0]
syllables = "You move and all the birds go white".split()
duration = (end - start) * B + 0.34


def demo(shift):
    x = zeros(round(SR * duration))
    rng = np.random.default_rng(6102)
    breath = np.random.default_rng(62012)
    notes = []
    for q, nextq, p, v, w in zip(
        positions, positions[1:] + [end], pitches, weights, syllables
    ):
        t = (q - start) * B
        d = 0.48 if w == "move" else B * (nextq - q)
        p += shift
        notes.append([t, t + d, w, p])
        put(x, felt(p, d + 0.097, rng, 0.59 * v), t + 0.003, 20 * np.log10(v))
        if d > 0.345:
            put(
                x,
                sustain_note(p, d + 0.108, breath, -0.11, 0.74),
                t + 0.012,
                20 * np.log10(v) - 9.5,
                -0.09,
            )
        put(
            x,
            felt(p + 12, d * 0.68 + 0.09, rng, 0.49 * v),
            t + 0.009,
            20 * np.log10(v) - 14.7,
            0.11,
        )
    x = band(x, 105, 7400)
    x = fx(
        x * db(-17 - level(x)),
        comp(-19, 2.03, 13, 123),
        bell(330, -2.7),
        shelf(2100, 3),
    )
    x += 0.23 * room(x, 0.9, 1.11, 5260)
    return limit(trim(x, 0.002, 0.14) * db(-16.9 - level(x)), -2), notes


def make():
    data = []
    b, s = sf.read(DIR / "Backing.wav", dtype="float32")
    assert s == SR
    off = at(start)
    length = off + duration + 0.63
    for shift, k in [(-5, "C"), (0, "F")]:
        x, notes = demo(shift)
        track = b[: round(SR * length)].copy()
        if shift:
            track = pb.time_stretch(
                track.T, SR, pitch_shift_in_semitones=shift
            ).T.copy()
        track = trim(track, 0.035, 0.51)
        track = limit(track * db(-21.6 - level(track)), -3)
        print(k, [n[-1] for n in notes], len(x) / SR, len(track) / SR)

        def encode(name, z):
            f = audio(DEST, name + "-" + k, z, 192)
            return base64.b64encode(f.read_bytes()).decode("ascii")

        data.append(
            dict(
                key=k,
                notes=notes,
                guide=encode("Phrase", x),
                backing=encode("Music", track),
            )
        )
        if shift:
            y = zeros(round(SR * 10.8))
            put(y, x, 0.22)
            count = 6.5 - 4 * B
            for i in range(4):
                put(y, tap(), count + i * B, -1)
            audio(DEST, "Sing-after-four", y, 192)
    cfg = dict(parts=data, period=B, off=off, duration=duration)
    (DEST / "data.json").write_text(json.dumps(cfg, separators=(",", ":")))
    return cfg


def build():
    config = make()
    page = Path(__file__).with_name("vocals.html")
    (DEST / "Record.html").write_text(
        page.read_text().replace(
            "__SESSION__", json.dumps(config, separators=(",", ":"))
        )
    )


if __name__ == "__main__":
    build()
