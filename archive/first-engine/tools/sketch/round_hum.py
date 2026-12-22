"""A wordless lead. Keep the musical gesture and the sound of the throat separate."""

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly

from soundings import SR
from soundings.dsp import band, put, room, trim
from tools.tide.model import bell, fx, shelf

RATE = 400
HZ = 16000
STEP = HZ // RATE


@dataclass
class Airflow:
    pitch: np.ndarray
    weight: np.ndarray
    mouth: np.ndarray


def blur(x, sec):
    return gaussian_filter1d(x, sec * RATE)


def lobe(x, c, w):
    return w * w / (w * w + (x - c) ** 2)


def sing(line, seed, *, octave=0, size=1.0, opening=1.0, air=0.0, edge=0.0):
    """Vary glottal tilt, nasal coupling and vowel independently of volume.
    The upper voice can keep the lips together on a loud note. The lower
    voice needs enough second and third harmonic to survive a small speaker.
    """
    rng = np.random.default_rng(seed)
    n = len(line.pitch)

    def motion(w):
        z = blur(rng.normal(size=n), w)
        return z / max(1.0e-8, z.std())

    def expand(x):
        return np.interp(np.arange(STEP * n) / STEP, np.arange(n), x).astype("f")

    strength = blur(line.weight, 0.008)
    pushed = blur(strength, 0.112)
    aperture = np.clip(blur(line.mouth, 0.032) * opening + 0.023 * motion(0.071), 0.04, 1.0)
    pitch = line.pitch + octave * 12 + 0.059 * motion(0.084) + 0.025 * motion(0.012)
    f = 440.0 * np.exp2((pitch - 69) / 12)
    # Rounded hum to open 'uh'. The first two resonances are mobile.
    throat = size * (334 + 248 * aperture + 38 * pushed + 9 * motion(0.132))
    upper = size * (1015 + 201 * aperture + 31 * motion(0.159))
    tilt = 1.97 - 0.46 * pushed - 0.34 * aperture + 0.055 * motion(0.095) + 0.22 * (1 - size)
    gains = []
    for k in range(1, 38):
        fk = k * f
        if np.min(fk) > 6800:
            break
        mouth = (
            0.12
            + 1.46 * lobe(fk, throat, 137)
            + 0.75 * lobe(fk, upper, 207)
            + (0.13 + 0.26 * pushed) * lobe(fk, 2480 * size, 291)
            + 0.14 * lobe(fk, 3170 * size, 390)
        )
        nose = (
            0.091
            + 1.36 * lobe(fk, 252 * size, 127)
            + 0.23 * lobe(fk, 980 * size, 169)
            + 0.11 * lobe(fk, 2430 * size, 320)
        ) * (1 - 0.6 * lobe(fk, 620 * size, 105))
        gain = (mouth * (0.27 + 0.73 * aperture) + nose * 0.82 * (1 - aperture)) * k ** (-tilt)
        if k == 1:
            gain += 0.3
        # Gentle edge appears only on sustained peaks.
        gain += edge * k ** (-1.27) * pushed**2 * lobe(fk, 2130, 1360)
        gains.append(gain * np.clip((7270 - fk) / 550, 0, 1))
    mag = blur(np.sqrt(np.sum(np.square(gains), axis=0)), 0.021)
    phase = 2 * np.pi / HZ * np.cumsum(expand(f), dtype="d") + rng.uniform(0, np.pi)
    voice = np.zeros(n * STEP, "f")
    slow = expand(aperture)
    for k, g in enumerate(gains, 1):
        # Excite every partial with the same pulse. A slight shift in
        # closure changes the higher harmonics more than the first.
        angle = -np.arctan((f * k - throat) / 137) - np.arctan((f * k - upper) / 207)
        voice += expand(g / (0.15 + mag) ** 0.86) * np.sin(k * phase + expand(angle) + 0.04 * k * slow)
    voice *= expand(1 + 0.038 * motion(0.019) + 0.015 * motion(0.003))
    # Optional aspiration for an open vowel. A closed hum has no
    # broadband air layer. Retain small timing and closure variations.
    if air:
        wind = band_at(rng.normal(size=len(voice)), 700, 5360)
        voice += air * wind * (0.92 + 0.5 * np.sin(phase)) * expand(1.28 - 0.69 * pushed)
    voice *= expand(strength**1.09)
    return trim(resample_poly(voice, SR // HZ, 1).astype("f"), 0.01, 0.025)


def band_at(x, lo, hi):
    from scipy.signal import butter, sosfilt

    return sosfilt(butter(2, [lo, hi], fs=HZ, btype="bandpass", output="sos"), x).astype("f")


def space(y, send=0.68):
    direct = fx(band(y, 85, 8600), bell(270, -1.05), bell(475, 0.75), shelf(1900, 1.1))
    side = np.zeros_like(direct)
    put(side, direct[:, ::-1], 0.029, -18, -0.49)
    put(side, direct, 0.053, -20, 0.71)
    put(side, direct[:, ::-1], 0.276, -19.5, 0.48)
    x = direct + band(side, 210, 3300)
    return x + send * room(band(x, 170, 4800), 1.97, 0.97, 4620)
