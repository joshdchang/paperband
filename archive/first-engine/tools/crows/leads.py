"""Springy closed-mouth verse, fast releases, very little vibrato. The
rhythmic reference is conversation. A few falsetto notes ring beyond a cut."""

import sys

import numpy as np

from soundings.dsp import band, put, room
from tools.halflight.desk import blank, ease, note
from tools.halflight.singers import vowel
from tools.sketch.round_hum import RATE, Airflow, blur, sing
from tools.tide.model import bell, comp, fx, shelf

from .chart import Q, at, gate, s
from .words import ROWS, verify


def lane(notes, rng, kind, wide=False):
    # Each consonant gets a little space before the pitched part.
    begin = notes[0][0] - 0.09
    stop = notes[-1][0] + notes[-1][2] + 0.107
    t = np.arange(round((stop - begin) * RATE)) / RATE + begin
    pitch = np.full_like(t, float(notes[0][1]))
    thrust = np.ones_like(t)
    amp = []
    jaw = []
    where = []
    light = kind == "light"
    clipped = kind in ("stop", "bounce")
    out = kind in ("hook", "light", "echo", "ah")
    slide = kind == "ah"
    for j, (a, n, d, w, token) in enumerate(notes):
        mark = token.strip("“”.,?!-").lower()
        u = t - a - rng.normal(0, 0.007 if wide else 0.0027)
        if j:
            prev = notes[j - 1][1]
            dy = n - prev
            duration = min(d * 0.65, 0.126 if slide else (0.038 + 0.0071 * abs(dy)) * (1.13 if light else 1))
            pitch += dy * ease(u, -duration * 0.56, duration * 0.44)
            pitch += np.sign(dy) * 0.092 * np.exp(-(((u - 0.048) / 0.044) ** 2))
            dip = (
                0.17
                if slide
                else 0.84
                if dy == 0 or mark[0] in "ktpbcs"
                else 0.59
                if mark[0] in "wyhdfghj"
                else 0.52
            )
            thrust *= 1 - dip * np.exp(-(((u + 0.014) / (0.021 if d < 0.3 else 0.027)) ** 2))
        else:
            pitch -= rng.uniform(0.43, 1.42) * np.exp(-np.maximum(u, 0) / 0.037)
            thrust *= ease(u, -0.008, 0.032 if d < 0.38 else 0.047)
        nod = (0.47 if w > 75 else 0.24) * np.exp(-(((u - 0.075) / 0.079) ** 2))
        pitch += nod * (0.53 if not slide else 0.2)
        peak = d >= 0.36 and (out or w >= 80)
        if peak:
            pitch += (
                0.077
                * ease(u, 0.18, 0.45)
                * ease(u, d, d - 0.11)
                * np.sin(2 * np.pi * (rng.uniform(4.95, 5.65) * u + 0.018 * u * u) + rng.random() * 6)
            )
        if j == len(notes) - 1:
            pitch -= (0.31 if light else 0.78 if kind in ("stop", "close", "bounce") else 0.45) * ease(
                u, d - min(d * 0.41, 0.12), d
            )
            last = d - (min(0.067, 0.18 * d) if not slide else 0.018)
            thrust *= ease(u, last, last - min(0.111 if out else 0.073, 0.32 * d))
        effort = (w / 100) ** 0.68
        v = 0.41 if light else 0.49 if slide else 0.55 if out else 0.48
        if mark in (
            "oh",
            "know",
            "crows",
            "cold",
            "coat",
            "goes",
            "road",
            "told",
            "note",
            "two",
            "blue",
            "you",
        ):
            v -= 0.12
        if mark in (
            "what",
            "tell",
            "laugh",
            "cross",
            "change",
            "got",
            "gap",
            "back",
            "black",
            "down",
            "tap",
            "clap",
        ):
            v += 0.12
        if mark in (
            "the",
            "a",
            "your",
            "they",
            "at",
            "on",
            "in",
            "it",
            "i",
            "of",
            "to",
            "is",
            "you",
            "as",
            "did",
            "an",
            "up",
            "ing",
            "er",
        ):
            v *= 0.79
        v *= min(1.35, effort * 1.16)
        peakpos = 0.23 if not light else 0.39
        where.extend([a + d * 0.03, a + d * peakpos, a + d * 0.67, a + d * 0.96])
        amp.extend(
            [
                effort * 0.79,
                effort,
                effort * (0.86 if not clipped else 0.7),
                effort * (0.69 if not clipped else 0.62),
            ]
        )
        jaw.extend([v * 0.42, v, v * 0.82, v * (0.27 if d > 0.32 else 0.57)])
    strength = np.interp(t, where, amp)
    open_ = np.interp(t, where, jaw)
    return begin, Airflow(blur(pitch, 0.0048), blur(thrust * strength, 0.006), blur(open_ * thrust, 0.009))


