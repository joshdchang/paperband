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


def doom(s, breaths, held, seed=3, dark=430, name="man"):
    """A bass man with his mouth nearly shut, cut out of long notes he has really held: "doo-doom". breaths: [[(seconds, midi, seconds long, _, how hard)]]; held: [(sound, the midi note it is on)], mono at SR, a second or more each.
    Every note is another stretch of him, so none comes round again. The lips part in 30 ms, and shut again halfway through a long one: that is the whole consonant. A dum with a bright vowel and a hard d, the same each time, was heard
    as "a very solemn man doing the bass part of a novelty a cappella song"; this is what is left when the novelty is taken away."""
    rng, out = np.random.default_rng(seed), np.zeros(s.N, "f")
    soft = [(y / (np.sqrt((y ** 2).mean()) + 1e-9), p) for y, p in held]
    shut = [band(np.repeat(y[:, None], 2, 1).astype("f"), 40, dark).mean(1) for y, _ in soft]
    ease = lambda x: .5 - .5 * np.cos(np.pi * np.clip(x, 0, 1))
    for r in breaths:
        i = int(rng.integers(len(soft)))
        for t, p, d, _, v in r:
            y, note = soft[i]
            long = d + .1
            u = np.arange(round(long * SR)) / SR
            up = p - note - rng.uniform(.7, 1.6) * np.exp(-u / rng.uniform(.03, .05)) + rng.normal(0, .06) - rng.uniform(.2, .8) * ease((u - d + .1) / .2)  # he comes up into it and lets it sag
            go = np.cumsum(2 ** (up / 12))
            k = rng.uniform(.12, max(.13, len(y) / SR - go[-1] / SR - .15)) * SR + go
            whole = np.arange(len(y))
            a, b = np.interp(k, whole, y), np.interp(k, whole, shut[i])
            wide = ease((u + .004) / rng.uniform(.03, .05)) * (.35 + .65 * v)
            if d > .25:
                wide *= 1 - .92 * ease((u - d * rng.uniform(.38, .55)) / .1)
            x = (a * wide + 1.1 * b * (1 - wide)) * ease(u / .012) * (1 - ease((u - d + .03) / .11)) * (.75 + .25 * np.exp(-u / .16))
            put1(out, (.1 * x).astype("f"), t + rng.normal(0, .004), 20 * np.log10(max(v, .05)))
            ledger.note(name, t, p, d)
    return out
