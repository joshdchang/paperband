"""New vocal score for Stay Till the Static. Notes at concert pitch.

Each verse row has bar, positions in eighths (last entry is release),
pitches, relative syllable weights and aperture at the stressed vowels.
The words come straight from the existing chart.
"""

from dataclasses import replace

import numpy as np
import soundfile as sf

from soundings import SR
from soundings.dsp import auto, band, db, put, room, trim
from tools.tide.model import comp, fx, level

from .arrange import print_bus
from .first_light import U
from .first_light_finish import console
from .opening import touch
from .reprise_release import ED
from .round_hum import RATE, Airflow, blur, sing, space
from .static import OUT, lines
from .static_mix import export, master
from .strum import take

FOLDER = OUT / "afterglow"
FOLDER.mkdir(exist_ok=True)
# Six-eighth bars. D♭ = 61, F = 65, A♭ = 68.
VERSE = [
    (2, [-1.04, -0.6, 0.02, 0.91, 1.4, 2.44, 4.36], [56, 58, 61, 60, 58, 65], [37, 48, 84, 49, 39, 87], 0.52),
    (3, [-0.83, -0.08, 0.83, 1.37, 2.34, 4.42], [63, 61, 60, 58, 60], [43, 89, 50, 44, 75], 0.48),
    (4, [-1.09, -0.61, 0.09, 1.84, 2.38, 3.05, 4.53], [56, 58, 61, 60, 61, 65], [43, 48, 93, 49, 49, 81], 0.64),
    (5, [-0.9, -0.48, 0.02, 3.96], [63, 61, 56], [48, 49, 78], 0.42),
    (6, [-0.6, 0.02, 1.51, 2.06, 4.28], [58, 63, 61, 58], [42, 85, 45, 72], 0.62),
    (7, [-1, -0.55, 0.08, 1.8, 2.55, 3.71, 4.89], [56, 58, 61, 60, 58, 56], [40, 48, 88, 52, 75, 43], 0.55),
    (8, [-0.41, 0.12, 2.76, 4.55], [58, 63, 65], [56, 88, 101], 0.64),
    (9, [-0.91, -0.5, 0.01, 0.94, 1.61, 3.88], [63, 61, 60, 58, 56], [52, 42, 79, 53, 62], 0.38),
]
FIRST = [
    (10, [0.04, 1.86, 2.37, 3.01, 4.06, 5.32], [65, 63, 61, 58, 61], [98, 57, 46, 89, 62], 0.79),
    (11, [-0.15, 1.42, 1.98, 2.91, 4.15, 5.43], [61, 58, 61, 63, 61], [88, 50, 50, 98, 61], 0.69),
    (
        12,
        [0.06, 1.98, 2.5, 3.07, 4.05, 5.91, 7.48, 8.11, 10.38],
        [68, 65, 63, 61, 63, 65, 63, 61],
        [106, 60, 43, 88, 59, 86, 39, 74],
        0.86,
    ),
    (14, [-0.31, 1.6, 2.12, 2.99, 4.11, 5.4], [61, 58, 61, 63, 61], [83, 56, 45, 94, 68], 0.64),
    (15, [0.04, 1.82, 2.31, 3.06, 4.15, 5.21], [65, 63, 61, 68, 65], [100, 56, 44, 106, 73], 0.91),
    (16, [-0.43, 0.09, 1.94, 2.57, 4.41, 5.96, 10.19], [65, 63, 61, 60, 57, 58], [44, 90, 42, 87, 55, 75], 0.59),
]
TURN = [
    (
        18,
        [-0.57, 0.11, 1.09, 1.43, 1.97, 2.65, 4.19, 6.05, 9.38],
        [58, 61, 58, 56, 58, 65, 63, 61],
        [39, 76, 42, 56, 44, 94, 73, 69],
        0.55,
    ),
    (20, [-1.04, -0.54, 0.23, 1.01, 2.81, 4.01], [56, 58, 61, 63, 58], [41, 69, 47, 90, 52], 0.56),
    (21, [-1.5, -0.84, 0.22, 1.1, 4.47], [58, 61, 63, 68], [37, 74, 49, 91], 0.71),
]
LAST = [
    (22, [0.12, 1.91, 2.33, 3.15, 4.16, 5.47], [65, 63, 61, 58, 61], [77, 45, 36, 79, 49], 0.51),
    (23, [-0.18, 1.27, 1.92, 2.98, 4.09, 5.37], [61, 58, 61, 63, 65], [87, 52, 43, 97, 73], 0.67),
    (
        24,
        [0.03, 2.03, 2.52, 3.02, 4.15, 5.92, 7.58, 8.07, 10.73],
        [68, 65, 63, 61, 63, 65, 68, 70],
        [111, 63, 55, 92, 74, 99, 64, 103],
        0.91,
    ),
    (26, [-0.13, 1.5, 2.13, 2.91, 4.02, 5.41], [65, 63, 61, 63, 65], [96, 60, 52, 104, 73], 0.81),
    (27, [0.03, 1.82, 2.35, 3.11, 4.21, 5.2], [68, 65, 63, 68, 65], [107, 59, 52, 110, 74], 0.94),
    (28, [-0.48, 0.02, 2.05, 2.64, 4.45, 6.05, 10.62], [65, 63, 61, 60, 57, 58], [53, 91, 44, 81, 52, 68], 0.57),
]
SCORE = VERSE + FIRST + TURN + LAST


