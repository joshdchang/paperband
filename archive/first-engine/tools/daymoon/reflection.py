"""Water excites tuned strings. Each crest comes back at the pitches of the hand."""

import sys

import numpy as np
import soxr
from scipy.signal import fftconvolve

from soundings import SR
from soundings.dsp import auto, band, db, put, room, spread, trim
from tools.halflight.colors import bend, source
from tools.halflight.desk import ease, norm, note, shift
from tools.tide.model import bell, comp, fx, hz, shelf

from .strings import ring, s


def lake():
    r = np.random.default_rng(732)
    # The chirr above the lapping sits close to B. Play the water a minor
    # third lower so the little bird falls near the opening G sharp.
    wave = soxr.resample(source("space/water.flac"), SR * 2 ** (-3 / 12), SR)
    wave = band(wave, 92, 7730)
    waves = trim(wave, 0.42, 2.91)
    y = s.empty()
    note(y, waves, 0, -31.47)
    note(y, trim(wave[5 * SR :][: 6 * SR, ::-1], 1.9, 2.24), s.at(61.42), -38.2)
    auto(
        y,
        [
            (0, -0.08),
            (1.66, 0.88),
            (2.62, -2.8),
            (4.07, 0.4),
            (6.66, 3.81),
            (8, 1.16),
            (9.4, -7.71),
            (14.5, -11.4),
            (29, -6.1),
            (32, 0.51),
            (34.56, 2.1),
        ],
    )
    s.write("Water", y)
    # The two ears have slightly different resonances. Use the shape and
    # timing of real splashes, keeping only the resonating response here.
    pool = s.empty()
    for ear in (0, 1):
        for j, p, floor, peak, a, b in [
            (1, 47, -28.86, -29, 0, 12),
            (2, 52, -26.56, -29, 0, 14),
            (4, 59, -30.11, -25.64, 0, 11),
            (4, 61, -36.18, -30.44, 0, 8.26),
            (5, 64, -31.94, -30.54, 0, 14.07),
            (5, 66, -33.21, -27.7, 1.26, 13),
            (5, 68, -37.41, -28.86, 2.67, 9.67),
            (5, 71, -41.33, -31.81, 0, 8.76),
        ]:
            src = wave[round(a * SR) : round(b * SR), ear]
            ir = ring(j, p, 3.73 if p < 62 else 3.19, 0.45, r, 0.2, True)
            response = fftconvolve(src, ir)
            response = band(response, hz(p) * 0.79, hz(p) * 1.83)
            response = trim(response, 0.54, 0.88)
            response = norm(response, peak)
            t = np.arange(len(response)) / SR + a
            env = ease(t, a, a + 0.92) * ease(t, b + 1.5, b - 0.74)
            val = np.interp(
                t,
                [a, a + 0.77, 3.71, 5.81, 7.46, 8.4, 14.0],
                [floor, floor, peak, peak - 1.1, peak - 0.64, peak - 4.9, peak - 8.66],
            )
            response *= env * db(val - peak)
            start = round(a * SR)
            pool[start : start + len(response), ear] += response
    x = fx(pool, bell(630, -1.6), comp(-23, 3.1, 41, 238))
    x = shift(x, 0.00151, 513)
    x += 1.03 * spread(room(band(x, 177, 2500), 3.27, 1.21, 4200), 1.19)
    s.write("Surface", x)


