"""The arm keeps moving through rests. A string rings until it is touched again."""

from collections import namedtuple
import numpy as np
from .model import (
    SR,
    timeline,
    at,
    bars,
    zeros,
    room,
    band,
    reflections,
    fx,
    bell,
    shelf,
    comp,
    put,
    add1,
)
from .strings import OPEN, voicing, string_note, wood, contact, release

Touch = namedtuple("Touch", "time pitch velocity point up cutoff muted")


def strokes(i, second=False):
    # Beat, range of strings, direction, pressure. The same right hand from
    # the first chord carries the pulse through the change of harmony at bar 5.
    sec = bars[i]["section"]
    if i in (46, 47, 48, 49, 51):
        return [] if i != 49 else [(2.5, 5, 3, 0.38)]
    if i == 62:
        return [(0, 1, 5, 0.89), (1.5, 5, 4, 0.46), (2.0, 2, 4, 0.48)]
    if i == 63:
        return [(0, 0, 5, 0.7)]
    if i in (16, 52):
        return [(2, 0, 5, 1.08), (2.5, 5, 3, 0.52), (3, 2, 5, 0.73), (3.5, 5, 4, 0.31)]
    if sec in ("flood", "crest") or i in (24, 25, 26, 60, 61):
        notes = [
            (0, 0, 5, 1.01),
            (0.5, 5, 4, 0.46),
            (1, 2, 5, 0.73),
            (1.5, 5, 3, 0.69),
            (2, 1, 3, 0.69),
            (2.5, 5, 3, 0.54),
            (3, 1, 5, 0.85),
            (3.5, 5, 4, 0.41),
        ]
        drop = [(1, 4), (1, 5), (2, 4), (4, 7)][i % 4]
        return [v for j, v in enumerate(notes) if j not in drop]
    if i in (12, 13, 14, 15, 36, 37, 50) or sec == "breath":
        return [
            (0, 0, 5, 0.87),
            (1, 2, 5, 0.67),
            (1.5, 5, 3, 0.54),
            (2, 1, 4, 0.76),
            (2.5, 5, 3, 0.52),
            (3, 2, 5, 0.79),
            (3.5, 5, 4, 0.51),
        ]
    if i == 28:
        return [(0, 1, 4, 0.67), (2, 2, 5, 0.54), (3.5, 5, 4, 0.42)]
    if i == 2:
        return [
            (0, 1, 4, 0.91),
            (0.5, 5, 3, 0.51),
            (1, 2, 5, 0.66),
            (1.5, 5, 4, 0.42),
            (2.5, 5, 3, 0.68),
            (3, 2, 4, 0.67),
        ]
    if i in (0, 4, 8, 32):
        return [
            (0, 1, 5, 1.0),
            (1, 2, 4, 0.63),
            (1.5, 5, 3, 0.61),
            (2.5, 5, 3, 0.59),
            (3, 1, 4, 0.78),
            (3.5, 5, 4, 0.46),
        ]
    if i in (1, 5, 9, 29, 33):
        return [
            (0, 0, 4, 0.89),
            (0.5, 4, 3, 0.35),
            (1, 2, 5, 0.75),
            (1.5, 5, 3, 0.52),
            (2.5, 5, 4, 0.62),
            (3, 2, 4, 0.72),
        ]
    if i in (3, 7, 11, 31, 35):
        return [
            (0, 1, 5, 0.87),
            (1, 2, 4, 0.62),
            (1.5, 5, 3, 0.54),
            (2, 2, 5, 0.84),
            (3, 2, 4, 0.5),
        ]
    return [
        (0, 1, 5, 0.84),
        (1, 2, 5, 0.72),
        (1.5, 5, 3, 0.53),
        (2.5, 5, 3, 0.48),
        (3, 1, 4, 0.73),
    ]


