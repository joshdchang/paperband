"""The open D and the one-finger answer. Song-specific hand choreography."""

from dataclasses import replace
import numpy as np
import soundfile as sf
from soundings.dsp import db, trim, band
from .guitar_body import Event, OPEN, play
from .score import at, bars, SR, DIR, N


class Hands:
    def __init__(self, other):
        self.other = other
        self.r = np.random.default_rng(8371 + 99 * other)
        self.strikes = []
        self.moves = []

    def select(self, i):
        self.i = i
        self.grip = bars[i].pitches
        self.offset = self.r.normal(0.026 if self.other else 0.004, 0.006)
        self.reach = (
            self.r.uniform(0.198, 0.239)
            if not self.other
            else self.r.uniform(0.128, 0.176)
        )
        self.dynamic = (0.88 + 0.18 * bars[i].energy) * self.r.uniform(0.951, 1.047)
        self.low = next(s for s, p in enumerate(self.grip) if p is not None)
        self.lift = at(4 * i + 4)

    def time(self, q):
        return at(4 * self.i + q) + self.offset

    def shift(self, q, d, v):
        self.moves.append((self.time(q), d, v))

    def touch(self, q, k, v, d=4.67, p=None, kind=None, m=0, delay=0):
        s = self.low if k == "b" else k
        if p is None:
            p = self.grip[s]
        if p is None:
            return
        v = self.dynamic * v * self.r.uniform(0.948, 1.046)
        start = self.time(q) + delay + self.r.normal(0, 0.0034)
        stop = self.time(q + d)
        release = self.r.uniform(0.041, 0.074)
        if self.i + 1 < len(bars):
            nxt = bars[self.i + 1].pitches[s]
            if nxt == p:
                stop = min(stop, self.lift + (1.34 if s >= 3 else 0.46))
            else:
                gate = 0.013 if p == OPEN[s] else self.r.uniform(0.037, 0.084)
                stop = min(stop, self.lift - gate)
        kind = kind or ("thumb" if s <= 2 else "finger")
        x = (
            self.reach
            + (
                0.037
                if kind == "thumb"
                else -0.045
                if kind in ("up", "down")
                else -0.016
            )
            + self.r.normal(0, 0.011)
        )
        self.strikes.append(Event(start, s, p, v, stop, kind, x, release, m, self.grip))

    def rake(self, q, a, b, v, span=0.055, d=4.17, m=0, notes=None):
        if a == "b":
            a = self.low
        up = a > b
        n = abs(a - b)
        for j in range(n + 1):
            f = j / max(1, n)
            s = a - j if up else a + j
            vel = v * (0.92 + 0.13 * np.sin(f * np.pi) - 0.16 * f)
            delay = span * (1.13 * f - 0.13 * f * f)
            self.touch(
                q, s, vel, d, (notes or {}).get(s), "up" if up else "down", m, delay
            )

    def pinch(self, q, a, b, v, d=3.76, hi=None, lo=None, delta=0.018):
        self.touch(q, a, v * 0.811, d, lo)
        self.touch(q, b, v, d, hi, delay=delta)

    def finish(self):
        out = []
        for s in range(6):
            ns = sorted(
                (e for e in self.strikes if e.string == s), key=lambda e: e.start
            )
            for j, e in enumerate(ns):
                if j + 1 < len(ns):
                    nxt = ns[j + 1]
                    if nxt.kind in ("hammer", "pull"):
                        end = nxt.start + 0.012
                        rel = 0.022
                    elif nxt.pitch == e.pitch:
                        end = nxt.start + 0.005
                        rel = 0.021
                    else:
                        end = nxt.start - 0.017
                        rel = 0.038
                    if e.stop > end:
                        e = replace(e, stop=end, release=rel)
                if e.stop - e.start >= 0.021:
                    out.append(e)
        return out, self.moves


def flick(h, q, v=1):
    # Lift from the third fret of the second string, then let the thumb
    # answer on the fourth string. The unfretted D can continue over it.
    h.touch(q, 4, 0.627 * v, 0.9, 60)
    h.touch(q + 0.36, 4, 0.498 * v, 0.96, 57, "pull")
    h.touch(q + 0.819, 2, 0.657 * v, 1.27, 53, "finger")


