"""Shortcut rhythm section.

The two players share a heel accent on 1, the and of 2, and 4. Substitutions
are scheduled on the score clock. All sound is made in pocket_skin/pocket_low.
Run python -m tools.shortcut.pocket to print the three independent stems.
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
from . import pocket_skin as skin
from .pocket_low import Touch, render_line
from .score import SR, N, DIR, bars, at


@dataclass(frozen=True)
class Hit:
    q: float
    voice: str
    v: float
    late: float = 0
    pan: float = 0


# q, length (in beats), strength, pitch above the bass note, treatment.
# Bass and kick share accents, but the bass is free to hold across them.
ANCHOR = (
    (0, 1.35, 1, 0, "hold"),
    (1.5, 1.26, 0.81, 0, "normal"),
    (3, 0.81, 0.82, 0, "stop"),
)
ANSWER = (
    (0, 2.26, 0.96, 0, "hold"),
    (2.5, 0.77, 0.85, 0, "normal"),
    (3.5, 0.42, 0.63, 0, "stop"),
)
LONG = ((0, 3.76, 0.95, 0, "hold"),)
REST = ((0, 1.93, 0.93, 0, "hold"),)
LAND = (
    (0, 1.35, 1.08, 0, "hold"),
    (1.5, 1.36, 0.73, 7, "normal"),
    (3, 0.85, 0.87, 0, "stop"),
)
SPLIT = (
    (0, 1.86, 0.92, 0, "hold"),
    (2, 0.85, 0.76, 12, "normal"),
    (3, 0.74, 0.81, 0, "stop"),
)
PICKUP = (
    (0, 2.39, 0.97, 0, "hold"),
    (2.5, 0.89, 0.78, 0, "normal"),
    (3.5, 0.42, 0.65, 12, "stop"),
)


def low_events():
    events = []
    # The early verse leaves the guitar entirely alone at the bottom.
    parts = {
        7: ((3, 0.88, 0.61, 0, "scoop"),),
        8: LONG,
        9: REST,
        10: ((0, 2.34, 0.93, 0, "hold"), (2.5, 0.87, 0.72, 7, "stop")),
        11: LONG,
        12: REST,
        13: ((0, 2.75, 0.92, 0, "hold"), (3, 0.93, 0.79, 0, "normal")),
        14: (
            (0, 1.35, 0.96, 0, "hold"),
            (1.5, 1.34, 0.79, 0, "normal"),
            (3, 0.88, 0.76, 1, "legato"),
        ),
        15: ((0, 1.44, 0.86, 0, "stop"),),
        17: LAND,
        18: ANSWER,
        19: (
            (0, 1.32, 0.96, 0, "hold"),
            (1.5, 0.7, 0.67, 12, "stop"),
            (3, 0.94, 0.83, 0, "normal"),
        ),
        20: LONG,
        21: ANCHOR,
        22: (
            (0, 2.27, 0.91, 0, "hold"),
            (2.5, 0.84, 0.73, 0, "normal"),
            (3.5, 0.46, 0.70, 2, "legato"),
        ),
        23: ((0, 3.42, 0.91, 0, "hold"),),
        24: ANCHOR,
        25: REST,
        26: ANCHOR,
        27: REST,
        28: (
            (0, 1.37, 1, 0, "hold"),
            (1.5, 1.32, 0.77, 7, "stop"),
            (3, 0.92, 0.71, 0, "normal"),
        ),
        29: ((0, 2.7, 0.94, 0, "hold"), (3.5, 0.36, 0.69, 0, "letgo")),
        30: ANCHOR,
        31: ANSWER,
        32: SPLIT,
        33: (
            (0, 1.26, 0.88, 0, "hold"),
            (1.5, 0.84, 0.74, 0, "stop"),
            (2.5, 1.26, 0.77, 0, "normal"),
        ),
        34: (
            (0, 1.31, 0.94, 0, "hold"),
            (1.5, 1.31, 0.83, 0, "normal"),
            (3, 0.93, 0.74, 3, "scoop"),
        ),
        35: ((0, 1.6, 0.85, 0, "stop"),),
        36: (
            (0, 1.35, 1, 0, "hold"),
            (1.5, 1.17, 0.86, 0, "normal"),
            (3, 0.96, 0.83, -1, "legato"),
        ),
        37: LAND,
        38: ANSWER,
        39: ANCHOR,
        40: (
            (0, 1.78, 0.97, 0, "hold"),
            (2, 0.71, 0.75, 7, "stop"),
            (3, 0.93, 0.78, 0, "normal"),
        ),
        41: ANCHOR,
        42: PICKUP,
        43: ((0, 2.6, 0.95, 0, "hold"),),
        44: ((0, 3.82, 0.78, 0, "ring"),),
        46: LONG,
        47: ((0, 3.91, 0.93, 0, "hold"),),
        48: ((0, 2.72, 0.95, 0, "hold"), (3, 0.67, 0.72, 12, "stop")),
        49: (
            (0, 1.38, 0.91, 0, "hold"),
            (1.5, 1.17, 0.77, 7, "normal"),
            (3, 0.89, 0.81, 4, "scoop"),
        ),
        50: (
            (0, 1.28, 1.0, 0, "hold"),
            (1.5, 0.72, 0.79, 0, "stop"),
            (2.5, 0.73, 0.85, 0, "normal"),
            (3.5, 0.42, 0.74, 1, "legato"),
        ),
        51: ((0, 1.19, 0.93, 0, "hold"),),
        53: LAND,
        54: ANSWER,
        55: ANCHOR,
        56: (
            (0, 1.37, 1, 0, "hold"),
            (1.5, 0.72, 0.78, 0, "normal"),
            (2.5, 0.44, 0.65, 7, "stop"),
            (3, 0.96, 0.84, 0, "hold"),
        ),
        57: ANCHOR,
        58: PICKUP,
        59: ((0, 3.38, 0.91, 0, "hold"),),
        60: ANCHOR,
        61: (
            (0, 2.34, 0.96, 0, "hold"),
            (2.5, 0.73, 0.76, 7, "normal"),
            (3.5, 0.46, 0.67, 0, "normal"),
        ),
        62: (
            (0, 1.41, 0.93, 0, "hold"),
            (1.5, 1.41, 0.76, 0, "normal"),
            (3, 0.88, 0.83, -5, "stop"),
        ),
        63: ((0, 2.35, 0.95, 0, "hold"), (2.5, 1.15, 0.73, 0, "letgo")),
        64: ((0, 3.87, 0.95, 0, "ring"),),
        65: ((0, 2.62, 0.76, 0, "hold"),),
        66: ((0, 3.1, 0.66, 0, "ring"),),
    }
    for i, part in parts.items():
        bar = bars[i]
        strength = 0.32 + 0.74 * bar.energy
        if i in (17, 36, 53, 64):
            strength += 0.061
        if i <= 11:
            strength *= 0.69
        if 44 <= i < 48:
            strength *= 0.82
        for onset, dur, v, p, kind in part:
            events.append(
                Touch(
                    4 * i + onset, bar.bass + p, 4 * i + onset + dur, strength * v, kind
                )
            )
    return events


def kit_score():
    """Each role is a gesture. A later pass places the individual contacts."""
    hits = []

    def play(i, voice, pattern, gain=1.0, late=0, pan=0):
        for q, v in pattern:
            hits.append(Hit(i * 4 + q, voice, v * gain, late, pan))

    def relay(i, gain, shift=0):
        play(i, "click", [(shift, 0.87), (shift + 1.5, 0.67)], gain, 0.007, -0.15)
        play(
            i, "release", [(shift + 0.5, 0.67), (shift + 2, 0.54)], gain, 0.013, -0.103
        )

    def toss(i, beats, gain):
        for j, b in enumerate(beats):
            # The forward throw takes longer to accelerate than a hand moving back.
            forward = b % 1 == 0.5
            v = (1 if forward else 0.59) * (0.77 if b == 1.5 else 1)
            play(
                i,
                "shake" if forward else "back",
                [(b, v)],
                gain,
                -0.022 if forward else -0.043,
                0.28,
            )

    def tap(i, q, v):
        play(i, "tap", [(q, v)], 1, 0.017, -0.18)

    def crack(i, q, v, wide=False):
        play(i, "open" if wide else "snare", [(q, v)], 1, 0.014, -0.059)
        if wide:
            play(i, "wing", [(q, v)], 1, 0.025, 0.22)

    def heel(i, steps, gain=1.0):
        play(i, "beat", steps, gain, -0.001)

    def drop(i, v):
        play(i, "land", [(0, v)], 1, -0.003)
        play(i, "floor", [(0, v * 0.86)], 1, 0.013, -0.29)
        play(i, "mist", [(0, v)], 1, 0.007, -0.63)
        play(i, "mist", [(0, v * 0.82)], 1, 0.031, 0.76)

    # First time through the key click is the entire rhythm section.
    relay(3, 0.61, 1.0)
    for i in (4, 6):
        tap(i, 2, 0.31 if i == 4 else 0.39)
    relay(7, 0.54, 0.5)
    for i in (8, 9, 10, 11):
        if i in (8, 10):
            play(i, "palm", [(0, 0.64), (1.5, 0.42)], late=0.01, pan=-0.16)
        if i != 11:
            tap(i, 2, 0.49)
    play(11, "release", [(2, 0.44)], late=0.015, pan=-0.23)
    # An indicator left ticking behind the lift. Its spring return sounds
    # after the tensioned contact and before the next relay cycle.
    for n, v in enumerate([0.56, 0.63, 0.61, 0.56, 0.52, 0.44]):
        q = 0.52 + 1.5 * n
        play(12, "click", [(q, v)], late=0.005, pan=-0.29)
        play(12, "release", [(q + 0.5, v * 0.78)], late=0.009, pan=-0.21)
    for i in (12, 13, 14):
        heel(i, [(0, 0.57), (1.5, 0.37)] if i != 13 else [(0, 0.59)])
        tap(i, 2, 0.54)
        toss(
            i,
            [0.5, 1.5, 2.5, 3.5] if i < 14 else [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
            0.42 + 0.06 * (i - 12),
        )
    play(14, "palm", [(3, 0.61), (3.5, 0.51)], pan=-0.15)
    play(15, "tap", [(0, 0.44)], late=0.013, pan=-0.14)
    heel(15, [(0, 0.51)])
    # A big attack on NIGHT. A single backbeat lets the melody walk past it.
    for start in (16, 36, 52):
        last = start == 52
        middle = start == 36
        intensity = 0.84 if start == 16 else 0.94 if middle else 1.0
        if middle:
            drop(start, 0.96)
            heel(start, [(1.5, 0.67), (3, 0.77)])
            crack(start, 2, 0.88)
            toss(start, [0.5, 1.5, 2.5, 3.5], 0.59)
            play(start + 1, "land", [(0, 0.94)], late=-0.004)
        else:
            drop(start + 1, 0.97 if not last else 1.15)
        for j in range(1, 8):
            i = start + j
            amp = intensity * (0.81 if j == 7 else 1.0)
            if j == 1:
                pat = [(1.5, 0.71), (3, 0.83)]
            elif j == 7:
                pat = [(0, 0.96)]
            elif j in (2, 6):
                pat = [(0, 1.0), (2.5, 0.79), (3.5, 0.72)]
            elif j == 4:
                pat = (
                    [(0, 0.94), (2.5, 0.77)]
                    if not last
                    else [(0, 0.96), (1.5, 0.69), (3, 0.77)]
                )
            else:
                pat = [(0, 1.0), (1.5, 0.76), (3, 0.84)]
            heel(i, pat, amp)
            if j == 7:
                if middle:
                    play(i, "floor", [(1.5, 0.62), (2, 0.57)], pan=0.28)
                else:
                    tap(i, 2, 0.48)
                continue
            if (last and j >= 3) or (middle and j >= 5):
                crack(i, 1, 0.81 * amp)
                crack(i, 3, 0.95 * amp, wide=True)
            else:
                crack(i, 2, 0.98 * amp, wide=last or middle or j == 1)
            if j in (2, 5):
                play(i, "tip", [(1.72, 0.49), (3.77, 0.39)], late=0.003, pan=0.18)
            if j == 6:
                play(i, "floor", [(3.5, 0.72 * amp)], late=0.013, pan=0.26)
            beats = [0.5, 1.5, 2.5, 3.5] if j % 2 else [0, 0.5, 1, 1.5, 2.5, 3, 3.5]
            if j == 1:
                beats = [1.5, 2.5, 3.5]
            toss(i, beats, 0.55 * amp)
            if middle or last:
                play(
                    i,
                    "pedal",
                    [(0.5, 0.54), (1.0, 0.42), (2.5, 0.57), (3.0, 0.37)],
                    amp,
                    0.012,
                    -0.37,
                )
                if j % 2 == 0:
                    play(i, "loose", [(3.5, 0.67 * amp)], late=-0.004, pan=-0.37)
        relay(start + 7, 0.58, 0.5)
    # After the first return the clap becomes small enough to hear the fret release.
    heel(24, [(0, 0.66), (1.5, 0.48), (3, 0.58)])
    tap(24, 2, 0.61)
    play(25, "palm", [(0, 0.54)], pan=-0.16)
    relay(25, 0.69, 1.0)
    for i in range(26, 35):
        amp = 0.72 if i < 30 else 0.79
        heel(
            i,
            [(0, 0.97), (1.5, 0.68), (3, 0.64)]
            if i % 2 == 0
            else [(0, 0.89), (2.5, 0.76)],
            amp,
        )
        if i in (29, 33):
            tap(i, 2, 0.69)
        elif i == 34:
            crack(i, 1, 0.58)
            crack(i, 3, 0.67)
        else:
            play(i, "clap", [(2, 0.68 if i <= 29 else 0.79)], late=0.019, pan=-0.093)
        if i in (26, 30, 32):
            play(i, "tip", [(3.73, 0.44)], late=0.009, pan=0.24)
        if i not in (29, 33):
            toss(
                i,
                [0.5, 1.5, 2.5, 3.5] if i < 30 else [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
                0.49 if i < 30 else 0.55,
            )
    heel(35, [(0, 0.66)])
    play(35, "palm", [(1, 0.55)], late=0.017, pan=0.12)
    # The bridge first returns to the relay. Low drums pass a phrase between hands.
    relay(44, 0.56, 0.5)
    relay(46, 0.63)
    play(46, "palm", [(0, 0.52), (1.5, 0.44)], pan=-0.17)
    play(47, "palm", [(0, 0.55), (2.0, 0.49), (3.5, 0.46)], pan=0.21)
    for i in (48, 49, 50):
        a = 0.66 + 0.102 * (i - 48)
        heel(i, [(0, 0.94), (1.5, 0.74), (3, 0.79)], a)
        play(i, "floor", [(0, 0.91), (2.5, 0.68)], a, 0.004, -0.29)
        play(i, "high", [(1.5, 0.66), (3.5, 0.67)], a, 0.012, 0.3)
        if i == 49:
            crack(i, 2, 0.68)
        if i == 50:
            play(
                i,
                "open",
                [(1, 0.71), (2, 0.76), (2.75, 0.53), (3, 0.84)],
                late=0.014,
                pan=-0.06,
            )
            play(i, "wing", [(3, 0.72)], late=0.021, pan=0.29)
    play(51, "high", [(0, 0.69)], late=0.002, pan=0.27)
    play(51, "floor", [(0, 0.81)], pan=-0.21)
    heel(51, [(0, 0.77)])
    # After the minor IV an extra four bars repeat the hook, dropping strokes
    # rather than announcing another new section.
    for i in (60, 61, 62, 63):
        if i == 63:
            heel(i, [(0, 0.87), (2.5, 0.61)])
            crack(i, 2, 0.73)
            break
        heel(
            i,
            [(0, 0.97), (1.5, 0.74), (3, 0.79)]
            if i != 61
            else [(0, 0.94), (2.5, 0.73), (3.5, 0.62)],
        )
        crack(i, 2, 0.94, wide=True)
        toss(i, [0.5, 1.0, 1.5, 2.5, 3.5], 0.52)
        if i == 60:
            play(i, "mist", [(0, 0.77)], pan=0.41)
            play(i, "mist", [(0, 0.59)], late=0.027, pan=-0.38)
    play(64, "land", [(0, 0.74)])
    play(64, "palm", [(1.5, 0.54)], late=0.007, pan=-0.32)
    relay(65, 0.59, 1.0)
    play(66, "release", [(2, 0.49)], late=0.014, pan=-0.24)
    return sorted(hits, key=lambda h: h.q)


def _contact(rng, voice, v):
    if voice in ("beat", "land"):
        return skin.kick(rng, v, voice == "land")
    if voice in ("floor", "high", "palm"):
        return skin.floor(rng, v, 1.39 if voice == "high" else 1.0, voice == "palm")
    if voice in ("tap", "tip"):
        y = skin.shell(rng, v, voice == "tip")
        if voice == "tap":
            slap = skin.hands(rng, v)
            y = 0.64 * np.pad(y, (0, len(slap) - len(y))) + 0.71 * slap
        return y
    if voice in ("snare", "open"):
        y = skin.snare(rng, v, dry=voice == "snare")
        hands = skin.hands(rng, v)
        i = round(SR * rng.uniform(0.002, 0.007))
        y[i : i + len(hands)] += (0.85 if voice == "snare" else 0.49) * hands
        return y
    if voice in ("clap", "wing"):
        return skin.hands(rng, v, loose=True)
    if voice in ("click", "release"):
        return skin.relay(rng, voice == "release")
    if voice in ("shake", "back"):
        return skin.shake(rng, v, voice == "shake")
    return skin.bronze(rng, v, "crash" if voice == "mist" else voice)


GAIN = {
    "beat": -10.7,
    "land": -10.11,
    "floor": -15.8,
    "high": -16.7,
    "palm": -16.15,
    "tap": -14.9,
    "tip": -21.47,
    "snare": -14.99,
    "open": -15.72,
    "wing": -18.58,
    "clap": -12.4,
    "click": -16.58,
    "release": -16.85,
    "shake": -22.1,
    "back": -21.05,
    "pedal": -22.48,
    "loose": -23.9,
    "mist": -34.12,
}


def drum_player(events):
    feet = zeros(N)
    skins = zeros(N)
    small = zeros(N)
    kicks = []
    rng = np.random.default_rng(8459)
    push = rng.normal(0, 0.0029, len(bars))
    actors = [np.random.default_rng(41051 + i) for i in range(len(bars))]
    for h in events:
        bar = int(h.q // 4)
        r = actors[bar]
        foot = h.voice in ("land", "beat")
        # Both hands relax together on the last eighth. The foot
        # stays a little ahead of the fretting hand.
        behind = 0.0053 if h.q % 1 == 0.5 else 0
        when = (
            at(h.q)
            + h.late
            + r.normal(push[bar], 0.00235 if foot else 0.00413)
            + behind
        )
        v = h.v * r.uniform(0.961, 1.036)
        if foot:
            dst = feet
            kicks.append((when, v))
        elif h.voice in ("snare", "open", "wing", "floor", "high", "clap"):
            dst = skins
        else:
            dst = small
        y = _contact(r, h.voice, v)
        put(dst, y, when, GAIN[h.voice] + 22.3 * np.log10(v), h.pan)
    overhead = band(skins + 0.31 * feet, 114, 9870)
    ambience = fx(
        room(overhead, 0.87, 0.89, 6140), comp(-34.5, 4.1, 11, 110), bell(625, -1.7)
    )
    wide = 0.71 * ambience + 0.62 * reflections(overhead, 1.38)
    drums = fx(
        feet + skins + wide,
        comp(-15.7, 2.26, 22, 121),
        bell(386, -1.31),
        shelf(4800, -1.7),
    )
    precision = fx(
        small
        + 0.62 * reflections(small, 0.93)
        + 0.33 * room(band(small, 405, 6520), 0.49, 0.74, 4730),
        bell(2870, -1.1),
        shelf(7310, -1.7),
        comp(-22, 1.8, 9, 101),
    )
    return drums, precision, kicks


def render():
    kit, details, kicks = drum_player(kit_score())
    bass = render_line(low_events(), kicks)
    return dict(drums=kit, percussion=details, bass=bass)


if __name__ == "__main__":
    t = time.perf_counter()
    DIR.mkdir(exist_ok=True, parents=True)
    for key, x in render().items():
        assert x.shape == (N, 2) and x.dtype == np.float32 and np.isfinite(x).all()
        output = DIR / f"pocket-{key}.npy"
        tmp = output.with_suffix(".tmp.npy")
        np.save(tmp, x)
        tmp.replace(output)
        chorus = x[round(at(4 * 53) * SR) : round(at(4 * 59) * SR)]
        print(
            key,
            "overall",
            round(float(level(x)), 2),
            "late chorus",
            round(float(level(chorus)), 2),
            "peak",
            round(float(abs(x).max()), 3),
            flush=True,
        )
    print("Elapsed", round(time.perf_counter() - t, 1))