def print_line(dst, points, vol, pan, seed, kind, scale=1):
    start = points[0][0] - 0.13
    end = points[-1][0] + points[-1][2] + 0.29
    x = blank(end - start)
    for j, (tone, sz, side, dt, lvl) in enumerate(
        {
            "single": [(0, 0.954, 0, 0, 0), (1, 1.016, 0.25, 0.014, -11.5)],
            "light": [(0, 1.047, 0, 0, 0), (1, 1.065, -0.44, 0.016, -7.12), (0, 0.974, 0.47, 0.027, -8.13)],
            "hook": [(0, 0.983, -0.06, 0, 0), (1, 1.056, 0.47, 0.022, -7.34), (0, 0.94, -0.51, 0.016, -6.5)],
            "ah": [
                (1, 0.968, 0.22, 0.011, -3.1),
                (0, 1.079, -0.59, 0, -4.73),
                (1, 1.074, 0.55, 0.036, -4.86),
            ],
            "echo": [(1, 1.014, -0.41, 0, -3.82), (0, 0.962, 0.52, 0.023, -1.77)],
        }.get(kind, [(0, 0.961, -0.04, 0, 0), (1, 0.943, 0.23, 0.013, -9.85)])
    ):
        k = seed * 751 + 3 + j * 112
        rng = np.random.default_rng(k)
        a, f = lane(points, rng, kind, j > 0)
        y = (
            vowel(f, rng, sz * scale, amount=0.42)
            if tone
            else sing(f, k, size=sz * scale, opening=0.92, edge=0.18 if kind != "light" else 0.098)
        )
        note(x, y, a - start + dt, lvl, side)
    x = fx(x, bell(455, -1.29), bell(900, -1.31), shelf(1830, 3.67))
    note(dst, x, start, vol, pan)


def lead():
    verify()
    y = s.empty()
    side = s.empty()
    for j, row in enumerate(ROWS):
        pts = row.points()
        vol = {
            "light": -17.64,
            "hook": -16.41,
            "close": -18.28,
            "bounce": -17.28,
            "stop": -17.34,
            "echo": -17.52,
        }[row.style]
        vol += 0.53 if 52 <= row.bar < 68 or row.bar >= 76 else 0
        print_line(y, pts, vol, 0, 301 + j, row.style)
        if row.style in ("hook", "bounce", "light") or row.bar in (6, 10, 11, 13, 15, 38, 42, 44, 69):
            onset = 0 if row.bar in (28, 29, 44, 60, 61, 84, 85) else 1 if row.style == "hook" else -1
            if row.style == "hook" and row.bar in (20, 52, 76):
                onset = 3
            echoes = [(a + 0.019, n - 12, d, w, token) for a, n, d, w, token in pts[onset:]]
            print_line(
                side,
                echoes,
                vol - 12.84 if row.style != "hook" else vol - 11.39,
                0.083,
                503 + j,
                "single",
                0.91,
            )
    y = fx(band(y, 149, 9960), comp(-19, 2.71, 9, 69), bell(1410, 0.82), shelf(3110, 1.23))
    side = fx(band(side, 85, 5520), comp(-24, 2, 15, 92))
    # short lively wall reflections, almost no tail
    wet = s.empty()
    put(wet, y[:, ::-1], 0.054, -19.3, 0.63)
    put(wet, y, 0.096, -21.52, -0.59)
    y += band(wet, 261, 5350)
    y += 0.32 * room(band(y, 216, 5100), 0.62, 0.63, 5730)
    s.write("Voice", y + side)


