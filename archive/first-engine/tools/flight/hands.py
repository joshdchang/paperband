"""Phrased voicings for steel, a high second take and two electric players."""

import numpy as np
from scipy import signal
from soundings.dsp import band, put, room
from tools.tide.model import (
    SR,
    N,
    zeros,
    at,
    bars,
    fx,
    bell,
    comp,
    shelf,
    reflections,
    add1,
    timeline,
)
from tools.tide.strings import voicing, wood, OPEN
from tools.tide.player import strokes
from .wire import render_string, finger


def acoustic_arm(i):
    # Weight, speed and changes of direction belong to a whole gesture.
    # The wrist completes the rest of each movement even if only two strings sound.
    patterns = [
        [
            (0, 1, 5, 0.98),
            (0.955, 2, 4, 0.61),
            (1.5, 5, 3, 0.58),
            (2.46, 5, 3, 0.46),
            (2.98, 1, 4, 0.73),
            (3.51, 4, 3, 0.39),
        ],
        [
            (0.016, 1, 4, 0.78),
            (0.97, 1, 4, 0.61),
            (1.48, 5, 3, 0.59),
            (1.98, 2, 3, 0.41),
            (2.47, 5, 4, 0.32),
            (3, 2, 5, 0.64),
        ],
        [
            (0, 1, 4, 0.89),
            (1, 2, 5, 0.57),
            (1.49, 5, 3, 0.55),
            (2.5, 5, 3, 0.63),
            (3, 2, 4, 0.52),
            (3.49, 4, 3, 0.37),
        ],
        [
            (0.01, 0, 4, 0.92),
            (0.98, 2, 4, 0.48),
            (1.5, 5, 4, 0.57),
            (2.49, 5, 3, 0.61),
            (3, 2, 4, 0.56),
        ],
        [
            (0, 1, 4, 0.82),
            (0.98, 2, 4, 0.57),
            (1.5, 5, 4, 0.47),
            (2.52, 4, 3, 0.38),
            (3, 2, 4, 0.54),
        ],
        [
            (-0.085, 1, 4, 0.77),
            (1, 2, 4, 0.51),
            (1.5, 5, 4, 0.46),
            (2, 2, 3, 0.39),
            (2.49, 4, 3, 0.35),
            (3.02, 2, 4, 0.57),
        ],
        [
            (0, 1, 3, 0.94),
            (0.52, 4, 4, 0.39),
            (1.0, 2, 5, 0.63),
            (1.54, 5, 4, 0.47),
            (2.51, 5, 3, 0.57),
            (3.04, 2, 4, 0.61),
        ],
        [
            (0.012, 2, 5, 0.78),
            (1.47, 4, 3, 0.48),
            (2.03, 2, 5, 0.56),
            (3.45, 5, 4, 0.38),
        ],
    ]
    if i < 12:
        return patterns[i] if i < 8 else patterns[(i - 7) % 4]
    if i in (29, 30, 31, 32, 33, 34, 35):
        return patterns[i % 4 + 4]
    if i in (15, 37):
        return [(0, 1, 5, 0.84)]
    if i in (46, 47, 48, 49, 51):
        return []
    if i == 50:
        return [
            (0, 1, 3, 0.45),
            (0.99, 2, 4, 0.53),
            (1.48, 5, 3, 0.42),
            (2, 1, 4, 0.62),
            (2.99, 2, 4, 0.71),
        ]
    return strokes(i)