def opening(h):
    p = h.touch
    if h.i == 0:
        # The hand stays open against the G. E rubs against F on the way down.
        p(0.002, 0, 0.824, 3.82, m=0.033)
        h.pinch(0.052, 3, 5, 0.641, 1.824, hi=64, lo=55, delta=0.031)
        p(0.913, 4, 0.505, 1.41, 57)
        p(1.294, 4, 0.597, 0.74, 60, "hammer")
        p(1.841, 4, 0.547, 1.91, 57, "pull")
        p(1.878, 5, 0.341, 1.57, 62, "pull")
        p(2.377, 2, 0.708, 1.61, 53)
        p(3.273, 2, 0.365, 0.562, 50, "pull")
    else:
        p(-0.022, "b", 0.853, 3.72)
        h.pinch(0.099, 2, 5, 0.704, 3.84, delta=0.028)
        p(0.873, 4, 0.389, 1.81)
        h.pinch(1.807, 3, 5, 0.705, 2.38)
        p(3.524, 4, 0.353, 0.748)


def first_verse(h, k):
    p = h.touch
    if k == 0:
        p(0.028, "b", 0.72, 3.16, m=0.052)
        h.pinch(0.069, 2, 4, 0.585, 2.6)
        h.pinch(1.558, 3, 5, 0.548, 2.45)
        h.pinch(2.524, 2, 4, 0.438, 1.33, hi=57)
    if k == 1:
        p(-0.012, 1, 0.745, 3.75, m=0.036)
        h.pinch(0.082, 2, 5, 0.46, 2.96)
        # A high answer after the sung vowel, a delicate left-hand pull.
        p(1.797, 5, 0.657, 1.08, 65)
        p(2.194, 5, 0.467, 0.57, 64, "pull")
        p(2.608, 5, 0.503, 1.337, 62, "pull")
        p(3.102, 3, 0.39, 0.774, 57)
    if k == 2:
        p(0.009, 1, 0.713, 3.73)
        h.pinch(0.101, 2, 4, 0.662, 2.45)
        h.rake(1.541, 3, 5, 0.469, 0.068)
        h.pinch(2.56, 2, 4, 0.483, 1.21)
    if k == 3:
        p(-0.025, 0, 0.722, 3.75)
        h.pinch(0.01, 2, 5, 0.579, 1.97)
        flick(h, 1.67, 0.976)
        p(3.101, 5, 0.472, 0.96, 62)
    if k == 4:
        p(0.012, 1, 0.756, 3.08, m=0.024)
        h.rake(0.069, 2, 4, 0.511, 0.074)
        h.pinch(1.556, 3, 5, 0.562, 1.62)
        h.pinch(2.56, 2, 4, 0.485, 1.26)
    if k == 5:
        p(-0.02, 1, 0.758, 3.11)
        h.pinch(0.028, 3, 5, 0.489, 2.35)
        p(1.787, 2, 0.558, 0.977)
        p(2.442, 4, 0.522, 0.738)
        p(2.612, 5, 0.444, 0.661)


