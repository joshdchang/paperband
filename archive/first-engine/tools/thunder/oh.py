"""A second tune, sung on open ohs. Each singer approaches the vowel on
their own pitch path, then rounds it toward 'oo' as the breath runs out."""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, resample_poly, sosfilt

from soundings import SR
from soundings.dsp import band, put, room, trim
from tools.tide.model import bell, comp, fx, shelf

from .chart import PART, Q, at, blank, write


def lift(t):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))


def singer(knots, seed, tract, octave, strength, detune):
    rng = np.random.default_rng(seed)
    end = knots[-1][0] * Q + rng.normal(0, 0.027)
    sr = 16000
    rate = 400
    t = np.arange(round((end + 0.15) * rate)) / rate

    def drift(d):
        x = gaussian_filter1d(rng.normal(size=len(t)), d * rate, mode="mirror")
        return x / (x.std() + 1e-9)

    def up(x):
        return np.interp(np.arange(len(t) * 40) / 40, np.arange(len(t)), x).astype("f")

    curve = np.full_like(t, knots[0][1] + octave + detune)
    curve -= rng.uniform(1, 2.4) * np.exp(-t / rng.uniform(0.047, 0.095))
    glow = lift(t / rng.uniform(0.047, 0.107)) * lift((end - t) / min(0.32, end * 0.31))
    jaw = (0.38 + 0.62 * lift(t / rng.uniform(0.043, 0.14))) * lift((end - 0.05 - t) / min(0.38, 0.4 * end))
    vib = lift((t - 0.18) / 0.32)
    for j, (u, p) in enumerate(knots[1:-1], 1):
        age = t - Q * u - rng.normal(0, 0.017)
        leap = p - knots[j - 1][1]
        curve += leap * lift(0.54 + age / rng.uniform(0.125, 0.236))
        curve += np.sign(leap) * 0.09 * np.exp(-(((age - 0.07) / 0.061) ** 2))
        glow *= 1 - (0.65 if leap == 0 else 0.36) * np.exp(-(((age + 0.031) / 0.051) ** 2))
        jaw *= 1 - 0.39 * np.exp(-(((age + 0.026) / 0.087) ** 2))
        vib *= 1 - 0.83 * np.exp(-((age / 0.143) ** 2))
    curve += (
        vib
        * rng.uniform(0.086, 0.153)
        * np.sin(2 * np.pi * (t * rng.uniform(4.44, 5.54) + t * t * 0.061) + rng.random() * 6)
    )
    curve += 0.041 * drift(0.099) + 0.014 * drift(0.014) - 0.31 * lift((t - end + 0.21) / 0.24)
    pressure = strength * (0.84 + 0.16 * np.sin(2.9 * t + 0.11) + 0.043 * drift(0.084))
    vowel = jaw * (0.91 + 0.04 * drift(0.115)) * (1 - 0.48 * lift((t - 0.49 * end) / (0.36 * end)))
    # Start with almost closed lips, then resolve a softer, higher
    # resonance over the open vowel. Smooth the harmonics separately.
    f = 440 * np.exp2((curve - 69) / 12)
    f1 = tract * (309 + 265 * vowel + 38 * pressure + 8 * drift(0.11))
    f2 = tract * (726 + 209 * vowel + 28 * drift(0.14))
    f3 = tract * (2250 + 283 * vowel + 36 * drift(0.12))
    spectra = []
    for k in range(1, min(41, int(6930 / f.min()) + 1)):
        fk = f * k

        def lobe(fc, w):
            return w * w / (w * w + (fk - fc) ** 2)

        shape = (
            0.041
            + 1.03 * lobe(f1, 77)
            + 0.73 * lobe(f2, 90)
            + 0.35 * lobe(f3, 131)
            + 0.25 * lobe(3140 * tract, 191)
            + 0.126 * lobe(3900 * tract, 202)
        )
        g = (k ** (-1.39 + 0.18 * pressure + 0.23 * vowel)) * shape
        if k == 1:
            g += 0.203 + 0.036 * (1 - vowel)
        spectra.append(g * lift((7110 - fk) / 770))
    norm = np.sqrt(np.sum(np.square(spectra), axis=0))
    phase = np.cumsum(2 * np.pi / sr * up(f), dtype="d") + rng.uniform(-np.pi, np.pi)
    y = np.zeros(len(phase), "f")
    for k, mag in enumerate(spectra, 1):
        angle = -np.arctan((f * k - f1) / 100) - np.arctan((f * k - f2) / 149)
        y += up(mag / (0.19 + norm) ** 0.86) * np.sin(k * phase + up(angle) + 0.08 * k)
    # A little irregular flow escapes at the open part of each glottal cycle.
    # It lives only inside a sung vowel and moves along with its pitch.
    source = rng.normal(size=len(phase)) * (0.22 + 0.78 * np.maximum(0, np.cos(phase - 0.71)))

    def air(lo, hi):
        a = sosfilt(butter(2, [lo, hi], fs=sr, btype="bandpass", output="sos"), source)
        return a / (a.std() + 1e-9)

    airiness = 0.009 + 0.033 * np.exp(-(((t - 0.055) / 0.062) ** 2)) + 0.015 * (1 - vowel)
    y += up(airiness) * (0.76 * air(780, 1060) + 0.79 * air(2250, 2960) + 0.32 * air(3580, 5140))
    y *= up((1 + 0.033 * drift(0.012)) * pressure**1.3 * glow)
    return trim(resample_poly(y, 3, 1).astype("f"), 0.006, 0.029)


