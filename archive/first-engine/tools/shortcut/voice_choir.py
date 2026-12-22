"""An ensemble of independent vowel gestures. The harmony follows the
singer's vowel changes rather than doubling the written chords at barlines.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy import ndimage
import soxr
from .score import at, N, DIR, SR
from .voice_source import FS, STEP, drift, tract
from soundings.dsp import band, room, put, trim


def exhale(rng, knots, duration, effort, voice_size, vowel, variation):
    """A voiced /m/ or /u/ opens toward the text vowel, then loses pressure.
    knots is (seconds, MIDI) relative to a gesture's start.
    """
    d = duration
    n = int(np.ceil((d + 0.17) / STEP)) + 1
    t = np.arange(n) * STEP

    def w(*points):
        u, v = zip(*points)
        return np.interp(t, u, v)

    def fleck(scale, sec):
        return scale * drift(rng, n, sec)

    # Merge written pitches into sung legato, with an individual, slower scoop
    # across the first few glottal cycles. The five voices never share an LFO.
    shape = []
    for j, (x, p) in enumerate(knots):
        if j:
            shape.append(
                (x - rng.uniform(0.118, 0.205), knots[j - 1][1] + rng.normal(0, 0.09))
            )
        shape.append((x + rng.uniform(0.05, 0.122), p))
    shape.insert(0, (0, knots[0][1] - rng.uniform(0.36, 1.71)))
    shape.append((duration + 0.08, knots[-1][1] - rng.uniform(0.28, 1.36)))
    u, v = zip(*shape)
    pitch = PchipInterpolator(u, v)(np.clip(t, u[0], u[-1]))
    pitch += rng.normal(-0.011, 0.086) + fleck(0.061, 0.124) + fleck(0.027, 0.032)
    pitch += (
        np.sin(
            np.cumsum(2 * np.pi * STEP * (rng.uniform(4.36, 5.86) + fleck(0.18, 0.135)))
        )
        * rng.uniform(0.096, 0.243)
        * np.clip(t / 0.43, 0, 1)
    )
    rise = d * rng.uniform(0.214, 0.44)
    peak = d * rng.uniform(0.47, 0.65)
    swell = w((0, 0), (0.037, 0.03), (rise, 0.88), (peak, 1), (d * 0.843, 0.44), (d, 0))
    swell = ndimage.gaussian_filter1d(swell, 6.11)
    pressure = swell**1.1 * (1 + fleck(0.049, 0.083) + fleck(0.039, 0.043))
    # Singers enter round, open the vowel, then close onto the diphthong.
    open_vowel = np.array(
        {
            "ay": [661, 1370, 2622, 3360],
            "ey": [518, 1830, 2605, 3330],
            "oo": [378, 981, 2360, 3290],
            "ah": [688, 1193, 2530, 3330],
            "ow": [490, 1030, 2410, 3270],
        }[vowel]
    )
    neutral = np.array([336, 878, 2270, 3290])
    end = np.array([404, 1855, 2570, 3380]) if vowel in ("ay", "ey") else neutral
    # Voices behind the front two retain more of the round "oo".
    release = ndimage.gaussian_filter1d(w((peak, 0), (d * 0.926, 1)), 7)[:, None]
    opening = (
        ndimage.gaussian_filter1d(w((0, 0), (rise, 0.87), (peak, 0.97)), 6)[:, None]
        * variation
    )
    form = (
        neutral
        + opening * (open_vowel - neutral)
        + release * (end - open_vowel) * variation
    )
    form[:, 0] += np.clip(pitch - 55, 0, 16) * 4.6
    form *= np.array([1 + fleck(r, 0.096) for r in [0.022, 0.021, 0.012, 0.008]]).T
    form *= voice_size
    bow = 1 - effort * 0.6 * swell
    bw = np.array([112.0, 169.0, 229.0, 290.0])[None, :] * (0.8 + 0.68 * bow[:, None])
    rd = np.clip(1.34 + bow * 0.91 + fleck(0.092, 0.16), 1.33, 2.46)
    tilt = -0.34 - 0.57 * bow
    nasal = 0.095 + np.clip(1 - t / 0.26, 0, 1) * 0.66
    asp = 0.055 + 0.15 * bow + 0.013 * fleck(1, 0.09)
    rough = 0.108 + 0.31 * bow
    y = tract(rng, pitch, rd, rough, asp, form, bw, nasal, tilt, pressure)
    return soxr.resample(y.astype("f"), FS, SR)


def gestures():
    """Vowel entry, release, sung interval changes, level and vowel."""
    # The pickup survives into the silence only as a breath.
    yield 55.69, 59.42, [(0, 55, 62)], -8.95, "ay"
    for base, ride in [(64, -2.4), (144, -1.7), (208, 0)]:
        if base == 144:
            yield base - 0.17, base + 1.76, [(0, 52, 55)], -4.6, "ah"
        yield (
            base + 3.884,
            base + 6.914,
            [(0, 55, 62 if base != 208 else 59)],
            ride,
            "ay",
        )
        if base > 64:
            yield (
                base + 11.16,
                base + 13.94,
                [(0, 59, 62), (1.04, 52, 59)],
                ride - 3.53,
                "oo",
            )
        yield (
            base + 16.93,
            base + 19.91,
            [(0, 52, 64), (2.09, 55, 62)],
            ride - 1.7,
            "ay",
        )
        # A sustained E becomes Eb over Cm. At the B7 turn take the
        # opposite approach and let the leading tone climb to D#.
        if base == 144:
            yield (
                base + 25.37,
                base + 28.59,
                [(0, 57, 64), (2.55, 54, 63)],
                ride - 0.56,
                "ay",
            )
        else:
            yield (
                base + 25.58,
                base + 30.85,
                [(0, 60, 64), (2.46, 60, 63)],
                ride + 0.13,
                "ay",
            )
    yield 137.35, 140.27, [(0, 52, 60)], -4.69, "ah"
    yield 196.5, 199.89, [(0, 52, 61), (1.28, 52, 57)], -5.73, "ey"
    yield 200.02, 204.48, [(0, 52, 55), (2.11, 55, 60)], -2.26, "oo"
    yield 241.87, 243.95, [(0, 55, 62)], -3.64, "ay"
    yield 245.95, 248.36, [(0, 52, 60)], -3.1, "ay"
    yield 250.40, 255.19, [(0, 55, 62), (1.57, 54, 62)], -0.74, "ay"
    yield 263.88, 266.69, [(0, 55, 59)], -8.37, "oo"


def choir():
    front = np.zeros((N, 2), "f")
    back = np.zeros_like(front)
    rng = np.random.default_rng(63991)
    # Size, stereo position, gain, register index and vowel articulation.
    singers = [
        (0.982, -0.54, -1.5, 1, 0.92),
        (1.052, 0.65, -1.8, 2, 0.96),
        (0.934, 0.17, -3.6, 1, 0.66),
        (1.134, -0.83, -4.8, 2, 0.65),
        (1.07, 0.91, -3.1, 1, 0.73),
        (1.19, -0.16, -6.92, 2, 0.38),
    ]
    for q, limit, shape, gain, vowel in gestures():
        for i, (size, pan, amp, part, openness) in enumerate(singers):
            first = at(q) + rng.uniform(-0.063, 0.066) + (i - 1) * 0.015
            last = at(limit) + rng.uniform(-0.095, 0.083)
            knots = [(at(q + u[0]) - at(q), u[part]) for u in shape]
            y = exhale(
                rng, knots, last - first, rng.uniform(0.59, 0.91), size, vowel, openness
            )
            dest = front if i < 2 else back
            put(dest, y, first, gain + amp + rng.uniform(-1.1, 1.1) - 26, pan)
    front = band(front, 165, 5940)
    back = band(back, 238, 3410)
    # Distant entries reach the listener almost entirely in reflections.
    wet = room(front + 0.44 * back, 2.36, 1.18, 5380)
    far = room(back + 0.33 * front, 4.18, 1.66, 3930)
    return trim(front * 0.79 + back * 0.31 + wet * 0.85 + far * 0.94, 0.01, 0.5)


if __name__ == "__main__":
    DIR.mkdir(exist_ok=True, parents=True)
    y = choir()
    assert y.shape == (N, 2) and np.isfinite(y).all()
    np.save(DIR / "voice-choir.npy", y)
    print("voice-choir", np.max(abs(y)), np.sqrt(np.mean(y**2)))
