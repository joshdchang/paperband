"""The two-note descending call. Lips change the pitch, jaw moves with the breath."""

import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, resample_poly, sosfilt

from soundings.dsp import band, put, room, spread, trim
from tools.halflight.desk import blank, ease, note
from tools.tide.model import bell, comp, fx, shelf

from .chart import SR, Q, at, gate, s
from .leads import lane
from .words import ROWS


def breath(x, lo, hi, sr):
    a = sosfilt(butter(2, [lo, hi], btype="bandpass", fs=sr, output="sos"), x)
    return a / (a.std() + 1e-9)


def scatter(rng, n, h, rate):
    z = gaussian_filter1d(rng.normal(size=n), h * rate)
    return z / (np.std(z) + 1e-8)


def whistle(c, d, rng, small):
    t = np.arange(int((d + 0.086) * SR)) / SR
    rate = 500
    clock = np.arange(round((t[-1] + 0.04) * rate)) / rate

    def drift(h):
        return np.interp(t, clock, scatter(rng, len(clock), h, rate))

    p0 = c[0][1]
    pitch = p0 - rng.uniform(1.5, 3.25) * np.exp(-t / 0.028)
    amp = ease(t, 0, 0.033) * ease(t, d, d - 0.066)
    for i, (when, n) in enumerate(c[1:]):
        leap = n - c[i][1]
        age = t - when
        pitch += leap * ease(age, -0.061, 0.042) + np.sign(leap) * 0.244 * np.exp(
            -(((age - 0.034) / 0.042) ** 2)
        )
        amp *= 1 - 0.57 * np.exp(-(((age + 0.017) / 0.023) ** 2))
    pitch += 0.082 * drift(0.024) + 0.05 * drift(0.004) + 0.146 * np.sin(t * 37) * ease(t, 0.141, 0.41)
    pitch -= rng.uniform(0.83, 2.85) * ease(t, d - 0.076, d + 0.016)
    pitch += small
    freq = 440 * np.exp2((pitch - 69) / 12)
    phase = np.cumsum(freq * 2 * np.pi / SR)
    tone = np.sin(phase) + 0.079 * np.sin(2 * phase + 0.03) + 0.015 * np.sin(3.007 * phase + 0.11)
    air = rng.normal(size=len(t))
    y = amp * (tone + 0.081 * breath(air, 1450, 3840, SR)) * (1 + 0.057 * drift(0.013))
    y += 0.066 * breath(air, 3760, 8500, SR) * ease(t, 0, 0.025) * ease(t, d * 0.42, 0.042)
    return trim(y, 0.011, 0.026)


def calls():
    r = np.random.default_rng(89)
    a = s.empty()

    def pair(b, u, notes, d, v, pan):
        for j in range(2):
            y = whistle([(when * Q, n) for when, n in notes], d * Q, r, 0.078 if j else -0.036)
            note(a, y, at(b, u) + 0.021 * j, v - 8.8 * j, pan if not j else -0.6)

    D = [(0, 85), (0.52, 81)]
    for b, u, g, p in [
        (0, 0.24, -23.16, -0.19),
        (1, 1.45, -23.5, 0.25),
        (3, -0.49, -24.5, -0.13),
        (7, 1.93, -30.2, 0.43),
        (13, 3.19, -31.83, 0.5),
        (23, 0.14, -25.6, 0.31),
        (26, 1.39, -25.16, -0.25),
        (30, 3.02, -29.4, 0.36),
        (35, -0.42, -22.6, 0.23),
        (38, 2.64, -28.02, 0.49),
        (42, 2.67, -31.91, 0.39),
        (55, 0.17, -25.37, 0.48),
        (58, 1.33, -25.14, -0.34),
        (62, 3.06, -28.8, 0.4),
        (67, -0.46, -22.54, 0.26),
        (69, 1.95, -27.51, -0.4),
        (74, 2.29, -26.1, -0.17),
        (79, 0.18, -24.35, 0.44),
        (82, 1.41, -26.11, -0.21),
        (86, 3.11, -28.11, 0.45),
        (91, -0.49, -22.06, 0.26),
    ]:
        pair(b, u, D, 1.29 if b in (0, 1, 35, 67, 91) else 1.04, g, p)
    for b in (0, 2, 33, 65, 89):
        if b == 0:
            pair(b, 2.78, [(0, 81), (0.43, 85), (0.77, 88)], 1.27, -26.61, 0.37)
        if b == 2:
            pair(b, 0.27, [(0, 83), (0.55, 78), (1.16, 81)], 1.87, -26.34, 0.08)
        if b > 3:
            pair(b, 2.78, [(0, 80), (0.42, 83), (0.74, 85), (1.19, 81)], 1.94, -25.54, 0.42)
    echo = s.empty()
    put(echo, a[:, ::-1], Q * 0.752, -15.8, -0.59)
    put(echo, a, Q * 1.49, -19.81, 0.71)
    x = fx(a, bell(1070, -1.3, 1.79), shelf(2120, -1.51), comp(-18, 2.2, 8, 66))
    x += band(echo, 559, 3130)
    x += 0.72 * spread(room(x, 1.12, 0.89, 4460), 1.22)
    s.write("Teeth", gate(x, -30))