def score():
    text = lines()
    data = []
    for (bar, positions, pitches, weights, op), ph in zip(SCORE, text, strict=True):
        assert len(weights) == len(pitches) == len(ph) == len(positions) - 1
        data.append(
            [
                (ED.at(bar) + u * U, p, (v - u) * U, w[3])
                for u, v, p, w in zip(positions, positions[1:], pitches, ph)
            ]
        )
    return data


def ramp(t):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))


def performance(groups, weights, opens, begin, seconds, seed, *, harmony=False):
    # Move pitch through the consonant. Keep one breath under the
    # little syllables and let 'st' genuinely close off the previous note.
    t = np.arange(round(seconds * RATE)) / RATE + begin
    rng = np.random.default_rng(seed)
    pitch = np.full(len(t), np.nan)
    energy = np.zeros_like(t)
    aperture = np.zeros_like(t)
    for row, velocities, width in zip(groups, weights, opens, strict=True):
        start = row[0][0]
        stop = row[-1][0] + row[-1][2]
        active = (t >= start - 0.04) & (t < stop + 0.043)
        s = t[active]
        if not len(s):
            continue
        mot = np.full_like(s, float(row[0][1]))
        breath = ramp((s - start + 0.014) / (0.066 if row[0][2] > 0.3 else 0.039)) * ramp(
            (stop + 0.018 - s) / min(0.19, row[-1][2] * 0.65)
        )
        amp = []
        vowels = []
        stamp = []
        for j, ((when, p, d, w), weight) in enumerate(zip(row, velocities, strict=True)):
            word = w.lower().strip(".,-")
            u = s - when
            slow = d > 0.43
            link = not w
            delay = 0.012 if harmony else 0.002
            if j:
                prev = row[j - 1][1]
                diff = p - prev
                run = min(0.72 * d, 0.23 if link else 0.089 + 0.0095 * abs(diff))
                moved = ramp(0.55 + (u - delay) / run)
                mot += diff * moved
                held = 0.98 if link else 0.29 if word.startswith("st") else 0.55 if p == prev else 0.71
                breath *= 1 - (1 - held) * np.exp(-(((u + 0.014) / (0.036 if held < 0.6 else 0.026)) ** 2))
                mot += np.sign(diff) * 0.092 * np.exp(-(((u - 0.036) / 0.048) ** 2))
            else:
                # A very short upward reach into 'stay', then a pause
                # near the centre of the pitch before any vibrato.
                depth = 0.84 if word == "stay" else 0.37 if slow else 0.17
                mot -= depth * np.exp(-np.maximum(u, 0) / (0.047 if slow else 0.02))
            if d > 0.33:
                end = ramp((u - d + 0.12) / 0.142)
                grow = ramp((u - 0.16) / min(0.39, d * 0.51)) * (1 - end)
                mot += (
                    grow
                    * (0.115 if d < 0.8 else 0.158)
                    * np.sin(2 * np.pi * (rng.uniform(4.68, 5.36) * u + 0.075 * u**2) + rng.uniform(0, 6))
                )
                if j == len(row) - 1:
                    mot -= 0.29 * ramp((u - d + 0.16) / 0.18)
            v = weight * 0.01
            mouth = width * (0.51 + 0.49 * v)
            if word in ("hum", "snow", "gone", "home", "now") or link:
                mouth *= 0.71
            if slow:
                stamp.extend([when + 0.022 * d, when + 0.36 * d, when + 0.76 * d, when + 0.965 * d])
                amp.extend([v * 0.75, v, v * (0.74 if j == len(row) - 1 else 0.87), v * 0.65])
                vowels.extend([0.27 * mouth, mouth, 0.83 * mouth, 0.33 * mouth])
            else:
                stamp.extend([when + 0.15 * d, when + 0.53 * d, when + 0.88 * d])
                amp.extend([v * 0.87, v, v * 0.86])
                vowels.extend([0.63 * mouth, 0.88 * mouth, 0.71 * mouth])
        pitch[active] = mot
        energy[active] = breath * np.interp(s, stamp, amp)
        aperture[active] = np.interp(s, stamp, vowels) * breath
    live = np.isfinite(pitch)
    pitch = np.interp(t, t[live], pitch[live])
    return Airflow(pitch, blur(energy, 0.011), blur(aperture, 0.017))