# Knots are in quarter notes from the pickup. A zero denotes the release.
# Voices finish the line across the guitar, then take over the second turn.
def record():
    ohs = blank()

    def stack(b, u, notes, gain, spread=1, shade=0.85, single=False):
        seed = round(911 + b * 263 + 23 * u)
        y = np.zeros((round((notes[-1][0] * Q + 0.64) * SR), 2), "f")
        parts = [
            (1.025, 0, -0.05, 0.033, -0.6),
            (0.952, -12, 0.16, -0.056, -2.3),
            (0.97, -12, 0.68, -0.105, -5.7),
            (1.06, 0, -0.65, 0.071, -4.3),
        ]
        for j, (size, octave, pan, cents, g) in enumerate(parts[:2] if single else parts):
            a = singer(notes, seed + j * 114, size, octave, shade, cents)
            put(y, a, [0.017, 0.054, 0.036, 0][j], g, pan * spread)
        take = y[: round(notes[-1][0] * Q * SR)]
        put(ohs, y, at(b, u) - 0.031, gain - 20 * np.log10(take.std() + 1e-8))

    stack(2, 1.43, [(0, 59), (0.61, 62), (1.64, 59), (2.47, 57), (3.4, 0)], -35, 0.96, 0.56)
    stack(7, 0.17, [(0, 62), (0.62, 59), (1.41, 57), (2.68, 0)], -33, 0.9, 0.61)
    stack(11, 2.13, [(0, 59), (0.46, 57), (1.21, 0)], -37, 0.7, 0.47, True)
    stack(15, 1.31, [(0, 57), (0.73, 61), (1.75, 0)], -35, 0.76, 0.57)
    stack(17, 2.13, [(0, 54), (0.63, 57), (1.55, 0)], -34, 0.95, 0.6)
    stack(18, 1.93, [(0, 59), (1.21, 57), (2.47, 0)], -33, 0.89, 0.61)
    for b, vol in [(20, -32.73), (42, -31.5), (62, -29.73)]:
        stack(b, 1.38, [(0, 62), (0.58, 59), (1.44, 0)], vol, 0.87, 0.62)
        stack(b + 1, 1.4, [(0, 61), (0.54, 57), (1.37, 0)], vol - 1.25, 0.92, 0.65)
        stack(b + 3, 1.35, [(0, 57), (0.46, 59), (1.36, 0)], vol - 1.5, 0.94, 0.65)
        stack(b + 5, 1.54, [(0, 62), (0.58, 59), (1.39, 0)], vol - 0.5, 1, 0.7)
    # The first exposed response has air on either side of the second note.
    stack(27, 3.29, [(0, 57), (0.65, 62), (1.71, 66), (2.31, 64), (3.26, 62), (4.22, 0)], -23.86, 1.11, 0.87)
    stack(28, 0.18, [(0, 54), (1.47, 57), (2.79, 0)], -31.1, 1.05, 0.69)
    stack(29, -0.19, [(0, 59), (0.73, 57), (2.25, 0)], -25.92, 0.91, 0.73)
    stack(33, 1.32, [(0, 62), (0.71, 59), (1.91, 0)], -32.47, 1, 0.65)
    stack(37, 0.45, [(0, 57), (0.62, 61), (1.41, 57), (2.17, 0)], -33, 1, 0.65)
    stack(49, 2.91, [(0, 57), (0.48, 59), (1.14, 66), (2.52, 62), (3.22, 0)], -22.66, 1.09, 0.92)
    stack(50, -0.05, [(0, 59), (1.43, 57), (2.79, 59), (4.18, 61), (6.79, 0)], -28.44, 1.21, 0.78)
    stack(50, 2.37, [(0, 64), (0.85, 66), (1.75, 69), (3.22, 64), (4.62, 0)], -23.44, 0.88, 0.9)
    stack(51, 3.15, [(0, 62), (0.79, 66), (1.61, 66), (2.47, 64), (3.51, 62), (4.68, 0)], -23.55, 1.07, 0.91)
    stack(52, 0.11, [(0, 59), (1.37, 57), (2.72, 54), (3.74, 0)], -27.65, 1.2, 0.78)
    stack(52, 3.27, [(0, 59), (0.74, 62), (1.43, 57), (2.94, 0)], -23.37, 1, 0.8)
    stack(56, 1.5, [(0, 59), (0.84, 57), (1.81, 0)], -35, 0.78, 0.49, True)
    stack(68, 0.12, [(0, 62), (1.51, 57), (2.41, 0)], -29.25, 1.08, 0.84)
    stack(69, 1.03, [(0, 57), (0.92, 61), (1.59, 64), (2.6, 0)], -27.12, 1.13, 0.82)
    stack(70, -0.17, [(0, 62), (0.63, 67), (1.77, 66), (2.86, 0)], -26.1, 1.09, 0.9)
    stack(71, -0.29, [(0, 62), (0.54, 61), (1.62, 57), (3.38, 0)], -27.8, 1, 0.78)
    stack(75, 0.52, [(0, 57), (0.61, 54), (2.47, 0)], -36.1, 0.81, 0.45, True)
    ohs = fx(band(ohs, 114, 6450), bell(320, -0.8), shelf(1890, 0.76), comp(-19, 1.9, 20, 151))
    echoes = blank()
    put(echoes, ohs[:, ::-1], Q * 0.75, -16.75, -0.22)
    ohs += band(echoes, 254, 3400)
    ohs += 0.88 * room(band(ohs, 230, 5020), 2.43, 1.13, 5210)
    write(PART, "Open", ohs)


if __name__ == "__main__":
    record()
