"""Shared sample reading: one resampling step from the original file to 48 kHz."""

import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from .. import BANKS, SR

BANK, GUESTS = BANKS / "band", BANKS / "guests"
PRE = 0.004  # seconds kept ahead of the measured onset, under a fade-in


def db(x):
    return 10.0 ** (x / 20.0)


def home(folder):
    return BANK / folder if (BANK / folder).is_dir() else GUESTS / folder


@lru_cache(maxsize=None)
def index(folder):
    path = home(folder) / "index.json"
    if not path.is_file():
        raise FileNotFoundError(f"{path} is missing; run: soundings banks get band guests")
    return json.loads(path.read_text())


@lru_cache(maxsize=96)
def _read(folder, file, sr, first, speed, chunks):
    """Stereo 48 kHz audio from source frame `first`, `chunks` x 2 s long, played
    `speed` times as fast. Changing pitch and changing sample rate are one step."""
    want = int(chunks * 2 * speed * sr) + 64
    x, _ = sf.read(home(folder) / file, start=first, frames=want, dtype="float32", always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    r = Fraction(SR / (sr * speed)).limit_denominator(600)
    y = signal.resample_poly(x, r.numerator, r.denominator, axis=0).astype("f")
    y.flags.writeable = False
    return y


def read(folder, row, speed=1.0, seconds=2.0, pre=PRE):
    """(audio, seconds before the onset). The file's own onset sits at `pre`."""
    first = max(0, row["onset"] - int(pre * speed * row["sr"]))
    y = _read(folder, row["file"], row["sr"], first, round(speed, 7), int(np.ceil(seconds / 2)))
    lead = (row["onset"] - first) / row["sr"] / speed
    y = y[: int(seconds * SR)].copy()
    n = max(24, int(lead * SR * 0.8))
    if len(y) > 2 * n:
        y[:n] *= (np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2)[:, None]
    return y, lead


def tail(y, seconds=0.02):
    """Fade the last `seconds` to exactly zero."""
    n = min(len(y), int(seconds * SR))
    if n:
        y[-n:] *= (np.cos(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2)[:, None]
    return y


def add(dst, src, when, gain=1.0):
    i = round(when * SR)
    a, b = max(0, -i), min(len(src), len(dst) - i)
    if b > a:
        dst[i + a : i + b] += src[a:b] * np.float32(gain)


def tilt(y, amount_db, corner):
    """Raise or lower everything above `corner` Hz by amount_db, gently (6 dB/octave)."""
    if abs(amount_db) < 0.1:
        return y
    b, a = signal.butter(1, corner, "high", fs=SR)
    return y + (db(amount_db) - 1) * signal.lfilter(b, a, y, axis=0).astype("f")


def highpass(y, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, "high", fs=SR, output="sos"), y, axis=0).astype("f")


def lowpass(y, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, "low", fs=SR, output="sos"), y, axis=0).astype("f")


def loudness(x, start=0.0, seconds=0.4):
    seg = x[int(start * SR) : int((start + seconds) * SR)]
    return float(10 * np.log10(np.mean(np.square(seg)) + 1e-12))
