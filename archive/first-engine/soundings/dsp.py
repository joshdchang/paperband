"""Native stereo rendering primitives. All times in seconds except frame counts."""

import ctypes as c
import sys
from functools import lru_cache
import numpy as np
from scipy import signal
from . import ROOT, SR

F, U, P = c.c_float, c.c_size_t, c.c_void_p


def db(gain):
    return 10.0 ** (gain / 20.0)


@lru_cache(maxsize=1)
def kernel():
    libname = {"darwin": "libsoundings.dylib", "win32": "soundings.dll"}.get(
        sys.platform, "libsoundings.so"
    )
    location = ROOT / "native" / "target" / "release" / libname
    if not location.is_file():
        raise RuntimeError(
            "Build the audio engine first with cargo build --manifest-path native/Cargo.toml --release"
        )
    lib = c.CDLL(str(location))
    lib.soundings_api.restype = c.c_int
    if lib.soundings_api() != 2:
        raise RuntimeError("Native kernel version mismatch. Rebuild the library.")
    for name, sig in [
        ("snd_play", [P, U, P, U, U, P, U, c.c_double]),
        ("snd_space", [P, P, U, F, F, F]),
        ("snd_width", [P, P, U, F]),
        ("snd_limit", [P, U, F, U, F]),
    ]:
        fn = getattr(lib, name)
        fn.argtypes = sig
        fn.restype = c.c_int
    return lib


def render_voice(samples, controls, step, frames, start=0.0):
    """Band-limit the source first for large upward transpositions."""
    x = np.ascontiguousarray(samples, dtype=np.float32)
    ctl = np.ascontiguousarray(controls, dtype=np.float32)
    if x.ndim != 1 or ctl.ndim != 2 or ctl.shape[1] != 2 or step < 1 or frames < 0:
        raise ValueError("Expected mono samples and positive-step (rate, gain) knots")
    out = np.zeros(frames, "f")
    if kernel().snd_play(
        x.ctypes.data,
        len(x),
        ctl.ctypes.data,
        len(ctl),
        step,
        out.ctypes.data,
        frames,
        start,
    ):
        raise ValueError(
            "Invalid pitch/gain envelope or too few knots for the requested duration"
        )
    return out


def stereo(a):
    z = np.ascontiguousarray(a, dtype="f")
    if z.ndim != 2 or z.shape[1] != 2:
        raise ValueError("Expected interleaved stereo")
    return z


def spread(x, factor):
    source = stereo(x)
    output = np.empty_like(source)
    if kernel().snd_width(source.ctypes.data, output.ctypes.data, len(source), factor):
        raise ValueError("Width must be finite")
    return output


def room(a, rt=1.5, size=0.78, hz=5800):
    x = stereo(a)
    out = np.empty_like(x)
    if kernel().snd_space(x.ctypes.data, out.ctypes.data, len(x), rt, size, hz):
        raise ValueError("Room parameters out of range")
    return out


def limit(x, ceiling=-1.35, look=0.004, release=0.072):
    z = stereo(x).copy()
    if kernel().snd_limit(
        z.ctypes.data, len(z), db(ceiling), round(look * SR), release
    ):
        raise ValueError("Invalid limiter settings")
    return z


def put(dst, src, when=0.0, gain=0.0, pan=0.0):
    i = round(when * SR)
    a, b = max(-i, 0), min(len(dst) - i, len(src))
    if b <= a:
        return
    part = src[a:b]
    if part.ndim == 1:
        part = part[:, None]
    level = np.sqrt([1.0 - pan, 1.0 + pan]) * db(gain)
    dst[i + a : i + b] += part * level.astype("f")


def band(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], fs=SR, btype="bandpass", output="sos")
    return signal.sosfilt(sos.astype("f"), np.ascontiguousarray(x, dtype="f"), axis=0)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x), dtype=np.float64)))


def strongest(x, seconds=0.16):
    n = max(1, round(seconds * SR))
    if len(x) < n:
        return rms(x)
    a = x[: len(x) // n * n].reshape(len(x) // n, -1)
    return float(np.sqrt(np.max(np.mean(np.square(a), axis=1))))


def trim(x, attack=0.002, release=0.032):
    y = x.copy()
    n = min(len(y), round(attack * SR))
    m = min(len(y), round(release * SR))
    if n:
        y[:n] *= (
            np.sin(np.linspace(0, np.pi / 2, n, dtype="f")).reshape(
                (-1,) + (1,) * (y.ndim - 1)
            )
            ** 2
        )
    if m:
        y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2).reshape(
            (-1,) + (1,) * (y.ndim - 1)
        )
    return y


def auto(x, points):
    """Gain envelope interpolated in dB, in place."""
    ts = np.array([round(t * SR) for t, _ in points])
    vals = np.array([v for _, v in points])
    if np.any(np.diff(ts) < 0):
        raise ValueError("Automation times must rise")
    for i in range(0, len(x), 131072):
        sl = x[i : i + 131072]
        env = np.interp(np.arange(i, i + len(sl)), ts, vals).astype("f")
        sl *= db(env).reshape((-1,) + (1,) * (sl.ndim - 1))
    return x
