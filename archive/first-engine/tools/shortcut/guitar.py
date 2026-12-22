"""Two independent right hands playing the Shortcut chart.

The lower guitar keeps the thumb pulse in the same register as the voice.
The second player takes a narrow set of inversions further up the neck.
"""

from dataclasses import replace
import numpy as np
import soundfile as sf

from soundings.dsp import band, db, trim
from tools.tide.model import fx, shelf, bell
from .guitar_body import Pluck, OPEN, instrument
from .score import bars, at, DIR, SR, N

# Grips for the top four strings of a second guitar with a capo at fret five.
HIGH = {
    "G": (None, None, 55, 62, 67, 71),
    "G/B": (None, None, 59, 62, 67, 71),
    "G6": (None, None, 55, 64, 67, 71),
    "D": (None, None, 57, 62, 66, 69),
    "D/F#": (None, None, 57, 62, 66, 69),
    "Dsus4": (None, None, 57, 62, 67, 69),
    "Em": (None, None, 59, 64, 67, 71),
    "Em7": (None, None, 59, 62, 67, 71),
    "Em9": (None, None, 59, 62, 66, 71),
    "C": (None, None, 55, 60, 64, 72),
    "Cadd9": (None, None, 55, 62, 64, 72),
    "Cmaj7": (None, None, 55, 60, 64, 71),
    "Cm": (None, None, 55, 60, 67, 75),
    "Am7": (None, None, 57, 60, 67, 72),
    "B7": (None, None, 57, 63, 66, 71),
    "A7": (None, None, 57, 61, 64, 69),
}


class Hands:
    def __init__(self, second=False):
        self.r = np.random.default_rng(75017 + int(second))
        self.second = second
        self.events = []
        self.moves = []
        self.v = 1.0
        self.offset = 0.0
        self.row = None

    def setup(self, i):
        b = bars[i]
        self.i = i
        self.row = HIGH[b.name] if self.second else b.pitches
        self.low = next(k for k, x in enumerate(self.row) if x is not None)
        self.v = (0.78 + 0.26 * b.energy) * self.r.uniform(0.968, 1.037)
        if not self.second:
            # Keep the alternating bass audible when the index finger
            # leaves the A string and the low F sharp is taken by the thumb.
            if b.name == "D/F#":
                self.v *= 1.117
            elif b.name == "G/B":
                self.v *= 1.05
            elif b.name in ("D", "Dsus4"):
                self.v *= 1.048
            if i == 53:
                self.v *= 1.056
        else:
            if b.name in ("Am7", "D/F#", "Dsus4"):
                self.v *= 0.862
        self.offset = self.r.normal(0.011 if self.second else 0.001, 0.0046)
        self.wrist = (
            self.r.uniform(0.13, 0.171)
            if not self.second
            else self.r.uniform(0.094, 0.128)
        )
        self.carry = self.r.uniform(1.04, 1.68)
        self.swing = self.r.normal(0.0065, 0.0043)

    def when(self, q):
        # The arm is moving through the space on skipped strokes too.
        return (
            at(4 * self.i + q)
            + self.offset
            + (self.swing if q % 1 else 0)
            + self.r.normal(0, 0.0033)
        )

    def contact(self, q, s, v, hold, kind, location, t, p, mute):
        p = self.row[s] if p is None else p
        if p is None:
            return
        # If a string remains fretted through the bar, leave it alone until
        # the right hand re-engages it. Open strings take a little longer to stop.
        end = at(4 * self.i + q + hold)
        if self.i + 1 < len(bars):
            nxt = bars[self.i + 1]
            next_row = HIGH[nxt.name] if self.second else nxt.pitches
            change = at(4 * self.i + 4)
            travel = abs(p - (next_row[s] or p))
            if next_row[s] == p:
                end = min(end, change + self.carry)
            else:
                gate = 0.021 if p == OPEN[s] else 0.046 + 0.009 * travel
                end = min(end, change - self.r.uniform(0.67, 1.18) * gate)
        vel = self.v * v * self.r.uniform(0.933, 1.068)
        self.events.append(
            Pluck(
                t,
                s,
                p,
                vel,
                end,
                kind,
                location,
                self.r.uniform(0.037, 0.066),
                mute,
                self.row,
                at(4 * self.i + 4),
            )
        )

    def pick(self, q, s, v, hold=4.8, p=None, kind=None, mute=0.0, offset=0.0):
        s = self.low if s == "b" else s
        kind = kind or ("thumb" if s < 3 else "finger")
        x = (
            self.wrist + 0.066 if kind == "thumb" else self.wrist + 0.025
        ) + self.r.normal(0, 0.008)
        self.contact(q, s, v, hold, kind, x, self.when(q) + offset, p, mute)

    def brush(self, q, first, last, v, span=0.038, hold=4.6, mute=0.0, override=None):
        first = self.low if first == "b" else first
        up = first > last
        t = self.when(q)
        n = abs(last - first)
        span *= self.r.uniform(0.9, 1.11)
        if up:
            t -= 0.006
        x = self.wrist + self.r.normal(0, 0.012)
        for j in range(n + 1):
            s = first - j if up else first + j
            a = j / max(n, 1)
            # A faster motion towards the end of the stroke skates over
            # the last course. Small flex in the pick delays the wound strings.
            weight = (
                (0.86 + 0.23 * np.sin(np.pi * a) - 0.073 * a)
                if up
                else (1.0 + 0.17 * np.sin(np.pi * a) - 0.205 * a)
            )
            lag = (1.21 * a - 0.21 * a * a) * span + self.r.normal(0, 0.0013)
            self.contact(
                q,
                s,
                v * weight,
                hold,
                "up" if up else "down",
                x + 0.012 * (0.5 - a),
                t + lag,
                (override or {}).get(s),
                mute,
            )

    def move(self, q, d, v):
        self.moves.append((self.when(q), d, v))

    def strokes(self):
        # Each pluck takes over from the previous vibration on that course.
        # A light touch preserves the tail, a fret change extinguishes it.
        notes = []
        for s in range(6):
            seq = sorted(
                (x for x in self.events if x.string == s), key=lambda x: x.start
            )
            for j, e in enumerate(seq):
                if j + 1 < len(seq):
                    nxt = seq[j + 1]
                    if nxt.kind in ("hammer", "pull"):
                        stop = nxt.start + 0.011
                        rel = 0.021
                    elif e.pitch == nxt.pitch:
                        stop = nxt.start + 0.004
                        rel = 0.013 if e.kind in ("up", "down") else 0.022
                    else:
                        stop = nxt.start - self.r.uniform(0.009, 0.026)
                        rel = self.r.uniform(0.028, 0.043)
                    if stop <= e.stop + 0.015:
                        e = replace(e, stop=stop, release=rel)
                if e.stop > e.start + 0.016:
                    notes.append(e)
        return notes


