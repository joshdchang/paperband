"""A steel-string guitar as a physical model: six strings over one bridge. instruments/guitar/acoustic.py plays it."""
from dataclasses import dataclass

STANDARD = (40, 45, 50, 55, 59, 64)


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


def fingering(notes, tuning, frets=19, keep=()):
    """Which string each note is played on: [(note, string)], for notes (seconds, midi, seconds long, ..) in any order. Notes that start together never share one; otherwise the lowest fret on a
    string that is free, near where the hand already is. keep: strings that are only ever played open, as a banjo's fifth is."""
    out, busy, hand = [], [0.] * len(tuning), 0.
    for n in sorted(notes, key=lambda n: (round(n[0], 2), -n[1])):
        can = [s for s, open_ in enumerate(tuning) if 0 <= n[1] - open_ <= (0 if s in keep else frets)]
        free = [s for s in can if not any(q == s and abs(m[0] - n[0]) < .012 for m, q in out[-len(tuning):])]
        if not free:
            raise ValueError(f"no string left for midi {n[1]} at {n[0]:.2f} s")
        reach = lambda s: abs(n[1] - tuning[s] - hand) * (n[1] > tuning[s]) + .3 * (n[1] - tuning[s]) + 6 * max(0, min(busy[s] - n[0], 1))
        s = min(free, key=reach)
        out.append((n, s))
        busy[s] = n[0] + n[2]
        if n[1] > tuning[s]:
            hand += .5 * (n[1] - tuning[s] - hand)
    return out
