"""A pair of steel-string instruments, played in eighths with pushed upstrokes."""

from dataclasses import dataclass, replace
import argparse
import numpy as np
import soundfile as sf
from soundings.dsp import db, trim, rms, limit, band, put, room
from tools.tide.model import fx, bell, shelf, comp, level
from .score import OPEN, SR, N, at, bars, DIR
from .maple_voice import render_hand


@dataclass(frozen=True)
class Pluck:
    string: int
    note: int
    down: bool
    force: float
    start: float
    stop: float
    release: float
    mute: float
    legato: bool = False


def pattern(b, side):
    # (eighth, pressure, palm damping). Left and right hands keep swinging
    # through the rests. Missing contacts are intentional, not random dropouts.
    if b.strum == 0:
        return []
    p = b.part
    i = b.index
    if p == "coda" or i == 71:
        return [(0, 1.0, 0)]
    if p == "bridge":
        if i < 52:
            return [(int(2 * b.push), 1.0, 0.23), (3, 0.83, 0.29), (6, 0.91, 0.21)]
    if p == "break":
        if b.stop < 2:
            return [(0, 1.0, 0.0)]
        return [(0, 1.0, 0), (3, 0.86, 0), (6, 0.84, 0.0)]
    if p.startswith("lift"):
        if b.stop < 3:
            return [
                (0, 1.0, 0),
                (1, 0.45, 0.03),
                (2, 0.73, 0.08),
                (3, 0.7, 0),
                (4, 0.96, 0.16),
            ]
        return [
            (0, 1.0, 0.02),
            (2, 0.64, 0.05),
            (3, 0.8, 0.03),
            (5, 0.5, 0.12),
            (6, 0.96, 0),
            (7, 0.58, 0),
        ]
    if b.push < 0:
        first = [(-1, 1.0, 0.01), (0, 0.46, 0.18)]
    else:
        first = [(0, 1.0, 0.01)]
    if p.startswith("verse") or p == "bridge":
        if i in (4, 5, 6, 7, 26, 27, 28, 29):
            if not side:
                return first + [(2, 0.71, 0.34), (3, 0.58, 0.08), (6, 0.83, 0.07)]
            if i % 2 == 0:
                return [(2, 0.47, 0.15), (3, 0.88, 0.08), (6, 0.78, 0.0)]
            return first + [(3, 0.79, 0.04), (5, 0.36, 0.19), (6, 0.58, 0.01)]
        if b.strum < 0.49:
            return first + [(3, 0.85, 0.22), (6, 0.76, 0.16)]
        if i % 4 == 2:
            return first + [
                (2, 0.41, 0.18),
                (3, 0.79, 0.11),
                (5, 0.43, 0.06),
                (6, 0.84, 0.03),
            ]
        if i % 4 == 3:
            return first + [
                (3, 0.86, 0.1),
                (4, 0.49, 0.36),
                (6, 0.86, 0.06),
                (7, 0.5, 0.03),
            ]
        return first + [
            (2, 0.42, 0.23),
            (3, 0.87, 0.06),
            (5, 0.33, 0.12),
            (6, 0.79, 0.04),
        ]
    if p == "intro":
        return first + [
            (2, 0.51, 0.15),
            (3, 0.89, 0),
            (5, 0.38, 0.12),
            (6, 0.92, 0),
            (7, 0.52, 0.02),
        ]
    if b.stop < 3:
        return first + [(1, 0.38, 0.12), (2, 0.82, 0.01), (3, 0.41, 0), (4, 0.94, 0.02)]
    turn = p.startswith("turn") or p == "out"
    return (
        first
        + ([(1, 0.40, 0.12)] if i % 2 == 0 and turn else [])
        + [
            (2, 0.69 if turn else 0.51, 0.04),
            (3, 0.87, 0),
            (4, 0.36 if not turn else 0.62, 0.14),
            (5, 0.58, 0.02),
            (6, 0.95, 0.01),
            (7, 0.57, 0.05),
        ]
    )