def verse(h, k):
    p, r = h.pick, h.brush
    # First and third bars share a rhythm. A little descending three-note
    # figure is allowed to finish the sentence on alternating chords.
    if k in (0, 2, 4, 6):
        punch = k == 0
        p(0, "b", 0.92 if punch else 0.85, 2.3)
        r(0.025, 2, 5 if punch or k == 6 else 4, 0.74 if punch else 0.63, 0.056)
        if k == 0:
            r(0.752, 4, 3, 0.28, 0.018, 0.32, 0.28)
            r(1.484, 2, 4, 0.68, 0.037, 1.46, override={4: 62})
            p(2.26, 5, 0.715, 1.07, p=67)
            p(2.552, 5, 0.535, 0.69, p=64, kind="pull")
            r(3.008, 3, 4, 0.68, 0.019, override={4: 62})
            p(3.53, 2, 0.41, 0.288, mute=0.49)
        if k == 2:
            p(0.738, 3, 0.44, 0.51)
            r(1.493, 2, 5, 0.69, 0.041)
            r(2.535, 5, 4, 0.42, 0.021, 0.46)
            r(3.014, 2, 4, 0.69, 0.032)
        if k == 4:
            p(0.715, 4, 0.53, 0.71, p=59)
            p(1.017, 4, 0.414, 0.47, p=60, kind="hammer")
            r(1.506, 2, 4, 0.66, 0.042, override={4: 62})
            p(2.298, "b", 0.52, 0.45, mute=0.33)
            r(3.004, 3, 5, 0.64, 0.027)
            r(3.537, 4, 3, 0.32, 0.013, 0.226, 0.36)
        if k == 6:
            r(0.737, 4, 3, 0.31, 0.016, 0.34, 0.36)
            r(1.502, 2, 5, 0.69, 0.049)
            p(2.224, "b", 0.48, 0.71)
            r(2.552, 5, 3, 0.48, 0.032)
            r(3.028, 2, 4, 0.64, 0.026)
    if k in (1, 5):
        p(0.004, "b", 0.89, 2.36)
        r(0.044, 2, 4, 0.57, 0.057)
        p(0.729, 5, 0.57, 1.12)
        if k == 1:
            p(1.512, 5, 0.48, 0.478, p=64, kind="pull")
            p(2.023, 2, 0.77, 1.54)
            r(2.515, 4, 3, 0.587, 0.018)
            p(3.257, 3, 0.405, 0.51)
            r(3.51, 4, 3, 0.36, 0.021, 0.31, 0.33)
        else:
            r(1.501, 2, 5, 0.59, 0.048)
            r(2.494, 5, 3, 0.59, 0.036, override={5: 64})
            p(3.028, 4, 0.61, 0.64)
            p(3.524, 3, 0.37, 0.27, mute=0.27)
    if k == 3:
        p(0, "b", 0.91)
        r(0.07, 2, 4, 0.59, 0.051)
        r(1.036, 3, 5, 0.581, 0.031)
        r(1.529, 4, 3, 0.43, 0.023, 0.37)
        p(2.025, 2, 0.64, 1.41)
        p(2.508, 4, 0.57, 1.01, p=60)
        p(2.792, 4, 0.49, 0.51, p=59, kind="pull")
        r(3.06, 2, 3, 0.54, 0.023)
    if k == 7:
        r(-0.032, "b", 5, 0.814, 0.057)
        p(0.767, 3, 0.36, 0.46)
        r(1.497, 2, 5, 0.58, 0.046)
        p(2.22, "b", 0.5, 0.68)
        r(2.54, 4, 3, 0.44, 0.024)
        r(3.008, 2, 5, 0.73, 0.047)
        r(3.521, 5, 3, 0.4, 0.023, 0.33, 0.37)


