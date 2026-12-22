"""Stay Till the Static. The downbeat belongs to the bass strings.

Each row holds a right-hand phrase and the changes under that hand.
A position is a sixteenth within a bar of 6/8. Right-hand cells give
position, strength, strings crossed (bass is 6), and timing offset in ms.
A fretted string stays live through every missed pass of the pick.
"""

import numpy as np
import soundfile as sf

from soundings import SR
from soundings.dsp import band, db
from tools.ice.maple import Pluck
from tools.tide.model import bell, comp, fx, level, shelf

from . import resonance
from .engine import STANDARD
from .first_light import SIZE, U
from .first_light_space import tape
from .static import OUT

FOLDER = OUT / "strum"
EXTRA = round(24 * U * SR)
LENGTH = SIZE + EXTRA


def when(i, j=0):
    return tape(i, j) + EXTRA / SR


LAND = [
    (0, 58, "643", 0),
    (1, 10, "34", 19),
    (2, 43, "4321", 18),
    (4, 13, "43", 9),
    (5, 22, "234", 4),
    (6, 34, "4321", 11),
    (8, 11, "54", 4),
    (9, 18, "23", 11),
    (10, 38, "4321", 4),
    (11, 17, "234", 11),
]
ANSWER = [
    (0, 41, "654", 0),
    (2, 21, "43", 7),
    (3, 36, "1234", 2),
    (5, 14, "234", -7),
    (6, 29, "5432", 2),
    (7, 16, "23", 11),
    (9, 14, "23", 6),
    (10, 31, "4321", -4),
    (11, 14, "23", 6),
]
LEAN = [
    (0, 52, "543", -4),
    (1, 11, "34", 20),
    (2, 44, "4321", 12),
    (4, 14, "54", 10),
    (5, 24, "23", 0),
    (6, 35, "4321", 7),
    (8, 19, "43", 4),
    (9, 17, "23", 6),
    (10, 34, "4321", -3),
    (11, 14, "23", 5),
]
RELEASE = [
    (0, 48, "643", -8),
    (2, 27, "432", 13),
    (3, 32, "123", 10),
    (5, 14, "23", 0),
    (6, 35, "54321", 10),
    (8, 18, "43", 8),
    (9, 24, "123", 12),
    (11, 20, "234", 5),
]

FALL = [
    (0, 45, "65432", -5),
    (1, 12, "23", 10),
    (3, 32, "1234", 7),
    (5, 17, "234", -8),
    (6, 36, "5432", 3),
    (7, 14, "23", 10),
    (9, 26, "123", 5),
    (10, 20, "432", -1),
    (11, 10, "23", 8),
]
RISE = [
    (0, 46, "6543", -2),
    (2, 30, "432", -2),
    (3, 25, "123", 12),
    (5, 16, "234", -4),
    (6, 42, "54321", 2),
    (8, 23, "432", -4),
    (9, 28, "123", 4),
    (11, 16, "234", -6),
]
UNDER = [
    (0, 42, "654", -3),
    (2, 28, "432", 4),
    (3, 16, "23", 8),
    (5, 20, "123", 6),
    (6, 32, "543", -4),
    (8, 18, "432", 0),
    (9, 23, "123", 11),
    (11, 13, "234", 3),
]
TURN = [
    (0, 44, "65432", -1),
    (2, 21, "43", 5),
    (3, 25, "123", 11),
    (5, 16, "23", 6),
    (6, 34, "5432", 8),
    (8, 28, "4321", -2),
    (9, 19, "123", 4),
    (10, 26, "4321", 4),
    (11, 18, "234", 1),
]

