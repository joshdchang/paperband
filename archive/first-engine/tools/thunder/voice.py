"""Hand placed note targets and a close, closed-mouth vocal guide."""

from dataclasses import replace

import numpy as np

from soundings.dsp import band, db, put, room, trim
from tools.sketch.afterglow import close_lead, performance
from tools.sketch.round_hum import RATE, blur, space
from tools.sketch.round_hum import sing as layer
from tools.tide.model import comp, fx, level

from .chart import PART, RAW, Q, at, blank, read, ride, write
from .topline import BRIDGE, CHORUS, END, LAST, MAP, SECOND, TIDE, VERSE, check


def clean(s):
    return s.strip("“”.,?!-").lower()


def sing(rows, low, mouth, edge, vol, seed):
    groups = [r.group() for r in rows]
    start = groups[0][0][0] - 0.34
    stop = groups[-1][-1][0] + groups[-1][-1][2] + 1.15
    line = performance(groups, [r.lean for r in rows], [r.colour for r in rows], start, stop - start, seed)
    t = start + np.arange(len(line.pitch)) / RATE
    weight = line.weight.copy()
    aperture = line.mouth.copy()
    for g in groups:
        for j, (s, p, d, word) in enumerate(g):
            w = clean(word)
            a, b = t.searchsorted([s - 0.09, s + d + 0.037])
            z = t[a:b] - s
            if w in (
                "a",
                "the",
                "to",
                "me",
                "in",
                "with",
                "an",
                "der",
                "er",
                "and",
                "ry",
                "gle",
                "dow",
                "ty",
            ):
                aperture[a:b] *= 0.73
                weight[a:b] *= 0.83
            if w in (
                "thun",
                "half",
                "how",
                "come",
                "draw",
                "hear",
                "breath",
                "pool",
                "turns",
                "wind",
                "one",
                "let",
                "clear",
                "did",
            ):
                aperture[a:b] *= 1.085
            if w in (
                "thun",
                "roll",
                "through",
                "time",
                "down",
                "you",
                "hour",
                "out",
                "town",
                "high",
                "dive",
                "pool",
                "ti",
                "hand",
                "sky",
                "line",
                "rain",
                "thing",
            ):
                aperture[a:b] *= 1 - 0.49 * np.clip((z / d - 0.76) / 0.205, 0, 1)
            if j and w:
                hold = (
                    0.035
                    if w
                    in (
                        "thun",
                        "through",
                        "clear",
                        "turns",
                        "sky",
                        "storm",
                        "half",
                        "come",
                        "time",
                        "geth",
                        "break",
                    )
                    else 0.022
                )
                weight[a:b] *= 1 - (0.59 if hold > 0.03 else 0.34) * np.exp(-(((z + 0.014) / hold) ** 2))
            if w == "thun":
                weight[a:b] *= 1 + 0.07 * np.exp(-(((z - 0.19) / 0.16) ** 2))
    line = replace(line, weight=blur(weight, 0.006), mouth=blur(aperture, 0.008))
    y = close_lead(line, low, mouth, edge)
    y *= db(vol + 0.4 - level(y))
    y = fx(y, comp(-16, 1.8, 21, 141))
    y *= db(vol - level(y))
    return trim(y, 0.02, 0.29)


TAKES = [
    ("v1", VERSE[:8], 0.205, 0.71, 0.17, -23.14),
    ("storm", VERSE[8:], 0.19, 0.75, 0.19, -21.72),
    ("chorus1", CHORUS, 0.15, 0.8, 0.21, -18.52),
    ("map", MAP[:8], 0.18, 0.73, 0.18, -22.76),
    ("drawing", MAP[8:], 0.24, 0.69, 0.15, -22.47),
    ("chorus2", SECOND, 0.145, 0.81, 0.21, -18.19),
    ("open", TIDE, 0.173, 0.8, 0.215, -21.27),
    ("minute", BRIDGE[:4], 0.235, 0.65, 0.16, -24.35),
    ("secret", BRIDGE[4:], 0.22, 0.7, 0.16, -23.01),
    ("return", LAST, 0.157, 0.77, 0.21, -18.17),
    ("ink", END, 0.23, 0.61, 0.135, -25.48),
]


def record():
    check()
    guide = blank()
    for name, rows, *settings in TAKES:
        dest = RAW / (name + ".wav")
        if not dest.exists():
            write(RAW, name, sing(rows, *settings, 664 + rows[0].bar * 3))
        y = read(RAW, name)
        if name == "open":
            y += room(band(y, 145, 3300), 3.45, 1.22, 4850) * 0.72
        if name == "ink":
            y += room(band(y, 166, 3380), 3.41, 1.17, 4580) * 0.66
        put(guide, y, rows[0].group()[0][0] - 0.34)
    ride(
        guide,
        [
            (8, -0.34),
            (11, 0.7),
            (15, -0.14),
            (16, -0.57),
            (18, 0.64),
            (19.8, -0.54),
            (20, 0),
            (26, 0.19),
            (27, -0.5),
            (30, 0),
            (34, 0.22),
            (37, 0.25),
            (38, -0.64),
            (39.75, -0.89),
            (40, 0.56),
            (41.72, 0.24),
            (42, 0),
            (49, 0.3),
            (50, -0.47),
            (53, 0.01),
            (54, -0.74),
            (56, 0.53),
            (58, 0.16),
            (59, -0.22),
            (60, -1.44),
            (61, -1.53),
            (61.68, -2.63),
            (62, -3.6),
            (63, -2.61),
            (63.9, -0.13),
            (64, 0.24),
            (68, 0.31),
            (70, 0.37),
            (71, -0.35),
            (72, 0.05),
            (73, 0.57),
            (74, -0.1),
        ],
    )
    write(PART, "Guide", guide)


