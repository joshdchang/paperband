"""Resample local playing-session recordings once. Runtime assets use lossless FLAC."""

import sys
from pathlib import Path
import numpy as np
import soundfile as sf
import soxr
from scipy.ndimage import uniform_filter1d
from soundings import SR, ASSETS
from soundings.dsp import band, trim
import json


def read(path, d=None, off=0):
    with sf.SoundFile(path) as snd:
        sr = snd.samplerate
        snd.seek(round(off * sr))
        x = snd.read(-1 if d is None else int(d * sr), dtype="float32")
    return soxr.resample(x, sr, SR) if sr != SR else x


def pack(original, guitars):
    dst = ASSETS / "space"
    for name in ("memory", "calls", "shore"):
        x = read(original / (name + ".wav"))
        assert np.max(abs(x)) < 1
        sf.write(dst / (name + ".flac"), x, SR, "PCM_24")
    sf.write(
        dst / "water.flac",
        trim(band(read(original / "noise/richwise.mp3", 12, 115.1), 295, 7500), 0.8, 1),
        SR,
        "PCM_24",
    )
    notes = {}
    for p, key in [
        (60, "c4"),
        (63, "eb4"),
        (66, "gb4"),
        (69, "a4"),
        (72, "c5"),
        (75, "eb5"),
        (78, "gb5"),
    ]:
        for i in [1, 2]:
            x = read(guitars / f"eg{key}_{i}.wav", 6.12, 0.099)
            f0 = 440 * 2 ** ((p - 69) / 12)
            spec = np.abs(np.fft.rfft(x[:36000] * np.hanning(36000), SR * 8))
            j = round(8 * f0 * 0.95)
            f = (j + spec[j : round(8 * f0 * 1.05)].argmax()) / 8

            def partial(low, high, n):
                a = band(x, low * f, high * f, n)
                env = np.sqrt(
                    np.maximum(1e-13, uniform_filter1d(a.astype("d") ** 2, size=3648))
                )
                return a / (env + env.max() * 0.032)

            wave = (
                0.73 * partial(0.88, 1.15, 5)
                + 0.06 * partial(1.84, 2.24, 4)
                + 0.018 * partial(2.75, 4.5, 3)
            )
            y = trim(np.tanh(wave * 0.46), 0.002, 0.24)
            sf.write(dst / f"swell_{p}_{i}.flac", y, SR, "PCM_24")
            notes[f"{p}_{i}"] = f
    (dst / "tuning.json").write_text(json.dumps(notes, indent=2) + "\n")


if __name__ == "__main__":
    pack(*map(Path, sys.argv[1:]))
