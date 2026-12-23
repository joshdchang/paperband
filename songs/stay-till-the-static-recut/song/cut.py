"""The finished parts of the first version, cut to the new form. Read only: stems/ holds them (paperband banks get static-stems)."""
import numpy as np
import soundfile as sf

from paperband import SONG, SR
from .score import SCORE as s

TRACKS = SONG / "stems"
FIRST, BAR = .35, 6 * s.U
old = lambda i: FIRST + (i + 9) * BAR  # seconds, for a bar as the first version counts them
# (new bar from, to, the old bar it starts on). One bar is gone before the last chorus, and the last chorus ends the way the middle one did, because there it ran on
# into the humming and here it has to again; the old last chorus was already on its way home.
CUT = [(0, 70, -9), (70, 76, 62), (76, 86, 42), (86, 95, 70)]
# These lean into a bar before it starts, so they bring their own last bar with them.
LEAN = {"Reverse": [(0, 69, -9), (69, 76, 61), (76, 86, 42), (86, 95, 70)]}
BOWED = {"Strings", "Cello", "Voices", "Air", "Reverse", "Electric", "Guide"}


def stem(name, plan=None):
    x = sf.read(TRACKS / f"{name}.flac", dtype="float32", always_2d=True)[0]
    out = np.zeros((s.N, 2), "f")
    early, blend = (.17, .2) if name in BOWED else (.028, .014)
    plan = plan or LEAN.get(name, CUT)
    for j, (n0, n1, i) in enumerate(plan):
        a = s.at(n0) - (early if j else FIRST)
        z = s.at(n1) - early + blend if j < len(plan) - 1 else s.N / SR
        src = round((a - s.at(n0) + old(i)) * SR)
        p, q = round(a * SR), min(s.N, round(z * SR))
        y = x[src: src + q - p].copy()
        q = p + len(y)
        m = round(blend * SR)
        if j:
            y[:m] *= np.sin(np.linspace(0, np.pi / 2, m, dtype="f"))[:, None]
        if j < len(plan) - 1:
            y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m, dtype="f"))[:, None]
        out[p:q] += y
    return out