END = round(SR * (ED.at(35) + 1.79))
PRINT = FOLDER / "print"


def read(name, at=0, seconds=None):
    path = ED.audio / "Tracks" / (name + ".wav")
    return sf.read(
        path, start=round(at * SR), frames=-1 if seconds is None else round(seconds * SR), dtype="float32"
    )[0]


def blank():
    return np.zeros((END, 2), "f")


def close_lead(line, low=0.14, opening=0.73, edge=0.19):
    line = replace(line, weight=line.weight**0.62)
    centre = sing(line, 341, size=0.94, opening=opening, edge=edge)
    shadow = sing(line, 147, size=0.90, octave=-1, opening=1.0, edge=edge)
    support = sing(line, 17, size=1.08, opening=opening * 0.87, edge=edge)
    x = np.zeros((len(centre), 2), "f")
    put(x, centre, 0, 0, -0.055)
    put(x, shadow, 0.016, 20 * np.log10(low), 0.13)
    put(x, support, 0.023, -6.2, 0.34)
    return space(x, 0.72)


def guide():
    g = blank()
    # Preserve the liked first chorus as its own take. Touch the verse
    # later and lower, leave much more air on the first two returns.
    chart = score()
    for a, seconds, low, mouth, edge, vol, fade in [
        (22.0, 18.0, 0.18, 0.73, 0.19, 0.56, 0.09),
        (40.0, 18.0, 0.14, 0.73, 0.19, 0.40, 0.13),
        (57.93, 9.0, 0.25, 0.66, 0.16, -0.34, 0.31),
        (66.54, 18.0, 0.148, 0.81, 0.24, -0.36, 0.78),
    ]:
        selection = [j for j, r in enumerate(chart) if a <= r[0][0] < a + seconds and not (a == 57.93 and j >= 17)]
        line = performance(
            [chart[i] for i in selection],
            [SCORE[i][3] for i in selection],
            [SCORE[i][4] for i in selection],
            a,
            seconds,
            841,
        )
        y = close_lead(line, low, mouth, edge)
        match = level(read("Guide", a, seconds))
        y *= db(match - level(y) + 0.6)
        y = fx(y, comp(-16, 1.75, 22, 145))
        y *= db(match - level(y) + vol)
        put(g, trim(y, 0.026, fade), a)
    auto(g, [(66.42, 0), (66.74, -2.7), (68.91, -1.8), (70.8, -0.15), (78.9, 0.05), (82, -1.2)])
    return g