def back():
    y = s.empty()

    def ad(b, pts, stop, level, pan, k):
        n = [
            (at(b, u), p, (v[0] - u) * Q, 84 if i % 2 == 0 else 67, "oh")
            for i, ((u, p), v) in enumerate(zip(pts, [*pts[1:], (stop,)]))
        ]
        print_line(y, n, level, pan, k, "ah", 0.99)

    # A clipped, octave-skipping reply, the same two notes as the whistle.
    for k, (b, v) in enumerate(
        [
            (0, -24.3),
            (1, -25.7),
            (3, -25.6),
            (7, -29.5),
            (11, -28.5),
            (15, -26.81),
            (23, -24.64),
            (35, -21.24),
            (39, -28.67),
            (43, -25.42),
            (47, -25.01),
            (55, -23.8),
            (67, -23.1),
            (70, -26.37),
            (79, -23.72),
            (90, -25.67),
        ]
    ):
        if b in (0, 1):
            ad(b, [(1.54, 61), (2.05, 57)], 2.63, v, 0.26 if b == 0 else -0.35, 683 + k)
        elif b in (35, 67):
            ad(b, [(-0.39, 64), (0.11, 61), (0.51, 57)], 1.27, v, 0.28, 683 + k)
        elif b == 3:
            ad(b, [(0.02, 61), (0.58, 56)], 1.47, v, -0.18, 683 + k)
        elif b == 90:
            ad(b, [(2.57, 61), (3.01, 57)], 3.89, v, 0.48, 683 + k)
        elif b in (23, 55, 79):
            ad(b, [(-0.18, 64), (0.31, 61), (1, 57)], 1.97, v, 0.38, 683 + k)
        else:
            ad(b, [(-0.09, 61), (0.42, 56)], 1.38, v, -0.38, 683 + k)
    for b in (20, 52, 76):
        ad(b + 1, [(0.17, 61), (0.87, 56), (1.54, 53)], 2.52, -27.85, 0.48, b + 99)
        ad(b + 2, [(1.59, 61), (2.7, 59), (3.34, 57)], 4.28, -25.32, -0.41, b + 100)
        ad(b + 6, [(0.07, 57), (1.17, 54)], 1.79, -28.7, 0.51, b + 101)
        ad(b + 8, [(1.55, 62), (2.38, 59)], 3.12, -26.3, -0.52, b + 102)
        ad(b + 9, [(1.52, 59), (2.42, 56)], 3.25, -26.78, 0.54, b + 103)
        ad(b + 13, [(1.14, 61), (2.19, 59)], 2.88, -26, -0.32, b + 104)
        ad(b + 14, [(0.86, 61), (1.6, 57), (2.13, 54)], 3.27, -24.31, 0.42, b + 105)
    for i, b in enumerate([12, 13, 44, 45, 72, 73]):
        pts = [(1.51, 62 if b % 2 == 0 else 59), (2.74, 59 if b % 2 == 0 else 56)]
        if b in (72, 73):
            pts = [
                (0.95, 66 if b == 72 else 68),
                (2.04, 66 if b == 72 else 68),
                (2.97, 62 if b == 72 else 63),
            ]
        ad(b, pts, 3.63, -29 if b < 52 else -25.6, -0.48 if i % 2 else 0.43, b + 202)
    x = fx(band(y, 155, 7700), shelf(3300, 0.75), comp(-22, 2.37, 17, 112))
    x += 0.74 * room(band(x, 266, 7120), 1.09, 0.81, 5080)
    s.write("Ohs", gate(x, -29))


if __name__ == "__main__":
    if "lead" in sys.argv:
        lead()
    if "back" in sys.argv:
        back()
