"""A kit with three different entrances. The rigging is heard at the shore
before a struck rope becomes the edge of the backbeat. Underneath the transients,
the sustained finger bass and tuned low drum trade places on each attack.
"""

from dataclasses import replace
import numpy as np
from functools import lru_cache
from . import SR, rhythm
from .dsp import band, put, trim, strongest, room


@lru_cache(maxsize=12)
def _mast(i):
    raw = rhythm._sample("snap", "wharf")
    t = (0.30, 0.933, 1.545, 2.163, 2.787, 3.384, 3.99, 4.638, 5.262, 5.91)[i]
    hit = raw[round((t - 0.045) * SR) : round((t + 0.173) * SR)]
    hit = band(trim(hit, 0.012, 0.071), 367, 14600)
    return hit * 0.087 / max(strongest(hit, 0.041), 0.00001)


@lru_cache(maxsize=8)
def _drum(i):
    """A pop beater and a descending drum tuned above the lowest bass notes."""
    soft = rhythm._sample("pop" + str(i % 5 + 1), "groove")
    target = rhythm._sample("kick" + str(i % 3))
    t = np.arange(len(soft), dtype="f") / SR
    # Keep the thump round. Measure polarity against this particular take.
    freq = 62.5 + i * 0.46 + 79 * np.exp(-t / 0.018) + 14 * np.exp(-t / 0.082)
    amp = np.minimum(1, t / 0.003) * np.exp(-t / 0.154)
    membrane = amp * np.sin(2 * np.pi * np.cumsum(freq / SR))
    core = 0.68 * soft + 0.36 * target[: len(soft)].mean(1)
    if np.dot(core[:3900], membrane[:3900]) < 0:
        membrane *= -1
    z = core + 0.245 * membrane + 0.52 * band(soft, 1240, 7450)
    z = trim(z, 0.0001, 0.085)
    return (0.244 * z / max(strongest(z, 0.094), 0.0001)).astype("f")


def check_kit(kit, cut):
    if not isinstance(kit, dict) or set(kit) != {"kick", "snare", "bass"}:
        raise ValueError("Score kick, snare and bass together")
    for key in ("kick", "snare"):
        events = kit[key]
        if (
            not isinstance(events, (list, tuple))
            or len(events) > 8
            or any(not 0 <= t < cut for t in events)
            or any(b - a < 0.16 for a, b in zip(events, events[1:]))
        ):
            raise ValueError("Invalid percussion grid")
    if not isinstance(kit["bass"], (list, tuple)) or len(kit["bass"]) > 8:
        raise ValueError("Too many bass notes")
    last = -1
    for q, p, d, v in kit["bass"]:
        if (
            not 0 <= q < cut
            or q < last - 0.025
            or type(p) is not int
            or not 26 <= p <= 47
            or not 0.1 <= d <= cut - q + 0.001
            or not -18 <= v <= 4
        ):
            raise ValueError("Invalid bass part")
        last = q + d


def backbeats(bar):
    if bar.silent or bar.section == "breath":
        return ()
    if bar.kit is not None:
        return tuple(bar.kit["snare"])
    return tuple(v for v in (1, 3) if v < bar.cut)


def pattern(bar):
    """An even verse emphasizes the new beat at the first entrance. The
    refrain pushes the foot ahead, leaving space for the bass to answer."""
    if bar.silent:
        return ()
    if bar.kit is not None:
        return tuple(bar.kit["kick"])
    if bar.section == "verse":
        return tuple(v for v in (0.0, 1.0, 2.0, 3.0) if v < bar.cut)
    if bar.section in ("flood", "crest"):
        return tuple(
            t for t in (0.0, 1.5, 2.0, 3.5 if bar.phase % 2 else 3.0) if t < bar.cut
        )
    return rhythm.accents(bar)