# The three descending notes of 'stay, till the', in longer values.
# Later, the interval opens instead and a single lower voice resolves.
CODA = [
    (30, [0.21, 2.35, 2.86, 3.64, 4.69, 8.32], [65, 63, 61, 58, 61], [73, 52, 45, 57, 64], 0.49),
    (32, [-0.42, 1.96, 3.09, 7.32], [65, 63, 61], [58, 43, 44], 0.32),
]


def hum_score():
    return [
        [(ED.at(bar) + u * U, p, (v - u) * U, "") for u, v, p in zip(pos, pos[1:], pitches)]
        for bar, pos, pitches, _, _ in CODA
    ]


def ending():
    start = ED.at(30) - 0.54
    line = performance(hum_score(), [g[3] for g in CODA], [g[4] for g in CODA], start, 11.0, 451)
    solo = close_lead(line, 0.19, 0.65, 0.11)
    solo *= db(-27.8 - level(solo))
    solo += 0.79 * room(band(solo, 170, 3970), 3.71, 1.2, 5200)
    auto(solo, [(0, -1), (2.51, -1), (4.35, 1.1), (6.3, 0.25), (10, -5)])
    answer = blank()
    put(answer, solo, start)
    # The thumb and chimes from the opening make a tiny, slowed reply.
    rng = np.random.default_rng(851)
    bells = blank()
    for i, u, p, v, pan in [
        (31, 2.52, 56, -34, -0.26),
        (31, 2.74, 65, -33, 0.13),
        (31, 3.01, 73, -35, 0.29),
        (32, 0, 54, -31, -0.22),
        (32, 0.16, 61, -34, 0.06),
        (32, 0.41, 68, -34, 0.19),
        (32, 2.61, 77, -33, 0.29),
        (32, 3.04, 75, -33, -0.13),
        (33, 0.09, 49, -31, -0.17),
        (33, 0.17, 56, -33, 0.13),
        (33, 0.29, 65, -34, -0.12),
        (33, 0.58, 73, -32.3, 0.26),
    ]:
        put(bells, touch(p, 4.6, rng, 1), ED.at(i) + u * U, v, pan)
    bells += 1.41 * room(band(bells, 167, 5780), 3.91, 1.27, 4990)
    # One hand keeps moving after the band has gone. Only the
    # lowest and highest strings get a last quiet answer.
    player = take(
        [
            (
                [(0, 38, "643", 0), (2, 22, "4321", 18), (5, 13, "23", 9), (6, 25, "432", 7), (9, 14, "123", 23)],
                [(0, "1x3210")],
            ),
            ([(0, 38, "5432", 7), (2, 20, "1", 16)], [(0, "x32010")]),
        ],
        1,
        618,
        tail=3.9,
    )
    hand = blank()
    put(hand, player, ED.at(32) - 0.35, -13.4, -0.32)
    hand += 0.91 * room(band(hand, 153, 6500), 2.74, 1, 5400)
    return answer, bells, hand


