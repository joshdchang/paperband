"""The unpitched floor and a long, bowed low line for Slow Down.

The first and third refrains start in almost complete silence below the
guitar. Two held words, eight beats apart, describe the length of a stroke.
Run python -m tools.slow.pocket for the three 48 kHz stereo prints.
"""

from __future__ import annotations

from dataclasses import dataclass
import time
import numpy as np

from tools.tide.model import (
    band,
    bell,
    comp,
    fx,
    level,
    put,
    reflections,
    room,
    shelf,
    zeros,
)
from . import pocket_tone as tone
from .score import SR, N, DIR, at, bars


@dataclass(frozen=True)
class Stroke:
    bar: int
    beats: float
    force: float
    gesture: str
    pitch: int | None = None


@dataclass(frozen=True)
class Contact:
    bar: int
    beat: float
    force: float
    voice: str
    pan: float = 0.0


def low_score():
    return [
        # The two imperceptibly low swells are air behind "house" and "now".
        Stroke(9, 3.89, 0.114, "ghost"),
        Stroke(13, 3.97, 0.145, "ghost"),
        # Hold the fifth of the first chord across F/A and then D over Bb and Dm.
        Stroke(20, 8.11, 0.82, "strike", 33),
        Stroke(22, 8.02, 0.73, "wane", 38),
        Stroke(24, 4.1, 0.85, "weight"),
        Stroke(25, 4.10, 0.79, "wane"),
        Stroke(26, 3.91, 0.86, "drag"),
        Stroke(27, 2.15, 0.46, "wane"),
        # Keep the floor empty until the word lands. In particular: no
        # bass note on the front of either "slow" in bars 28 and 48.
        Stroke(29, 4.17, 1.04, "strike"),
        Stroke(30, 4.10, 0.85, "weight"),
        Stroke(31, 4.13, 0.89, "strike"),
        Stroke(32, 4.11, 0.84, "wane"),
        Stroke(33, 4.13, 1.05, "strike"),
        Stroke(34, 4.04, 0.89, "weight"),
        Stroke(35, 3.62, 0.84, "wane"),
        Stroke(36, 4.11, 0.69, "drag"),
        Stroke(37, 3.99, 0.72, "weight"),
        Stroke(38, 4.16, 0.72, "weight"),
        Stroke(39, 3.19, 0.68, "wane"),
        # Climb through E and F up to the suspension. A very quiet bow change
        # falls on the high point, followed by eight beats of no low end.
        Stroke(42, 4.16, 0.6, "drag"),
        Stroke(43, 4.21, 0.69, "drag"),
        Stroke(44, 4.21, 0.78, "drag"),
        Stroke(45, 4.09, 0.91, "weight"),
        Stroke(46, 4.47, 0.97, "drag"),
        Stroke(49, 4.18, 1.13, "strike"),
        Stroke(50, 4.09, 0.91, "weight"),
        Stroke(51, 4.19, 0.94, "strike"),
        Stroke(52, 4.13, 0.84, "weight"),
        Stroke(53, 4.17, 1.10, "strike"),
        Stroke(54, 4.02, 0.88, "weight"),
        Stroke(55, 3.57, 0.72, "wane"),
        Stroke(56, 4.07, 0.66, "drag"),
        Stroke(57, 4.24, 0.62, "wane"),
        Stroke(58, 4.02, 0.55, "weight"),
        Stroke(59, 4.18, 0.52, "wane"),
    ]


def contacts():
    r = []

    def step(i, q=0, v=1.0, large=False):
        r.append(Contact(i, q, v, "land" if large else "heel"))

    def snap(i, q, v):
        r.append(Contact(i, q, v, "palm", -0.124))

    def drag(i, q, v, pan):
        r.append(Contact(i, q, v, "drag", pan))

    # The first trace of a rhythm after the low string is a shoe shifting.
    drag(23, 3.9, 0.31, 0.29)
    step(24, 0, 0.29)
    step(25, 2.46, 0.23)
    step(26, 0, 0.39)
    drag(26, 2.94, 0.61, -0.32)
    for base in [29, 49]:
        final = base == 49
        f = 1 if final else 0.89
        # Two lines per pair. The answering line loses one attack so
        # there is never a continuous loop or a straight backbeat.
        step(base, 0, 1.08 * f, True)
        snap(base, 1.54, 0.96 * f)
        step(base, 3.0, 0.63 * f)
        snap(base + 1, 1.47, 0.79 * f)
        if final:
            step(base + 1, 2.98, 0.47)
        drag(base + 1, 3.96, 0.53 * f, -0.32)
        step(base + 2, 0, 0.92 * f, True)
        snap(base + 2, 1.53, 0.9 * f)
        step(base + 2, 3.0, 0.61 * f)
        snap(base + 3, 1.52, 0.75 * f)
        step(base + 3, 3.04, 0.56 * f)
        step(base + 4, 0, 1.04 * f, True)
        snap(base + 4, 1.5, 0.91 * f)
        step(base + 4, 3, 0.65 * f)
        if final:
            step(base + 5, 0, 0.58)
        snap(base + 5, 1.5, 0.71 * f)
        if not final:
            drag(base + 5, 3.88, 0.41 * f, 0.36)
            step(base + 6, 0, 0.59)
    # Scuffs under the wordless turn, with the boot lifted clear.
    drag(36, 0.19, 0.43, 0.19)
    drag(38, 1.53, 0.33, -0.23)
    # Let the bridge gather momentum through its last held syllable.
    step(44, 0, 0.42)
    step(44, 2.63, 0.29)
    step(45, 0, 0.63)
    step(45, 2.46, 0.41)
    drag(45, 3.91, 0.74, 0.32)
    step(46, 0, 0.82, True)
    step(46, 1.97, 0.52)
    # A last noise of skin or cloth at the turn away from the mic.
    drag(56, 0.36, 0.45, 0.21)
    return sorted(r, key=lambda e: 4 * e.bar + e.beat)


