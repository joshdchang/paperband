"""A second image of the chord, catching up to the first."""

import numpy as np
from scipy.signal import fftconvolve

from soundings import SR
from soundings.dsp import band, put, room, spread, trim
from tools.band import keys
from tools.halflight.desk import ease, note, shift
from tools.tide.model import comp, fx, shelf

from .strings import s


def sun():
    # Two bowed half-steps around a fixed note. Never an orchestral block
    # on the beats of the vocal. All the swells go through the same room.
    choir = s.empty()

    def part(t, p, d, v, pan, attack=0.55, tail=0.84):
        y, head = keys.note("strings", p, d + 0.21, 0.31, 0)
        y = trim(y[round(SR * head) : round(SR * (head + d))], attack, tail)
        note(choir, y, t, v, pan)

    part(0.19, 47, 3.44, -34.83, 0.09, 0.82, 1.17)
    part(0.73, 64, 4.16, -33.47, -0.39, 1.99, 1.5)
    part(1.05, 71, 3.37, -31.44, 0.49, 1.39, 1.11)
    part(1.79, 56, 2.33, -30.68, -0.26, 1.36, 0.78)
    part(1.98, 68, 2.73, -30.73, -0.42, 1.15, 0.87)
    part(2.19, 73, 2.63, -34.78, 0.49, 1.09, 1.04)
    part(3.66, 63, 2.81, -32.69, 0.38, 0.39, 0.94)
    part(4.12, 52, 3.41, -34.53, 0.03, 1.01, 0.89)
    part(4.72, 71, 3.98, -29.67, -0.47, 1.97, 1.12)
    part(5.36, 64, 3.53, -30.51, 0.45, 1.54, 1.11)
    part(5.93, 56, 2.84, -31.4, -0.24, 1.39, 0.77)
    part(6.01, 73, 3.49, -29.75, 0.52, 1.79, 1.56)
    part(7.27, 49, 3.04, -33, 0.3, 1.15, 1.28)
    part(9.6, 64, 3.73, -34.3, -0.33, 1.32, 1.12)
    part(10.98, 66, 4.59, -29.8, 0.32, 1.45, 1.57)
    part(11.43, 59, 4.32, -32.78, -0.26, 1.41, 1.03)
    part(12.14, 51, 4.18, -33.67, -0.24, 1.36, 0.98)
    part(12.73, 64, 3.6, -29.48, -0.39, 1.76, 0.87)
    part(13.21, 68, 3.24, -30.66, 0.37, 1.69, 0.89)
    for b, n, d, v, pan in [
        (30, 52, 9, -35.2, 0.22),
        (36.6, 54, 4.4, -33.1, 0.32),
        (37, 59, 10, -36.5, -0.4),
        (39.9, 56, 8, -33.91, -0.32),
        (45.7, 52, 8, -35.55, -0.11),
        (46.9, 64, 7, -34.31, 0.39),
        (50, 59, 5.5, -33.73, -0.31),
        (53.5, 63, 6, -34.18, 0.41),
        (55.6, 54, 6.5, -32.42, -0.12),
        (55.5, 66, 8.3, -30.15, -0.39),
        (58.6, 64, 7, -31.61, 0.32),
        (60.3, 71, 6.3, -33.46, -0.29),
        (61.2, 56, 6.6, -32.46, 0.27),
        (62.47, 52, 7.12, -31.16, -0.24),
        (64, 61, 7, -33.9, 0.31),
    ]:
        part(s.at(b), n, s.span(b, d), v, pan, 0.48 * d / 3, min(d * 0.19, 1.48))
    x = fx(band(choir, 121, 3890), shelf(1624, -1.92), comp(-25, 2.2, 42, 183))
    echo = spread(room(band(x, 219, 3730), 3.7, 1.25, 3640), 1.48)
    s.write("Sky", x + 1.28 * echo)


