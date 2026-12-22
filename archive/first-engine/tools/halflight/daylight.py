"""The low, far side of the pick becomes the close side."""

import sys

import numpy as np

from soundings.dsp import band, put, room, spread, trim
from tools.band import keys, kit
from tools.sketch.afterglow import close_lead, performance
from tools.tide.model import bell, comp, fx, shelf

from .colors import body
from .desk import SR, note, shift
from .noon import s


def doubles():
    # Make the reflected notes duller and slower than their direct sound.
    electric = s.part("Hand2")
    x = band(band(electric, 117, 791), 90, 1590)
    x = fx(x, bell(287, -1.91), bell(576, -1.87, 1.74), comp(-24, 2.17, 21, 124))
    ac = s.part("Pluck")
    ac = fx(ac, bell(390, -1.15), bell(962, -1.82), shelf(3120, -0.98))
    x = spread(x, 1.26)
    # The little note you hear through the wall is the note in the hand.
    whole = ac * 0.77 + x * 0.72
    z = spread(room(band(whole, 219, 4090), 3.86, 1.32, 4910), 1.21)
    side = shift(z, 0.0034, 331)
    y = s.empty()
    put(y, side[:, ::-1], 0.024, -1.08, 0.11)
    put(y, side, 0.099, -5.61, -0.32)
    ambience = band(y, 310, 3240)
    # Let the fingers come through rather than bringing in a second tune.
    s.ride(
        ambience,
        [
            (0, 1.26),
            (3, 0.26),
            (6, 1.27),
            (9, 0.76),
            (14, -1.3),
            (16, -3.1),
            (24, -3.21),
            (31, -1.73),
            (32, -4.61),
            (39, -5.8),
            (48, -6.81),
            (51, -8.24),
            (58, -6.3),
            (62, -5.82),
            (64, 0.95),
            (68, 1.13),
        ],
    )
    s.ride(
        x,
        [
            (0, 0.5),
            (6, 0.03),
            (8, -1.09),
            (11, -1.4),
            (14, -2.38),
            (16, -4.97),
            (23, -4.47),
            (31, -7.11),
            (32, -13.36),
            (36, -17.1),
            (41, -15.34),
            (45, -10.21),
            (52, -14.13),
            (57, -15.61),
            (63, -8.53),
            (64, -2.5),
        ],
    )
    s.ride(
        ac,
        [
            (0, -9.21),
            (2.2, -9.78),
            (5, -10.47),
            (7, -8.12),
            (8, -4.45),
            (12, -3.48),
            (15, -2.1),
            (16, -0.27),
            (23, -0.37),
            (24, -0.08),
            (29, -1.76),
            (31, -4.79),
            (32, -14.42),
            (36, -16.24),
            (39, -12.44),
            (42, -16.05),
            (46, -11.11),
            (48, -15.23),
            (55, -12.74),
            (56, -16.4),
            (60, -14.61),
            (62, -11.49),
            (64, -1.72),
            (70, -2.23),
        ],
    )
    s.write("Line", x + ac + ambience)


