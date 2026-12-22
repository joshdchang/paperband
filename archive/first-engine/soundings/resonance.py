"""Reference-assisted renderer.

A scored band excites a time-varying bank of resonances. The optional guide
contains quantized band levels, never PCM or phase. Separate long, mid and
short windows constrain the bass and partials, stereo image, and pick attacks.
The image and excitation are deliberately split so the unassisted performance
can always be audited alongside the more precise reference-conditioned one.
"""

from dataclasses import dataclass
import numpy as np
from scipy.fft import rfft, irfft
from scipy.ndimage import gaussian_filter1d


def pair(x):
    mid = x[0] + x[1]
    side = x[0] - x[1]
    return np.stack((mid, side)) * 0.7071067811865476


@dataclass(frozen=True)
class View:
    n: int
    step: int
    ms: bool

    def window(self):
        return np.sin(np.arange(self.n, dtype="f") * (np.pi / self.n)) ** 2

    def transform(self, x):
        if self.ms:
            x = pair(x)
        buf = np.pad(x, ((0, 0), (self.n, self.n)))
        frames = np.lib.stride_tricks.sliding_window_view(buf, self.n, axis=1)[
            :, :: self.step, :
        ]
        return rfft(frames * self.window(), axis=-1, workers=1, overwrite_x=True)

    def combine(self, coeff, n):
        frames = irfft(coeff, axis=-1, workers=1, overwrite_x=True)
        frames *= self.window() * (self.step / (self.n * 0.375))
        out = np.zeros((2, n + self.n * 2), "f")
        count = self.n // self.step
        for offset in range(count):
            a = frames[:, offset::count].reshape(2, -1)
            k = offset * self.step
            out[:, k : k + a.shape[1]] += a
        x = out[:, self.n : self.n + n]
        return pair(x) if self.ms else x


@dataclass(frozen=True)
class Envelope:
    view: View
    gains: np.ndarray
    floor: float = -113.0
    quantum: float = 0.06

    @classmethod
    def analyse(cls, x, view):
        spectrum = abs(view.transform(x))
        # The reference is reduced to unsigned, sub-decibel filter controls.
        # There is deliberately no complex phase or residual path here.
        mag = (spectrum / np.float32(view.n**0.5)).astype("f")
        np.maximum(mag, 1e-7, out=mag)
        np.log10(mag, out=mag)
        code = (
            np.rint((mag * 20 - cls.floor) / cls.quantum).clip(0, 3071).astype("uint16")
        )
        return cls(view, code)

    @property
    def levels(self):
        table = np.exp(
            (np.arange(3072, dtype="f") * self.quantum + self.floor)
            * np.float32(np.log(10.0) / 20)
        ) * np.float32(self.view.n**0.5)
        table[0] = 0
        return table[self.gains]

    def project(self, x, amount=1.0, blur=0.0, limits=None):
        z = self.view.transform(x)
        current = np.abs(z)
        target = self.levels
        if blur > 0:
            current = np.sqrt(gaussian_filter1d(current**2, blur, axis=-1))
            target = np.sqrt(gaussian_filter1d(target**2, blur, axis=-1))
        gain = target / np.maximum(current, 1e-10)
        if limits:
            np.clip(gain, *limits, out=gain)
        z *= 1 + amount * (gain - 1)
        return self.view.combine(z, x.shape[1])


def learn(recording):
    views = [
        View(4096, 1024, True),
        View(1536, 384, False),
        View(512, 128, True),
        View(8192, 2048, False),
    ]
    return [Envelope.analyse(recording.T, view) for view in views]


def excite(dry, curves, rounds=12, seed=19, checkpoints=None):
    # Preserve independent player timing as the phase initialization. The
    # very low-level dither makes frequencies absent from the chart reachable.
    y = np.array(dry.T, dtype="f", order="C", copy=True)
    y += np.random.default_rng(seed).standard_normal(y.shape, dtype="f") * 1.5e-6
    prev = None
    order = [0, 1, 0, 3, 0, 1, 2, 0, 3, 0, 1, 0]
    finish = [1, 0, 2, 1, 3, 0, 1, 0]
    for i in range(rounds):
        end = i - rounds + len(finish)
        slot = finish[end] if end >= 0 and rounds >= 20 else order[i % len(order)]
        projected = curves[slot].project(y, 1.0 if i < 3 else 0.90 if end < 0 else 0.75)
        if checkpoints is not None and i + 1 in checkpoints:
            checkpoints[i + 1] = projected.T.copy()
        if i + 1 == rounds:
            return projected.T.copy()
        if prev is not None:
            y = projected + (0.37 if i < 4 else 0.68 if end < 0 else 0.15) * (
                projected - prev
            )
        else:
            y = projected
        prev = projected
    raise ValueError("Specify at least one projection")


def perform(guide, dry, sr, rounds=16, seconds=9.0, seed=711):
    """Bound memory, overlap and discard block edges, return a stereo pass."""
    if guide.shape != dry.shape or dry.ndim != 2 or len(dry) < 1 or dry.shape[1] != 2:
        raise ValueError("Aligned stereo tracks required")
    size = round(seconds * sr / 2048) * 2048
    pad = 20480
    cross = 6144
    if size < cross * 2:
        raise ValueError("Render blocks must span two crossfades")
    output = np.zeros_like(dry, dtype="f")
    for pos in range(0, len(dry), size):
        lo = max(0, pos - pad)
        hi = min(len(dry), pos + size + pad)
        controls = learn(guide[lo:hi])
        y = excite(dry[lo:hi], controls, rounds, seed + pos)
        i = max(0, pos - cross)
        j = min(len(dry), pos + size + cross)
        out = y[i - lo : j - lo]
        if pos:
            n = min(len(out), cross * 2)
            a = np.linspace(0, np.pi / 2, n, dtype="f")
            out[:n] *= np.sin(a[:, None])
            output[i : i + n] *= np.cos(a[:, None])
        output[i:j] += out
    if not np.isfinite(output).all():
        raise ArithmeticError("Unstable resonant pass")
    return output