def rhythm(h, k, full=False):
    r, p = h.brush, h.pick
    if k in (0, 2, 4, 6, 8, 10):
        r(
            -0.032,
            "b",
            5,
            0.968 if k in (0, 4, 8) else 0.885,
            0.049 if k in (0, 4, 8) else 0.042,
        )
        if k in (2, 6):
            r(0.51, 5, 3, 0.419, 0.023, 0.42, mute=0.16)
            p(1.023, 2, 0.54, 0.364, mute=0.4)
        else:
            r(0.776, 4, 2, 0.34, 0.019, 0.29, 0.47)
        r(1.49, 2, 5, 0.79, 0.039)
        if full:
            r(2.006, "b", 3, 0.52, 0.031, 0.424, mute=0.21)
        r(2.502, 5, 3, 0.51, 0.024)
        r(3.004, 1 if h.low == 0 else 2, 5, 0.79, 0.046)
        if k != 4:
            r(3.529, 4, 3, 0.422, 0.017, 0.336, mute=0.21)
    if k in (1, 5, 9):
        p(-0.014, "b", 0.99)
        r(0.014, 2, 5, 0.86, 0.049)
        if k == 1:
            p(0.791, 3, 0.42, 0.34)
            r(1.041, 2, 4, 0.68, 0.031)
        else:
            r(1.006, 2, 4, 0.657, 0.031)
            r(1.516, 5, 3, 0.49, 0.025)
        if full:
            r(2.05, 1 if h.low == 0 else 2, 3, 0.47, 0.024, 0.39, 0.52)
        r(2.456, 5, 2, 0.713, 0.037)
        p(3.034, 2, 0.545, 0.33, mute=0.32)
        r(3.472, 5, 3, 0.677, 0.024, 0.472)
    if k == 3:
        r(-0.023, "b", 4, 0.93, 0.041)
        p(0.499, 5, 0.61, 1.34)
        r(1.036, 2, 4, 0.652, 0.034)
        r(1.52, 4, 3, 0.46, 0.02)
        p(2.003, "b", 0.83, 1.72)
        r(2.493, 5, 3, 0.61, 0.025)
        r(3.046, 2, 5, 0.713, 0.037)
        if full:
            r(3.516, 5, 3, 0.401, 0.021, 0.33, 0.31)
    if k in (7, 11):
        r(0.012, "b", 5, 0.87, 0.064)
        if h.i in (23, 59):
            p(1.547, 4, 0.56, 0.85)
            r(2.061, 3, 5, 0.66, 0.041, 1.22)
        elif h.i == 43:
            p(1.521, 2, 0.57, 0.76)
            r(2.018, 2, 5, 0.786, 0.035, 0.94)
        else:
            r(0.76, 4, 3, 0.51, 0.023, 0.39)
            r(1.467, 2, 5, 0.786, 0.041)
            r(2.478, 4, 2, 0.59, 0.03)
            r(3.02, 2, 5, 0.84, 0.044, 0.62)