def plan(n, take):
    rng = np.random.default_rng(6802 + take)
    parts = [[] for _ in range(6)]
    floor = np.zeros(n, "f")
    previous = voicing("F")
    for i, b in enumerate(bars):
        q = 4 * i
        if at(q) >= n / SR:
            break
        chord = voicing(b["chord"])
        if i == 2:
            chord = [41, 48, 55, 60, 60, 65]
        if i == 3:
            chord = [41, 48, 53, 57, 60, 65]
        join = at(q + b["cut"])
        if i == 63:
            join = n / SR - 0.22
        if i and sum(p != v for p, v in zip(chord, previous)) >= 2:
            if i in [
                4,
                6,
                9,
                12,
                15,
                17,
                23,
                25,
                28,
                31,
                34,
                36,
                39,
                41,
                44,
                50,
                53,
                58,
                60,
                62,
            ]:
                finger(
                    floor,
                    at(q) - rng.uniform(0.021, 0.084),
                    rng.uniform(0.086, 0.19),
                    rng,
                    rng.uniform(0.97, 2.76),
                )
        if take:
            if not (8 <= i < 15 or 16 <= i < 27 or 32 <= i < 46 or 52 <= i < 62):
                continue
            seq = (
                [(0, 1, 5, 0.81), (1.49, 5, 3, 0.51), (3.02, 2, 5, 0.56)]
                if i % 2 == 0
                else [(0, 2, 5, 0.83), (2.49, 5, 3, 0.57)]
            )
            if i in (16, 52):
                seq = [(2, 1, 5, 0.96), (3.01, 3, 5, 0.61)]
            if i < 12 or 32 <= i < 36:
                seq = seq[:1]
        else:
            seq = acoustic_arm(i)
        gesture = float(np.sin(i * 1.38 + 0.51))
        for j, (beat, lo, hi, v) in enumerate(seq):
            if beat >= b["cut"] - 0.025:
                continue
            up = lo > hi
            direction = -1 if up else 1
            _brush = (0.42 if take else 0.52) + rng.uniform(-0.16, 0.18)
            target = (
                at(q + beat) + 0.009 * gesture + 0.0023 * np.sin(0.72 * q + beat * 1.73)
            )
            if take:
                target += rng.uniform(0.004, 0.027)
            strings = [s for s in range(lo, hi + direction, direction) if chord[s]]
            # A downstroke accelerates from the bass and glances off the first
            # string. A return stroke has a flatter path and less penetration.
            t = target + (0.004 if up else -0.025) + rng.uniform(-0.006, 0.006)
            pace = (
                rng.uniform(0.0094, 0.0178)
                * (0.77 if up else 1.0)
                * (1.23 if j == 0 and i < 12 else 0.97)
            )
            loc = rng.uniform(0.152, 0.222) + 0.02 * gesture + 0.015 * int(up)
            hand = np.exp(0.065 * np.cos(i * 0.64 + 2.1 * beat))
            depth = rng.uniform(-0.05, 0.04)
            for line, s in enumerate(strings):
                nt = chord[s]
                if take and s < 4:
                    nt += 12
                if not take and i in (1, 9, 35) and beat > 2.3 and s == 4:
                    nt += 2
                vel = (
                    v
                    * hand
                    * (1 + depth)
                    * rng.uniform(0.89, 1.11)
                    * (0.67, 0.76, 0.92, 0.92, 0.92, 0.78)[s]
                )
                if up and s < 4:
                    vel *= 0.71
                if j > 0 and (line == len(strings) - 1 and s == 5):
                    vel *= 0.86
                let = join
                if i < 63 and b["cut"] == 4:
                    nxt = voicing(bars[i + 1]["chord"])[s]
                    if nxt == chord[s] and i not in [45, 49]:
                        let += 1.46 if nt == OPEN[s] else 0.56
                    elif nt == OPEN[s]:
                        let += 0.112
                    else:
                        let -= rng.uniform(0.038, 0.119)
                elif i != 63:
                    let -= rng.uniform(0.01, 0.082)
                if let - t < 0.026:
                    continue
                path = []
                if (
                    not take
                    and i in (1, 3, 7, 11, 14, 28, 33, 35, 61)
                    and j == 0
                    and s in (2, 3)
                    and nt > OPEN[s]
                ):
                    path = [
                        (0, -1.96),
                        (0.087, -1.95),
                        (0.103, -0.94),
                        (0.116, 0.16),
                        (0.161, 0.0),
                    ]
                damping = 0.93 if s >= 3 else 1.17
                if i in (7, 11, 28, 31) and beat > 1.7 and s < 4:
                    damping = 2.65
                if beat > 3 and i in (14, 22, 27, 36, 45, 59):
                    damping = 6.62
                parts[s].append((t, nt, vel, loc + 0.005 * s, up, let, path, damping))
                t += pace * (1.16 - line * 0.086) * rng.uniform(0.81, 1.12)
        previous = chord
    return parts, floor


