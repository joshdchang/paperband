"""A small model of the transition from pick attack to ringing strings.

The predictive features use only audio through 64 ms after a detected onset.
The renderer is an offline dynamic EQ. It compares the predicted decay with
that of the instrument it is processing, using linked gains for both ears.
"""

from dataclasses import dataclass
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

SR = 48000
MS = SR // 1000
CENTERS = [92, 139]
BANDS = [(110, 610), (610, 2250), (2250, 11000)]


def energy(x):
    """Energy per millisecond. Causal filters avoid leaking the tail into features."""
    z = np.asarray(x, dtype="f")
    n = len(z) // MS
    y = z[: n * MS].reshape(n * MS, -1)
    result = []
    for a, b in BANDS:
        sos = signal.butter(2, [a, b], btype="bandpass", fs=SR, output="sos")
        part = signal.sosfilt(sos.astype("f"), y, axis=0)
        result.append((part * part).reshape(n, -1).mean(axis=1))
    return np.column_stack(result)


def find(e):
    hi = (e[:, 2] + 0.13 * e[:, 1]).astype(float) ** 0.33
    # Locate the leading edge of a group of string contacts.
    rise = np.gradient(gaussian_filter1d(hi, 4))
    peaks = signal.find_peaks(rise, distance=165, height=0.012 * np.quantile(hi, 0.92))[
        0
    ]
    return peaks[(peaks > 45) & (peaks + 172 < len(e))]


def mean_db(e, peaks, a, b):
    slices = e[peaks[:, None] + np.arange(a, b)]
    return 10 * np.log10(np.maximum(1e-13, slices.mean(1, dtype=float)))


def inputs(e, peaks, long=True):
    start = mean_db(e, peaks, 0, 24)
    prior = mean_db(e, peaks, -43, -8)
    slope = mean_db(e, peaks, 12, 24) - mean_db(e, peaks, 0, 12)
    change = np.clip(start - prior, -15, 28)
    color = start[:, 1:] - start[:, :1]
    x = np.column_stack([color, change, slope])
    if not long:
        return x
    settled = mean_db(e, peaks, 40, 64)
    return np.column_stack([x, settled - start, settled[:, 1:] - settled[:, :1]])


def response(e, peaks):
    first = mean_db(e, peaks, 0, 24)
    return np.column_stack([mean_db(e, peaks, t - 12, t + 12) - first for t in CENTERS])


@dataclass(frozen=True)
class Decay:
    center: np.ndarray
    scale: np.ndarray
    base: np.ndarray
    coefficients: np.ndarray

    @classmethod
    def learn(cls, features, labels):
        if len(features) < 10 or len(features) != len(labels):
            raise ValueError("Need at least ten paired contacts")
        center = np.median(features, axis=0)
        scale = np.maximum(1, np.median(abs(features - center), axis=0) * 1.4826)
        x = np.clip((features - center) / scale, -3, 3)
        base = np.median(labels, axis=0)
        y = np.clip(labels - base, -15, 15)
        ridge = np.eye(x.shape[1]) * len(x) * 0.16
        weights = np.linalg.solve(x.T @ x + ridge, x.T @ y)
        return cls(center, scale, base, weights)

    def predict(self, features):
        return (
            self.base
            + np.clip((features - self.center) / self.scale, -3, 3) @ self.coefficients
        )

    def save(self, path):
        np.savez(path, **vars(self))

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as arc:
            return cls(**arc)


@dataclass(frozen=True)
class SettledDecay:
    """From the end of the sweep, apply pooled dB slopes per frequency range."""

    tail: np.ndarray

    @classmethod
    def learn(cls, features, labels):
        return cls(np.median(labels - np.tile(features[:, 8:11], (1, 2)), axis=0))

    def predict(self, features):
        return np.tile(features[:, 8:11], (1, 2)) + self.tail

    def render(self, audio, amount=1.0):
        x = np.asarray(audio, dtype="f")
        if not 0 <= amount <= 1 or x.ndim != 2 or x.shape[1] != 2:
            raise ValueError("Expected stereo audio and amount in [0,1]")
        if len(x) < MS * 240 or not amount:
            return x.copy()
        e = energy(x)
        peaks = find(e)
        if not len(peaks):
            return x.copy()
        delta = self.predict(inputs(e, peaks)) - response(e, peaks)
        gains = np.zeros_like(e)
        for j, p in enumerate(peaks):
            changes = np.clip(
                delta[j].reshape(-1, 3) * [0.32, 0.55, 0.74], [-2, -3, -5], [2, 3, 5]
            )
            # Protect the initial contact, remove the correction by the next stroke.
            for k in range(3):
                gains[p : p + 165, k] = np.interp(
                    np.arange(165), [64, *CENTERS, 164], [0, *changes[:, k], 0]
                )
        gains = gaussian_filter1d(gains, 4, axis=0)
        out = x.copy()
        for k, (lo, hi) in enumerate(BANDS):
            sos = signal.butter(2, [lo, hi], btype="bandpass", fs=SR, output="sos")
            wave = signal.sosfiltfilt(sos.astype("f"), x, axis=0)
            grid = np.arange(len(e)) * MS
            for i in range(0, len(x), SR * 5):
                z = out[i : i + SR * 5]
                env = np.interp(np.arange(i, i + len(z)), grid, gains[:, k])
                z += (
                    wave[i : i + len(z)]
                    * (np.exp2(amount * env / 6.0206) - 1).astype("f")[:, None]
                )
        return out