def sweep(b, side, low, eighth, down, emphasis, v):
    # One player leans into the wound strings and lets them go,
    # the second swings past the middle two, barely touching the root.
    # Vary which edge of the chord the pick clears on its return.
    first = low
    last = 5
    if down and emphasis:
        if side:
            first = max(low + 1, 2)
            if b.index % 3 == 0 and b.strum < 0.87:
                first = max(3, first)
            last = 5 if eighth != 6 or b.index % 2 else 4
        else:
            last = 3 if eighth == 0 else 4
            if eighth == 6:
                first = min(low + 1, 2)
    elif down:
        if side:
            if v < 0.43:
                return ()
            first = max(2, low)
            last = 4 if v < 0.62 else 5
        else:
            first = min(low + 1, 2) if eighth == 2 else low
            last = min(4, first + (1 if v < 0.72 else 2))
    else:
        if v < 0.45 and not side:
            return ()
        if side:
            last = 5 if eighth != 3 or b.index % 2 else 4
            first = max(2, last - (2 if v > 0.6 else 1))
        else:
            first = 2 if v > 0.76 else 3
            last = 4 if eighth == 3 or b.index % 2 else 5
    if b.index in (4, 5, 6, 7, 26, 27, 28, 29):
        if eighth in (0, -1) and not side:
            first = low
            last = low if b.index % 2 == 0 else min(low + 1, 3)
        if eighth == 3:
            if side:
                first, last = 3, 4
            else:
                first, last = 2, 3
        if eighth == 6 and not side:
            first, last = low, min(3, low + 2)
    if b.part == "coda":
        first, last = low, 5
    if b.stop < 4 and eighth == 4:
        first, last = low, 5
    return list(range(first, last + 1))[:: 1 if down else -1]


def decorate(out, touch, b, eighth, side):
    k, onset, force = touch.string, touch.start, touch.force
    # Hammer a fretted third into the open suspended shape on
    # chosen downbeats. One hand holds, one hand moves.
    if (
        k == 2
        and eighth == 0
        and not side
        and b.chord in ("D", "D9", "F#m", "F#m7")
        and b.index in (6, 10, 14, 22, 28, 36, 44, 50, 60, 66)
    ):
        landed = onset + 0.105
        out.append(
            replace(
                touch,
                note=OPEN[k],
                force=force * 0.79,
                stop=landed + 0.008,
                release=0.016,
            )
        )
        touch = replace(touch, start=landed, force=0.86 * force, legato=True)
    if k == 5 and b.chord == "E/G#" and side and eighth == -1 and b.strum > 0.46:
        landed = onset + 0.16
        out.append(
            replace(
                touch, note=69, force=0.69 * force, stop=landed + 0.005, release=0.02
            )
        )
        touch = replace(touch, start=landed, force=0.69 * force, legato=True)
    if (
        b.chord in ("A", "A/C#", "A/E")
        and k == 4
        and side
        and eighth == 3
        and b.index % 4 == 0
    ):
        transition = onset + 0.106
        out.append(
            replace(
                touch,
                note=61,
                force=force * 0.86,
                stop=transition + 0.013,
                release=0.024,
            )
        )
        touch = replace(touch, start=transition, force=0.91 * force, legato=True)
    if b.chord == "E" and k == 5 and side and eighth == 0 and b.index % 4 == 0:
        transition = onset + 0.147
        out.append(
            replace(
                touch,
                note=69,
                force=force * 0.82,
                stop=transition + 0.012,
                release=0.023,
            )
        )
        touch = replace(touch, start=transition, force=0.79 * force, legato=True)
    if (
        b.chord == "F#m7"
        and k == 5
        and side
        and eighth == 3
        and b.index % 4 == 1
        and b.part != "break"
    ):
        transition = onset + 0.226
        out.append(replace(touch, stop=transition + 0.009, release=0.018))
        touch = replace(
            touch, start=transition, note=66, force=0.86 * force, legato=True
        )
    if (
        b.chord in ("D9", "D")
        and k == 5
        and side
        and eighth == 6
        and b.index in (7, 11, 29, 33)
    ):
        transition = onset + 0.184
        out.append(replace(touch, note=69, stop=transition + 0.01, release=0.023))
        touch = replace(
            touch, start=transition, note=66, force=0.91 * force, legato=True
        )
    out.append(touch)


