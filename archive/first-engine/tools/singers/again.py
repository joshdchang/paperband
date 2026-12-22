"""When a tune comes round again, how much of the singing comes round with it.

Two notes count as the same place in a motif when they are the same pitch,
reached and left by the same steps, and about as long. Only pairs from
different phrases of one song with different consonants are compared, so what
is shared belongs to the tune and not to the words.
"""

from collections import defaultdict
import numpy as np
from .singer import blocks, key


def shared(phrases, z, groups):
    """Correlation per block of what is left of a note once the page is accounted for."""
    by = defaultdict(lambda: defaultdict(list))
    for p, (g, keep, _) in zip(phrases, groups):
        notes = p["raw"]["notes"]
        m = [e["midi"] for e in notes]
        for j, ok in enumerate(keep):
            if ok:
                words = tuple(e["how"] for e in notes[max(0, j - 1) : j + 2])
                by[p["song"]][key(m, j)].append((g.start + j, id(p), words, np.log(p["more"][j]["seconds"])))
    a, b, w = [], [], []
    for song in by.values():
        for v in song.values():
            pairs = [(x[0], y[0]) for i, x in enumerate(v) for y in v[:i] if x[1] != y[1] and x[2] != y[2] and abs(x[3] - y[3]) < 0.4]
            a += [q[0] for q in pairs]
            b += [q[1] for q in pairs]
            w += [1 / np.sqrt(max(1, len(pairs)))] * len(pairs)
    a, b, w = np.array(a), np.array(b), np.array(w)
    out = []
    for q in blocks():
        x, y = z[a][:, q], z[b][:, q]
        ws = w[:, None]
        out.append((ws * x * y).sum() / np.sqrt((ws * x * x).sum() * (ws * y * y).sum()))
    return np.clip(out, 0, 0.95), len(a)
