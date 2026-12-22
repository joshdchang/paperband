"""Bare consonant rhythm and three moving vowels. No recorded voice."""

import numpy as np
from scipy.signal import resample_poly

from soundings.dsp import band, put, room, trim
from tools.halflight.desk import blank, ease, note
from tools.sketch.round_hum import RATE, blur
from tools.tide.model import bell, comp, fx, shelf

from .air import breath, scatter
from .chart import Q, s
from .leads import lane
from .words import ROWS

# Centre of the tongue, jaw, and where a long vowel closes.
ROUND = "know crows clothes coat road oh told cold goes notes blue two you through mouth".split()
FORWARD = "teeth me beak six teen same gate did please keep they hair little lit- change name five side eyes".split()
OPEN = "clap tap flat black laugh got cross down shut hair tell gap laugh sun head last".split()


def take(pts, style, r, scale, octave, back):
    start, a = lane(pts, r, style, back)
    t = start + np.arange(len(a.pitch)) / RATE
    knots = []
    tongue = []
    jaw = []
    v = a.weight.copy()
    pitch = a.pitch.copy() + octave * 12
    for j, (on, n, d, w, word) in enumerate(pts):
        mark = word.strip(".,!?").lower()
        front = 0.19 if mark in ROUND else 0.86 if mark in FORWARD else 0.49
        height = 0.88 if mark in OPEN else 0.43 if mark in FORWARD else 0.49 if mark in ROUND else 0.63
        height *= min(1.05, 0.0071 * w + 0.39)
        knots.extend([on - 0.034, on + 0.04, on + d * 0.54, on + d * 0.88])
        tongue.extend([0.31, front - 0.04, front, 0.21 if mark in ROUND else 0.51])
        jaw.extend([0.11, height * 0.84, height, 0.16 if mark in ROUND else height * 0.44])
        dt = t - on
        pitch += r.normal(-0.062, 0.066) * ease(dt, -0.04, 0.03) * ease(dt, d, d - 0.038)
        # Let voiced consonants carry pitch. The first little vowel in
        # 'what did you' is on its way down before 'did' comes around.
        if j:
            v += (0.061 if mark[0] in "sktpf" else 0.167) * np.exp(-(((dt + 0.009) / 0.038) ** 2))
        if d > 0.28 and w >= 76:
            pitch -= r.uniform(0.09, 0.27) * ease(dt, 0.066, 0.203) * ease(dt, d + 0.018, d - 0.04)
        if j == len(pts) - 1:
            pitch -= r.uniform(0.12, 1.19) * ease(dt, d - min(0.21, 0.52 * d), d - 0.024)
            if mark in ROUND:
                v *= 1 - 0.33 * ease(dt, d * 0.49, d * 0.92)

    def drift(sec):
        return scatter(r, len(t), sec, RATE)

    def up(x):
        return np.interp(np.arange(len(t) * 40) / 40, np.arange(len(t)), x).astype("f")

    y = blur(np.interp(t, knots, tongue), 0.024)
    x = blur(np.interp(t, knots, jaw), 0.019)
    p = blur(pitch, 0.012) + 0.072 * drift(0.052) + 0.028 * drift(0.006)
    f = 440 * np.exp2((p - 69) / 12)
    pressure = blur(v, 0.071)
    f1 = scale * (249 + 454 * x + 25 * pressure + 19 * drift(0.045))
    f2 = scale * (604 + 1430 * y + 52 * drift(0.071))
    f3 = scale * (2354 + 274 * y + 43 * drift(0.037))
    slope = 1.85 - 0.36 * pressure - 0.22 * x + 0.047 * drift(0.13)
    wave = np.cumsum(up(f), dtype="d") * np.pi / 8000 + r.uniform(-np.pi, np.pi)
    hs = []
    shifts = []
    for k in range(1, min(42, 1 + int(6850 / min(f)))):
        a = k * f

        def peak(c, w):
            return 1 / (1 + ((a - c) / w) ** 2)

        m = (
            0.032
            + 1.26 * peak(f1, 91)
            + 0.87 * peak(f2, 119)
            + 0.6 * peak(f3, 161)
            + 0.45 * peak(3320 * scale, 262)
            + 0.19 * peak(4310 * scale, 309)
        )
        m = m * (0.43 + 0.69 * x) + (0.12 + 1.1 * peak(279 * scale, 102)) * (1 - x) ** 2
        h = m * k ** (-slope) * ease(a, 7010, 6200)
        if k == 1:
            h += 0.094 + 0.22 * (1 - x)
        hs.append(h)
        shifts.append(-np.arctan((a - f1) / 94) - np.arctan((a - f2) / 127) - np.arctan((a - f3) / 161))
    level = blur(np.sqrt(np.sum(np.square(hs), axis=0)), 0.017)
    z = np.zeros(len(wave), "f")
    for k, (h, phase) in enumerate(zip(hs, shifts), 1):
        z += up(h / (0.063 + level) ** 0.98) * np.sin(k * wave + up(phase + 0.029 * k * x))
    # A trace of turbulent air only where the vowel reopens.
    air = r.normal(size=len(z)) * (0.23 + 0.77 * np.maximum(0, np.cos(wave + 0.66)))
    flow = (
        0.39 * breath(air, 796, 1570, 16000)
        + 0.69 * breath(air, 2170, 3510, 16000)
        + 0.39 * breath(air, 3792, 5700, 16000)
    )
    z += up(0.009 + 0.082 * np.maximum(0, v - blur(v, 0.035))) * flow
    z *= up(blur(v, 0.009) ** 0.94 * (1 + 0.045 * drift(0.009)))
    return start, trim(resample_poly(z, 3, 1), 0.008, 0.013)


def main():
    direct = s.empty()
    for j, row in enumerate(ROWS):
        pts = row.points()
        t0 = pts[0][0] - 0.147
        z = blank(pts[-1][0] + pts[-1][2] - t0 + 0.22)
        style = row.style
        loud = style in ("hook", "light", "echo")
        vol = {
            "close": -17.91,
            "light": -16.52,
            "hook": -16.01,
            "stop": -17.44,
            "echo": -16.41,
            "bounce": -16.51,
        }[style]
        for k, (scale, oct, g, pan, lag) in enumerate(
            [
                (0.964, 0, 0, 0, 0),
                (1.043, 0, -6.47 if loud else -11.13, -0.49, 0.019),
                (0.941, -1, -11.68 if loud else -14.51, 0.17, 0.009),
                (1.011, 0, -7.18, 0.52, 0.024),
            ]
        ):
            if k == 3 and not loud:
                continue
            r = np.random.default_rng(301 + j * 91 + k * 101)
            onset, tone = take(pts, style, r, scale, oct, k > 0)
            note(z, tone, onset - t0 + lag, g, pan)
        note(direct, z, t0, vol)
    x = fx(
        band(direct, 100, 8490),
        bell(318, -1.21),
        bell(1130, -0.95),
        shelf(2760, 1.03),
        comp(-20, 2.23, 11, 89),
    )
    space = s.empty()
    for d, db, pan in [
        (0.037, -17.67, 0.57),
        (0.073, -19.3, -0.48),
        (Q * 0.77, -20.91, 0.26),
        (Q * 1.54, -25.67, -0.43),
    ]:
        put(space, x[:, ::-1], d, db, pan)
    space = band(space, 289, 4140)
    s.write("Close", x + space + 0.69 * room(band(x + space, 287, 6020), 1.04, 0.78, 5970))


if __name__ == "__main__":
    main()
