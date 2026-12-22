"""Singer's score. Times land on the vowel. Give the consonant its lead-in.

There are two clocks here. Earliest articulation is for reading/lyrics.
Vowel time is for the note, and doesn't move when a consonant needs longer.
"""

from dataclasses import replace

import numpy as np

from soundings.dsp import auto, db, trim
from tools.tide.model import comp, fx, level

from .afterglow import SCORE, close_lead, performance
from .arrange import print_bus
from .full_song import RAW, U, at
from .full_voice import BRIDGE, HOOK, LAMPS, V2
from .full_voice import melody as rough
from .round_hum import RATE, blur

# The pickups lean in early enough to sing the whole thought. Numbers are
# eighths. A note after the final syllable is the lift of that syllable.
VERSE = [
    (2, [-1.06, -0.58, 0.04, 1.24, 1.77, 2.32, 4.51]),
    (3, [-0.74, 0.03, 1.18, 1.88, 2.49, 4.16]),
    (4, [-0.91, -0.46, 0.14, 1.99, 2.48, 3.08, 4.68]),
    (5, [-0.74, -0.34, 0.12, 3.69]),
    (6, [-0.51, 0.06, 1.61, 2.19, 4.57]),
    (7, [-0.91, -0.47, 0.06, 1.38, 2.08, 3.46, 4.48]),
    (8, [-0.41, 0.15, 2.73, 4.35]),
    (9, [-1.16, -0.48, 0.07, 1.29, 1.91, 4.22]),
]
TURN = [
    (18, [-0.56, 0.05, 1.14, 1.65, 2.28, 2.95, 4.30, 6.13, 9.53]),
    (20, [-0.68, 0.05, 1.28, 1.82, 3.23, 4.58]),
    (21, [-0.49, 0.04, 2.47, 3.04, 5.26]),
]
SECOND = [
    (24, [-1.05, -0.54, 0.06, 1.39, 1.88, 2.47, 4.54]),
    (25, [-0.68, 0.02, 1.62, 2.31, 4.12]),
    (26, [-1.01, -0.50, 0.07, 1.61, 2.24, 3.04, 4.97]),
    (27, [-0.48, 0.04, 3.71]),
    (28, [-0.52, 0.08, 1.53, 3.07, 4.57]),
    (29, [-0.57, 0.05, 1.97, 2.5, 4.31]),
    (30, [-1.06, -0.54, 0.05, 1.6, 2.17, 3.24, 4.98]),
    (31, [-0.57, 0.04, 1.27, 2.78, 4.35]),
    (32, [-0.64, 0.05, 1.69, 2.89, 5.26, 5.95, 9.79]),
    (34, [-0.89, -0.1, 1.48, 2.65, 5.18, 5.94, 10.23]),
]
SNOW = [
    (52, [-1.35, -0.49, 0.12, 1.41, 1.97, 3.02, 4.68]),
    (53, [-0.9, -0.49, 0.05, 1.68, 2.31, 3.06, 3.53]),
    (54, [-1.36, -0.48, 0.07, 2.33, 2.98, 4.61]),
    (55, [-0.85, -0.43, 0.12, 4.04]),
    (56, [0.71, 3.43]),
    (57, [0.79, 3.64]),
    (58, [0.68, 3.40]),
    (59, [-1.95, -1.23, -0.14, 0.44, 1.73, 3.0, 4.79]),
    (60, [-0.45, 0.11, 1.48, 3.03, 5.46, 6.13, 9.94]),
]


def chorus(i):
    # 'Sta' carries the phrase. A short 'tic' is part of the same gesture.
    # On the long line leave a true gap before the 't' of 'takes'.
    return [
        (i, [0.04, 1.63, 2.19, 3.03, 4.57, 5.27]),
        (i + 1, [-0.12, 1.61, 2.16, 2.96, 4.52, 5.3]),
        (i + 2, [0.03, 1.78, 2.29, 3.03, 4.53, 5.98, 7.54, 8.16, 10.26 if i != 62 else 10.65]),
        (i + 4, [-0.24 if i != 62 else -0.02, 1.61, 2.19, 3.02, 4.55, 5.36]),
        (i + 5, [0.04, 1.69, 2.28, 3.04, 4.42, 5.06]),
        (i + 6, [-0.51, 0.04, 1.96, 2.61, 5.11, 6.02, 10.14 if i != 62 else 10.71]),
    ]


CLOCK = VERSE + chorus(10) + TURN + SECOND + chorus(36) + SNOW + chorus(62)
SOURCES = rough()
WEIGHT = [x[3] for x in SCORE[:17]] + [x[4] for x in V2 + LAMPS + HOOK + BRIDGE] + [x[3] for x in SCORE[17:]]
WIDTH = [x[4] for x in SCORE[:17]] + [x[5] for x in V2 + LAMPS + HOOK + BRIDGE] + [x[4] for x in SCORE[17:]]
assert len(SOURCES) == len(WEIGHT) == len(WIDTH) == len(CLOCK) == 48

