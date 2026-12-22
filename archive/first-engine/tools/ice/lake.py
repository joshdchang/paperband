"""The same bent interval through the surface and from very close up."""

import numpy as np
from .score import DIR, SR, N, BEAT, bars, LAB, at
from tools.tide.model import (
    hz,
    fx,
    shelf,
    bell,
    dbnorm,
    filtered_noise,
    modes,
    controls,
    edge_env,
    comp,
)
from soundings.dsp import room, db, put, band, trim
from tools.tide.air import cluster
import soundfile as sf


def blank():
    return np.zeros((N, 2), "f")


def icicle(note, v, d, r):
    # A strip of spring steel on a box. Harmonics start out sounding like
    # the pluck and slowly expose the pitch. One tine buzzes more than the rest.
    n = round(SR * d)
    t = np.arange(n) / SR
    f = hz(note)
    rates = controls(n)
    x = np.array([1, 2.002, 2.981, 3.998, 5.57, 6.314, 7.98, 8.06, 9.699, 12.37])
    g = np.array([0.86, 0.46, 0.16, 0.11, 0.087, 0.088, 0.066, 0.034, 0.018, 0.014])
    g *= np.exp(-f * x / (2750 + v * 2700)) * r.uniform(0.84, 1.15, len(x))
    loss = np.array([3.58, 3.9, 6.4, 9.3, 31, 29, 22.2, 23, 34, 40])
    z = np.column_stack([f * x, g, loss, r.uniform(-2, 2, len(g))])
    shift = 10 * v * np.exp(-rates / 0.06) + 2.27 * np.sin(27 * rates + note)
    y = modes(n, z, np.exp2(shift / 1200))
    wood = modes(
        n,
        np.array(
            [
                [119, 0.28, 21, 0.5],
                [370, 0.11, 32, 2.4],
                [615, 0.2, 34, 0.035],
                [1207, 0.18, 86, 2.45],
                [1984, 0.14, 77, 1.1],
            ]
        ),
    )
    y += wood * (0.37 if note >= 70 else 0.64)
    y += filtered_noise(r, n, 2110, 11900) * np.exp(-t / 0.008) * 0.096
    return edge_env(y, 0.0023, min(0.186, d * 0.28)) * v**1.2