def refrain(h, k):
    p, r = h.touch, h.rake
    if k == 0:
        p(0.033, 0, 0.741, 2.57, m=0.064)
        h.pinch(0.056, 2, 4, 0.539, 2.58)
        h.pinch(1.531, 3, 5, 0.529, 2.12)
        h.pinch(2.538, 2, 4, 0.477, 1.36)
    if k == 1:
        p(-0.023, 1, 0.913, 3.687)
        r(0.018, 2, 5, 0.672, 0.056)
        h.pinch(1.635, 2, 5, 0.742, 2.42)
        h.pinch(2.557, 3, 5, 0.553, 1.754)
    if k == 2:
        p(0.017, 0, 0.788, 2.44, m=0.047)
        h.pinch(0.079, 2, 4, 0.685, 2.22)
        h.pinch(1.598, 3, 5, 0.592, 1.77)
        h.pinch(2.554, 2, 4, 0.475, 1.372)
    if k == 3:
        p(-0.043, 1, 0.862, 3.78)
        r(0.008, 2, 5, 0.676, 0.084)
        p(1.764, 5, 0.774, 1.275, 64)
        p(2.228, 5, 0.562, 1.771, 62, "pull")
        h.pinch(2.895, 3, 4, 0.633, 1.09)
    if k == 4:
        r(0.024, "b", 4, 0.719, 0.086)
        h.pinch(1.53, 3, 5, 0.59, 2.232)
        h.pinch(2.574, 2, 4, 0.458, 1.366)
    if k == 5:
        p(-0.02, "b", 0.839, 3.92)
        r(0.028, 2, 5, 0.692, 0.052)
        h.pinch(1.649, 2, 5, 0.659, 2.38)
        h.pinch(2.531, 3, 4, 0.565, 1.365)
    if k == 6:
        p(0.011, 0, 0.792, 3.147)
        h.pinch(0.053, 2, 4, 0.597, 2.41)
        r(1.491, 3, 5, 0.574, 0.056)
        p(2.536, 1, 0.515, 0.777, m=0.185)
        p(3.548, 4, 0.388, 0.448)
    if k == 7:
        p(-0.012, 0, 0.837, 3.935)
        h.pinch(0.027, 2, 5, 0.645, 3.59)
        flick(h, 1.498)
        p(3.18, 5, 0.455, 1.283, 62)


def turn(h, k):
    p, r = h.touch, h.rake
    p(-0.024, "b", 0.881, 3.19)
    r(0.019, 2, 5, 0.687, 0.066)
    if k in (0, 2):
        p(0.777, 3, 0.373, 0.48, m=0.24)
        h.pinch(1.465, 2, 5, 0.664, 2.43)
        p(2.446, "b", 0.454, 0.731, m=0.184)
        r(2.981, 3, 5, 0.582, 0.032)
    elif k == 1:
        h.pinch(1.443, 3, 5, 0.612, 1.723, hi=65)
        p(2.041, 5, 0.519, 0.741, 64, "pull")
        p(2.563, 5, 0.514, 1.554, 62, "pull")
        r(3.064, 2, 4, 0.513, 0.063)
    else:
        flick(h, 1.332, 0.893)
        p(2.876, 3, 0.439, 0.624)


def second_verse(h, k):
    p, r = h.touch, h.rake
    if k in (0, 2):
        p(0.012, "b", 0.748, 2.63, m=0.046)
        h.pinch(0.084, 2, 5, 0.634, 3.4)
        p(1.743, 4, 0.487, 1.442)
        if k == 2:
            r(2.584, 3, 4, 0.446, 0.03, 1.23)
    if k == 1:
        h.pinch(0.018, 2, 4, 0.61, 3.51)
        p(0.797, 5, 0.474, 2.22)
        p(1.628, 1, 0.587, 2.16, m=0.083)
        p(2.477, 3, 0.534, 1.12)
        p(3.064, 5, 0.435, 1.08)
    if k == 3:
        r(-0.022, "b", 4, 0.646, 0.086)
        h.pinch(1.029, 3, 5, 0.585, 2.53)
        flick(h, 2.154, 0.84)
    if k == 4:
        p(-0.01, "b", 0.826, 2.745)
        h.pinch(0.081, 2, 4, 0.638, 2.4)
        r(1.559, 3, 5, 0.547, 0.045)
        p(2.212, 1, 0.44, 0.739, m=0.231)
        r(3.006, 2, 4, 0.527, 0.048)
    if k == 5:
        r(-0.019, "b", 5, 0.722, 0.094)
        h.pinch(1.582, 2, 5, 0.63, 1.892)
        p(2.442, 1, 0.553, 1.119)
        p(3.256, 4, 0.406, 0.647)
    if k == 6:
        p(0.024, 0, 0.791, 2.38)
        r(0.071, 2, 5, 0.719, 0.053)
        p(1.54, 4, 0.512, 1.32)
        r(2.514, 2, 5, 0.644, 0.071)
    if k == 7:
        p(-0.012, 1, 0.723, 1.91)
        h.pinch(0.085, 3, 5, 0.538, 1.74)