def drops():
    # The first struck pair is barely separated. The overtones of the
    # upper note fall into the next gesture. No motor, no continuous bed.
    y = s.empty()
    for i, (t, n, d, v, pan) in enumerate(
        [
            (0.729, 64, 3.91, -28.83, -0.04),
            (0.847, 71, 3.44, -31.22, 0.38),
            (1.619, 76, 3.79, -30.43, -0.22),
            (2.93, 73, 2.35, -34.7, 0.39),
            (4.311, 59, 3.57, -31.31, 0.34),
            (4.49, 71, 3.55, -34.44, -0.32),
            (5.8, 68, 2.7, -32.94, 0.09),
            (6.32, 66, 3.31, -31.04, -0.33),
            (7.43, 64, 3.99, -32.47, 0.33),
            (8.91, 71, 3.55, -31.08, -0.43),
            (10.92, 59, 3.26, -35.56, 0.22),
            (13.25, 66, 2.73, -31.13, 0.25),
            (14.37, 64, 3.57, -33.51, -0.29),
            (19.24, 71, 2.94, -37.51, 0.41),
            (24.83, 68, 2.23, -35, -0.39),
            (29.62, 66, 2.75, -34.45, 0.31),
            (31.61, 64, 4.45, -31.9, -0.36),
            (31.82, 71, 4.09, -33.07, 0.34),
            (32.16, 76, 3.91, -33.19, -0.28),
        ]
    ):
        a, head = keys.note("vibraphone", n, d, 0.27, i % 2)
        a = trim(a[round(SR * head) : round(SR * (head + d))], 0.014, 0.84)
        note(y, a, t, v, pan)
    z = band(y, 341, 4470)
    e = s.empty()
    put(e, z[:, ::-1], 0.41, -13.78, 0.36)
    put(e, z, 0.823, -17.31, -0.36)
    y = z + band(e, 646, 3120)
    s.write("Rings", y + 1.42 * spread(room(y, 3.28, 1.19, 5090), 1.54))


def slow():
    # Freeze a few individual guitar notes, smear the changing phases
    # across stereo and let them disappear under the real-time downstroke.
    r = np.random.default_rng(432)
    n = round(SR * 2.91)
    t = np.arange(n) / SR
    y = s.empty()
    source = s.part("Hand")
    for i, (b, peak, span, v, side) in enumerate(
        [
            (32, 2.91, 2.03, -31.75, -0.34),
            (40, 4.28, 1.68, -35.46, 0.39),
            (40, 6.6, 2.74, -33.8, -0.31),
            (48, 8.11, 2.25, -26.44, 0.18),
            (16, 10.35, 2.07, -35.74, -0.38),
            (24, 12.2, 2.97, -34.15, 0.54),
            (32, 15.02, 3.84, -24.42, 0.19),
            (40, 19.88, 2.26, -35.27, -0.51),
            (48, 23.69, 2.66, -35.42, 0.42),
            (56, 27.48, 2.56, -31.62, -0.44),
            (64, 30.69, 2.98, -26.96, 0.25),
        ]
    ):
        a = trim(s.cut(source, b + 0.04, b + 0.93).mean(1), 0.026, 0.11)
        # A cloud of close, quiet versions of the actual attack.
        convolve = []
        for chan in range(2):
            fir = r.standard_normal(n) * ease(t, 0, 0.08) * np.exp(-t * (2.17 + 0.27 * chan))
            x = fftconvolve(a, fir)
            convolve.append(x)
        chord = band(np.stack(convolve, axis=1), 231, 5390)
        # Rescale the *envelope* without a change of key.
        count = round((span + 0.96) * SR)
        h = np.arange(count) / SR
        x = np.zeros((count, 2), "f")
        for start in range(-SR // 3, count, SR // 2):
            j = r.integers(12000, 56000)
            put(x, trim(chord[j : j + SR], 0.48, 0.52), start / SR)
        amp = ease(h, 0.01, span) ** 1.72 * ease(h, span + 0.96, span - 0.01)
        x *= amp[:, None]
        note(y, x, peak - span, v, side)
    x = shift(y, 0.0023, 184)
    s.write("Diffuse", x + 0.83 * spread(room(x, 1.26, 0.97, 4260), 1.41))


if __name__ == "__main__":
    sun()
    drops()
    slow()