def strings():
    r = np.random.default_rng(1413)
    out = s.empty()

    def touch(t, j, p, d, g, pan, kind=True):
        a = ring(j, p, d, 0.43 if kind else 0.57, r, -0.08, kind)
        x = band(a, 95, 3160 if kind else 4780)
        note(out, x, t, g, pan)

    # A pair of natural harmonics brushed slowly. The first three
    # attacks are intentionally separated enough to hear the decay.
    for u, j, p, d, g, pan in [
        (0.72, 2, 52, 4.76, -27.6, -0.16),
        (0.791, 4, 59, 4.15, -26.91, 0.13),
        (0.858, 5, 64, 4.2, -23.55, 0.18),
        (1.675, 5, 71, 3.21, -27.26, -0.28),
        (3.37, 4, 59, 3.21, -31.12, 0.24),
        (4.318, 3, 56, 3.11, -29.2, -0.24),
        (4.42, 5, 64, 3.59, -27.54, 0.1),
        (6.223, 4, 59, 3.05, -29.62, -0.28),
        (7.315, 5, 66, 2.41, -27.99, 0.21),
    ]:
        touch(u, j, p, d, g, pan)
    for b, p, d, g in [
        (16.06, 64, 3.04, -27.88),
        (17.49, 71, 2.03, -25.73),
        (18.55, 68, 1.12, -27.42),
        (19.05, 66, 1.13, -28.14),
        (20.14, 64, 3.35, -26.88),
        (21.61, 59, 3.41, -29.61),
        (24.21, 64, 2.64, -28.02),
        (25.6, 71, 1.98, -28.31),
        (26.56, 68, 1.66, -30.12),
        (27.08, 66, 2.73, -26.18),
        (28.16, 64, 3.21, -27.36),
        (29.52, 59, 1.87, -28.81),
        (38.2, 64, 2.86, -32.98),
        (39.52, 71, 2.47, -31.13),
        (44.21, 64, 2.3, -32.82),
        (50.98, 64, 2.42, -31.67),
        (51.56, 71, 1.81, -32.84),
        (61.2, 59, 1.77, -30.05),
        (62.6, 66, 2.18, -31.41),
        (64, 52, 8.53, -31.4),
        (64.16, 59, 8.02, -29.4),
        (64.31, 64, 7.7, -25.9),
        (65.56, 71, 6.33, -30.84),
    ]:
        touch(
            s.at(b),
            5 if p >= 64 else 4 if p >= 59 else 2,
            p,
            s.span(b, d),
            g,
            0.28 if p != 71 else -0.14,
            b < 16 or b >= 62 or p >= 68,
        )
    dry = fx(out, bell(904, -2.43), shelf(1790, -2.76), comp(-24, 1.84, 26, 144))
    echo = s.empty()
    for dt, g, pan in [(0.073, -13.87, 0.71), (0.391, -15.24, -0.56), (0.774, -19.85, 0.55)]:
        put(echo, dry[:, ::-1], dt, g, pan)
    z = dry + band(echo, 359, 2940)
    z += 1.33 * spread(room(band(z, 260, 4810), 3.46, 1.21, 4430), 1.52)
    s.write("Harmonics", z)


def slide():
    y = s.empty()
    r = np.random.default_rng(422)

    def bow(t, p, ts, g, pan, attack, release):
        a = bend(p, ts, r, attack, release)
        x = band(a, 123, 3790)
        note(y, x, t, g, pan)

    # One long slide, still in motion when the low E arrives. Answer it
    # with a shorter, higher figure coming down over the second chord.
    bow(
        0.66,
        [57.47, 58.91, 59.03, 59.09, 61.01, 60.98],
        [0, 0.82, 1.92, 2.23, 2.54, 3.53],
        -25.53,
        -0.32,
        0.99,
        0.96,
    )
    bow(
        1.51,
        [67.31, 67.92, 68.05, 68.03, 66.07, 65.95, 64.04, 63.87],
        [0, 0.46, 0.96, 1.24, 1.51, 1.89, 2.41, 3.28],
        -24.87,
        0.27,
        0.69,
        0.86,
    )
    bow(4.08, [63.31, 64, 64.07, 64.02, 63.92], [0, 0.58, 1.86, 2.26, 3.43], -27.43, -0.21, 0.67, 1.19)
    bow(5.49, [58.72, 59.01, 61.1, 61.02, 61.02], [0, 0.58, 1.51, 2.39, 3.77], -24.57, 0.39, 1.49, 0.96)
    bow(6.33, [68.02, 68.1, 68.04, 67.97], [0, 1.19, 1.87, 2.64], -27.13, -0.23, 1.45, 0.64)
    for b, p, mid, g, pan in [
        (20.54, 64, 66, -29.39, -0.27),
        (25.24, 66, 64, -27.14, 0.31),
        (28.94, 59, 61, -29.03, -0.21),
        (37.42, 64, 66, -32.1, 0.36),
        (44.29, 64, 64, -32.51, -0.32),
        (48.23, 59, 61, -30.3, 0.38),
        (53.23, 64, 66, -31.71, -0.31),
        (59.48, 66, 64, -27.8, 0.33),
        (62.21, 59, 61, -26.2, -0.27),
        (64.77, 68, 66, -28.1, 0.21),
    ]:
        bow(
            s.at(b),
            [p - 0.18, p, p + 0.05, mid + 0.12, mid, mid - 0.06],
            [0, 0.64, 1.18, 1.71, 2.03, 3.21],
            g,
            pan,
            0.84,
            1.06,
        )
    side = s.empty()
    put(side, y[:, ::-1], 0.379, -12.21, -0.33)
    put(side, y, 0.769, -17.18, 0.51)
    x = fx(y + band(side, 201, 2090), bell(389, -0.74), shelf(1220, -2.56))
    z = spread(room(band(x, 182, 3380), 2.88, 1.27, 4100), 1.41)
    s.write("Bends", x + 1.48 * z)


if __name__ == "__main__":
    if "water" in sys.argv:
        lake()
    if "slide" in sys.argv:
        slide()
    if "notes" in sys.argv:
        strings()
