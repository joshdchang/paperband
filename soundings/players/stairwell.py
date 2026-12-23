"""Four or five people singing nonsense where the echo is free. They are SoulX-Singer (soundings/person) with a different made-up person's few sentences behind each, so they say real syllables: da DUM, doo, sha, ooh.

    WHO = dict(bass="P-deep", low="him", mid="P-tenor", top="P-treble")       anybody in VOICES/refs, or a Singer
    part(s, "mid", rows)        rows: [[(seconds, midi, seconds long, "sha", how hard 0-1)]], one list a breath     -> mono, dry
    stairs(y)                   the stairwell

Street groups had habits worth keeping. Everybody has another consonant for the same syllable (goo, boo, loo, shoo), so that nobody hears a word (the Flamingos, 1959). The bass keeps them in tune. One microphone, and whoever is loud
stands back from it. Every note sung is kept by the engine, so it costs time once. `part` sings a repeated breath only `takes` different times and turns them round, as one person's strokes are never quite alike."""
import numpy as np

from .. import SR, ledger
from ..person import Line, Note, engine
from ..sound import band, bell, fx, put, room, trim

WHO = dict(bass="P-deep", low="him", mid="P-tenor", top="P-treble")
SOUNDS = {"da": "D-AH0", "dum": "D-AH1-M", "dm": "D-UH1-M", "doo": "D-UW1", "goo": "G-UW1", "loo": "L-UW1", "shoo": "SH-UW1", "sha": "SH-AA1", "ooh": "UW1", "ahh": "AA1", "oh": "OW1", "mmm": "M", "wah": "W-AA1", "bop": "B-AA1-P", "dah": "D-AA1"}


def part(s, who, rows, seed=1, takes=4, steps=14, folk=WHO, loose=.006, name=None):
    """Mono, on the song's clock. A breath that comes back (the same syllables, notes and lengths) is sung `takes` times and no more."""
    rng = np.random.default_rng(seed)
    shapes, lines, at = {}, [], 0.0
    place = []  # (which line, seconds, how hard)
    for r in rows:
        t0 = r[0][0]
        key = tuple((round(t - t0, 2), p, round(d, 2), w) for t, p, d, w, _ in r)
        have = shapes.setdefault(key, [])
        if len(have) < takes:
            long = r[-1][0] + r[-1][2] - t0
            lines.append(Line(who, len(lines), tuple(Note(at + 1 + t - t0, at + 1 + t - t0 + d, p, w, 2 if v > .5 else 0) for t, p, d, w, v in r)))
            have.append(len(lines) - 1)
            at += long + .9
            j = have[-1]
        else:
            j = have[int(rng.integers(len(have) - 1)) + 1 if len(have) > 1 else 0]
            shapes[key] = [q for q in have if q != j] + [j] if len(have) > 1 else have
        place.append((j, t0, max(v for *_, v in r)))
        for t, p, d, *_ in r:
            ledger.note(name or who, t, p, d)
    got = engine.takes(lines, folk[who], (seed,), steps, sounds=SOUNDS)
    cut = {}
    for (one,) in got:
        for line, _, y, start in engine.apart(one):
            cut[line.index] = (y * 10 ** ((-22 - engine.loudness(y)) / 20), start - line.notes[0].start)
    out = np.zeros(s.N, "f")
    for j, t, v in place:
        y, before = cut[j]
        put1(out, trim(y.copy(), .008, .03), t + before + rng.normal(0, loose), 24 * np.log10(max(v, .05)))
    return out


def put1(out, y, t, gain=0.0):
    i = round(t * SR)
    if i < 0:
        y, i = y[-i:], 0
    y = y[: max(0, len(out) - i)]
    out[i: i + len(y)] += y * 10 ** (gain / 20)


def stairs(y, wet=.5, long=1.9, dark=3600, near=1.0):
    """Concrete, five floors, no carpet: first the wall opposite, then everything above."""
    x = np.repeat(y[:, None], 2, 1) if y.ndim == 1 else y
    first = np.zeros_like(x)
    for ms, g, side in ((17, .5, 0), (29, .42, 1), (43, .33, 0), (61, .24, 1)):
        k = round(ms * SR / 1000)
        first[k:, side] += g * x[:-k].mean(1)
    tail = room(np.ascontiguousarray(band(x, 140, 6500)), long, 1.15, dark)
    tail *= x.std() / (tail.std() + 1e-9)
    return (near * x + wet * (.8 * band(first, 200, 5000) + tail)).astype("f")