def tumbler():
    g = np.random.default_rng(4057)
    x = blank()

    def pick(q, p, v=0.77, gain=-13.0, pan=0.0, d=1.24):
        put(x, icicle(p, v, d, g), at(q) + g.uniform(-0.007, 0.009), gain, pan)

    # Tempt the ear with two fragments of the shape.
    for q, p, v, a in [
        (1.48, 73, 0.67, -0.32),
        (2, 71, 0.63, 0.44),
        (2.51, 69, 0.64, -0.21),
        (4, 66, 0.71, -0.31),
        (5.493, 71, 0.83, 0.42),
        (6.526, 68, 0.614, -0.36),
        (7, 64, 0.59, 0.12),
    ]:
        pick(q, p, v, -12.45, a)
    for base in [16, 104, 192]:
        # Deliberate negative space around the tops of the vocal lines.
        for j in range(4 if base != 192 else 2):
            q = base + 4 * j
            p = [
                (52, 61, 64, 57),
                (52, 59, 64, 56),
                (54, 62, 64, 57),
                (54, 62, 69, 57),
            ][j]
            for h, k, v in [(0, 0, 0.8), (1.5, 2, 0.66), (2.05, 1, 0.52), (3, 3, 0.77)]:
                if base == 192 and h in (2.05, 3):
                    continue
                pick(
                    q + h,
                    p[k],
                    v,
                    -12.75 if base == 192 else -13.94 if base == 104 else -16.7,
                    [-0.23, 0.49, -0.17, 0.21][k],
                )
    for b in bars:
        i = b.index
        q = i * 4
        if i in (4, 5, 6, 7, 26, 27, 28, 29, 48, 49, 57, 58, 72, 73):
            continue
        if (
            b.part.startswith("lift")
            or b.part == "bridge"
            or b.part == "break"
            or (i >= 30 and i <= 33)
            or (8 <= i <= 11)
        ):
            li = sorted(set(p for p in b.notes if p))
            for off, k, v in [
                (0, -3, 0.79),
                (0.477, -1, 0.41),
                (1.48, -2, 0.73),
                (2, -3, 0.58),
                (2.5, -2, 0.39),
                (3, -1, 0.68),
            ]:
                if off >= b.stop or i == 56 and off > 1.75:
                    continue
                if (i < 12 or i < 52 and i >= 48) and v < 0.53:
                    continue
                p = li[k]
                if p < 52:
                    p += 12
                if i in [10, 11, 12, 13, 34, 35, 52, 53, 54, 55, 56] and k == -1:
                    p += 12
                pick(
                    q + off,
                    p,
                    v,
                    -16.8
                    if i < 12
                    else -17.76
                    if i < 34
                    else -15.21
                    if i < 52
                    else -13.78,
                    0.48 if k == -1 else -0.34,
                )
    for i in (14, 36, 58):
        off = i * 4
        for add in (1, 3, 5):
            octave = 12 if (i == 58 and add == 5) else 0
            notes = [(61, 64, 69), (57, 61, 64), (61, 64, 69)][add // 2]
            for j, k, v in [
                (0.502, 2, 0.87),
                (0.971, 1, 0.53),
                (1.475, 0, 0.67),
                (2.49, 2, 0.48),
            ]:
                if add == 1 and i == 58:
                    continue
                pick(
                    off + 4 * add + j,
                    notes[k] + octave,
                    v,
                    -16.98 if i == 14 else -15.71,
                    [0.65, -0.42, -0.42][k],
                )
        for j, p, v in [(29, 71, 0.62), (29.481, 69, 0.63), (29.997, 68, 0.73)]:
            pick(off + j, p + 12, v, -15.48, 0.52)
    for q in (88, 176, 264):
        for k, p, v in [
            (0, 69, 0.86),
            (1.51, 73, 0.76),
            (1.99, 71, 0.74),
            (2.516, 69, 0.91),
            (4.031, 66, 0.78),
            (5.51, 71, 0.81),
            (7.515, 69, 0.67),
            (7.997, 71, 0.84),
            (9.54, 76, 0.83),
            (10, 73, 0.81),
            (10.49, 71, 0.842),
            (12.012, 69, 0.79),
        ]:
            if k >= 12 and q >= 176:
                continue
            pick(
                q + k,
                p + (12 if k < 6 and q != 176 else 0),
                v,
                -18.38 if q == 176 else -15.24,
                0.38 if k % 1 > 0.4 else -0.25,
            )
    air = room(band(x, 420, 8660), 2.33, 1.26, 6580)
    rev = blank()
    for delay, v, pan in [
        (0.747, -10.37, 0.66),
        (1.504, -14.99, -0.9),
        (2.263, -20.04, 0.43),
    ]:
        put(rev, band(x[:, ::-1], 359, 5400), delay * BEAT, v, pan)
    return fx(
        x + 0.71 * air + rev,
        bell(680, -1.71),
        shelf(2375, 1.67),
        comp(-21, 1.57, 14, 137),
    )


def ripple():
    # Light skates along a frozen sheet, with a gliding aftertone.
    g = np.random.default_rng(991)
    y = blank()
    for b in [188.55, 227.77]:
        for j in range(3):
            n = round(SR * g.uniform(0.54, 1.06))
            t = np.arange(n) / SR
            a = g.uniform(885, 1611)
            z = np.zeros(n, "f")
            for f, v, r in [
                (a, 1, 54),
                (a * 2, 0.55, 61),
                (a * 1.492, 0.67, 74),
                (a * 3.09, 0.29, 36),
            ]:
                phi = (
                    f
                    * (1 + 0.7 * np.exp(-t * 0.62))
                    * (0.16 + 0.92 * np.exp(-t * r * 0.25))
                )
                z += (
                    np.sin(np.cumsum(2 * np.pi / SR * phi))
                    * np.minimum(t * 137, 1)
                    * v
                    * np.exp(-t * 9.62)
                )
            z += filtered_noise(g, n, 740, 9370) * 0.44 * np.exp(-t * 21)
            put(
                y,
                edge_env(z, 0.0018, 0.279),
                at(b + j * 0.227 + g.uniform(0.02, 0.26)),
                -37.7 if j else -31.97,
                g.uniform(-0.81, 0.76),
            )
    return band(y + 0.94 * room(y, 2.61, 1.09, 5110), 224, 8800)


def arc():
    r = np.random.default_rng(9037)
    core = blank()

    def chord(q, d, ps, vol, soft=False, n=3):
        z = cluster(ps, d * BEAT, r, soft, n)
        put(core, z, at(q), vol + 22)

    chord(-0.34, 6.42, [50, 57, 64, 66, 73], -25.9, False, 4)
    chord(2.1, 5.98, [52, 59, 64, 68, 71], -24.45, False, 4)
    chord(5.05, 3.06, [52, 59, 64, 68, 76], -24.37)
    chord(9.56, 5.77, [52, 61, 64, 69], -32.46, True, 2)
    chord(24, 5.27, [50, 57, 64, 66], -38.3, True, 2)
    chord(38.875, 6.28, [54, 61, 64, 69], -36.82, True)
    for q in (56, 144, 232):
        k = (q - 56) // 88
        sv = [-0.84, 0.55, 1.17][k]
        chord(q - 12.1, 6, [50, 57, 62, 66], -33.3 + sv, True)
        chord(q - 8.31, 5.32, [47, 54, 57, 62, 66], -30 + sv)
        chord(q - 4.798, 3.66, [52, 59, 64, 69, 76], -27.51 + sv)
        if q != 232:
            chord(q - 0.089, 4.39, [50, 57, 62, 66, 69], -28.23 + sv, False)
        chord(q + 3.51, 5.18, [45, 52, 61, 64, 69], -30.06 + sv, True)
        chord(q + 7.744, 4.2, [52, 56, 64, 71], -30.16 + sv, False)
        chord(q + 11.41, 5.39, [54, 57, 61, 69], -33.34 + sv, True)
        chord(q + 15.778, 4.984, [50, 57, 62, 66, 69], -29.07 + sv)
        chord(q + 19.521, 5.364, [49, 57, 64, 69, 73], -30.52 + sv)
        chord(q + 23.92, 5.134, [52, 59, 64, 69, 71], -29.51 + sv)
        chord(q + 27.542, 3.1, [52, 59, 64, 68, 76], -26.01 + sv)
        # Brass-like swells stay below the returned guitar.
        chord(q + 31.67, 4.36, [50, 57, 66, 69], -27.8 + sv)
        chord(q + 35.299, 4.75, [49, 57, 64, 69], -30.21 + sv)
        chord(q + 39.63, 4.057, [52, 59, 64, 68, 71], -28.5 + sv)
        chord(q + 43.37, 3.78, [54, 61, 64, 69], -29.1 + sv)
    chord(115.93, 6.71, [50, 57, 62, 66], -35.7, True)
    chord(123.6, 6.91, [49, 56, 61, 64], -33.06, True)
    chord(198.6, 5.67, [49, 54, 61, 69], -35.28, True)
    chord(202.95, 5.11, [52, 56, 59, 64], -32.9)
    chord(206.95, 5.91, [47, 54, 57, 62, 66], -30.23)
    chord(211.5, 5.33, [50, 57, 66, 69], -28.76)
    chord(215.28, 4.65, [52, 57, 64, 69, 73], -27.21)
    chord(219.5, 5.41, [52, 59, 64, 68, 71], -25.59)
    chord(223.5, 4.67, [50, 57, 62, 66, 69, 76], -23.93)
    chord(227.07, 3.83, [50, 57, 62, 65, 69, 77], -24.92)
    chord(279.19, 4.89, [50, 57, 62, 66, 69], -26.5)
    chord(283.45, 4.49, [50, 57, 62, 65, 69], -27.44)
    # Rising thirds above the last chorus. Let the melody cross underneath.
    for q, d, tones, amp in [
        (235.87, 4.52, [64, 69, 73], -30.97),
        (239.81, 4.58, [68, 71, 76], -29.15),
        (243.71, 4.59, [69, 73, 78], -28.68),
        (247.62, 4.62, [69, 74, 78], -27.67),
        (251.54, 4.92, [69, 73, 76], -27.61),
        (255.62, 4.58, [69, 71, 76], -27.73),
        (259.75, 2.64, [68, 71, 76], -28.42),
    ]:
        chord(q, d, tones, amp, False, 3)
    # Use a quarter of the opening in the last breath, with no strings under the last chord.
    wet = room(core, 2.71, 1.28, 5450)
    y = band(0.61 * core + wet, 168, 5176)
    return fx(y, bell(430, -1.58), bell(1710, 0.78), shelf(2823, -1.67))


def turn():
    r = np.random.default_rng(438)
    y = blank()
    guitar = np.load(DIR / "picked.npy", mmap_mode="r")
    line = np.load(DIR / "line.npy", mmap_mode="r")
    for b, beats, level in [
        (2, 6.296, -24.93),
        (4, 1.5, -34.9),
        (8, 1.596, -34.21),
        (12, 3.655, -31.35),
        (14, 2.266, -32.07),
        (18, 2.4, -35.8),
        (22, 2.8, -31.3),
        (28, 2.2, -31.63),
        (34, 4.63, -29.61),
        (44, 1.734, -32.1),
        (52, 2.721, -31.734),
        (54, 2.632, -29.736),
        (56, 3.23, -27.163),
        (59, 1.721, -24.73),
        (66, 3.36, -29.82),
        (72, 2.06, -31.27),
    ]:
        k = round(SR * at(b * 4))
        n = round(SR * beats * BEAT)
        p = guitar[k : k + n] + 0.42 * line[k : k + n]
        x = band(p, 288, 7910)
        w = (0.264 * x + 0.921 * room(x, 3.17, 1.28, 6077))[::-1].copy()
        w = trim(dbnorm(w, level), beats * BEAT * 0.61, 0.022)
        put(y, w, at(b * 4 - beats) - 0.018)
    # Dispersive chirps. Let them sound close only in the break.
    y += ripple() * 0.713
    for q in [0, 193.86, 228]:
        d = 3.854 if q == 0 else 1.822
        n = round(d * SR)
        for p in [-0.76, 0.76]:
            w = filtered_noise(r, n, 394, 5531) + 0.576 * filtered_noise(r, n, 107, 324)
            put(y, edge_env(w, 0.3, 0.24) * db(-46.2), at(q), 0, p)
    return y


if __name__ == "__main__":
    for name, func in [("tine", tumbler), ("air", arc), ("tape", turn)]:
        z = func()
        print(name, z.std(), np.max(abs(z)), flush=True)
        np.save(DIR / (name + ".npy"), z.astype("f"))
        sf.write(LAB / (name + ".wav"), z, SR, "FLOAT")