# Two bars on one bass, moving the pinky. At the third downbeat only
# the low end changes. The full descent is saved for the repeat.
OPENING = [
    (LAND, [(0, "1x3210"), (9, "1x3213")]),
    (ANSWER, [(0, "1x3213"), (5, "1x3210")]),
    (LEAN, [(0, "x02010"), (5, "x02013"), (8, "x02010")]),
    (RELEASE, [(0, "320013"), (5, "320003"), (8, "320000")]),
]
SECOND = [
    (LAND, [(0, "x32030"), (9, "x32033")]),
    (ANSWER, [(0, "x32033"), (5, "x32030")]),
    (LEAN, [(0, "022000"), (5, "022003"), (8, "022000")]),
    (RELEASE, [(0, "xx0233"), (5, "xx0232"), (8, "xx0202")]),
]
VERSE = [
    (LAND, [(0, "1x3210"), (9, "1x3213")]),
    (FALL, [(0, "032010"), (3, "032030"), (6, "032010")]),
    (UNDER, [(0, "x02010")]),
    (ANSWER, [(0, "320000"), (6, "320003")]),
    (RISE, [(0, "1x3210"), (6, "1x3213"), (9, "1x3210")]),
    (FALL, [(0, "032010"), (8, "032030")]),
    (UNDER, [(0, "xx0211")]),
    (RISE, [(0, "x02010"), (6, "x02013"), (8, "x02010")]),
    (TURN, [(0, "3x0013")]),
    ([(0, 44, "65432", -5), (2, 17, "43", 8), (3, 22, "123", 6)], [(0, "320003")]),
]
# The last two notes of the first question anticipate the vocal pickup.
# Return in the gaps after 'snow' and 'the one we went to'.
FIGURE = [
    (
        [
            (0, 42, "32", 7),
            (2, 34, "1", 27),
            (3, 38, "1", 14),
            (5, 14, "3", -7),
            (6, 32, "2", 8),
            (7, 22, "3", 17),
            (9, 31, "1", 2),
            (10, 33, "1", 0),
        ],
        [(0, "x32030"), (3, "x32033"), (8, "x32030"), (10, "x32033")],
    ),
    (
        [
            (0, 42, "31", -3),
            (2, 31, "1", 19),
            (3, 27, "1", 25),
            (5, 29, "2", 4),
            (6, 32, "3", 4),
            (8, 19, "4", 8),
            (9, 27, "32", 8),
        ],
        [(0, "x20003"), (2, "x20002"), (3, "x20000"), (5, "x20030"), (8, "x20000")],
    ),
    ([(0, 26, "43", 3), (5, 16, "23", 18), (9, 21, "2", 35)], [(0, "022030")]),
    ([(0, 28, "43", 8), (6, 19, "32", 15), (9, 22, "1", 3)], [(0, "xx0202")]),
    ([(0, 27, "32", 8), (6, 18, "1", 4), (9, 24, "2", 14)], [(0, "x32030")]),
    (
        [
            (0, 29, "43", 0),
            (4, 21, "3", 17),
            (5, 27, "2", 12),
            (6, 35, "1", 3),
            (8, 30, "1", 2),
            (9, 23, "1", 10),
            (11, 20, "2", -8),
        ],
        [(0, "x20030"), (6, "x20003"), (8, "x20002"), (9, "x20000")],
    ),
    ([(0, 27, "32", 5), (6, 17, "2", 3), (9, 25, "1", 0)], [(0, "x02010")]),
    ([(0, 22, "43", 0), (7, 23, "3", 14), (9, 26, "2", 8), (10, 32, "1", 1)], [(0, "022030")]),
    ([(0, 33, "31", 9), (5, 26, "2", 6), (6, 28, "3", 0), (9, 21, "2", 7)], [(0, "xx0233")]),
    ([(0, 28, "21", 1)], [(0, "xx0232")]),
]


def take(chart, capo, seed, *, lead=0.35, tail=2.0):
    tuning = tuple(p + capo for p in STANDARD)
    rng = np.random.default_rng(seed)
    grips, strokes = [], []
    for i, (pattern, changes) in enumerate(chart):
        ts = lead + 6 * i * U
        for u, f in changes:
            grip = tuple(None if k == "x" else p + int(k, 16) for p, k in zip(tuning, f, strict=True))
            grips.append((ts + 0.5 * u * U, grip))
        for u, v, path, lean in pattern:
            at = ts + 0.5 * u * U
            hand = next(g for a, g in reversed(grips) if a <= at + 1.0e-6)
            line = [6 - int(k) for k in path if hand[6 - int(k)] is not None]
            assert line, (i, u, path)
            down = line[-1] > line[0] if len(line) > 1 else not u % 2
            start = at + lean / 1000 + rng.normal(0, 0.003)
            width = (0.0057 if down else 0.0043) * rng.uniform(0.8, 1.33)
            for j, s in enumerate(line):
                pressure = (1 if j == 0 else 0.84) * (1.38 if s == 5 else 0.82 if s in (3, 4) else 1.0)
                force = v * 0.01 * pressure * rng.uniform(0.90, 1.12) * min(1, (v / 30) ** 0.63)
                strokes.append((start, s, hand[s], down, force, at))
                start += width * rng.uniform(0.59, 1.4)
    end = lead + 6 * U * len(chart) + tail
    score = []
    for j, (t, s, m, down, v, at) in enumerate(strokes):
        lift = next((a - 0.018 for a, g in grips if a > at + 0.01 and g[s] != m), end)
        # A light return pass doesn't silence a ringing course. Let
        # its old motion bleed through until the next firm contact.
        touch = min(
            (a + 0.009 + 0.27 * max(0.0, 1 - w / v) ** 1.5 for a, k, _, _, w, _ in strokes[j + 1 :] if k == s),
            default=end,
        )
        stop = min(lift, touch, end, t + 2.4)
        score.append(Pluck(s, m, down, v, t, stop, 0.075 if stop == touch else 0.079, 0))
    y = resonance.render(score, grips, [], tuning, round(end * SR), seed, round_pick=True)
    y = fx(
        band(y, 73, 14800),
        bell(117, -1.9),
        bell(245, 1.2),
        bell(520, 1.3),
        bell(968, -5.7, 1.45),
        bell(1720, 1.7, 1.7),
        shelf(3500, 1.9),
    )
    y *= db(-17 - level(y))
    return fx(y, comp(-18, 2, 18, 108))


