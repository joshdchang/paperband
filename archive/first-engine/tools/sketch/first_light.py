"""The second arrangement of Stay Till the Static. All times share the original chart.

Render these alternate performances once, then mix with first_light_mix.
"""

from dataclasses import replace
import sys

import numpy as np
import soundfile as sf

from soundings import SR
from soundings.dsp import band, put, room, trim
from tools.band import keys
from . import engine, carry
from .songs import G
from .static import BARS, OUT, SONG, N, SHAPES, at, phrasing

DEST = OUT / "first-light"
U = 60 / SONG.bpm
OFFSET = round(3 * SONG.bar * SR)
SIZE = N + OFFSET
START = OFFSET / SR
CHANGES = list(BARS)
CHANGES[19] = ("Fm/Ab", "b 3 . 21 . 3", 0.43)
CHART = replace(SONG, shapes=dict(SHAPES, **{"Fm/Ab": "4x3111"}), bars=CHANGES)


def close():
    # Keep the exact opening and the two refrains. Crossfade a freshly
    # played middle eight in the space between the two ringing notes.
    bars = CHANGES[16:23]
    take = replace(CHART, bars=bars, seed=247)
    return engine.guitar(take, round((at(len(bars)) + 1.5) * SR), coupled=True)


def high(*, round_pick=False):
    # Same chords under a second hand. The first two open G-shape
    # strings make Ab and Db and keep ringing across the bass changes.
    shapes = dict(G, C="x32033", D6="xx0202", B7="x21202", D="xx0232", Cm="x35543")
    alt = {
        "Fwide": "C",
        "Fmaj7": "C",
        "C/E": "G/B",
        "C9": "G",
        "C": "G",
        "Dm7": "Am7",
        "G6": "D6",
        "G": "D",
        "Gsus": "Dsus4",
        "Am7": "Em7",
        "Am": "Em7",
        "Fm/Ab": "Cm",
        "E7": "B7",
        "F6": "C",
    }
    # The accompaniment starts as two separate notes. Keep their places
    # in the moving strum. The pairs come back as the song goes out.
    plan = [
        "S . . . . 21",
        "b . . . 2 .",
        "b . . . . 2",
        "b . 2 . . .",
        "b . . . . 21",
        "b . . . . .",
        "D . . . . 2",
        "b . 2 d . 1",
        "D . u d . 21",
        "b . . . . .",
        "D . 2 d . u",
        "D . u d . 21",
        "D . 2 d . u",
        "D . u . . 21",
        "S . 2 d . u",
        "D . u D u 2",
        "S . . d . .",
        "b . . . . 21",
        "b . . . . 21",
        ".",
        ". . 2 . . 1",
        "D . . . . .",
        ".",
        ". . . . . u",
        "D . u D . u",
        "D . 2 d . 21",
        "D . u D . u",
        "D . 2 D u 2",
        "S . . D . .",
        "b . . . . .",
        "S . . . . 21",
        "S . . . . .",
    ]
    bars = [(alt[c], p, v if i > 9 else 0.47) for i, ((c, _, v), p) in enumerate(zip(CHANGES, plan, strict=True))]
    part = replace(SONG, capo=6, shapes=shapes, bars=bars, seed=424)
    return engine.guitar(part, N, coupled=True, round_pick=round_pick)


def breath():
    # Restore the close, soft part of the same performance under the swell.
    # Only the harmonies widen. The centre stays attached to the syllables.
    line, join = phrasing()
    direct = carry.hum(line, 3, 1.0)
    second = carry.shifted(replace(line, effort=line.effort * join), 0.026, -0.09)
    companion = carry.hum(second, 27, 0.7)
    y = direct + 0.41 * companion[:, ::-1]
    # A breath follows the actual aperture on long vowels. No hard-edged sibilants.
    r = np.random.default_rng(123)
    effort = carry.smooth(line.effort, 0.011)
    hiss = band(r.normal(size=(N, 2)).astype("f"), 2900, 9300)
    air = hiss * 0.39 + hiss.mean(axis=1, keepdims=True)
    y += air * (0.0031 * effort**1.6)[:, None]
    return y