def part(side, end):
    rng = np.random.default_rng(430981 + side)
    per = [[] for _ in range(6)]
    lifts = []
    previous = None
    for b in bars[:end]:
        if not b.strum:
            continue
        ahead = bars[b.index + 1].push if b.index + 1 < len(bars) else 0.0
        deadline = at(b.index * 4 + min(b.stop, 4 + ahead))
        low = next(i for i, p in enumerate(b.notes) if p is not None)
        shift = rng.normal(0.013 if side else -0.009, 0.0063)
        if previous is not None and previous.notes != b.notes:
            lifts.append(
                (
                    at(4 * b.index + b.push) - 0.082 + shift,
                    b.strum,
                    previous.notes,
                    b.notes,
                )
            )
        previous = b
        for eighth, v, mute in pattern(b, side):
            if eighth / 2 >= min(b.stop, 4 + ahead) - 0.06:
                continue
            down = eighth % 2 == 0
            emphasis = eighth == -1 or eighth == 0 and not b.push or eighth == 6
            # The change anticipated on four-and is deliberately swept low to high.
            if eighth == -1:
                down = True
            use = sweep(b, side, low, eighth, down, emphasis, v)
            if not use:
                continue
            offset = shift + rng.normal(0, 0.0047) + (0.003 if not down else 0)
            if eighth == 0 and not b.push:
                offset -= 0.011
            if not side and down:
                offset -= 0.011
            if side and not down:
                offset -= 0.014
            start = at(4 * b.index + eighth / 2) + offset
            gap = rng.uniform(0.014, 0.024) * (0.82 if not down else 1.0)
            if b.part == "coda":
                gap = 0.025
            if b.part == "intro" and eighth == 0:
                gap *= 1.23
            pressure = b.strum**0.77 * v * rng.uniform(0.88, 1.1)
            center = (
                (1.1 if not side else 3.48) if down else (3.12 if not side else 4.22)
            )
            center += rng.uniform(-0.48, 0.55)
            for j, k in enumerate(use):
                weight = 0.45 + 0.62 * np.exp(-0.5 * ((k - center) / 1.08) ** 2)
                if down and k == low and emphasis:
                    weight *= 0.88
                if not down and k == 5:
                    weight *= 0.88
                if b.strum < 0.6 and not down:
                    weight *= 0.90
                onset = (
                    start + gap * (j + 0.12 * np.sin(j * 1.1)) + rng.normal(0, 0.0021)
                )
                stop = deadline - rng.uniform(0.024, 0.058)
                tail = 0.061
                if b.part == "coda":
                    stop = deadline + 1.81
                    tail = 0.36
                elif b.stop < 4:
                    stop = deadline
                    tail = 0.027
                elif (
                    b.index + 1 < len(bars)
                    and bars[b.index + 1].notes[k] == b.notes[k]
                    and bars[b.index + 1].strum
                ):
                    stop = deadline + 0.48
                    tail = 0.069
                if k < 2 and b.part != "coda":
                    stop = min(stop, onset + rng.uniform(0.235, 0.45))
                    tail = 0.095
                if eighth == 0 and b.push < 0:
                    weight *= 0.69
                if k == low and eighth in (-1, 0) and not side:
                    weight *= 1.2 if b.part.startswith("verse") else 0.91
                    if b.part.startswith("verse") and b.index in (4, 6, 26, 28):
                        weight *= 1.34
                        stop = min(deadline, onset + 0.55)
                force = pressure * weight * rng.uniform(0.83, 1.16)
                touch = Pluck(k, b.notes[k], down, force, onset, stop, tail, mute)
                decorate(per[k], touch, b, eighth, side)
    score = []
    for line in per:
        # The return sweep can arrive ahead of a planned hammer-on. Retain
        # the new attack and clip only the held course, including at stops.
        following = float("inf")
        for n in reversed(line):
            if following <= n.stop + 0.012:
                n = replace(n, stop=min(n.stop, following + 0.009), release=0.022)
            if n.stop > n.start + 0.027:
                score.append(n)
                following = n.start
    return sorted(score, key=lambda p: p.start), lifts