def steel(n=N, take=False):
    parts, scrape = plan(n, take)
    body = zeros(n)
    air = zeros(n)
    for s, events in enumerate(parts):
        x, noise = render_string(events, s, n, 808 + s + take * 88)
        # Light saddle and fret contact compressed under the stroke.
        x += band(np.tanh(x * 2.4) - x * 2.4, 1060, 9680) * 0.052
        put(body, x, 0, 0, (s - 2.5) * 0.136)
        put(air, noise, 0.00022, -0.66, (s - 2.5) * -0.071)
        add1(body[:, s % 2], 0.00057 + 0.00008 * s, x, 0.227)
    put(air, scrape, 0, -0.32, 0.17)
    x = wood(body + 0.71 * air) + 0.47 * air
    # A small fraction of the soundboard movement drives sympathetic
    # modes. Undamped courses decay after the pick has left the last string.
    h = timeline(0.63)
    ir = np.zeros_like(h)
    for p in OPEN:
        for j in [1, 2, 3, 4, 6]:
            f = 440 * 2 ** ((p - 69) / 12) * j
            ir += (
                np.exp(-(8 + 2.31 * j) * h)
                * np.sin(np.pi * 2 * h * f)
                * 0.000127
                / (j**0.46)
            )
    x += signal.oaconvolve(body, ir[:, None], axes=0)[:n]
    # The radiated pressure is proportional to bridge velocity above the
    # principal air mode. Keep the plectrum noise outside the box low pass.
    x = fx(
        x * 0.165,
        bell(166, -3.3),
        bell(234, 1.56),
        bell(305, 1.24, 1.33),
        bell(479, -5.31),
        bell(779, -5.14),
        shelf(1760, 2.14),
        bell(1627, -1.7),
        bell(4516, 7.37, 1.08),
        shelf(8330, -4.77),
        comp(-19, 2.19, 16, 156),
    )
    y = np.zeros(n, "f")
    add1(y, 0.00207, x[:, 0], 0.31)
    add1(y, 0.00441, x[:, 1], -0.22)
    x[:, 0] += y
    x[:, 1] -= 0.73 * y
    return (
        x + 1.18 * reflections(x) + 0.438 * room(band(x, 138, 7500), 1.38, 1.09, 7150)
    )