def arc():
    # The low voices arrive half a breath before the hands. A high F
    # lasts over three bass notes, then we hear the same F in the last bar.
    score = [
        (-2.97, 46, 5.9, 0.24),
        (-2.88, 61, 10.7, 0.25),
        (-2.63, 65, 14.9, 0.32),
        (-2.42, 56, 7, 0.25),
        (-2.01, 42, 5.8, 0.32),
        (-1.88, 58, 9.7, 0.34),
        (-1.1, 44, 6.2, 0.36),
        (-1.01, 63, 5.8, 0.34),
        (-0.83, 68, 5, 0.38),
        (-0.36, 73, 2.8, 0.33),
        (0.05, 53, 11.3, 0.16),
        (1.85, 49, 10.7, 0.19),
        (2.24, 65, 14.2, 0.19),
        (3.92, 46, 5.7, 0.24),
        (4.86, 41, 6, 0.26),
        (5.91, 39, 5.7, 0.3),
        (6.94, 46, 6, 0.3),
        (7.76, 49, 8, 0.27),
        (8.11, 68, 5, 0.28),
        (8.88, 60, 4.45, 0.31),
        (9.28, 63, 4, 0.31),
        (9.96, 42, 11.6, 0.39),
        (9.85, 65, 22.2, 0.27),
        (10.02, 68, 10.8, 0.28),
        (11.84, 41, 6.7, 0.36),
        (12.82, 37, 6.6, 0.31),
        (13.44, 73, 6.7, 0.33),
        (13.96, 42, 11.8, 0.42),
        (14.8, 65, 6.3, 0.4),
        (15.68, 68, 2.1, 0.39),
        (15.92, 41, 6.3, 0.33),
        (16.03, 69, 5.4, 0.38),
        (16.96, 46, 5.9, 0.35),
        (17.11, 68, 5.2, 0.21),
        (17.83, 42, 6.7, 0.29),
        (17.84, 65, 11.7, 0.25),
        (17.9, 58, 5.8, 0.27),
        (18.92, 45, 6.2, 0.32),
        (18.98, 57, 5.6, 0.29),
        (19.05, 63, 5.3, 0.23),
        (19.95, 39, 5.8, 0.32),
        (19.94, 58, 5.4, 0.29),
        (20.88, 44, 5.9, 0.28),
        (20.91, 63, 5.5, 0.34),
        (21.96, 53, 7.8, 0.16),
        (22.96, 58, 6.2, 0.21),
        (23.21, 65, 13.6, 0.32),
        (23.83, 41, 6.4, 0.45),
        (23.9, 73, 9.8, 0.34),
        (24.93, 37, 5.9, 0.43),
        (25.41, 75, 5.2, 0.41),
        (25.9, 39, 5.7, 0.42),
        (26.25, 77, 5.1, 0.37),
        (26.9, 42, 6.1, 0.47),
        (27.15, 75, 3.5, 0.39),
        (27.71, 73, 2.1, 0.42),
        (27.96, 41, 5.9, 0.39),
        (28.05, 72, 4.9, 0.39),
        (28.02, 69, 4.5, 0.32),
        (28.87, 70, 2.8, 0.25),
        (29.83, 42, 6.9, 0.25),
        (30.1, 65, 9.7, 0.25),
        (30.95, 49, 7.2, 0.28),
    ]
    return keys.play("strings", [(START + at(t) - 0.092, p, d * U, v) for t, p, d, v in score], SIZE / SR, seed=456)