def harmonies():
    voices = blank()
    seq = []

    def line(b, pan, vol, *notes):
        seq.append((b, pan, vol, notes))

    line(14, 0.44, -36.1, (1.47, 59), (2.63, 62), (3.26, 59), (3.61, 0))
    line(16, -0.44, -34.5, (1.98, 62), (3.78, 0))
    line(18, 0.5, -33.9, (0, 59), (1.44, 56), (2.04, 59), (3.19, 57), (4.31, 0))
    for i, lift in [(20, 0), (42, 1.2), (62, 1.56)]:
        if i != 62:
            line(i, -0.42, -33.9 + lift, (0.13, 62), (1.57, 59), (2.39, 0))
            line(i + 1, 0.44, -34.2 + lift, (-0.35, 59), (0.12, 61), (2.32, 0))
        line(i + 2, -0.42, -33.73 + lift, (0.07, 57), (1.14, 54), (2.12, 0))
        line(i + 2, 0.41, -32.07 + lift, (2.69, 59), (3.59, 62), (4.61, 61), (5.23, 59), (6.45, 0))
        line(i + 4, -0.53, -33.9 + lift, (0.08, 59), (1.57, 64), (2.49, 0))
        line(i + 5, 0.45, -32.71 + lift, (0.16, 59), (1.46, 59), (1.99, 62), (2.76, 0))
        line(i + 6, -0.47, -30.87 + lift, (-0.67, 61), (-0.33, 62), (0.16, 66), (1.67, 62), (2.46, 0))
        line(i + 7, 0.37, -33 + lift, (-1.06, 61), (-0.46, 59), (0.16, 57), (0.74, 57), (2.49, 0))
    line(33, 0.39, -34.4, (0.32, 62), (2.49, 0))
    line(36, -0.29, -35, (1.07, 59), (1.69, 62), (2.87, 0))
    line(40, -0.45, -36.2, (1.94, 64), (3.33, 61), (4.43, 0))
    line(50, 0.44, -31.8, (0.15, 62), (1.64, 59), (2.57, 59), (3.37, 62), (4.17, 64), (6.48, 0))
    line(50, -0.49, -33, (0.23, 59), (1.52, 55), (3.17, 57), (4.43, 61), (6.47, 0))
    line(52, 0.53, -30.8, (0.07, 66), (1.54, 66), (2.4, 62), (3.28, 59), (4.21, 57), (6.04, 0))
    line(52, -0.53, -32.4, (0.04, 62), (1.47, 62), (3.13, 59), (4.23, 54), (6.01, 0))
    line(56, -0.46, -36.3, (1.94, 62), (3.1, 0))
    line(58, 0.35, -35.1, (2.61, 64), (3.38, 59), (4.02, 0))
    line(64, -0.53, -32.6, (2.84, 62), (3.73, 66), (4.79, 62), (5.34, 59), (6.52, 0))
    line(68, 0.48, -32.8, (0.15, 62), (1.55, 57), (2.32, 0))
    line(70, 0.52, -30.36, (-0.78, 62), (-0.36, 64), (0.11, 67), (1.77, 66), (2.4, 0))
    line(70, -0.53, -31.73, (0.15, 62), (1.77, 62), (2.42, 0))
    line(71, -0.52, -32.3, (-1.03, 61), (-0.47, 59), (0.21, 61), (3.04, 0))
    line(74, 0.4, -38.27, (0.17, 55), (1.55, 59), (2.41, 57), (3.98, 54), (6.12, 0))
    for k, (i, pan, g, notes) in enumerate(seq):
        starts = at(i, notes[0][0]) - 0.32
        group = [(at(i, u), p, (v - u) * Q, "") for (u, p), (v, _) in zip(notes, notes[1:])]
        duration = at(i, notes[-1][0]) - starts + 0.36
        air = performance([group], [[66] * len(group)], [0.57], starts, duration, 664 + k, harmony=True)
        y = layer(air, 644 + k, opening=0.81, size=1.035 if pan > 0 else 0.978, edge=0.158)
        put(voices, y, starts, g - 20 * np.log10(y.std() + 1e-8) - 3.46, pan)
    print(PART, flush=True)
    write(PART, "Harmony", space(voices, 1.27))


if __name__ == "__main__":
    record()
    harmonies()
