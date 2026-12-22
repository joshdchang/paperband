"""Motif-driven melodic part writing. The controls are score-scale choices, not MIDI jitter."""

from dataclasses import dataclass
from itertools import pairwise
import random
from .score import note, name, normalize

# Cadences and syncopations occupy two bars. Each attack has a role in the phrase.
# Values are (beat in cell, length in beats, contour in scale steps, stress).
CELLS = {
    "wake": (
        (0, 0.68, 0, 0),
        (0.77, 0.34, 1, -1),
        (1.24, 1.28, 2, 2),
        (2.67, 0.35, 1, -1),
        (3.19, 0.64, -1, 0),
        (4, 1.46, -2, 1),
        (5.58, 0.39, -1, -1),
        (6.08, 1.06, 0, 0),
    ),
    "cross": (
        (0.45, 0.46, 0, -1),
        (1, 0.41, 0, 0),
        (1.5, 1.14, 2, 2),
        (2.79, 0.62, 1, 0),
        (3.52, 1.93, -1, 1),
        (5.69, 0.47, -2, -1),
        (6.24, 0.83, -1, 0),
    ),
    "arc": (
        (0, 1.24, 2, 2),
        (1.52, 0.38, 1, -1),
        (2.0, 0.79, 0, 0),
        (3.5, 0.42, -1, -1),
        (4.0, 1.65, -2, 1),
        (5.77, 0.42, -1, 0),
        (6.39, 0.78, -3, -1),
    ),
    "air": (
        (0.03, 1.88, 0, 1),
        (2.24, 0.36, 1, 0),
        (2.76, 0.84, 2, 1),
        (4.0, 1.51, 0, 1),
        (5.6, 1.29, -2, -1),
    ),
    "tide": (
        (0.02, 0.68, -2, 0),
        (0.93, 0.4, 0, 0),
        (1.47, 1.77, 1, 1),
        (3.52, 0.37, 0, -1),
        (4.0, 1.42, 2, 2),
        (5.48, 0.61, 1, 0),
        (6.28, 0.91, 0, -1),
    ),
    "lamp": (
        (0, 1.27, 0, 1),
        (1.45, 0.66, -1, 0),
        (2.37, 0.51, -2, -1),
        (3.13, 0.48, -3, 0),
        (3.98, 1.06, -1, 1),
        (5.1, 0.32, -2, -1),
        (5.53, 1.37, -3, 0),
    ),
    "skip": (
        (0.45, 0.42, 0, 0),
        (1.0, 0.4, 0, 0),
        (1.54, 0.63, 2, 1),
        (2.27, 0.34, 3, -1),
        (2.77, 0.47, 2, 0),
        (3.51, 1.35, 0, 2),
        (5.07, 0.44, 1, 0),
        (5.56, 0.38, 0, -1),
        (6.06, 0.87, -1, 0),
    ),
    "answer": (
        (0, 1.32, 0, 2),
        (1.52, 0.64, -1, 0),
        (2.27, 0.62, -2, 0),
        (3.12, 0.49, -1, -1),
        (3.69, 2.44, -3, 1),
    ),
}
SCALES = {
    "major": (0, 2, 4, 5, 7, 9, 11),
    "minor": (0, 2, 3, 5, 7, 8, 10),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "pentatonic": (0, 2, 4, 7, 9),
}