def record():
    FOLDER.mkdir(exist_ok=True, parents=True)
    for name, chart, capo, seed in [("neck", OPENING + VERSE, 1, 732), ("answer", SECOND + FIGURE, 6, 612)]:
        y = take(chart, capo, seed)
        y = fx(y, bell(865, -2.3, 1.2), bell(111, -1.2), bell(206, 1.3))
        sf.write(FOLDER / (name + ".wav"), y, SR, subtype="FLOAT")
        print(name, len(y), level(y), flush=True)


# The thumb and first upstroke are common to both refrains. Answer the
# lyric with the upper courses. On 'gone', the wrist misses the strings.
REFRAIN = [
    (RISE, [(0, "133211"), (8, "1x3210")]),
    (ANSWER, [(0, "1x3210"), (3, "1x3213"), (6, "1x3210")]),
    (UNDER, [(0, "032010"), (8, "032030")]),
    (FALL[:5], [(0, "x32033")]),
    (LAND, [(0, "133211")]),
    (TURN, [(0, "1x3231")]),
    ([(0, 40, "65432", -6), (2, 17, "43", 7), (3, 24, "123", 9), (6, 35, "54321", 2)], [(0, "020100")]),
    (
        [(0, 39, "543", -1), (3, 24, "21", 20), (5, 17, "23", 3), (6, 23, "432", 6), (9, 29, "123", 4)],
        [(0, "x02010")],
    ),
    (UNDER, [(0, "1x3210")]),
    (
        [(0, 44, "654", 0), (2, 17, "43", 7), (3, 29, "12", 15), (7, 17, "3", 12), (9, 20, "23", 0)],
        [(0, "4x3111")],
    ),
    (RELEASE, [(0, "xx0211")]),
    ([(0, 43, "64321", 0)], [(0, "3x0013")]),
    ([(0, 36, "64321", 4)], [(0, "133211")]),
    ([(0, 35, "643", 0), (5, 14, "23", 7), *TURN[4:]], [(0, "1x3210")]),
    (RISE, [(0, "032010"), (8, "032030")]),
    (FALL, [(0, "x32033")]),
    (TURN, [(0, "xx0211")]),
    (RISE, [(0, "133211"), (8, "1x3213")]),
    ([(0, 43, "65432", -2), (2, 19, "43", 0), (3, 34, "123", 7), (6, 42, "654321", 5)], [(0, "020100")]),
]


def reprise():
    # The original strum keeps sounding on the left of the first chorus.
    # The same wrist now plays into the gaps at the right.
    neck = take(REFRAIN, 1, 337)
    sf.write(FOLDER / "refrain.wav", neck, SR, subtype="FLOAT")
    coda = [
        FIGURE[0],
        (
            [(0, 37, "531", -2), (2, 24, "1", 17), (3, 22, "1", 25), (5, 21, "2", 4), (6, 33, "32", 6)],
            [(0, "320003"), (2, "320002"), (3, "320000"), (5, "320030"), (6, "320003")],
        ),
    ]
    sf.write(FOLDER / "reply.wav", take(coda, 6, 831), SR, subtype="FLOAT")


def second_pass():
    from .engine import guitar
    from .first_light import CHART, high
    from .static import N, rhythm

    # The broader strokes under the two refrains use the same softer
    # contact as the run-up. Play the minor substitution in one pass.
    for name, fn in [
        ("broad", lambda: guitar(CHART, N, round_pick=True)),
        ("top", lambda: high(round_pick=True)),
        ("double", lambda: rhythm(True, round_pick=True)),
    ]:
        y = fn()
        sf.write(FOLDER / (name + ".wav"), y, SR, subtype="FLOAT")
        print(name, len(y), level(y), flush=True)


if __name__ == "__main__":
    record()
    reprise()
    second_pass()