# Milliseconds ahead of the note. Breath is silent, there is no added
# fricative track. Separate aspirates, hard stops and linked syllables.
ATTACK = {
    "at": 0,
    "a": 0,
    "quar": 68,
    "ter": 37,
    "to": 38,
    "six": 88,
    "they’re": 42,
    "read": 48,
    "ing": 0,
    "the": 35,
    "names": 48,
    "of": 0,
    "schools": 113,
    "that": 39,
    "are": 0,
    "closed": 88,
    "for": 62,
    "snow": 106,
    "you": 37,
    "turn": 48,
    "it": 0,
    "up": 0,
    "one": 35,
    "we": 29,
    "went": 42,
    "slow": 100,
    "down": 47,
    "where": 47,
    "sig": 74,
    "nal": 31,
    "goes": 43,
    "stay": 107,
    "till": 40,
    "sta": 112,
    "tic": 41,
    "takes": 60,
    "song": 89,
    "i’ll": 0,
    "hum": 52,
    "part": 54,
    "that’s": 46,
    "gone": 48,
    "they": 44,
    "call": 49,
    "by": 39,
    "new": 44,
    "name": 45,
    "now": 45,
    "say": 78,
    "old": 0,
    "beat": 54,
    "be": 44,
    "hind": 53,
    "foot": 65,
    "hill": 56,
    "you’d": 37,
    "let": 32,
    "me": 34,
    "out": 0,
    "so": 65,
    "my": 34,
    "dad": 42,
    "would": 38,
    "n’t": 29,
    "see": 78,
    "your": 32,
    "car": 52,
    "i’d": 0,
    "count": 52,
    "ten": 42,
    "steps": 108,
    "then": 43,
    "round": 42,
    "if": 0,
    "lights": 45,
    "were": 35,
    "still": 83,
    "on": 0,
    "get": 40,
    "back": 49,
    "in": 0,
    "al": 0,
    "ways": 39,
    "left": 42,
    "them": 35,
    "ra": 38,
    "di": 35,
    "o’s": 0,
    "off": 0,
    "and": 0,
    "light": 43,
    "o": 0,
    "ver": 38,
    "head": 51,
    "leaves": 46,
    "square": 113,
    "gold": 49,
    "two": 48,
    "three": 83,
    "roll": 53,
    "win": 40,
    "dow": 36,
    "i": 0,
    "don’t": 49,
    "make": 38,
    "four": 73,
}


def word(s):
    return s.lower().strip(".,-").replace("'", "’")


def chart():
    out = []
    for j, ((bar, pos), src) in enumerate(zip(CLOCK, SOURCES, strict=True)):
        assert len(pos) == len(src) + 1
        pitches = [p for _, p, _, _ in src]
        if j == 15:
            pitches = [56, 61, 60, 63, 58]
        if j == 16:
            pitches = [58, 61, 63, 68]
        # Keep the backing vowels on chord tones without throwing the
        # article 'the' up in the air ahead of the last high 'song'.
        if j == 44:
            pitches[-2] = 65
        weights = WEIGHT[j].copy()
        if j == 15:
            weights = [39, 76, 33, 94, 58]
        if j == 16:
            weights = [32, 91, 33, 99]
        for k, (_, _, _, s) in enumerate(src):
            w = word(s)
            if w == "tic":
                weights[k] = 45
            if w in ("the", "of", "a", "to", "them"):
                weights[k] = min(39, weights[k])
            if w == "that’s":
                weights[k] = 47
            if w == "sta":
                weights[k] = max(91, weights[k])
        out.append(
            (
                [
                    (at(bar, a), p, (z - a) * U, s)
                    for a, z, p, (_, _, _, s) in zip(pos, pos[1:], pitches, src)
                ],
                weights,
            )
        )
    return out


SUNG = chart()


def notes():
    # LRC, MIDI lyrics and screen cues start with the consonant. Don't
    # light up a syllable through a break in the voice.
    result = []
    for g, _ in SUNG:
        begins = [t - ATTACK[word(s)] / 1000 for t, p, d, s in g]
        row = []
        for k, (t, p, d, s) in enumerate(g):
            stop = begins[k + 1] if k + 1 < len(g) else t + d
            if word(s) == "tic" and k + 1 < len(g):
                stop = min(stop, t + 0.246)
            if word(s) == "it" and k + 1 < len(g) and word(g[k + 1][3]) == "to":
                stop = min(stop, t + 0.235)
            if word(s) == "beat":
                stop -= 0.074
            row.append((begins[k], p, stop - begins[k], s))
        result.append(row)
    return result


def check():
    cue = notes()
    assert all(d > 0.08 for r in cue for _, _, d, _ in r)
    for j, (a, b) in enumerate(zip(cue, cue[1:])):
        gap = b[0][0] - a[-1][0] - a[-1][2]
        assert gap >= 0.085, (j, gap)
    print("Checked", len(cue), "lines", sum(map(len, cue)), "syllables")


if __name__ == "__main__":
    check()