def e_strokes(i, second):
    if i in (46, 47, 50, 51, 62, 63):
        return []
    if i < 4:
        return [(2.5, 5, 3, 0.39)] if i == 3 and second else []
    if i in (16, 52):
        return [(2, 2 if second else 0, 5, 1.01), (3.5, 5, 3, 0.54)]
    if i in (48, 49):
        return [(0, 2, 5, 0.45)] if second else []
    sec = bars[i]["section"]
    if sec in ("verse", "shore"):
        if second:
            return (
                [(2.5, 5, 3, 0.42)]
                if i % 4 == 1
                else [(0, 2, 5, 0.46)]
                if i % 4 == 2
                else []
            )
        return [(0, 1, 5, 0.68 if i % 2 == 0 else 0.52)]
    if sec in ("rise", "breath"):
        return [(0.02, 3, 5, 0.57)] if second else [(0, 1, 4, 0.69), (2.5, 5, 3, 0.54)]
    if second:
        notes = (
            [(0, 2, 5, 0.81), (2.5, 5, 3, 0.67)]
            if i % 2
            else [(0, 3, 5, 0.83), (1.5, 5, 4, 0.64), (3.0, 3, 5, 0.62)]
        )
        if i in (24, 25, 26, 60, 61):
            return [(0, 2, 4, 0.52)]
        return notes
    return (
        [(0, 0, 4, 0.92), (1.5, 5, 3, 0.57), (3, 1, 4, 0.63)]
        if i % 2 == 0
        else [(0, 1, 5, 0.88), (2, 2, 4, 0.63)]
    )


def plan(rng, n, electric=False, second=False):
    fingers = [[] for _ in range(6)]
    scratches = np.zeros(n, "f")
    drift = 0.0
    for i, b in enumerate(bars):
        if at(i * 4) > n / SR:
            break
        grip = voicing(b["chord"])
        end = at(4 * i + b["cut"])
        if b["cut"] == 4:
            end = at(4 * i + 4) + 0.057 if i != 63 else n / SR - 0.2
        if i in (
            2,
            4,
            6,
            9,
            12,
            15,
            17,
            18,
            23,
            26,
            28,
            31,
            32,
            34,
            37,
            39,
            40,
            44,
            46,
            49,
            54,
            56,
            59,
            60,
            62,
        ):
            if not second and i % 4 != 2 or not electric:
                shift = (1, 3, 2, 4, 1, 2)[i % 6]
                release(
                    scratches,
                    at(i * 4) - rng.uniform(0.009, 0.061),
                    shift,
                    rng,
                    (2.15 if electric else 1.76) * (0.48 if i % 4 == 2 else 1),
                )
        patt = e_strokes(i, second) if electric else strokes(i)
        for j, (beat, low, high, strength) in enumerate(patt):
            if beat >= b["cut"] - 0.072:
                continue
            up = low > high
            strings = [
                s
                for s in range(low, high + (-1 if up else 1), -1 if up else 1)
                if grip[s]
            ]
            if not strings:
                continue
            drift = 0.52 * drift + rng.uniform(-0.006, 0.006)
            lag = (
                drift
                + (0.0115 if up else -0.004)
                + (0.005 * np.sin(1.75 * i))
                + (rng.uniform(0.008, 0.024) if second else 0)
            )
            gap = rng.uniform(0.008, 0.015) if up else rng.uniform(0.011, 0.017)
            if j == 0 and (i < 4 or electric):
                gap *= 1.36 if electric else 1.17
            if b["section"] == "crest":
                gap *= 0.84
            t = at(4 * i + beat) + lag - (0.019 if not up else 0.004)
            vel = strength * rng.uniform(0.935, 1.055)
            point = (
                (0.172 if electric else 0.186)
                + 0.023 * np.sin(0.89 * i)
                + rng.uniform(-0.015, 0.018)
            )
            # Hammering into a new shape stops fretted notes early. Open
            # strings and common tones can sustain across a bar line.
            for k, s in enumerate(strings):
                tone = grip[s]
                cutoff = end
                if i < 63 and b["cut"] == 4:
                    nxt = voicing(bars[i + 1]["chord"])[s]
                    if tone == nxt and i not in (45, 49, 51):
                        cutoff += 0.77 if tone != OPEN[s] else 1.4
                    elif tone != OPEN[s]:
                        cutoff -= rng.uniform(0.076, 0.14)
                weight = (0.89, 0.97, 1.02, 0.975, 0.86, 0.77)[s]
                if i < 4 and s <= 1:
                    weight *= 0.69
                touch = (
                    vel
                    * rng.uniform(0.84, 1.13)
                    * weight
                    * (1 - 0.15 * k / max(1, len(strings) - 1))
                )
                when = t + rng.uniform(-0.001, 0.001)
                fingers[s].append(
                    Touch(when, tone, touch, point + 0.002 * s, up, cutoff, False)
                )
                contact(scratches, when, touch, rng, s, 0.41 if electric else 1.03)
                t += gap * rng.uniform(0.86, 1.15) * (1.0 - 0.076 * k)
    return fingers, scratches