def main_hand(h):
    for i, b in enumerate(bars):
        h.setup(i)
        p, r = h.pick, h.brush
        if i in (
            3,
            5,
            7,
            11,
            12,
            15,
            17,
            22,
            23,
            25,
            28,
            31,
            35,
            38,
            42,
            44,
            49,
            51,
            53,
            58,
            59,
            61,
            64,
            66,
        ):
            h.move(
                -0.019 if i != 3 else 3.42,
                3.4 if i in (3, 12, 23, 44, 53, 59) else 1.61,
                0.68 if i in (23, 44, 59, 66) else 0.45,
            )
        if i < 3:
            continue
        if i == 3:
            p(3.49, 2, 0.71, 0.53)
            r(3.754, 4, 3, 0.506, 0.020, 0.277)
        elif i < 12:
            verse(h, i - 4)
        elif i in (12, 13, 14, 34):
            r(-0.015, "b", 5, 0.76 if i < 14 else 0.858, 0.059)
            r(0.732, 4, 3, 0.399, 0.017, 0.325, mute=0.31)
            r(1.494, 2, 5, 0.657, 0.043)
            p(2.045, 2, 0.52, 0.4)
            if i != 12:
                r(2.506, 4, 3, 0.44, 0.021)
            r(3.01, 2, 5, 0.764, 0.044)
            if i != 12:
                r(3.504, 5, 3, 0.446, 0.025, 0.29, mute=0.39)
        elif i in (15, 35, 51):
            r(-0.013, "b", 5, 0.882 if i != 51 else 0.774, 0.066, 1.911)
            if i != 51:
                r(1.252, 2, 4, 0.545, 0.032, 0.663, 0.21)
        elif i == 16:
            p(0.009, "b", 0.659, 1.51)
            r(0.075, 3, 4, 0.528, 0.038, 1.38)
            p(3.605, 2, 0.39, 0.238, mute=0.25)
        elif 17 <= i <= 23:
            if i == 17:
                # Save the widest first sweep for the downbeat of "night".
                r(-0.046, "b", 5, 1.0, 0.063)
                r(0.771, 4, 3, 0.338, 0.018, 0.24, 0.42)
                r(1.481, 2, 5, 0.791, 0.043)
                r(2.517, 5, 3, 0.511, 0.026)
                r(3.017, 2, 5, 0.76, 0.039)
                r(3.547, 4, 3, 0.413, 0.017, 0.26, mute=0.28)
            else:
                rhythm(h, i - 16)
        elif i in (24, 25):
            verse(h, i - 24)
        elif 26 <= i <= 33:
            if i in (26, 28, 30, 32):
                rhythm(h, i - 26)
            elif i in (27, 31):
                verse(h, 3 if i == 27 else 7)
            elif i == 29:
                verse(h, 5)
            else:
                r(-0.023, 2, 5, 0.85, 0.047)
                r(0.768, 4, 3, 0.393, 0.022, 0.32)
                r(1.503, 2, 5, 0.72, 0.042)
                r(2.51, 5, 3, 0.624, 0.028)
                r(3.046, 2, 5, 0.74, 0.034)
        elif 36 <= i <= 43:
            rhythm(h, i - 36, full=True)
        elif 44 <= i <= 47:
            p(0.012, "b", 0.764, 3.77)
            if i == 44:
                r(0.52, 2, 4, 0.477, 0.079, 3.39)
            if i == 45:
                p(0.506, 4, 0.476, 1.7)
                p(0.995, 5, 0.591, 1.73)
                p(2.53, 3, 0.432, 1.29)
            if i == 46:
                r(0.091, 2, 4, 0.592, 0.078)
                p(1.52, 5, 0.567, 2.33)
                p(2.55, 4, 0.51, 1.33)
            if i == 47:
                r(0.025, 2, 4, 0.66, 0.059)
                p(1.493, 3, 0.52, 0.89)
                r(2.544, 4, 3, 0.52, 0.034)
                p(3.291, 2, 0.4, 0.414, mute=0.36)
        elif 48 <= i <= 50:
            r(-0.01, "b", 4, 0.75 + 0.065 * (i - 48), 0.045)
            p(0.507, 5, 0.605, 1.2)
            r(1.042, 2, 4, 0.55, 0.031)
            r(1.524, 5, 3, 0.47, 0.026)
            r(2.01, "b", 4, 0.704, 0.046)
            if i >= 49:
                r(2.522, 5, 3, 0.48, 0.024)
            r(3.019, 2, 5, 0.648 + 0.086 * (i - 48), 0.045)
            if i == 50:
                r(3.51, 5, 3, 0.438, 0.025, 0.27, mute=0.34)
        elif i == 52:
            h.move(3.84, 2.38, 0.48)
        elif 53 <= i <= 63:
            rhythm(h, i - 52, full=True)
        elif i in (64, 65):
            h.v *= 0.925 if i == 64 else 0.876
            verse(h, i - 64)
        elif i == 66:
            p(0.012, 1, 0.781)
            r(0.063, 2, 4, 0.62, 0.099)
            p(1.557, 5, 0.592, 0.89, p=67)
            p(1.916, 5, 0.437, 0.821, p=64, kind="pull")
            r(2.797, 3, 4, 0.472, 0.054)
        else:
            p(0.01, 0, 0.719, 8.38)
            r(0.134, 2, 4, 0.541, 0.103, 8.16)
            p(0.814, 5, 0.412, 7.54)