def delivery(indices, start, duration, seed):
    rows = [SUNG[j][0] for j in indices]
    line = performance(
        rows, [SUNG[j][1] for j in indices], [WIDTH[j] for j in indices], start, duration, seed
    )
    amp = line.weight.copy()
    mouth = line.mouth.copy()
    clock = start + np.arange(len(amp)) / RATE
    for g in rows:
        for k, (t, p, d, s) in enumerate(g):
            w = word(s)
            # Shape the releases within each word. Hold the first vowel
            # of a diphthong, moving the lips late in the note.
            a, b = np.searchsorted(clock, [t - 0.14, t + d + 0.035])
            x = clock[a:b] - t
            if k:
                lead = ATTACK[w] * 0.001
                depth = (
                    0.77
                    if w in ("be", "takes", "tic", "back", "part", "steps", "to")
                    else 0.48
                    if lead > 0.04
                    else 0.22
                )
                amp[a:b] *= 1 - depth * np.exp(-(((x + 0.34 * lead) / max(0.021, lead * 0.53)) ** 2))
            if w in (
                "stay",
                "name",
                "names",
                "now",
                "hind",
                "lights",
                "down",
                "snow",
                "goes",
                "gold",
                "slow",
                "say",
                "old",
                "ways",
                "beat",
                "three",
                "four",
            ):
                mouth[a:b] *= 1 - 0.49 * np.clip((x / d - 0.75) / 0.21, 0, 1)
            if w in ("the", "them", "to", "a", "be", "of", "tic"):
                mouth[a:b] *= 0.72
                amp[a:b] *= 0.83
            if w in ("left", "part", "sta", "make", "beat", "six", "hind", "square"):
                mouth[a:b] *= 1.09
            if (w == "tic" and k + 1 < len(g)) or (
                w == "it" and k + 1 < len(g) and word(g[k + 1][3]) == "to"
            ):
                # Clear the final stop completely. No extra hiss or
                # simulated plosives in the guide.
                amp[a:b] *= 1 - np.clip((x - 0.155) / 0.088, 0, 1) * np.clip((d - 0.008 - x) / 0.045, 0, 1)
            if w == "beat":
                amp[a:b] *= 1 - np.clip((x - d + 0.194) / 0.076, 0, 1) * np.clip((d - x) / 0.046, 0, 1)
    return replace(line, weight=blur(amp, 0.007), mouth=blur(mouth, 0.009))


# Use the original microphone colours for each part. The bridge gets
# successively closer. The accompaniment falls away on the three steps.
TAKES = [
    ("turn", 14, 17, 57.77, 9.15, 0.25, 0.66, 0.16, -22.68),
    ("verse", 0, 8, 22.0, 18.42, 0.18, 0.73, 0.19, -23.94),
    ("first", 8, 14, 40.45, 17.68, 0.14, 0.73, 0.19, -18.94),
    ("hill", 17, 25, 70.11, 18.04, 0.19, 0.73, 0.17, -23.24),
    ("lamps", 25, 27, 87.6, 9.29, 0.195, 0.76, 0.19, -21.04),
    ("hook", 27, 33, 96.37, 17.65, 0.14, 0.76, 0.20, -18.45),
    ("snow", 33, 37, 130.33, 9.14, 0.25, 0.64, 0.15, -24.15),
    ("count", 37, 40, 139.5, 6.24, 0.21, 0.64, 0.12, -23.26),
    ("four", 40, 42, 145.39, 7.1, 0.19, 0.69, 0.13, -24.22),
    ("return", 42, 48, 152.18, 17.7, 0.148, 0.81, 0.24, -18.51),
]


def sing_take(take):
    name, a, b, start, dur, low, mouth, edge, vol = take
    line = delivery(range(a, b), start, dur, 841 + a * 7)
    y = close_lead(line, low, mouth, edge)
    y *= db(vol - level(y) + 0.45)
    y = fx(y, comp(-16, 1.75, 22, 145))
    y *= db(vol - level(y))
    if name == "turn":
        auto(y, [(0, -0.84), (4, -0.64), (6, -0.16), (6.76, 0.4), (7.62, 0.55), (7.95, 1.24)])
    elif name == "return":
        auto(
            y,
            [
                (0, -2.65),
                (2.3, -2.1),
                (4.3, 0.42),
                (4.7, 1.29),
                (10, 1.2),
                (12.8, 1.29),
                (14, 0.19),
                (16.87, -0.6),
            ],
        )
    elif name == "lamps":
        auto(y, [(0, -1.35), (3.65, -1.01), (5.1, 0.62), (8.9, 0.8)])
    elif name == "four":
        auto(y, [(0, 0.5), (3, 0.38), (4, 0.24), (6.3, -1.4)])
    print_bus(RAW, name, trim(y, 0.03, 0.24))


if __name__ == "__main__":
    import sys

    for take in TAKES:
        if take[0] in sys.argv or ("all" in sys.argv and not (RAW / (take[0] + ".wav")).is_file()):
            sing_take(take)
