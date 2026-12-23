"""Putting singers into the song: one close up, the same one doubled at the sides, one above, or a crowd."""
from dataclasses import replace

import numpy as np

from ..measure import level
from ..sound import comp, db, fx, put, trim
from .throat import performance, sing


def span(rows):
    return min(r[0][0] for r in rows) - .3, max(r[-1][0] + r[-1][2] for r in rows) + .4


def lead(score, tune, how, seed=341, late=.004, grit=None, dark=0.0, soft=0.0, plain=0.0, arc=0.0, uneven=0.0, manner=None):
    """how: {section: (brightness 0-1.2, openness 0-1, dB)}. A section she sings in must be listed.
    dark and soft are for a voice close to the ear with little around it, where the bright one sounds like a saxophone: try dark=.6, soft=.8 with
    brightness near .2 and openness near .6. plain (0-1) moves the mouth less. arc (0-1) leans a line toward its highest word.
    uneven (0-1) lets notes start and stop in different ways. manner="leaning" is a gentler, less regular singer (see throat.performance).
    Each can be one number or {section: number}.
    grit: a function that dirties one channel (a small amp, say); it gets (sound, section)."""
    out = np.zeros((score.N, 2), "f")
    for name in dict.fromkeys(k for k, _ in tune):
        bright, wide, vol = how[name]
        rows = [r for k, r in tune if k == name]
        a, z = span(rows)
        a = max(a, 0)
        d, s, p = (v.get(name, 0) if isinstance(v, dict) else v for v in (dark, soft, plain))
        b = performance(rows, a, z - a, seed + 500 + 37 * list(how).index(name), late, soft=s, plain=p, arc=arc, uneven=uneven, manner=manner)
        gentle = float(manner == "leaning")
        y = sing(b, seed, bright=bright, open_=wide, dark=d, buzz=1 - .6 * min(d, 1), gentle=gentle)
        y = y + .15 * sing(replace(b, force=b.force ** .8), seed // 2, octave=-1, size=.95, bright=.25, open_=.85, gentle=gentle)  # a little chest under it
        y = grit(y, name) if grit else y
        y = fx(np.stack([y, y], 1), comp(-24, 3, 5, 85))
        put(out, trim(y * db(vol - level(y)), .02, .35).astype("f"), a)
    return out


# (seed, where, seconds late, throat size, semitones)
TWINS = [(611, .85, .012, .97, 0), (977, -.85, .020, 1.03, 0)]
PAIR = [(433, .6, .018, .98, 0), (257, -.6, .026, .94, 0)]
CROWD = [(71, .75, .016, .92, 0), (72, -.75, -.006, 1.05, 0), (73, .4, .030, 1.12, -12), (74, -.4, .010, .9, -12)]


def people(score, tune, plan, crew=TWINS, move=None, bright=.9, loose=1.7, want=None, manner=None):
    """plan: {section: dB}. move(midi, seconds) -> midi, e.g. score.above for a harmony. want(line) picks which lines they join."""
    out = np.zeros((score.N, 2), "f")
    for name, vol in plan.items():
        rows = [r for k, r in tune if k == name and (want is None or want(r))]
        if not rows:
            continue
        a, z = span(rows)
        a = max(a, 0)
        for seed, pan, late, size, shift in crew:
            part = [[(t, (move(p, t) if move else p) + shift, d, w, k) for t, p, d, w, k in r] for r in rows]
            y = sing(performance(part, a, z - a, seed, late, loose, manner=manner), seed, size=size, bright=bright, open_=.97, gentle=float(manner == "leaning"))
            put(out, trim(y * db(vol - 24 - level(np.stack([y, y], 1))), .02, .3).astype("f"), a, 0, pan)
    return fx(out, comp(-28, 3, 6, 100))


def as_notes(tune, sections=None, up=0, hard=.7, soft=.45):
    """The sung tune as notes for an instrument: a melody shared with the voice, or taking over as she lets go."""
    return [(t, p + up, d, hard if k else soft) for name, line in tune if sections is None or name in sections for t, p, d, w, k in line]
