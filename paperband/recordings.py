"""Shared sample reading: one resampling step from the original file to 48 kHz."""

import hashlib
import json
import os
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from . import BANKS, ROOT, SR
from .made import seen
from .sound import db

BANK, GUESTS = BANKS / "band", BANKS / "guests"
PRE = 0.004  # seconds kept ahead of the measured onset, under a fade-in


def home(folder):
    return BANK / folder if (BANK / folder).is_dir() else GUESTS / folder


@lru_cache(maxsize=None)
def index(folder):
    path = home(folder) / "index.json"
    if not path.is_file():
        raise FileNotFoundError(f"{path} is missing; run: paperband banks get band guests")
    return json.loads(path.read_text())


def remembered(name, folder, depends, by, work):
    """Something small that takes long to work out from the recordings in a folder, such as how loud every take is, worked out once for all songs and kept in build/remembered.
    It is worked out again when the folder's index, anything in depends (values, or files of this program) or how recordings are read and measured has changed.
    by: functions that only run while it is worked out; whoever uses the answer has still used them (made.py)."""
    for f in by:
        seen("ran", f.__code__.co_filename, f.__code__.co_firstlineno)
    into = hashlib.sha1((home(folder) / "index.json").read_bytes())
    for d in (*depends, *(ROOT / f"paperband/{m}.py" for m in ("sound", "measure", "recordings"))):
        into.update(d.read_bytes() if isinstance(d, Path) else repr(d).encode())
    path = ROOT / f"build/remembered/{name}-{into.hexdigest()[:16]}.json"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        for old in path.parent.glob(f"{name}-{'?' * 16}.json"):
            old.unlink(missing_ok=True)
        half = path.with_suffix(f".{os.getpid()}")
        half.write_text(json.dumps(work()))
        half.replace(path)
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


def even(y):
    """Take out 80% of a held note's slow swells after its first second, so that
    chords stay balanced and a loop does not repeat a swell."""
    hop = int(0.05 * SR)
    p = np.array([np.mean(y[i : i + hop] ** 2) for i in range(0, len(y) - hop + 1, hop)])
    if len(p) < 40:
        return y
    k = np.hanning(23)[1:-1]
    e = 10 * np.log10(np.convolve(p, k, "same") / np.convolve(np.ones(len(p)), k, "same") + 1e-12)
    ref = np.median(e[20 : max(40, int(0.75 * len(e)))])
    t = (np.arange(len(e)) + 0.5) * 0.05
    g = np.clip(-0.8 * (e - ref), -8, 8) * np.clip((t - 0.4) / 0.8, 0, 1)
    dying = np.nonzero(e < ref - 9)[0]  # leave the recorded ending alone
    dying = dying[dying > len(e) // 2]
    if len(dying):
        g[dying[0] :] = g[dying[0] - 1]
    return y * db(np.interp(np.arange(len(y)) / SR, t, g)).astype("f")[:, None]


def sustain(y, need):
    """Extend a held note by returning to an earlier point with a long crossfade."""
    if len(y) >= need:
        return y[:need]
    hop = int(0.1 * SR)
    m = y.mean(axis=1)
    e = np.array([np.sqrt(np.mean(m[i : i + hop] ** 2)) for i in range(0, len(m) - hop, hop)])
    body = np.median(e[10 : max(11, len(e) // 2)])
    good = np.nonzero(e > body * 0.5)[0]
    end = int(good[-1]) * hop - int(0.4 * SR)
    fade = int(0.6 * SR)
    seg = m[end - fade : end]
    best = (-9.0, 0)
    for s in range(int(1.2 * SR), max(int(1.2 * SR) + 1, end - 3 * fade), 331):
        z = m[s - fade : s] if s >= fade else None
        if z is None:
            continue
        r = float(np.dot(seg, z) / (np.linalg.norm(seg) * np.linalg.norm(z) + 1e-9))
        lv = abs(20 * np.log10((np.linalg.norm(z) + 1e-9) / (np.linalg.norm(seg) + 1e-9)))
        if r - 0.05 * lv > best[0]:
            best = (r - 0.05 * lv, s, r)
    _, start, rho = best
    t = np.linspace(0, np.pi / 2, fade, dtype="f")
    a, b = np.cos(t), np.sin(t)
    norm = 1 / np.sqrt(np.maximum(0.2, 1 + 2 * rho * a * b))
    join = (y[end - fade : end] * (a * norm)[:, None] + y[start - fade : start] * (b * norm)[:, None]).astype("f")
    loop = np.concatenate([y[start : end - fade], join])
    out = [y[: end - fade], join]
    have = end
    while have < need:
        out.append(loop)
        have += len(loop)
    return np.concatenate(out)[:need]