def bloom(h, k, last):
    p, r = h.touch, h.rake
    if not k:
        if not last:
            h.pinch(0.051, 2, 5, 0.55, 1.89)
            p(1.671, 4, 0.373, 0.951)
        h.shift(3.891, 2.04, 0.308)
    if k in (1, 3, 5):
        # Lead with the low thumb. The upper strings arrive just after the
        # voice, followed once by a reverse brush rather than a pattern.
        p(-0.039, 1, 0.957 if k == 1 else 0.846, 3.347)
        r(-0.006, 2, 5, 0.824 if k == 1 else 0.761, 0.073 if k == 3 else 0.051)
        if k == 3:
            p(0.811, 3, 0.401, 0.346, m=0.26)
            p(1.549, 5, 0.805, 1.023, 64)
            p(2.096, 5, 0.637, 1.63, 62, "pull")
            r(2.598, 4, 2, 0.519, 0.035)
            h.pinch(3.048, 3, 4, 0.621, 1.16)
        else:
            h.pinch(1.52, 2, 5, 0.696, 2.68)
            if last and k == 1:
                p(2.341, 4, 0.547, 0.96, 60)
                p(2.683, 4, 0.427, 0.937, 57, "pull")
            elif k == 5:
                p(2.249, 3, 0.539, 1.31)
            r(2.969, 2, 4, 0.649, 0.054)
            if last and k == 5:
                r(3.557, 5, 3, 0.363, 0.029, 0.291, 0.23)
    if k == 2:
        p(0.033, 0, 0.806, 2.94, m=0.034)
        r(0.048, 2, 4, 0.617, 0.047)
        r(1.484, 3, 5, 0.627, 0.046)
        p(2.443, 1, 0.541, 0.93, m=0.052)
        if last:
            r(2.993, 2, 4, 0.545, 0.032)
    if k == 4:
        r(-0.018, "b", 4, 0.765, 0.082)
        p(0.839, 5, 0.536, 1.673)
        h.pinch(1.557, 3, 4, 0.596, 2.26)
        p(2.522, 1, 0.564, 0.761, m=0.16)
        r(3.03, 2, 5, 0.64, 0.05)
    if k == 6:
        p(-0.033, 0, 0.867, 2.69)
        r(0.038, 2, 5, 0.683, 0.063)
        r(1.537, 3, 5, 0.606, 0.044)
        p(2.621, 1, 0.538, 0.869, m=0.137)
    if k == 7:
        if not last:
            r(0.017, 0, 5, 0.781, 0.089)
            flick(h, 1.553, 0.952)
            p(3.037, 5, 0.482, 1.17)
        else:
            p(-0.023, 0, 0.816, 3.441)
            h.pinch(0.026, 2, 5, 0.714, 3.629)


def bridge(h, k):
    p, r = h.touch, h.rake
    if k < 2:
        p(0.044, "b", 0.634, 3.07, m=0.072)
        h.pinch(0.163 if k == 0 else 1.26, 2, 5, 0.538, 2.956)
        if k == 1:
            p(3.058, 3, 0.458, 0.847)
    if k in (2, 3):
        p(0.041, 0, 0.781, 2.21)
        p(0.548, 2, 0.506, 1.928)
        p(1.053, 3, 0.534, 2.388)
        h.pinch(1.781, 4, 5, 0.592, 2.379)
        p(2.543, 0, 0.565, 1.156, m=0.153)
        if k == 3:
            r(3.032, 2, 4, 0.465, 0.038)
    if k in (4, 5):
        r(-0.02, "b", 5, 0.755 if k == 4 else 0.837, 0.074)
        p(0.822, 4, 0.465, 0.86)
        r(1.49, 2, 5, 0.644, 0.041)
        p(2.535, "b", 0.705, 0.713, m=0.079)
        r(3.058, 3, 5, 0.663, 0.039)
        if k == 5:
            r(3.556, 4, 3, 0.422, 0.022, 0.302, 0.22)
    if k == 6:
        r(-0.046, 1, 5, 0.942, 0.057)
        h.pinch(1.023, 2, 5, 0.732, 1.71)
        r(1.968, 1, 5, 0.789, 0.048, 1.829)
    if k == 7:
        p(0.026, 4, 0.613, 1.63)
        p(0.063, 5, 0.505, 1.617)


