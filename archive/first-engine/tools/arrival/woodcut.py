"""A single modeled steel string guitar. Carry the two-note answer into a brush."""

import numpy as np
from scipy import signal
from tools.tide.model import (
    SR,
    zeros,
    db,
    put,
    trim,
    timeline,
    filtered_noise,
    fx,
    comp,
    bell,
    shelf,
    reflections,
    edge_env,
    room,
    band,
    level,
    limit,
    add1,
)
from tools.tide.strings import OPEN, wood
from tools.tide.render import audio
from tools.flight.wire import render_string, finger
from .study import DIR

# Frets relative to capo I. Let the top two strings ring over moving bass.
GRIPS = [
    (None, 4, 2, 1, 0, 0),
    (None, 0, 2, 2, 0, 0),
    (0, 2, 2, 1, 0, 2),
    (None, 2, 4, 4, 2, 2),
    (None, 4, 2, 1, 0, 0),
    (None, 0, 2, 2, 0, 0),
    (0, 2, 2, 1, 0, 2),
    (None, 2, 4, 4, 2, 2),
    (None, 0, 2, 2, 0, 0),
]
times = np.array([0.19, 2.52, 4.84, 7.19, 9.59, 11.88, 14.18, 16.49, 18.92, 21.8])
N = round(22.65 * SR)