def returns(hand, end):
    """A sideways scrape on the upstroke. Leave rests and pickups clear."""
    rng = np.random.default_rng(2755 + hand)
    strokes = []
    for b in bars[:end]:
        if not b.strum or b.index == 71 or b.part in ("coda", "break") or b.strum < 0.4:
            continue
        for beat in (1.5, 3.5):
            if b.stop < beat + 0.25:
                continue
            if beat == 3.5 and b.index + 1 < len(bars) and bars[b.index + 1].push:
                continue
            # The treble hand fills the gaps in the verse. Trade sides on the
            # open chord changes, where the upstroke already has a melody.
            side = 1 if beat == 3.5 else 0
            if (b.index // 2) % 2:
                side = 1 - side
            if hand != side:
                continue
            deep = b.part.startswith(("turn", "hook")) or b.part in ("out", "final")
            if beat == 1.5 and b.index % 4 not in (0, 1) and not deep:
                continue
            velocity = (
                (0.54 if beat == 1.5 else 0.83)
                * b.strum**0.65
                * rng.uniform(0.82, 1.12)
            )
            start = at(4 * b.index + beat) + rng.normal(0.002, 0.0039)
            strokes.append((start, velocity, b.notes))
    return strokes


def render(last=None):
    stop = len(bars) if last is None else last
    n = N if last is None else round(at(stop * 4) * SR)
    result = np.zeros((n, 2), "f")
    for hand in [0, 1]:
        notes, lifts = part(hand, stop)
        take = render_hand(notes, lifts, n, hand, returns(hand, stop))
        print(hand, len(notes), round(rms(take), 4), flush=True)
        pan = (-0.927, 0.941)[hand]
        put(result, take, 0, 0 if hand == 0 else -0.36, pan)
    direct = fx(
        band(result, 67, 15800),
        bell(231, 0.14),
        bell(453, -1.39),
        bell(1764, -1.19),
        shelf(2830, -0.49),
        shelf(7610, -1.89),
    )
    near = np.zeros_like(direct)
    for dt, lev, p in [
        (0.0067, -20.0, -0.68),
        (0.0131, -21.0, 0.7),
        (0.0215, -20.3, -0.44),
        (0.038, -23, 0.42),
    ]:
        put(near, direct[:, ::-1], dt, lev, p)
    wet = room(direct, 1.14, 0.73, 7350)
    y = direct + band(near, 110, 9520) + 0.76 * wet
    y *= db(-19.5 - level(y))
    y = fx(y, comp(-18, 1.63, 25, 111))
    y *= db(-19.2 - level(y))
    return trim(limit(y, -2.7, 0.004, 0.09), 0.005, 0.19)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--last", type=int)
    opts = parser.parse_args()
    y = render(opts.last)
    label = "maple"
    if opts.last:
        label += "-preview"
    print(len(y), float(level(y)), float(abs(y).max()))
    sf.write(DIR / (label + ".wav"), y, SR, subtype="PCM_24")
    if not opts.last:
        path = DIR / (label + ".tmp.npy")
        np.save(path, y)
        path.replace(DIR / (label + ".npy"))