def high_hand(h):
    for i, b in enumerate(bars):
        h.setup(i)
        r, p = h.brush, h.pick
        if i in (5, 10, 14, 24, 28, 32, 47, 49, 64):
            p(2.514, 4, 0.44, 1.01)
            p(3.065, 3, 0.508, 0.815)
        elif i in (13, 33, 48, 50):
            r(0.075, 3, 5, 0.519, 0.071, 2.77)
            r(3.013, 4, 3, 0.431, 0.037, 0.871)
        elif i in (
            17,
            18,
            19,
            20,
            21,
            22,
            36,
            37,
            38,
            39,
            40,
            41,
            42,
            53,
            54,
            55,
            56,
            57,
            58,
            60,
            61,
            62,
            63,
        ):
            v = 0.53 if i < 36 else 0.59 if i < 53 else 0.653
            if i % 4 == 3:
                p(0.086, 3, v)
                p(0.551, 4, v * 0.81)
                p(1.528, 5, v * 0.72)
                r(2.571, 5, 3, v * 0.89, 0.035)
            else:
                r(0.018, 2, 5, v, 0.064)
                if i > 35 and i % 2 == 0:
                    r(1.52, 4, 3, 0.43, 0.025, 0.527)
                r(2.517 if i % 2 == 1 else 3.029, 4, 2, v * 0.86, 0.035)
                if 53 <= i < 63 and i % 2:
                    r(3.515, 5, 4, v * 0.749, 0.021, 0.36)
        elif i in (23, 43, 59):
            r(0.071, 2, 4, 0.487, 0.075, 2.92)


def plan(second=False):
    """The same final string contacts feed the physical model and MIDI."""
    h = Hands(second)
    (high_hand if second else main_hand)(h)
    return h.strokes(), h.moves


def voice(second=False, n=N):
    notes, moves = plan(second)
    y = instrument(notes, moves, n, second)
    # A little less low-end and less direct high mids from the distant player.
    if second:
        y = fx(band(y, 175, 12600), bell(771, -1.49), shelf(3580, -1.07))
    peak = np.max(np.abs(y))
    if peak:
        y *= db(-4.3) / peak
    return trim(y, 0.012, 0.46)


def render():
    return {"steel": voice(), "second": voice(True)}


if __name__ == "__main__":
    import sys

    DIR.mkdir(exist_ok=True, parents=True)
    if "--preview" in sys.argv:
        n = round(at(4 * 24) * SR)
        z = voice(False, n)
        sf.write(DIR / "guitar-preview.wav", z, SR, subtype="PCM_24")
    else:
        for key, val in render().items():
            np.save(DIR / f"guitar-{key}.npy", val)
            print(key, val.shape, round(float(np.max(abs(val))), 4))