def neck(n, second):
    fingers = [[] for _ in range(6)]
    roomtone = np.zeros(n, "f")
    rng = np.random.default_rng(31971 + second)

    def voice(s, t, p, v, end, curve=(), pos=0.19, loss=0.75):
        if end - t < 0.03:
            return
        fingers[s].append((t, p, v, pos, False, end, curve, loss))

    def change(q, s, p, v, d, bend, offset=0.0, attack=0.09):
        # One attack, then a slide and vibrato rather than a new pick on each pitch.
        t = at(q) + offset
        path = [(0, -attack), (0.054, 0.08), (0.12, 0)]
        for a, b in bend:
            path.append((at(q + a) - at(q), b - p))
        voice(s, t, p, v, at(q + d) - 0.008, path, 0.181, 0.49)

    for i, b in enumerate(bars):
        q = 4 * i
        if at(q) > n / SR:
            break
        if i < 4 or i in (46, 47, 51, 62, 63):
            continue
        big = b["section"] in ("flood", "crest")
        if second and (
            i
            in (
                4,
                5,
                7,
                11,
                14,
                15,
                24,
                25,
                26,
                27,
                28,
                29,
                31,
                32,
                33,
                35,
                37,
                45,
                48,
                49,
                60,
                61,
            )
            or (not big and i < 12)
        ):
            continue
        if i in (48, 49) and not second:
            continue
        start = 2.0 if i in (16, 52) else 0
        seq = voicing(b["chord"])
        if i in (6, 9, 13, 17, 22, 28, 38, 40, 45, 54, 60) and not second:
            finger(
                roomtone,
                at(q) - rng.uniform(0.002, 0.039),
                rng.uniform(0.104, 0.206),
                rng,
                3.59,
            )
        if second:
            strings = [s for s in [3, 4, 5] if seq[s]]
            if i % 3 == 0:
                strings = strings[1:]
        else:
            strings = [s for s in (0, 1, 2, 3, 4, 5) if seq[s]]
            strings = strings[1:] if i in (4, 12, 17, 39, 53) else strings[:5]
            if not big and i % 2:
                strings = strings[1:4]
        t = (
            at(q + start)
            + (0.018 if second else -0.033 if not big else -0.019)
            + rng.uniform(-0.014, 0.01)
        )
        impact = (1.07 if big else 0.91 if i % 2 == 0 else 0.64) * (
            0.77 if second else 1.0
        )
        if b["section"] == "rise":
            impact *= 0.88
        if i in (15, 27, 37):
            impact = 0.61
        # On the quieter bars the high string arrives much later than the low chord.
        if i in (5, 7, 10, 11, 30, 33, 35):
            t += 0.025
        speed = rng.uniform(0.012, 0.025) if big else rng.uniform(0.017, 0.037)
        for j, s in enumerate(strings):
            p = seq[s]
            cutoff = at(q + b["cut"]) + (0.06 if b["cut"] == 4 else -0.01)
            if i < 63 and b["cut"] == 4 and voicing(bars[i + 1]["chord"])[s] == p:
                cutoff += 0.73
            if i in (4, 6, 12, 30, 34) and s == strings[-1]:
                t += 0.081
            rel = (0.0, 0.04, 0.09, 0.156)[min(j, 3)] * int(i % 3 == 1)
            t1 = t + rel
            velocity = impact * rng.uniform(0.71, 0.94) * (0.90 if s == 5 else 1.0)
            path = [(0, -0.061), (0.062, 0.015), (0.14, 0)]
            if (
                s == strings[-1]
                and i in (5, 8, 14, 19, 25, 30, 42, 44, 54, 57)
                and p >= OPEN[s] + 2
            ):
                path = [
                    (0, -1.94),
                    (0.081, -1.82),
                    (0.125, -0.76),
                    (0.149, 0.17),
                    (0.204, 0),
                ]
            if j == len(strings) - 1 and not big:
                path += [(0.5, 0.036), (0.8, 0.115), (1.14, 0)]
            voice(s, t1, p, velocity, cutoff, path, rng.uniform(0.133, 0.221), 0.81)
            t += speed * rng.uniform(0.61, 1.4)
        if big and start == 0 and b["cut"] > 3.51:
            if second and i % 2 == 0:
                change(q + 2.51, 4, seq[4], 0.54, 1.43, [], 0.014, 0.49)
            if not second:
                ch = [s for s in [4, 3, 2] if seq[s]]
                for k, s in enumerate(ch[: 2 if i % 2 else 3]):
                    t = at(q + (2.47 if i % 2 else 1.48)) + 0.012 * k
                    fingers[s].append(
                        (
                            t,
                            seq[s],
                            rng.uniform(0.37, 0.58),
                            0.183,
                            True,
                            at(q + 3.994),
                            [],
                            1.02,
                        )
                    )
    if second:
        # Answer only at the end of a sung thought, including a pair of notes
        # allowed to droop together after the fretting hand relaxes.
        change(
            12.49,
            4,
            65,
            0.51,
            3.42,
            [(0.69, 65), (0.94, 67), (1.26, 67), (1.49, 69), (3.3, 68.89)],
        )
        change(
            21.15, 4, 65, 0.53, 2.08, [(0.68, 65), (0.86, 64), (1.32, 64), (1.49, 62)]
        )
        change(
            26.95,
            5,
            67,
            0.62,
            4.43,
            [(0.52, 67), (0.83, 70), (0.98, 70.12), (1.42, 70), (3.58, 69.95)],
        )
        change(
            39.44, 4, 67, 0.47, 2.07, [(0.45, 67), (0.52, 65), (0.82, 65), (1.58, 62)]
        )
        change(54.28, 4, 62, 0.49, 2.73, [(0.43, 62), (0.71, 65), (2.68, 65.02)])
        for q in [95.5, 239.5]:
            # A stretched version of the refrain handed to the guitar.
            change(
                q,
                4,
                69,
                0.74,
                1.993,
                [(0.11, 69), (0.45, 72), (0.64, 72.06), (1.62, 72), (1.937, 69)],
            )
            change(
                q + 1.98,
                5,
                69,
                0.66,
                1.37,
                [(0.34, 69), (0.5, 67), (0.89, 67), (1.02, 65)],
            )
            change(
                q + 3.46,
                4,
                74,
                0.74,
                2.617,
                [(0.72, 74.04), (0.97, 72), (1.26, 72), (1.49, 69), (2.51, 69)],
            )
        change(103.52, 4, 62, 0.67, 2.68, [(0.66, 62), (0.95, 67), (2.4, 67)])
        change(108.03, 5, 70, 0.62, 1.71, [(0.5, 70), (0.85, 68), (1.51, 68)])
        change(
            128.62, 4, 69, 0.48, 1.77, [(0.27, 69), (0.38, 67), (0.57, 67), (0.73, 65)]
        )
        change(140.13, 5, 65, 0.46, 2.64, [(0.49, 65), (0.67, 70), (2.42, 69.86)])
    for s in fingers:
        s.sort(key=lambda t: t[0])
    return fingers, roomtone