def take():
    r = np.random.default_rng(16691)
    notes = [[] for _ in OPEN]
    dust = np.zeros(N, "f")
    for bar, grip in enumerate(GRIPS):
        a = times[bar]
        b = times[bar + 1]
        beat = (b - a) * 0.25
        low = 0 if bar in (2, 6) else 1

        def touch(
            q,
            s,
            v,
            hold=6,
            offset=0,
            up=False,
            fret=None,
            stroke=False,
            path=None,
            loss=1,
        ):
            f = grip[s] if fret is None else fret
            t = a + q * beat + offset + r.uniform(-0.002, 0.002)
            stop = min(
                t + hold * beat, b - (0.087 if f else 0.014) + r.normal(0, 0.008)
            )
            if bar == 8:
                stop = t + hold * beat
            if not f and bar < 8 and GRIPS[bar + 1][s] == 0:
                stop = min(t + hold * beat, b + 0.73)
            if s < 2:
                point = r.uniform(0.215, 0.267)
            elif stroke:
                point = r.uniform(0.105, 0.149)
            else:
                point = r.uniform(0.151, 0.202)
            notes[s].append(
                (
                    t,
                    f + OPEN[s],
                    v,
                    point,
                    up,
                    stop,
                    path or [],
                    loss
                    * (0.59 if s < 2 else 1.10 if s == 3 else 0.95)
                    * r.uniform(0.82, 1.08),
                )
            )

        def sweep(q, order, v, span, hold=4):
            # A heavier downstroke speeds up and skims the last courses.
            u = order[-1] < order[0]
            for j, s in enumerate(order):
                frac = j / (len(order) - 1)
                strength = (
                    v
                    * (0.93 + 0.19 * np.sin(np.pi * frac) - 0.23 * frac)
                    * r.uniform(0.91, 1.07)
                )
                touch(
                    q,
                    s,
                    strength,
                    hold,
                    (1.15 * frac - 0.15 * frac**2) * span,
                    u,
                    stroke=True,
                )

        if bar:
            finger(
                dust,
                a - 0.021,
                0.134 if bar in (1, 3, 4, 8) else 0.076,
                r,
                0.45 if bar in (1, 4, 8) else 0.19,
            )
        if bar == 0:
            touch(0, 1, 0.762)
            touch(0.46, 2, 0.36)
            touch(0.53, 3, 0.61)
            touch(0.565, 4, 0.7)
            touch(1.83, 5, 0.48, 1.92)
            touch(2.59, 4, 0.46)
            touch(3.46, 2, 0.31, 0.35)
        if bar == 1:
            touch(0, 1, 0.91)
            touch(0.495, 3, 0.67)
            touch(0.519, 4, 0.74, fret=2)
            touch(1.92, 2, 0.32)
            touch(2.43, 5, 0.72)
            touch(2.51, 4, 0.62, fret=2)
            touch(3.28, 4, 0.43, fret=0)
        if bar == 2:
            touch(0, 0, 0.96)
            touch(0.482, 2, 0.53)
            touch(0.52, 3, 0.61)
            touch(0.551, 4, 0.73)
            touch(1.893, 5, 0.64, fret=4)
            touch(2.56, 5, 0.50, fret=2)
            touch(3.58, 4, 0.32, 0.32)
        if bar == 3:
            touch(0, 1, 0.91)
            touch(0.506, 3, 0.56)
            touch(0.51, 4, 0.76)
            touch(1.56, 2, 0.39)
            touch(1.98, 4, 0.56, fret=4)
            sweep(2.49, [5, 4, 3], 0.46, 0.032, 0.69)
            touch(3.52, 3, 0.32, 0.32, up=True)
        if bar in (4, 5, 6, 7):
            touch(0.0, low, 0.801)
            sweep(0.048, [2, 3, 4], 0.56, 0.059, 2.06)
            if bar in (4, 6):
                sweep(0.81, [5, 4], 0.29, 0.016, 0.34)
            sweep(1.03, [2, 3, 4, 5], 0.64 if bar != 7 else 0.54, 0.047, 1.83)
            if bar != 6:
                sweep(1.52, [5, 4, 3], 0.45, 0.025)
            touch(2.01, low, 0.68, 1.82)
            if bar != 7:
                sweep(2.48, [4, 3, 2], 0.44, 0.033)
                sweep(3.02, [2, 3, 4], 0.6, 0.048)
                if bar == 4:
                    touch(3.47, 5, 0.43, up=True, fret=2)
                if bar == 5:
                    sweep(3.51, [5, 4], 0.36, 0.018)
                if bar == 6:
                    touch(3.47, 5, 0.48, up=True, fret=0)
            else:
                touch(2.39, 4, 0.62, fret=4)
                touch(2.81, 4, 0.44, fret=2)
                touch(3.26, 3, 0.48)
        if bar == 8:
            touch(0, 1, 0.86, 6)
            touch(0.52, 2, 0.45, 5)
            touch(0.555, 3, 0.59, 5)
            touch(0.595, 4, 0.62, 5)
            touch(1.16, 5, 0.43, 4)
    force = zeros(N)
    air = zeros(N)
    for s, events in enumerate(notes):
        y, n = render_string(sorted(events), s, N, 744 + s)
        # On the two wound bass strings the thumb occludes the nail.
        if s < 2:
            y = band(y, 52, 3020)
        elif s == 2:
            y = band(y, 61, 7310)
        put(force, y, 0, [5.95, 5.67, -1.69, -2.4, -1.4, -0.2][s], (s - 2.5) * 0.089)
        put(air, n, 0.00024, [-9, -9, -1.6, -1, -1.7, -1.3][s], (2.5 - s) * 0.096)
        for t, _, v, _, _, _, _, _ in events:
            # Short low thump of hand loading the top, with no separate percussion track.
            u = timeline(0.077)
            z = filtered_noise(r, len(u), 112, 640)
            add1(dust, t - 0.007, edge_env(z * np.exp(-u * 79), 0.007, 0.014), v * 0.17)
    put(air, dust, 0, -2.1, 0.27)
    g = wood(force + air * 0.73) + air * 0.57
    # Residual bridge vibration excites the open courses.
    t = timeline(0.74)
    ir = np.zeros_like(t)
    for p in OPEN:
        for j in (1, 2, 3, 4, 5, 7):
            f = 440 * 2 ** ((p - 69) / 12) * j
            ir += (
                np.exp(-(7 + 1.72 * j) * t)
                * np.sin(2 * np.pi * t * f)
                * 0.000183
                / j**0.54
            )
    g += signal.oaconvolve(force, ir[:, None], axes=0)[:N]
    g = fx(
        g * 0.24,
        bell(107, 6.23, 1.75),
        bell(193, -4.67),
        bell(268, -3.38),
        bell(528, -0.43),
        bell(927, -0.35),
        bell(1641, -2.38),
        shelf(2230, -0.39),
        bell(4350, 4.52),
        shelf(7500, -3.78),
        comp(-24, 2.91, 18, 128),
    )
    g = band(g, 65, 14300)
    ambience = band(g, 165, 6790)
    early = reflections(g, 1.12)
    close = g + 1.29 * early
    # Side reflections from the soundboard and the wall behind the player's shoulder.
    m = band(g.mean(axis=1), 155, 8680)
    side = np.zeros(N, "f")
    for delay, gain in [
        (0.0023, 0.29),
        (0.0067, -0.21),
        (0.0119, 0.21),
        (0.0216, -0.14),
        (0.0291, 0.118),
    ]:
        add1(side, delay, m, gain)
    close[:, 0] += 0.86 * side
    close[:, 1] -= 0.86 * side
    # Keep the direct attack close to the centre. Reflections extend beyond it.
    wet = 0.7 * room(ambience, 1.67, 1.24, 5200) + 0.41 * room(
        ambience, 3.7, 1.58, 4800
    )
    wet += 0.33 * early
    sig = close + wet
    sig *= db(-16.3 - level(sig))
    return trim(limit(sig, -1.85), 0.039, 0.73)


if __name__ == "__main__":
    x = take()
    print(round(float(level(x)), 2), float(abs(x).max()))
    audio(DIR, "Thumb-and-Brush", x, 256, True)