def others():
    # Sing across the bar lines. Only join on vowels that have room
    # to grow. A third voice stays behind to hold the falling note.
    dst = blank()
    for bar, notes, pan, vol in [
        (11, [(2.88, 58), (4.03, 58), (5.35, 0)], -0.36, -36),
        (12, [(0.14, 65), (2.45, 63), (3.2, 61), (5.3, 0)], 0.41, -35),
        (15, [(0.13, 61), (2.06, 58), (3.16, 65), (4.25, 61), (5.34, 0)], -0.36, -33),
        (16, [(0.11, 60), (2.44, 57), (4.38, 53), (5.92, 53), (9.35, 0)], 0.44, -36),
        (23, [(2.97, 58), (4.19, 61), (5.53, 0)], -0.26, -34.9),
        (24, [(0.16, 65), (2.35, 63), (3.57, 61), (5.33, 0)], 0.45, -32.7),
        (25, [(0.07, 61), (2.31, 65), (4.52, 0)], -0.54, -30.9),
        (26, [(0.08, 61), (2.9, 58), (4.13, 61), (5.55, 0)], 0.53, -33),
        (27, [(0.08, 65), (1.89, 63), (2.5, 61), (3.08, 65), (4.08, 61), (5.37, 0)], -0.44, -30.3),
        (28, [(0.11, 60), (2.5, 57), (4.41, 53), (5.94, 53), (9.16, 0)], 0.28, -34.8),
        (30, [(0.87, 58), (3.21, 56), (4.59, 53), (7.61, 0)], 0.49, -35.7),
    ]:
        start = ED.at(bar) - 0.39
        group = [(ED.at(bar) + a * U, p, U * (b - a), "") for (a, p), (b, _) in zip(notes, notes[1:])]
        line = performance([group], [[62] * len(group)], [0.48], start, 5.8, 103 + bar, harmony=True)
        raw = sing(line, bar * 33, opening=0.84, size=1.01, edge=0.19)
        put(dst, raw, start, vol - 20 * np.log10(raw.std() + 1e-9) - 5.6, pan)
    return space(dst, 1.21)


def acoustic_colour():
    # Start inside the bow and let vibrato emerge as the note hangs.
    # The motion here is from the players, not a synthetic LFO.
    import soxr

    from soundings import ASSETS
    from tools.band import keys

    bow = blank()
    for bar, u, p, duration, vol, pan in [
        (1, 2.1, 53, 1.43, -38, -0.44),
        (2, 2.83, 53, 1.17, -35.8, -0.35),
        (3, 2.44, 51, 1.53, -36.9, -0.3),
        (5, 0.43, 53, 1.38, -35.2, -0.2),
        (5, 3.33, 56, 1.26, -35.7, -0.29),
        (7, 2.2, 53, 1.43, -35.3, -0.32),
        (8, 0.11, 51, 1.88, -34.9, -0.13),
        (9, 1.03, 48, 1.37, -36, -0.14),
        (10, 0.86, 53, 1.75, -32.1, -0.25),
        (11, 0.52, 51, 1.29, -34.7, -0.3),
        (11, 3.01, 49, 1.52, -32.8, -0.36),
        (12, 0.43, 56, 2.51, -31.7, -0.35),
        (13, 0.93, 53, 1.85, -33.8, -0.19),
        (14, 0.12, 49, 2.36, -33.5, -0.3),
        (15, 1.78, 53, 1.76, -31, -0.36),
        (16, 0.48, 52, 1.34, -33.1, -0.23),
        (16, 3.02, 48, 1.43, -33, -0.28),
        (17, 0.16, 46, 1.54, -34, -0.16),
        (18, 0.6, 53, 2.13, -35.7, -0.42),
        (19, 0.07, 52, 2.21, -33.4, -0.43),
        (20, 0.23, 51, 1.65, -35.4, -0.32),
        (21, 0.17, 56, 1.54, -33.6, -0.26),
        (22, 1.38, 53, 1.68, -34.5, -0.36),
        (23, 0.52, 51, 1.42, -35.3, -0.36),
        (23, 3.39, 49, 1.49, -32.1, -0.42),
        (24, 0.26, 53, 2.59, -31.1, -0.42),
        (25, 1.61, 56, 1.88, -30.6, -0.38),
        (26, 0.26, 58, 2.18, -31.1, -0.49),
        (27, 0.39, 61, 1.99, -30.5, -0.43),
        (28, 0.02, 60, 1.37, -31, -0.34),
        (28, 2.85, 57, 1.3, -31, -0.32),
        (29, 0.13, 58, 1.86, -33, -0.15),
        (30, 0.02, 53, 2.36, -34.7, -0.28),
        (31, 0.23, 56, 1.83, -36.6, -0.45),
        (32, 0.16, 53, 2.45, -36.7, -0.52),
        (33, -0.28, 49, 3.37, -36.9, -0.34),
    ]:
        base = min((43, 47, 50, 53, 57, 60, 64), key=lambda a: abs(p - a))
        raw, s = sf.read(ASSETS / "bows" / f"vc{base}.flac", dtype="float32")
        a = round((0.22 + 0.057 * (bar % 6)) * s)
        y = soxr.resample(raw[a:], s * 2 ** ((p - base) / 12), SR)[: round(duration * SR)]
        y = trim(band(y, 117, 3100), min(0.49, 0.37 * duration), min(0.66, 0.41 * duration))
        put(bow, y, ED.at(bar) + u * U - 0.17, vol - 20 * np.log10(y.std()), pan)
    # A soft mallet catches a few open strings, then a much quieter bar
    # is left sounding after the last voice. Never strikes on every beat.
    hand = keys.play(
        "vibraphone",
        [
            (ED.at(i) + u * U, p, d, v)
            for i, u, p, d, v in [
                (1, 1.93, 68, 1.9, 0.27),
                (1, 3.12, 65, 2.4, 0.28),
                (3, 4.57, 63, 1.86, 0.26),
                (5, 2.87, 68, 1.45, 0.26),
                (5, 3.52, 65, 1.71, 0.32),
                (7, 4.77, 61, 1.62, 0.26),
                (9, 2.91, 56, 1.48, 0.23),
                (10, 4.45, 65, 2.38, 0.29),
                (11, 4.59, 63, 2.43, 0.31),
                (13, 3.96, 68, 1.86, 0.36),
                (15, 4.46, 65, 1.95, 0.29),
                (17, 3.15, 61, 2.52, 0.35),
                (19, 2.92, 64, 1.63, 0.28),
                (19, 3.84, 61, 1.65, 0.3),
                (21, 4.45, 68, 1.53, 0.25),
                (23, 3.83, 65, 1.91, 0.29),
                (25, 2.09, 68, 2.64, 0.37),
                (26, 4.56, 65, 2.06, 0.32),
                (27, 3.05, 68, 2.56, 0.29),
                (29, 3.6, 61, 1.84, 0.22),
                (31, 3.15, 65, 1.7, 0.24),
                (32, 3.31, 63, 1.64, 0.26),
                (33, 0.55, 61, 3.5, 0.34),
            ]
        ],
        END / SR,
        seed=162,
    )
    hand = band(hand, 240, 5750)
    hand *= db(-36.7 - level(hand))
    return bow + 0.84 * room(bow, 1.86, 0.8, 4550), hand + 1.15 * room(hand, 2.98, 1.16, 5450)


