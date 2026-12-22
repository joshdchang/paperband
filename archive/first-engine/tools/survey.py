"""Small independent reference check. Reads short local clips. Stores only measurements."""

import argparse
from pathlib import Path
import json
import numpy as np
import soundfile as sf
import pyloudnorm as pl
from scipy import signal


def measure(fn, start, end):
    with sf.SoundFile(fn) as f:
        rate = f.samplerate
        f.seek(round(start * rate))
        x = f.read(round((end - start) * rate), dtype="float64", always_2d=True)
    lufs = pl.Meter(rate).integrated_loudness(x)
    m = x.mean(axis=1)
    width = 20 * np.log10((x[:, 1] - x[:, 0]).std() / (2 * m.std()) + 1e-10)
    hz, p = signal.welch(x, fs=rate, axis=0, nperseg=4096)

    def power(f1, f2):
        return (
            10
            * np.log10(
                p[(hz >= f1) & (hz < f2)].mean(axis=1).sum() * (hz[1] - hz[0]) + 1e-12
            )
            - lufs
        )

    b = rate // 10
    env = 10 * np.log10(
        np.maximum(1e-12, np.mean(x[: len(x) // b * b].reshape(-1, 2 * b) ** 2, axis=1))
    )
    swing = np.percentile(env, 90) - np.percentile(env, 10)
    crest = 20 * np.log10(np.abs(x).max() / np.sqrt(np.mean(x**2)))
    return {
        k: round(float(v), 2)
        for k, v in zip(
            (
                "LUFS",
                "width",
                "crest",
                "level_range",
                "20_100",
                "100_300",
                "300_1500",
                "1500_5000",
                "5000_15000",
            ),
            [
                lufs,
                width,
                crest,
                swing,
                power(20, 100),
                power(100, 300),
                power(300, 1500),
                power(1500, 5000),
                power(5000, 15000),
            ],
        )
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("audio", type=Path)
    p.add_argument("start", type=float)
    p.add_argument("end", type=float)
    args = p.parse_args()
    print(json.dumps(measure(args.audio, args.start, args.end), indent=2))
