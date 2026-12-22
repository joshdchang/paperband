"""Two entrances. No recorded sound or external instrument samples."""

import sys
import numpy as np
from tools.tide.model import (
    SR,
    zeros,
    dbnorm,
    db,
    level,
    put,
    band,
    trim,
    timeline,
    filtered_noise,
    fx,
    comp,
    bell,
    shelf,
    reflections,
    edge_env,
    hz,
    room,
    finish,
)
from tools.tide.air import cluster, sweep, sustain
from tools.tide.answer import felt, sustain_note
from tools.tide.strings import OPEN, wood, string_note
from tools.tide.pulse import membrane
from tools.tide.render import audio
from tools.flight.wire import render_string
from tools.flight.ensemble import bow
from soundings import ROOT

DIR = ROOT / "build" / "arrival"
DIR.mkdir(parents=True, exist_ok=True)
B = 60 / 106


def at(q):
    return 0.235 + B * q


N = round(SR * at(55))


def blank():
    return zeros(N)


def stage(x, goal):
    return x * db(goal - level(x))


# All fingers and the bass share the same low-to-high voicings. Capo I.
# Dm7 / F over C / Bbadd9 / C(add9) / Dm7 / Gm11
CHORDS = [
    [None, 50, 57, 60, 65, 69],
    [None, 48, 53, 57, 60, 67],
    [None, 46, 53, 58, 60, 65],
    [None, 48, 55, 60, 64, 67],
    [None, 50, 57, 60, 65, 69],
    [43, None, 53, 58, 60, 67],
]