def bass():
    rng = np.random.default_rng(1058)
    x = zeros(N)
    for s in low_score():
        q = s.bar * 4
        pitch = s.pitch if s.pitch is not None else bars[s.bar].bass
        onset = at(q) + rng.normal(0.023, 0.0034)
        d = at(q + s.beats) - onset
        tone_body = tone.bow(rng, pitch, d, s.gesture, s.force)
        put(x, tone_body, onset, -16.3 + 20 * np.log10(s.force))
    # The direct sound below the strings is centred. Reflections contain
    # only the rosiny upper part of each note.
    distant = room(band(x, 142, 3480), 1.66, 1.31, 3520)
    return fx(
        band(x + 0.37 * distant, 23, 5160),
        bell(191, -1.1),
        comp(-17.6, 1.69, 48, 196),
        shelf(950, -1.1),
    )


def surfaces():
    rng = np.random.default_rng(88340)
    wood = zeros(N)
    air = zeros(N)
    for e in contacts():
        now = at(4 * e.bar + e.beat)
        v = e.force
        g = 20 * np.log10(v)
        if e.voice == "drag":
            duration = rng.uniform(0.151, 0.329)
            y = tone.swish(rng, duration, v > 0.5)
            put(air, y, now - duration + 0.017, g - 18.8, e.pan)
        elif e.voice == "palm":
            when = now + rng.normal(0.012, 0.0064)
            close = tone.snap(rng, v)
            put(wood, close, when, g - 11.73, e.pan)
            # Off-axis reflection and a second, deliberately late softer hand.
            second = band(tone.snap(rng, 0.61), 241, 4170)
            put(wood, second, when + rng.uniform(0.010, 0.025), g - 20.12, 0.31)
            put(wood, band(close, 324, 2910), when + 0.034, g - 25.41, 0.58)
            if e.bar in (29, 33, 49, 53):
                put(air, tone.swish(rng, 0.127), when - 0.082, g - 24, -0.32)
        else:
            big = e.voice == "land"
            when = now + rng.normal(-0.001 if big else 0.004, 0.0029)
            close = tone.boot(rng, v, big)
            put(wood, close, when, g - 10.18 if big else g - 11.91)
            if big:
                # The near wall is just far enough away for the initial
                # splinter to separate from the deeper thump.
                put(wood, band(close, 129, 2180), when + 0.021, g - 18.16, -0.36)
                put(wood, band(close, 122, 2870), when + 0.034, g - 18.95, 0.4)
                put(air, tone.swish(rng, 0.184, True), when - 0.075, g - 23.97, -0.31)
    overhead = band(wood, 107, 7400)
    far = fx(room(overhead, 1.19, 1.38, 4370), comp(-34, 3.12, 12, 208))
    drums = fx(
        wood + 0.82 * far + 0.69 * reflections(overhead, 1.56),
        shelf(3970, -2.6),
        bell(367, -1.47),
        comp(-15.4, 1.88, 24, 145),
    )
    return drums, air + 0.74 * room(air, 0.79, 1.14, 4120) + 0.39 * reflections(
        air, 1.31
    )


def render():
    drums, percussion = surfaces()
    return dict(drums=drums, percussion=percussion, bass=bass())


if __name__ == "__main__":
    t = time.perf_counter()
    DIR.mkdir(parents=True, exist_ok=True)
    for name, x in render().items():
        assert x.shape == (N, 2) and x.dtype == np.float32 and np.isfinite(x).all()
        output = DIR / f"pocket-{name}.npy"
        tmp = output.with_suffix(".tmp.npy")
        np.save(tmp, x)
        tmp.replace(output)
        b = level(x[round(at(4 * 49) * SR) : round(at(4 * 55) * SR)])
        print(
            name,
            round(float(level(x)), 2),
            round(float(b), 2),
            round(float(abs(x).max()), 3),
            flush=True,
        )
    print("Rendered in", round(time.perf_counter() - t, 2))