def rhythm():
    x = s.part("Palm")
    x = fx(x, bell(315, -0.65), bell(1800, -0.68), shelf(7210, -1.21))
    left = s.empty()
    put(left, shift(x[:, ::-1], 0.00144, 172), 0.027, -9.41, 0.6)
    x += band(left, 191, 6860)
    x += 0.86 * spread(room(band(x, 183, 7160), 1.81, 0.95, 6210), 1.31)
    s.ride(
        x,
        [
            (0, -89),
            (14, -89),
            (15.74, -73),
            (15.963, -2.73),
            (17, -3.21),
            (20, -3.48),
            (24, -3.01),
            (28, -3.16),
            (31, -2.64),
            (32, -1.03),
            (39, -1.36),
            (40, -0.61),
            (48, 0.2),
            (56, 0.36),
            (60, 0.2),
            (63, -0.38),
            (64, -1.21),
        ],
    )
    s.write("Pulse", x)
    r = np.random.default_rng(11)
    bass = s.empty()
    for j, b in enumerate(range(0, 65, 8)):
        p = [33, 28, 37, 35][j % 4]
        for u, v, d in [(0, -21.67, 5.11), (5.48, -25.33, 2.27)]:
            if (j < 2 or j == 8) and u:
                continue
            a, pre = keys.note("bass_electric", p, d * 0.48, 0.63, (j + int(u)) % 4)
            a = trim(band(a, 34, 576)[: round(SR * d * 0.49)], 0.011, 0.21)
            note(bass, a, s.at(b + u) - pre, v)
            z = body(p, d * 0.49, r, 0.53, 0.46)
            note(bass, z, s.at(b + u), v - 4.31)
    bass = fx(bass, bell(116, -2.1), comp(-22, 2.73, 16, 116))
    s.ride(
        bass,
        [
            (0, -9.33),
            (7, -8.63),
            (8, -6.37),
            (15, -6.11),
            (16, -2.72),
            (24, -2.81),
            (32, -1.61),
            (40, -1.78),
            (48, -1.4),
            (55, -1.32),
            (62, -1.18),
            (64, -2.43),
        ],
    )
    s.write("Slow", bass)
    kitpart = s.empty()
    for b in range(16, 63, 4):
        for u in [0] if b < 24 else [0, 2.5] if b % 8 == 0 else [0, 2.49] if b >= 48 else [0]:
            raw = kit.hit("kick_soft", 0.65, r)
            a = band(trim(raw[: round(SR * 0.398)], 0.0018, 0.24), 38, 1680)
            note(
                kitpart,
                a,
                s.at(b + u),
                (-26 if b < 24 else -23.46 if b < 32 else -21.02) - (1.88 if u else 0),
            )
        if b < 32 or b == 60:
            continue
        beat = s.at(b + 2) + 0.016
        a = trim(kit.hit("clap_dry", 0.69, r)[: round(SR * 0.168)], 0.001, 0.12)
        note(kitpart, band(a, 270, 5050), beat, -32.08, -0.23)
        a = trim(kit.hit("snare_low", 0.52, r)[: round(SR * 0.24)], 0.0012, 0.13)
        note(kitpart, band(a, 101, 2900), beat + 0.006, -28.32, 0.14)
    s.write("Foot", kitpart + 0.51 * room(kitpart, 0.74, 0.66, 4980))


WORDS = [
    ("All af- ter- noon,", [(31.05, 59, 78), (32.03, 61, 89), (32.57, 59, 48), (33.53, 64, 103), (36.01,)]),
    ("the moon’s been out.", [(38.95, 59, 39), (39.98, 64, 97), (41.10, 59, 41), (41.57, 59, 99), (44.43,)]),
    ("White as a pill", [(47.52, 64, 92), (48.64, 61, 47), (49.01, 59, 39), (49.53, 64, 104), (51.87,)]),
    (
        "in the back of your mouth.",
        [
            (54.84, 59, 51),
            (55.34, 59, 38),
            (55.94, 66, 101),
            (56.98, 64, 52),
            (57.43, 61, 51),
            (57.97, 59, 103),
            (61.28,),
        ],
    ),
]


def voice():
    y = s.empty()
    for j, (words, n) in enumerate(WORDS):
        pts = [(s.at(u), p, s.span(u, v[0] - u), k) for (u, p, w), v, k in zip(n, n[1:], words.split())]
        begin = pts[0][0] - 0.22
        d = s.at(n[-1][0]) - begin + 0.93
        contour = performance(
            [pts], [[w for u, p, w in n[:-1]]], [[0.42, 0.38, 0.46, 0.42][j]], begin, d, 439 + j
        )
        a = close_lead(contour, low=0.28, opening=0.74, edge=0.066)
        note(y, a, begin, [-18.71, -18.99, -17.51, -17.07][j])
    a = fx(band(y, 93, 5900), bell(371, -0.86), bell(1647, -1.28), comp(-19, 1.84, 24, 139))
    s.write("Low", a + 0.67 * room(band(a, 263, 3480), 2.51, 1.13, 4280))


if __name__ == "__main__":
    if "line" in sys.argv:
        doubles()
    if "band" in sys.argv:
        rhythm()
    if "lead" in sys.argv:
        voice()