def parts():
    def raw(s):
        return sf.read(FOLDER / (s + ".wav"), dtype="float32")[0]

    bus = {}
    for f in sorted((ED.audio / "Tracks").glob("*.wav")):
        name = f.stem
        x = blank()
        x[: ED.frames] = read(name)
        if name in ("Guide", "Voices", "Radio"):
            # Keep the actual opening. Remove the receiver's noise and
            # old performance entirely before the lead starts.
            x[: SR * 15] = trim(x[: SR * 15], 0, 2.0)
            x[SR * 15 :] = 0
        if name in ("Electric", "High", "Air", "Reverse", "Strings"):
            reduction = dict(Electric=-7.7, High=-5.2, Air=-3.5, Reverse=-3.7, Strings=-3.1)[name]
            auto(x, [(ED.at(29), 0), (ED.at(29.95), reduction), (ED.at(31), reduction - 1.7), (ED.at(32), -16)])
        bus[name] = x
    # Roll the reversed accents into the strings, without a bright
    # cutoff just before the vocal enters. Leave the opening alone.
    reverse = bus["Reverse"]
    reverse[15 * SR :] = band(reverse[15 * SR :], 172, 2830)
    auto(
        reverse,
        [
            (19, 0),
            (38, -0.9),
            (40.41, -4),
            (40.8, -9.7),
            (41.13, -5),
            (45, -1.7),
            (64, -2.1),
            (66.24, -7.8),
            (67, -1.3),
            (70, -0.9),
            (73, -1.1),
            (79, -3.2),
            (83.3, -10.4),
        ],
    )
    bus["Guide"] += raw("lead") + raw("response") * db(1.52)
    auto(
        bus["Guide"],
        [
            (19, 0),
            (23, 0.4),
            (32, 0.78),
            (39, 0.08),
            (41, 0),
            (56, 0),
            (58, 0.63),
            (66, 0.67),
            (70, 0.1),
            (76, 0.5),
            (79, 0),
            (84, 0.34),
            (89, 0.91),
        ],
    )
    bus["Voices"] += raw("others") * db(-2.2)
    bus["Acoustic"] += raw("late") * db(-1.62)
    bus["High"] += raw("bell")
    bus["Cello"] = auto(
        raw("bow"),
        [
            (19, -6.5),
            (27, -5.6),
            (35, -6),
            (38.8, -6.2),
            (41, -7),
            (53, -6),
            (57, -5.5),
            (65, -5.7),
            (70, -6.1),
            (78, -6.5),
            (82, -5.4),
            (85.1, -5.7),
            (89, -5),
            (94, -2.8),
        ],
    )
    bus["Mallet"] = auto(
        band(raw("hand"), 243, 2200),
        [
            (19, -6.7),
            (35, -7.2),
            (38, -8.7),
            (47, -7.3),
            (50, -7.7),
            (54, -7.4),
            (56, -10.2),
            (60, -9.6),
            (65, -7.2),
            (71, -7.3),
            (79, -7.2),
            (82, -9.1),
            (88, -7.5),
            (90, -11.3),
        ],
    )
    return bus


