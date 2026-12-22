"""Audio loading, matching and windowing, so the measures do not hear trivia.

Every clip is brought to the same form before any model sees it:
  - mono (stereo is averaged; GuitarSet is a single mic),
  - 44.1 kHz (GuitarSet's rate; our 48 kHz renders are resampled down),
  - a fixed 5 s window taken at the same times from a real take and its render,
  - loudness normalised to -23 LUFS per window (ITU-R BS.1770, pyloudnorm).
"""

from functools import lru_cache
from pathlib import Path
import numpy as np
import soundfile as sf
import librosa
import pyloudnorm
from . import ROOT

SR = 44100
WIN = 5.0
TARGET = -23.0
GS = ROOT / "assets" / "guitarset"
RENDERS = ROOT / "build" / "ears" / "r2"
_meter = pyloudnorm.Meter(SR)


def load(path, sr=SR):
    x, r = sf.read(str(path), dtype="float32", always_2d=True)
    x = x.mean(1)
    if r != sr:
        x = librosa.resample(x, orig_sr=r, target_sr=sr, res_type="soxr_hq")
    return x.astype("f")


def loudnorm(x, target=TARGET):
    with np.errstate(divide="ignore"):
        L = _meter.integrated_loudness(x.astype(float))
    if not np.isfinite(L):
        return x
    return (x * 10 ** ((target - L) / 20)).astype("f")


def active_windows(x, k=3, win=WIN, sr=SR, start=0.25):
    """Up to k non-overlapping windows that are mostly playing, spread over the take."""
    n = int(win * sr)
    frame = int(0.05 * sr)
    env = np.sqrt(np.convolve(x**2, np.ones(frame) / frame, "same") + 1e-12)
    ref = np.percentile(env, 95)
    cand = []
    for a in range(int(start * sr), len(x) - n + 1, n):
        if np.mean(env[a : a + n] > ref * 10 ** (-30 / 20)) > 0.6:
            cand.append(a)
    if len(cand) > k:
        cand = [cand[i] for i in np.linspace(0, len(cand) - 1, k).round().astype(int)]
    return cand


def cut(x, starts, win=WIN, sr=SR, norm=True):
    n = int(win * sr)
    out = []
    for a in starts:
        w = x[a : a + n]
        if len(w) < n:
            w = np.pad(w, (0, n - len(w)))
        out.append(loudnorm(w) if norm else w)
    return out


@lru_cache(None)
def gs_index():
    """(stem, player, kind) for every GuitarSet take."""
    out = []
    for p in sorted((GS / "mic").glob("*_mic.wav")):
        stem = p.stem[: -len("_mic")]
        out.append((stem, int(stem[:2]), "comp" if stem.endswith("comp") else "solo"))
    return out


def gs_real(stem):
    return load(GS / "mic" / f"{stem}_mic.wav")


def gs_render(stem, variant="base"):
    p = RENDERS / variant / f"{stem}.wav"
    return load(p) if p.exists() else None


def files(target, pattern="*"):
    t = Path(target)
    if t.is_dir():
        return sorted(q for q in t.rglob(pattern) if q.suffix.lower() in (".wav", ".flac", ".mp3", ".ogg"))
    return [t]
