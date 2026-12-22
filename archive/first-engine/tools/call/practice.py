"""Render mono pitch guides at played pitches, plus key variants for rehearsing."""

import subprocess
import numpy as np
import soundfile as sf
from pedalboard import time_stretch
from soundings import score, SR
from soundings.dsp import db
from soundings.engine import loudness, print_mix, limit
from .line import OUT, KEYS, chart
from .record import singer

ROOM = OUT / "room"


def encode(x, file, rate):
    x = np.ascontiguousarray(x, dtype="<f4")
    channels = 1 if x.ndim == 1 else 2
    assert np.max(abs(x)) < 1 and np.isfinite(x).all()
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(SR),
            "-ac",
            str(channels),
            "-i",
            "pipe:0",
            "-map_metadata",
            "-1",
            "-codec:a",
            "libmp3lame",
            "-b:a",
            str(rate) + "k",
            "-y",
            str(file),
        ],
        input=x.tobytes(),
        check=True,
        timeout=80,
    )
    assert sf.info(file).frames == len(x), file


def render():
    ROOM.mkdir(exist_ok=True, parents=True)
    s = chart()
    at = score.clock(s)
    tonal = np.load(OUT / "pitched.npy")
    fixed = np.load(OUT / "fixed.npy")
    n = len(tonal)
    for j in [2, 1, 3, 0]:
        key, shift = KEYS[j]
        if shift:
            shifted = time_stretch(
                np.ascontiguousarray(tonal.T),
                SR,
                1.0,
                pitch_shift_in_semitones=shift,
                high_quality=True,
                preserve_formants=False,
            )
            if abs(n - shifted.shape[-1]) > 0.02 * SR:
                raise ValueError("Key change lost sync")
            bed = fixed.copy()
            w = min(n, shifted.shape[-1])
            bed[:w] += shifted.T[:w]
            bed = print_mix(bed, -14.6)
            del shifted
        else:
            bed, r = sf.read(OUT / "Call-Me-In-Backing.wav", dtype="float32")
            assert r == SR and len(bed) == n
        encode(bed, ROOM / f"band{j}.mp3", 160)
        guide = singer(at, n, shift)
        guide *= db(-17.2 - loudness(guide))
        guide = limit(guide, -1.8, 0.006, 0.063)
        encode(guide.mean(axis=1), ROOM / f"line{j}.mp3", 64)
        print(
            key,
            len(bed),
            round(loudness(bed), 1),
            round(loudness(guide), 1),
            flush=True,
        )


if __name__ == "__main__":
    render()