def electric(n=N, second=False):
    parts, handling = neck(n, second)
    x = np.zeros(n, "f")
    fret = np.zeros(n, "f")
    for s, v in enumerate(parts):
        y, noise = render_string(v, s, n, 889 + s + 66 * second, mag=True)
        x += y
        fret += noise
    # Inductive pickup, small preamp and cone. The amp compresses the
    # initial transient. Quiet playing retains a clean tail.
    x = band(x + 1.09 * fret + 1.29 * handling, 79, 7350)
    x = fx(
        x * 0.227,
        bell(507, -3.78),
        bell(2190, 3.9),
        bell(3280, 2.27, 1.62),
        shelf(2000, 2.11),
    )
    hot = signal.resample_poly(x, 2, 1)
    hot = 0.35 * hot + 0.65 * (np.tanh(2.5 * hot + 0.079) - np.tanh(0.079)) * 0.404
    x = signal.resample_poly(hot, 1, 2)[:n]
    x = band(x, 84, 4830, 6)
    # A short reflection from the edge of the cone, before room processing.
    y = x.copy()
    add1(y, 0.00036, x, -0.182)
    add1(y, 0.00091, x, 0.087)
    y = fx(
        y, bell(714, -2.1), bell(1389, -1.3), bell(1598, 1.51), comp(-23, 2.26, 23, 171)
    )
    if second:
        for q in [95.5, 239.5]:
            a = round(at(q) * SR)
            ln = round(0.36 * SR)
            if a + ln < len(y):
                y[a : a + ln] *= (
                    0.079 + 0.921 * np.sin(np.linspace(0, np.pi / 2, ln)) ** 2
                )
    z = zeros(n)
    put(z, y, 0, 0, 0.16 if second else -0.19)
    return z