def _chord(song, beat):
    return {
        n % 12
        for n in song["bars"][max(0, min(len(song["bars"]) - 1, int(beat // 4)))][
            "voicing"
        ]
        if n >= 0
    }


@dataclass(frozen=True)
class Event:
    beat: float
    duration: float
    target: int
    stress: int
    repeat: int | None
    boundary: bool
    pin: int | None = None


def _events(song, scale, settings, rng):
    # Place the shapes first. Later occurrences remember the earlier fingerings
    # and can quote the hook while harmonies, register and endings change.
    cells = settings.get("cells", {})
    store = {}
    ev = []
    for spec in settings["phrases"]:
        q = 4 * spec["bar"]
        form = spec["shape"]
        if form == "choose":
            form = rng.choice(
                ("cross", "tide", "skip", "wake", "arc")
                if song["feel"] == "pop"
                else ("wake", "arc", "tide", "air", "lamp")
            )
        cell = cells[form] if form in cells else CELLS[form]
        center = note(spec["center"])
        anchor = min(range(len(scale)), key=lambda i: abs(scale[i] - center))
        tag = spec.get("recall")
        old = store.get(tag, [])
        line = []
        for j, (on, len_, relative, stress) in enumerate(cell):
            if not 0 <= on < 8 or len_ <= 0:
                raise ValueError("Each cell fits two bars")
            if on + q >= len(song["bars"]) * 4:
                break
            target = scale[max(0, min(len(scale) - 1, anchor + relative))]
            ix = old[j] if j < len(old) and j < spec.get("quote", 4) else None
            pin = spec.get("pin", {}).get(str(j))
            ev.append(
                Event(
                    q + on,
                    len_,
                    target,
                    stress,
                    ix,
                    j == 0,
                    note(pin) if pin is not None else None,
                )
            )
            line.append(len(ev) - 1)
        if tag and not old:
            store[tag] = line
    if any(b.beat - a.beat < 0.15 for a, b in pairwise(ev)):
        raise ValueError("Phrases overlap or are out of order")
    return ev


def _fit(song, events, scale, rng, width):
    """Bounded beam search. Resolve non-chord tones by step and reward motif recall."""
    paths = [(0.0, ())]
    for i, e in enumerate(events):
        pcs = _chord(song, e.beat)
        nextpcs = _chord(song, e.beat + e.duration * 0.81)
        strong = e.duration >= 1.0 or e.stress >= 1 or e.beat % 4 < 0.15
        pool = (
            [e.pin]
            if e.pin is not None
            else [p for p in scale if abs(p - e.target) <= 6]
        )
        # Draw one tie-breaker per pitch, independent of the number of candidate paths.
        perturb = {p: rng.uniform(-0.23, 0.23) for p in pool}
        options = []
        for p in pool:
            chordtone = p % 12 in pcs
            cost = abs(p - e.target) * 0.52 + perturb[p]
            if not chordtone:
                cost += 2.42 if strong else 0.52
            if p % 12 not in nextpcs:
                cost += 0.64 if strong else 0.05
            if i == len(events) - 1 and not chordtone:
                cost += 3.6
            for prior, path in paths:
                c = cost
                if path:
                    diff = p - path[-1]
                    prev = events[i - 1]
                    step = e.target - prev.target
                    pause = e.beat - prev.beat - prev.duration
                    if e.repeat is not None:
                        c += min(abs(p - path[e.repeat]) * 0.64, 2.66)
                    c += max(abs(diff) - 5, 0) * (0.41 if e.boundary else 0.96)
                    if not e.boundary:
                        c += 0.23 * abs(diff - step)
                        if diff * step < 0:
                            c += 1.04
                        if diff == 0 and step != 0:
                            c += 1.15
                        if pause < 0.3 and path[-1] % 12 not in _chord(song, prev.beat):
                            c += max(0, abs(diff) - 2) * 0.68
                        if (
                            len(path) > 1
                            and (path[-1] - path[-2]) * diff > 0
                            and abs(path[-1] - path[-2]) > 4
                        ):
                            c += 1.52
                    if len(path) > 1 and p == path[-2] == path[-1]:
                        c += 3.25
                options.append((c + prior, path + (p,)))
        paths = sorted(options)[:width]
    return paths[0][1]


def write_melody(data):
    song = normalize({**data, "melody": []})
    settings = song["write"]
    root = note(settings["tonic"] + "4") % 12
    degrees = SCALES[settings.get("scale", "major")]
    rng = random.Random(song["seed"])
    low, high = (note(k) for k in settings.get("range", ["B3", "D5"]))
    scale = [p for p in range(low, high + 1) if (p - root) % 12 in degrees]
    if not 50 <= low < high <= 79 or len(scale) < 5:
        raise ValueError("Choose at least five scale tones within MIDI 50–79")
    ev = _events(song, scale, settings, rng)
    pts = _fit(song, ev, scale, rng, 32)
    line = []
    for i, (e, p) in enumerate(zip(ev, pts)):
        bar = song["bars"][int(e.beat // 4)]
        v = 0.683 + 0.082 * e.stress + 0.16 * (bar["energy"] - 0.65)
        touch = "accent" if e.stress >= 2 else "soft" if e.stress < 0 else "pick"
        if (
            i > 0
            and not e.boundary
            and 0 < abs(pts[i - 1] - p) <= 2
            and e.beat - ev[i - 1].beat - ev[i - 1].duration < 0.173
            and e.stress < 1
        ):
            touch = "slur"
        if e.stress <= 0 and (i == len(ev) - 1 or ev[i + 1].boundary):
            touch = "trail"
        line.append([round(e.beat, 6), name(p), e.duration, round(v, 3), touch])
    return line


def complete(data):
    """A saved melody always takes precedence over the writing recipe."""
    if "write" in data and "melody" not in data:
        return {**data, "melody": write_melody(data)}
    return data