def draw():
    # A high steel harmonic. Follow the player's change in pressure through
    # the whole turn, especially the slow last bend from Ab up to Bb.
    from scipy.interpolate import PchipInterpolator

    rng = np.random.default_rng(791)
    x = np.zeros((SIZE, 2), "f")

    def slide(bar, knots, amp, pan, onset=0.35, tail=0.44):
        u, notes = zip(*knots)
        t = np.arange(round(u[-1] * U * SR)) / SR
        p = PchipInterpolator(u, notes)(t / U)
        p += (
            0.089
            * np.sin(2 * np.pi * (4.45 * t + 0.128 * np.sin(t * 3.6)) + rng.uniform(-2, 2))
            * (0.15 + 0.85 * np.minimum(t / 0.97, 1))
        )
        p += 0.027 * np.sin(2 * np.pi * 0.68 * t)
        phase = np.cumsum(2 * np.pi * 440 / SR * np.exp2((p - 69) / 12))
        tone = 0.0
        for j, strength in enumerate([0.86, 0.34, 0.105, 0.091, 0.066, 0.008, 0.026, 0.013]):
            tone += (
                strength
                * np.sin((j + 1) * phase * (1 + 0.000009 * j * j) + rng.random() * 3)
                * np.exp(-t * (0.12 + 0.24 * j))
            )
        wave = np.tanh(tone * 1.17) * (1 - 0.13 * np.sin(3.8 * t + 0.27))
        wave += 0.035 * band(rng.standard_normal(len(t)), 700, 3700) * np.exp(-0.59 * t)
        env = (
            np.sin(0.5 * np.pi * np.clip(t / onset, 0, 1)) ** 1.65
            * np.sin(0.5 * np.pi * np.clip((t[-1] - t) / tail, 0, 1)) ** 2
        )
        put(x, trim(wave * env, 0.016, 0.057), START + at(bar), amp, pan)

    # Db – Bb – F – Ab. Each answer remembers a different half of this figure.
    slide(-2.75, [(0, 70), (0.7, 72.84), (1.75, 73.06), (2.16, 70), (4.8, 69.84)], -28, 0.41)
    slide(-1.98, [(0, 64.77), (2.35, 65.06), (3.04, 68.04), (5.3, 68), (8.6, 67.88)], -25, -0.42, 1.09, 1.08)
    slide(0.02, [(0, 65), (0.87, 67.83), (1.5, 68), (4.94, 67.98), (5.21, 65.23), (6.8, 65)], -29, 0.36, 0.53, 0.72)
    slide(5.24, [(0, 65.02), (1.12, 68.09), (2.3, 67.96), (4, 67.89)], -32, 0.49, 0.55, 0.64)
    slide(9.08, [(0, 63), (1.9, 67.99), (3.4, 68.12), (5, 67.88)], -31, -0.37, 0.7, 0.5)
    slide(12.99, [(0, 68.03), (1.46, 72.98), (2.63, 73.1), (2.94, 70), (5.3, 69.89)], -27, 0.51, 0.59, 0.55)
    slide(15.16, [(0, 68), (1.9, 70), (3, 69.93), (5, 69.09)], -33, -0.41)
    slide(16.98, [(0, 65), (1.18, 67.92), (2.9, 68.01), (3.38, 65.02), (5.55, 65.03)], -27, 0.44, 0.56, 0.48)
    slide(21.33, [(0, 63), (1.02, 67.9), (1.61, 68.02), (4, 68.1)], -30, 0.52)
    slide(23.39, [(0, 68), (1.12, 72.77), (2.84, 73.01), (4, 72.92), (6, 72.78)], -31, -0.46, 0.64)
    slide(25.13, [(0, 73), (1.26, 75.02), (2.51, 75.1), (3, 73.1), (5.2, 72.88)], -28, 0.35, 0.6)
    slide(26.99, [(0, 68), (1.08, 70), (2, 70.01), (2.85, 73.07), (5.92, 72.89)], -28, -0.38, 0.57)
    slide(
        29.84,
        [
            (0, 65),
            (1.64, 67.97),
            (3, 68.12),
            (3.81, 69.99),
            (5.82, 69.87),
            (6.58, 68.04),
            (8.12, 68),
            (9.02, 65.1),
            (12.3, 65),
        ],
        -24,
        0.35,
        0.69,
        0.99,
    )
    air = np.zeros_like(x)
    put(air, x[:, ::-1], 1.5 * U, -8, 0.11)
    put(air, x, 3 * U, -14, -0.12)
    y = band(x + air, 320, 5300)
    return 0.72 * y + 1.8 * room(y, 4.75, 1.17, 4900)


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    takes = dict(high=high, close=close, draw=draw, arc=arc, breath=breath)
    for name in sys.argv[1:] or takes:
        y = takes[name]()
        assert np.isfinite(y).all()
        sf.write(DEST / (name + ".wav"), y, SR, subtype="FLOAT")
        print(name, len(y), float(abs(y).max()), flush=True)