def mouth(guide, rng, size, shine):
    sr = 16000
    length = len(guide.pitch)
    span = np.arange(length * 40) / 40

    def up(x):
        return np.interp(span, np.arange(length), x).astype("f")

    def flutter(h):
        return scatter(rng, length, h, 400)

    v = guide.weight
    op = guide.mouth
    p = guide.pitch + 0.061 * flutter(0.052) + 0.022 * flutter(0.009)
    f = 440 * np.exp2((p - 69) / 12)
    phase = np.cumsum(2 * np.pi / sr * up(f)) + rng.uniform(0, 6.28)
    env = np.clip(op * 1.26 + v * 0.13 + 0.06 * flutter(0.091), 0, 1)
    tone = np.zeros_like(phase)
    center = size * (262 + 177 * env + 13 * flutter(0.06))
    lip = size * (980 + 267 * env + 68 * flutter(0.085))
    top = size * (2440 + 214 * env + 22 * flutter(0.13))
    # A broad nasal notch. Let more of the third band through on clipped
    # vowels to keep the tune audible over bright right hand attacks.
    for k in range(1, min(45, 1 + int(7160 / min(f)))):
        y = k * f

        def bandpass(mid, w):
            return w**2 / (w**2 + (y - mid) ** 2)

        m = (
            0.065
            + bandpass(center, 112) * 0.64
            + bandpass(lip, 155) * 0.63
            + bandpass(top, 218) * 0.77
            + bandpass(3360 * size, 259) * 0.46
            + bandpass(4400 * size, 283) * 0.23
        )
        if k == 1:
            m = m * 0.54 + 0.454
        if k == 2:
            m *= 0.62 + 0.062 * env
        m *= 1 - (0.56 - 0.21 * env) * bandpass(698 * size, 130)
        m *= k ** (-1.71 + 0.57 * env + 0.19 * v + shine)
        m *= ease(y, 6900, 6090)
        phi = -np.arctan((y - center) / 105) - np.arctan((y - lip) / 160) - np.arctan((y - top) / 231)
        tone += up(m) * np.sin(phase * k + up(phi))
    pulses = np.square(np.maximum(0.0, np.cos(phase + 0.041)))
    x = rng.normal(size=len(tone)) * (0.35 + 0.65 * pulses)
    flow = (
        0.45 * breath(x, 790, 1405, sr) + 0.62 * breath(x, 2210, 3390, sr) + 0.4 * breath(x, 4150, 5720, sr)
    )
    dynamic = np.maximum(0, v - gaussian_filter1d(v, 14))
    tone += up(0.012 + 0.058 * dynamic) * flow
    tone *= up(v**0.88 * (1 + 0.062 * flutter(0.012)))
    return trim(resample_poly(tone.astype("f"), 3, 1), 0.009, 0.033)


def main():
    y = s.empty()
    for j, row in enumerate(ROWS):
        pts = row.points()
        t0 = pts[0][0] - 0.157
        z = blank(pts[-1][0] + pts[-1][2] - t0 + 0.22)
        vol = {
            "close": -18.27,
            "light": -17.27,
            "hook": -16.02,
            "stop": -17.35,
            "echo": -17.27,
            "bounce": -16.96,
        }[row.style]
        for k, (scale, g, pan, lag) in enumerate(
            [(0.968, 0, 0, 0), (1.06, -7.92, -0.32, 0.014), (0.899, -15.7, 0.16, 0.023)]
        ):
            r = np.random.default_rng(8192 + j * 235 + k * 33)
            start, source = lane(pts, r, row.style, k == 1)
            if k == 2:
                source.pitch -= 12
                g += 3.57 if row.style in ("hook", "bounce") else -3.8
            y0 = mouth(source, r, scale, 0.06 if k == 1 else -0.037)
            note(z, y0, start - t0 + lag, g, pan)
        note(y, z, t0, vol, 0.021)
    y = fx(band(y, 115, 8300), bell(310, -0.92), bell(908, -1.1), shelf(2090, 2.26), comp(-20, 2.12, 14, 78))
    wet = s.empty()
    put(wet, y[:, ::-1], 0.041, -18.8, -0.43)
    put(wet, y, 0.079, -21.9, 0.55)
    x = y + 0.37 * room(band(y, 314, 5900), 0.73, 0.67, 5480) + band(wet, 246, 4750)
    s.write("Mouth", x)


if __name__ == "__main__":
    if "calls" in sys.argv:
        calls()
    if "main" in sys.argv:
        main()