def strings():
    r = np.random.default_rng(951)
    hands = [[] for _ in OPEN]

    def contact(q, idx, v, life=3, delay=0, up=False, pitch=None):
        c = CHORDS[int(q // 4) % 6]
        p = pitch if pitch else c[idx]
        if p is None:
            return
        t = at(q) + delay + r.normal(0, 0.0038)
        stop = min(at((int(q / 4) + 1) * 4) - 0.025, t + life * B)
        if idx > 3 and pitch:
            stop = t + life * B
        hands[idx].append(
            (t, p, v * r.uniform(0.955, 1.055), r.uniform(0.143, 0.204), up, stop, [])
        )

    def roll(q, ss, v, d=2.9, span=0.071):
        for i, s in enumerate(ss):
            contact(
                q,
                s,
                v * (1 - 0.12 * (i == 0) - 0.07 * i),
                d,
                span * i / max(1, len(ss) - 1),
                ss[0] > ss[-1],
            )

    for j in range(13):
        q = 4 * j
        base = 0 if j % 6 == 5 else 1
        if j < 6:
            if j == 2:
                # Leave the stressed vowel alone. The next guitar breath completes it.
                continue
            if j == 1:
                roll(4.01, [1, 2, 3], 0.49, 2.18)
                contact(5.46, 4, 0.32, 1.35)
                continue
            roll(q, [base, 2, 3], 0.69 if j != 5 else 0.48)
            if j != 5:
                contact(q + 0.97, 4, 0.46, 2.56)
                contact(q + 1.52, 3, 0.41, 1.8)
                contact(q + 2.49, 2, 0.51, 1.01)
                if j in [0, 3]:
                    contact(q + 3.49, 4, 0.37, 0.53)
        elif j < 12:
            roll(q, [base, 2, 3, 4], 0.84 if j != 7 else 0.64, 3.3, 0.047)
            if j == 7:
                contact(q + 0.79, 2, 0.52, 1.01)
                roll(q + 1.53, [4, 3], 0.52, 0.61, 0.022)
                continue
            contact(q + 0.74, 2, 0.38, 0.81)
            roll(q + 1.02, [2, 3, 4], 0.47, 0.39, 0.05)
            if j not in (8, 11):
                roll(q + 1.49, [5, 4, 3], 0.68, 1.53, 0.029)
            contact(q + 2.01, base, 0.66, 1.59)
            roll(q + 2.5, [4, 3, 2], 0.58, 0.39, 0.024)
            if j in [6, 9, 10]:
                roll(q + 3.04, [2, 3, 4], 0.65, 0.66, 0.033)
            if j in [6, 9]:
                roll(q + 3.5, [5, 4], 0.5, 0.5, 0.017)
        else:
            roll(q, [1, 2, 3, 4], 0.56, 4.0, 0.09)
    # One exposed reply, later swallowed by the groove.
    for q, vel in [
        (10.25, 0.95),
        (22.26, 0.76),
        (34.24, 0.94),
        (46.26, 0.81),
        (49.65, 0.46),
    ]:
        contact(q, 4, vel, 1.97, pitch=62)
        contact(q + 0.068, 5, vel * 0.91, 1.35, pitch=69)
        contact(q + 0.81, 5, vel * 0.72, 1.21, pitch=67)
    y = blank()
    friction = blank()
    for s, events in enumerate(hands):
        x, z = render_string(sorted(events), s, N, 210 + s)
        put(y, x, 0, 0, (s - 2.54) * 0.084 - 0.12)
        put(friction, z, 0, 0, (s - 2.54) * -0.086)
    y = wood(y + 0.64 * friction) + 0.57 * friction
    y = fx(
        y * 0.15,
        bell(160, -3),
        bell(333, 1.6),
        bell(515, -5),
        bell(843, -4),
        bell(3900, 5),
        shelf(8300, -3),
        comp(-21, 2.67, 16, 165),
    )
    return band(y, 88, 13650) + 1.4 * reflections(y) + 0.25 * room(y, 1.47, 1.08, 6380)


# One pitch until "birds". The held vowel lands just before the pulse.
phrases = [
    (
        [4.15, 4.48, 5.94, 6.25, 6.68, 6.99, 7.63, 7.91],
        [57, 57, 57, 57, 57, 62, 60, 55],
        9.62,
        [0.72, 1.05, 0.56, 0.83, 0.6, 1.09, 0.68, 1.15],
    ),
    ([12.75, 13.4, 13.71], [57, 57, 52], 15.16, [0.96, 0.64, 1.05]),
    (
        [16.02, 16.26, 16.58, 16.97, 17.53, 18.11, 18.77, 19.07],
        [53, 57, 57, 60, 60, 62, 60, 55],
        20.94,
        [0.62, 0.92, 0.64, 0.96, 0.61, 1.02, 0.77, 1.04],
    ),
]


def melody():
    y = blank()
    for repeat in [0, 24]:
        ar = np.random.default_rng(62012)
        r = np.random.default_rng(6102)
        for ts, ps, end, vs in phrases:
            for i, (t, p, v, b) in enumerate(zip(ts, ps, vs, ts[1:] + [end])):
                d = B * min(b - t, 1.88)
                if t == 4.48:
                    d = 0.48
                e = d + 0.097
                a = at(t + repeat)
                z = felt(p, e, r, 0.59 * v)
                put(y, z, a, 20 * np.log10(v))
                if d > 0.345:
                    held = sustain_note(p, d + 0.108, ar, -0.11, 0.74)
                    put(y, held, a + 0.009, 20 * np.log10(v) - 10.6, -0.092)
                # Air and upper strings make the line legible on small speakers.
                put(
                    y,
                    felt(p + 12, d * 0.68 + 0.09, r, 0.49 * v),
                    a + 0.006,
                    20 * np.log10(v) - 15.4,
                    0.11,
                )
    y = stage(band(y, 129, 7400), -17)
    y = fx(y, comp(-19, 2.03, 13, 123), bell(330, -2.7), shelf(2100, 3))
    return y + 0.235 * room(y, 0.87, 1.14, 6160) + 0.093 * room(y, 2.55, 1, 3400)


def wings():
    r = np.random.default_rng(819)
    y = blank()
    for q, g in [(7.91, 0), (19.07, -7), (31.91, 1.4), (43.07, -1)]:
        # Fan out from a common start in the low middle. The high edge appears last.
        for i, (p, pan, delay) in enumerate(
            [
                (55, -0.18, 0.002),
                (62, 0.61, 0.023),
                (65, -0.62, 0.047),
                (69, 0.83, 0.077),
                (72, -0.87, 0.105),
                (79, -0.02, 0.147),
            ]
        ):
            length = 1.25 - 0.039 * i + r.uniform(-0.08, 0.055)
            for k in [0, 1]:
                z = bow(p + r.normal(0, 0.064), length, r, previous=p)
                air = sustain(p + r.normal(0, 0.045), length, r, True)
                t = timeline(length)
                z = band(z, 115, 3930) * 0.59 + 0.92 * dbnorm(air, -20)
                z *= np.interp(
                    t,
                    [0, 0.085, 0.24, 0.49, 0.8, length],
                    [0.07, 0.19, 0.82, 1, 0.76, 0],
                )
                put(
                    y,
                    z,
                    at(q) - 0.045 + delay + k * 0.032,
                    g - 1.26 * i - 1.25 * k,
                    pan * (-1 if k else 1),
                )
    y = fx(band(y, 165, 5450), shelf(920, -5.6), bell(2700, -3.5))
    return y + 0.72 * room(y, 2.08, 1.32, 5320)


def shoreline():
    r = np.random.default_rng(2269)
    y = blank()
    t = timeline(N / SR)
    for k in [1, -1]:
        s = filtered_noise(r, N, 137, 1140) + 0.28 * filtered_noise(r, N, 1120, 7560)
        w = np.sin(2.0 * np.pi * t * 0.153 + 1.38 + k * 0.38) + 0.6 * np.sin(
            2 * np.pi * t * 0.089 - 0.5
        )
        put(y, dbnorm(s, -35.0) * (0.79 + 0.37 * w), 0, 0, 0.78 * k)
    for q, d, ps, g in [
        (-1, 8, [38, 53, 57, 64], -4),
        (7, 3.55, [46, 53, 60], -6.5),
        (11, 6, [48, 55, 60], -6),
        (15.2, 6.8, [38, 53, 60], -5.8),
        (19, 5, [43, 55, 62], -6),
        (22.2, 9.1, [50, 53, 57, 64], -3.2),
        (31, 6, [46, 53, 60, 65], -1.2),
        (35.5, 6, [48, 55, 60, 64], -2.7),
        (39, 5.4, [50, 57, 60, 65], -2.3),
        (43, 6, [43, 53, 58, 60], -3),
        (46.4, 8.1, [38, 53, 57, 64], -5),
    ]:
        put(y, cluster(ps, d * B, r, True, 2), at(q), g)
    # A distant, falling call that the dry two-note figure will answer.
    tail = blank()
    for q, d, g in [
        (-1.24, 2.41, -2),
        (9.76, 2.46, -7),
        (20.36, 2.62, -5),
        (26, 1.87, -4),
        (33.42, 2.35, -3),
        (43.86, 2.81, -3),
        (48.74, 2.69, -3),
    ]:
        for k in [1, -1]:
            p = 69 + k * 0.04
            z = sweep(
                [p - 2.13, p - 0.32, p, p + 0.045, p - 1.84, p - 2, p - 2.05],
                [0, 0.42, 0.67, 0.97, 1.17, 1.38, d],
                d,
                r,
            )
            put(tail, z, at(q) + k * 0.034, g, 0.65 * k)
    y += tail * 0.78 + 1.5 * room(tail, 3.51, 1.53, 4520)
    return y + 0.54 * room(y, 2.7, 1.5, 4630)


def bass():
    r = np.random.default_rng(906)
    y = blank()
    for j in range(2, 13):
        p = [38, 36, 34, 36, 38, 31][j % 6]
        events = [(0, 0.72)] if j <= 5 or j == 12 else [(0, 1), (2.51, 0.77)]
        if j in (6, 10):
            events.insert(1, (1.51, 0.61))
        if j == 7:
            events = [(0, 0.93), (1.51, 0.63)]
        for i, (q, v) in enumerate(events):
            start = at(4 * j + q) + 0.013
            cut = 2.65 if j in [2, 7] else 3.94
            d = B * ((events[i + 1][0] if i + 1 < len(events) else cut) - q) - 0.05
            if i == 1 and j in (6, 10):
                p2 = p + 12
            else:
                p2 = p
            a = string_note(p2, 0, d, v, 0.186, r, stop=0.097, bass=True)
            t = timeline(d)
            sub = edge_env(
                np.sin(2 * np.pi * hz(p2) * t) * np.exp(-t * 0.4), 0.052, 0.075
            )
            b = np.tanh(0.72 * band(a, 34, 2140) + 0.68 * v * sub)
            put(y, b, start, -4.6 if j < 6 or j == 12 else 0)
    return fx(y * 0.16, bell(142, 1.63), bell(290, -1.4), comp(-19, 1.91, 31, 126))


def beat():
    r = np.random.default_rng(6794)
    y = blank()
    snap = blank()
    for j in range(6, 12):
        q = 4 * j
        attacks = [0, 1.49, 2.51] if j in [6, 8, 10] else [0, 2.51, 3.5]
        if j == 7:
            attacks = [0, 1.5]
        if j == 11:
            attacks = [0, 1.49, 2.52]
        for k in attacks:
            put(y, membrane(r, "kick"), at(q + k), -2 if not k else -4)
        for k in [1, 3]:
            if j == 7 and k == 3:
                continue
            t = at(q + k) + r.normal(0.023, 0.004)
            put(snap, membrane(r, "wood"), t - 0.008, -10.5, 0.17)
            put(snap, membrane(r, "skin"), t, -6.7 if j > 7 else -10.9, -0.12)
            for h in [-1, 1]:
                put(snap, membrane(r, "skin"), t + 0.012 + 0.006 * h, -13.1, 0.78 * h)
        for x in [0.5, 1.5] if j == 7 else [0.51, 1.46, 2.06, 2.53, 3.49]:
            put(
                snap,
                membrane(r, "wire"),
                at(q + x),
                -18 + r.normal(0, 0.8),
                0.25 if x < 2 else -0.29,
            )
    y += snap + 0.45 * room(snap, 1.16, 1.1, 6900)
    return fx(
        0.24 * y,
        bell(101, 1.5),
        bell(315, -2.8),
        bell(2110, -1.8),
        shelf(5500, -4.25),
        comp(-16, 2.23, 17, 147),
    )


def eddies():
    # A hinge, a small flutter and a reversed, pitch-bearing tail use the
    # same envelope. The first couple of pulses turn into the pickup.
    y = blank()
    r = np.random.default_rng(270)
    for q, weight in [
        (0, 0.68),
        (7.89, 1),
        (19.09, 0.72),
        (23.98, 1),
        (31.91, 1.03),
        (43.06, 0.84),
        (47.9, 0.6),
    ]:
        for v in [-1.0, 1.0]:
            z = blank()
            for k in range(9):
                d = r.uniform(0.094, 0.177)
                t = timeline(d)
                asp = filtered_noise(
                    r, len(t), r.uniform(200, 860), r.uniform(1860, 4900)
                )
                part = dbnorm(asp, -29) * np.sin(np.pi * t / d) ** 2.51
                put(
                    z,
                    part,
                    at(q - 0.12) + k**1.22 * 0.065 + r.normal(0.015, 0.03),
                    -k * 0.95 + 20 * np.log10(weight),
                    v * (0.12 + 0.093 * k),
                )
            y += z
    for q, p, w in [
        (0, 57, -4),
        (7.91, 55, -3),
        (23.99, 50, -1),
        (31.91, 55, 0),
        (43.07, 55, -3),
    ]:
        a = felt(p + 12, 1.11, r, 0.83)
        z = trim(band(a, 318, 4440)[::-1].copy(), 0.12, 0.042)
        put(y, dbnorm(z, -23), at(q) - 1.096, w + 3.6, 0.32)
    return y + 0.65 * room(y, 2.36, 1.4, 4650)


levels = {
    "strings": -20.2,
    "melody": -17.2,
    "wings": -20.2,
    "shoreline": -25.4,
    "bass": -20.8,
    "beat": -18.4,
    "eddies": -34.8,
}


def mix():
    parts = {
        name: stage(np.load(DIR / (name + ".npy")), gain)
        for name, gain in levels.items()
    }
    lead = parts.pop("melody")
    backing = sum(parts.values())
    for name, y in [("Two-Entrances", backing + lead), ("Backing", backing)]:
        z = finish(y, -15.33)
        audio(DIR, name, z, 256, True)
        print(
            name,
            len(z) / SR,
            np.max(abs(z)),
            [
                round(float(level(z[round(at(j) * SR) : round(at(j + 4) * SR)])), 1)
                for j in range(0, 52, 4)
            ],
            flush=True,
        )


if __name__ == "__main__":
    for name in levels:
        if len(sys.argv) == 1 or name in sys.argv[1:]:
            np.save(DIR / (name + ".npy"), globals()[name]())
    mix()