def play(n, electric=False, second=False):
    rng = np.random.default_rng(177 + 204 * electric + 317 * second)
    fingers, scratches = plan(rng, n, electric, second)
    out = zeros(n)
    for s, voice in enumerate(fingers):
        wire = np.zeros(n, "f")
        for i, e in enumerate(voice):
            t, p, v, pt, up, end, muted = e
            stop = 0.065
            if i + 1 < len(voice) and voice[i + 1].time < end:
                nxt = voice[i + 1]
                stop = rng.uniform(0.0068, 0.013)
                end = nxt.time - 0.0006
            length = min(n / SR - t, end - t, 5.7)
            if length < 0.02:
                continue
            x = string_note(
                p,
                s,
                length,
                v,
                pt,
                rng,
                electric,
                up,
                muted,
                stop,
                (-2.12 if second else 1.09) if electric else 0,
            )
            add1(wire, t, x, 1.0)
        if electric:
            put(out, wire, 0, 0, (s - 2.5) * 0.055)
        else:
            put(out, wire, 0, 0, (s - 2.5) * 0.201)
            # A slight disparity in travel from bridge and neck to the two mics.
            add1(out[:, s % 2], 0.00054 + 0.000065 * s, wire, 0.39)
    put(out, scratches, 0, 0, -0.11)
    if electric:
        body = band(out, 94, 6470)
        clean = fx(
            body,
            bell(161, 0.53),
            bell(475, -4.95),
            bell(752, -2.34),
            bell(1940, 4.34),
            shelf(1570, 5.92),
            bell(3820, 2.76),
        )
        sat = (np.tanh(0.65 * clean + 0.058) - np.tanh(0.058)) / 0.65
        x = 0.69 * clean + 0.31 * sat
        x = fx(x * 0.11, bell(1965, 1.35), bell(286, -0.62), comp(-21, 2.25, 18, 170))
        return band(x, 63, 4720, 7)
    x = wood(out)
    # Bridge to open strings, lightly damped. The brief after-ring is still
    # present in the gap when the hand leaves the neck.
    t = timeline(0.42)
    impulse = np.zeros_like(t)
    for p in OPEN:
        f = 440 * 2 ** ((p - 69) / 12)
        for h in (1, 2, 3):
            impulse += (
                np.sin(2 * np.pi * h * f * t)
                * np.exp(-(14 + 1.32 * h) * t)
                * 0.000102
                / h
            )
    from scipy.signal import oaconvolve

    y = oaconvolve(x, impulse[:, None], axes=0)[:n]
    x = fx(
        (x + y) * 0.104,
        bell(161, -2.02),
        bell(224, 1.11),
        bell(508, -2.23),
        bell(800, -3.45),
        shelf(3250, 5.17),
        bell(4520, 2.5),
        shelf(8000, -2.26),
        comp(-17.2, 1.74, 22, 137),
    )
    r = room(band(x, 166, 8730), 1.16, 1.04, 7800)
    # An off-axis, more distant microphone sees a second radiating
    # patch of the top and a strong first floor reflection.
    side = np.zeros(n, "f")
    add1(side, 0.00172, x[:, 0], 0.286)
    add1(side, 0.00404, x[:, 1], -0.23)
    x[:, 0] += side
    x[:, 1] -= 0.71 * side
    return x + 1.34 * reflections(x) + 0.315 * r