def _bass_note(bar, d, hand, attack, force, step):
    pitch = bar.root
    x = rhythm._pluck(pitch, d, hand, force, d < 0.22)
    if len(x) < 2:
        return x
    # Follow the pitch of the fretted bass. Preserve its imperceptible roughness
    # in the delay between the fundamental and the octave.
    t = np.arange(len(x), dtype="f") / SR
    f = 440 * 2 ** ((pitch - 69) / 12)
    angle = (t + 0.000117 * np.sin(16.1 * t + step * 0.1)) * np.float32(2 * np.pi * f)
    fade = np.minimum(1.0, t / 0.117) ** 1.55 * np.minimum(
        1.0, (d - t) / min(d * 0.39, 0.071)
    )
    hold = (
        np.sin(angle)
        + (0.81 if f < 55 else 0.48) * np.sin(2 * angle - 0.067)
        + 0.106 * np.sin(3 * angle - 0.45)
    ) * fade
    if np.dot(x, hold) < 0:
        hold *= -1
    low = 0.72 * x + hold * np.float32(0.119 if force >= 2 else 0.099)
    low = band(low, 28, 2750)
    low *= 0.205 / max(strongest(low, 0.162), 0.055)
    low *= 1 - 0.35 * np.exp(-t / 0.068)
    return rhythm._lock(attack[:, None], low)