def print_take(dest, bus, full=False):
    dest.mkdir(parents=True, exist_ok=True)
    backing = sum(y for k, y in bus.items() if k not in ("Guide", "Voices"))
    for title, signal, mark in [
        ("mix", backing + bus["Guide"] + bus["Voices"], ""),
        ("band", backing, " · Instrumental"),
    ]:
        if title == "band" and not full:
            break
        y = master(console(signal))
        # Carry the approved opening through to both 24-bit prints.
        src = sf.read(ED.audio / (title + ".wav"), frames=round(17.6 * SR), dtype="float32")[0]
        n = len(src)
        a = round(15.4 * SR)
        w = ramp(np.linspace(0, 1, n - a))[:, None]
        y[:a] = src[:a]
        y[a:n] = src[a:] * (1 - w) + y[a:n] * w
        export(dest / title, y, "Stay Till the Static · Afterglow" + mark)
    if full:
        (dest / "Tracks").mkdir(exist_ok=True)
        for k, v in bus.items():
            print_bus(dest / "Tracks", k, v)


def record():
    for name, bus in zip(("response", "bell", "late"), ending(), strict=True):
        print_bus(FOLDER, name, bus)
    print_bus(FOLDER, "others", others())
    print_bus(FOLDER, "lead", guide())
    for name, bus in zip(("bow", "hand"), acoustic_colour(), strict=True):
        print_bus(FOLDER, name, bus)


def without_colours():
    # Identical performances, start, master chain, loudness target.
    dry = blank()
    for file in sorted((PRINT / "Tracks").glob("*.wav")):
        if file.stem not in {"Cello", "Mallet"}:
            dry += sf.read(file, dtype="float32")[0]
    y = master(console(dry))
    n = round(15.4 * SR)
    b = round(17.6 * SR)
    src = sf.read(PRINT / "mix.wav", frames=b, dtype="float32")[0]
    w = ramp(np.linspace(0, 1, b - n))[:, None]
    y[:n] = src[:n]
    y[n:b] = src[n:] * (1 - w) + y[n:b] * w
    export(FOLDER / "clean", y, "Stay Till the Static · Without cello and vibraphone")


if __name__ == "__main__":
    import sys

    if "record" in sys.argv:
        record()
    if "print" in sys.argv:
        print_take(PRINT, parts(), True)
    if "compare" in sys.argv:
        without_colours()