def distant(h, i):
    # Fretted octave harmonics picked with the edge of the thumb. Only
    # answer the tail, never shadow the whole line or a singer's onset.
    p = h.touch
    if i in (1, 5, 9, 11, 13, 15, 16, 18, 21, 25, 31, 35, 40, 43, 51, 55, 60):
        high = i in (1, 9, 15, 18, 25, 35, 40, 55, 60)
        p(1.672, 5 if high else 4, 0.508, 2.15, 74 if high else 69, "harmonic")
        p(2.359, 4 if high else 2, 0.418, 1.26, 69 if high else 65, "harmonic")
    if i in (29, 30, 32, 33, 34, 36, 37, 38, 44, 45, 46, 49, 50, 52, 53, 54, 56, 58):
        # Narrow chords above the capo while the main hand is on bass notes.
        pairs = {
            "Bbmaj7": (62, 69),
            "Bbadd9": (62, 70),
            "F/A": (60, 65),
            "F6": (60, 69),
            "Dm7": (60, 65),
            "Gm": (62, 67),
            "Gm9": (62, 67),
            "Cadd9": (60, 67),
            "A7sus4": (62, 67),
        }
        lo, hi = pairs[bars[i].name]
        h.pinch(0.063, 4, 5, 0.582, 2.737, hi=hi, lo=lo, delta=0.044)
        if i in (29, 33, 45, 46, 49, 53, 56):
            p(1.658, 5, 0.521, 1.23, hi)
            p(2.442, 4, 0.387, 1.346, lo)
            p(3.007, 3, 0.452, 0.886, lo - 5)


def ending(h, i):
    p = h.touch
    if i <= 58:
        h.dynamic *= 1 - 0.103 * (i - 56)
        turn(h, i - 56)
    if i == 59:
        h.pinch(0.016, 0, 5, 0.806, 3.946)
        flick(h, 1.239, 0.875)
    if i == 60:
        p(0.007, 1, 0.726, 3.13)
        h.pinch(0.126, 2, 5, 0.67, 3.69, delta=0.045)
        p(1.879, 4, 0.448, 1.447)
    if i == 61:
        p(0.039, 0, 0.7, 7.552)
        p(0.13, 2, 0.559, 7.111)
        h.pinch(0.223, 3, 5, 0.556, 7.29, delta=0.076)
        p(1.953, 5, 0.452, 6.31, 62, "pull")


def plan(other=False):
    h = Hands(other)
    for i, b in enumerate(bars):
        h.select(i)
        if other:
            distant(h, i)
            continue
        if i in (
            1,
            3,
            6,
            8,
            11,
            14,
            16,
            18,
            20,
            22,
            26,
            31,
            34,
            36,
            40,
            42,
            45,
            47,
            51,
            54,
            56,
            60,
        ):
            h.shift(-0.028, 2.2, 0.37 if i not in (14, 26, 40, 47, 60) else 0.54)
        if i < 2:
            opening(h)
        elif i < 8:
            first_verse(h, i - 2)
        elif i < 16:
            refrain(h, i - 8)
        elif i < 20:
            turn(h, i - 16)
        elif i < 28:
            second_verse(h, i - 20)
        elif i < 36:
            bloom(h, i - 28, False)
        elif i < 40:
            turn(h, i - 36)
        elif i < 48:
            bridge(h, i - 40)
        elif i < 56:
            bloom(h, i - 48, True)
        else:
            ending(h, i)
    return h.finish()


def voice(other=False, n=N):
    events, moves = plan(other)
    y = play(events, moves, n, other)
    if other:
        y = band(y, 221, 9030)
    mx = np.max(np.abs(y))
    if mx:
        y *= db(-4.7) / mx
    return trim(y, 0.018, 0.547)


def render(n=N):
    return {"steel": voice(False, n), "second": voice(True, n)}


if __name__ == "__main__":
    import sys

    DIR.mkdir(exist_ok=True, parents=True)
    preview = "--preview" in sys.argv
    parts = render(round(at(80) * SR) if preview else N)
    if preview:
        z = parts["steel"] + 0.139 * parts["second"]
        sf.write(DIR / "guitar-preview.wav", z, SR, "PCM_24")
        for k, v in parts.items():
            np.save(DIR / f"guitar-preview-{k}.npy", v)
    else:
        for k, v in parts.items():
            np.save(DIR / f"guitar-{k}.npy", v)