def _hands(d, shore, bar, at, front, verse2, repeat):
    b = bar.start
    phase = bar.phase
    big = bar.section == "crest"
    rise = bar.section == "rise"
    v = bar.section == "verse"
    scale = (bar.energy - 0.88) * 5

    def hit(name, q, g, drift=0.0, pan=0.0, bank="groove"):
        if q >= bar.cut:
            return
        if bar.kit and name.startswith(("up", "down", "hat", "tamb")):
            g -= 1.92
        put(d, rhythm._sample(name, bank), at(b + q) + drift, scale + g, pan)

    if bar.section == "breath":
        hit("tide1", 0, -7, 0.001, 0.0, "rhythm")
        return
    if bar.first and not rise:
        hit("spray", 0, -8.82 if v else 0.3 if big else -0.8, 0.006, 0.18, "rhythm")
        hit("tide1", 0, -6.6 if v else -5, 0.008, -0.06, "rhythm")
    if bar.kit and v and not verse2:
        for j, q in enumerate((0.5, 1.5, 3.5)):
            if phase % 2 and j == 0:
                continue
            hit(
                "hat" + str(1 + (j + phase) % 6),
                q,
                -20.44 + (2.95 if j == 1 else -0.53),
                0.008 * (j - 1),
                0.46,
            )
    # The hard center is short, with the real snap a hair behind it.
    for j, q in enumerate(backbeats(bar)):
        k = phase * 2 + j
        rr = 1 + (k * 3 + bar.index) % 4
        lag = (0.013, 0.009, 0.017, 0.011, 0.008, 0.015, 0.013, 0.010)[k % 8]
        strength = 0.12 if j else -0.9
        if bar.kit and len(backbeats(bar)) == 1:
            strength += 1.94
            if front:
                hit("full" + str(1 + (rr + 2) % 4), q, -3.98, lag - 0.012, -0.21)
                hit("tide0", q, -6.99, lag + 0.009, 0.13, "rhythm")
        if v and not verse2:
            hit("mute" + str(1 + k % 3), q, -1.72 + strength, lag)
            hit("full" + str(rr), q, -7.75 + strength, lag + 0.001, 0.05)
            hit("rim" + str(1 + k % 3), q, -4.62 + strength, lag + 0.006, 0.18)
        elif rise:
            hit("tight" + str(1 + k % 2), q, -4.1 + strength, lag)
            hit("tide" + str(k % 3), q, -6.6 + strength, lag + 0.006, -0.16, "rhythm")
        else:
            main = -6 if verse2 else -1.18 if big else -1.92
            hit("full" + str(rr), q, main + strength, lag)
            if not verse2:
                hit("click" + str(1 + k % 3), q, -7.35 + strength, lag - 0.009, -0.1)
            hit(
                ("crack" if big else "snare") + str((rr + j) % 4),
                q,
                main + strength - (4.4 if big else 5.9),
                lag + 0.004,
                0.035,
                "rhythm",
            )
            hit(
                "tamb" + str(k % 3 + 1),
                q,
                -10.36 if v else -5.87 if big else -9.31,
                lag + 0.012,
                0.36,
            )
        put(
            shore,
            _mast((6, 2, 3, 0, 1, 5, 4, 7)[k % 8]),
            at(b + q) + lag - 0.029,
            (-6.53 if v else -5.32) + strength,
            0.23 if j else -0.26,
        )
    if rise:
        for j, q in enumerate(bar.beats):
            hit(
                "tide" + str((j + phase) % 3),
                q,
                -7.4 + min(phase, 3) * 1.2,
                0.004,
                0.09,
                "rhythm",
            )
    if big and phase in (0, 4):
        hit("tide2", 0, -6.22, 0.011, 0.14, "rhythm")
        if phase:
            hit("spray", 0, -3.47, 0.007, 0.26, "rhythm")
    if (front and phase in (3, 6) or rise and phase == 3) and bar.cut > 3.76:
        hit("ghost1", 3.5, -11, 0.011, -0.16)
        if big:
            hit("tom2", 3.74, -9.44, 0.005, 0.17)
    if front and (big or phase == 4) and not bar.last:
        hit("air" + str(phase % 2 + 1), 3.5, -3.1, -0.005, -0.38)
    if v and not verse2 and phase < 6:
        return
    # A real back and forth brush. Its long and short gestures describe one hand.
    for j in range(8):
        q = 0.5 * j
        if q >= bar.cut - 0.08:
            continue
        if v and j % 2 == 0:
            continue
        if rise and j % 2 == 0:
            continue
        if j == 0 and bar.first:
            continue
        i = (phase * 4 + j // 2) % 3 + 1
        g = (-3.64, 0.25, -3.72, 0.88, -3.11, 0.54, -4.5, 1.74)[j]
        g += -12.93 if v else -10.16 if rise else -7.61 if big else -9.21
        if not j % 2 and not big and j in (2, 6):
            continue
        hit(
            ("up" if j % 2 else "down") + str(i),
            q,
            g,
            -0.012 if j % 2 else -0.007,
            -0.38,
        )
        if j % 2 and (big or repeat and phase > 2):
            hit("hat" + str(1 + (i + phase) % 6), q, g - 3.67, 0.004, 0.24)


def coast(song, at, n):
    sea = np.zeros((n, 2), "f")
    line = rhythm._sample("halyard", "wharf")
    breeze = rhythm._sample("wind", "wharf")
    # Leave the original intervals in the mast recording slightly free on either
    # side of the beat. It drifts away from exact eighths after the first few taps.
    knock = band(trim(line[: round(3.56 * SR)], 0.018, 0.28), 540, 14700)
    knock *= 0.081 / max(strongest(knock, 0.082), 0.0001)
    for q, src, length, level, pan in song.get("field", []):
        x = {"wind": breeze, "mast": knock, "dock": line}[src]
        count = min(len(x), round((at(q + length) - at(q)) * SR))
        y = trim(
            x[:count], min(0.182, 0.12 * count / SR), min(0.779, 0.28 * count / SR)
        )
        y = y / max(0.0001, strongest(y, 0.172))
        put(sea, y, at(q), level, pan)
    return sea


def _line(bar, at, drum, bass, front, force):
    hits = {}
    for j, q in enumerate(bar.kit["kick"]):
        y = _drum((bar.index * 2 + j) % 5)
        hits[q] = y
        ghost = j and abs(q - bar.kit["kick"][j - 1]) < 0.83
        put(
            drum,
            y,
            at(bar.start + q),
            (bar.energy - 0.76) * 3.5
            + (0.94 if front else -0.44)
            - (3.16 if ghost else 1.57 if j else 0.0),
        )
    for j, (q, p, d, db) in enumerate(bar.kit["bass"]):
        t = at(bar.start + q)
        end = at(bar.start + q + d)
        # A bass pickup can lead a kick. Only check polarity for coincident notes.
        voice = _bass_note(
            replace(bar, root=p),
            end - t,
            "dig" if front else "pluck",
            hits.get(q, np.empty(0, "f")),
            force,
            (bar.index * 2 + j) % 5,
        )
        put(bass, voice, t + (0.005 if q in hits else -0.007), db)


def render(song, at, n):
    drum = np.zeros((n, 2), "f")
    bass = np.zeros_like(drum)
    shore = coast(song, at, n)
    seen = 0
    for bar in rhythm._bars(song["bars"]):
        if bar.silent:
            continue
        front = bar.section in ("flood", "crest")
        if front and bar.first:
            seen += 1
        verse2 = seen > 0 and bar.section == "verse"
        verse = bar.section == "verse"
        big = bar.section == "crest"
        force = 3 if big else 2 if front else 1 if not verse or verse2 else 0
        if bar.kit is not None:
            _line(bar, at, drum, bass, front, force)
            feet = ()
        else:
            feet = pattern(bar)
        for j, q in enumerate(feet):
            step = (bar.index * 2 + j) % 5
            pos = at(bar.start + q)
            stop = feet[j + 1] if j + 1 < len(feet) else bar.cut
            pulse = _drum(step)
            if verse:
                delta = (0.0, -4.2, -1.1, -4.5)[j]
            elif front:
                delta = (0.0, -1.61, -0.93, -2.84 if q == 3 else -3.14)[j]
            else:
                delta = 0 if not j else -1.68 if j == 1 else -2.7
            gain = (
                (bar.energy - 0.8) * 4
                + delta
                + (1.0 if front else -0.1 if verse2 else -0.74)
            )
            put(drum, pulse, pos, gain)
            duration = at(bar.start + stop) - pos
            d = max(0.01, duration - 0.018)
            if verse and q % 2 == 1:
                continue
            if verse:
                d = (at(bar.start + min(q + 2, bar.cut)) - pos) * (
                    0.92 if not verse2 else 0.91
                )
            if front:
                d *= 0.89 if j % 2 == 0 else 0.87
            if bar.section == "breath":
                d = min(d, 0.63)
            voice = _bass_note(bar, d, "dig" if front else "pluck", pulse, force, step)
            put(
                bass,
                voice,
                pos + 0.005,
                delta * 0.52 + (-0.06 if front else -1.54 if not verse else -2.7),
            )
        _hands(drum, shore, bar, at, front, verse2, seen == 2)
        if bar.cut < 4:
            end = round(at(bar.start + bar.cut) * SR)
            start = max(0, end - round(0.066 * SR))
            for y in (drum, bass):
                y[start:end] *= np.linspace(1, 0, end - start, dtype="f")[:, None]
                y[end : min(len(y), end + 4 * SR)] = 0.0
    # The air beside the outdoors recordings carries the snap into the same space.
    a = band(shore, 354, 11490)
    shore += 0.26 * room(a, 1.03, 0.88, 5690)
    if any("kit" in b for b in song["bars"]):
        from .engine import fx, peak, shelf

        bass = fx(bass, peak(93.1, 3.55, 0.86), peak(51.8, -0.77), peak(311, -1.28))
        drum = fx(drum, peak(101, 2.67), peak(1940, -1.4), shelf(8610, 5.56))
        # A short, wide return around the snap. Keep the drum fundamentals dry.
        snap = band(drum, 692, 15020)
        put(drum, room(snap, 1.82, 1.29, 8310), 0.029, -9.39)
    return {"bass": bass, "drums": drum, "shore": shore}
