"""Driven guitars, held back, standing behind everybody: two amplifiers a long way apart and one chord a bar. You notice when it stops."""
import json
from functools import lru_cache

import numpy as np
import soundfile as sf

from ... import BANKS, ledger
from ... import SR
from ...sound import band, bell, comp, fx, put, room, shelf, trim


@lru_cache(None)
def bank():
    rows = json.loads((BANKS / "edge" / "takes.json").read_text())
    return {(r["note"], int(k[-1])): (BANKS / "edge" / f"{k}.flac", r["cents"]) for k, r in rows.items() if "_mf_" in k}


def wall(score, play, who="wall"):
    """play(bar) -> [(beat, beats long, how hard 0-1)] or None. Fifths on the left, the notes that make the chord on the right."""
    notes_, out = bank(), np.zeros((score.N, 2), "f")
    for bar in range(score.total):
        hits = play(bar)
        if not hits:
            continue
        root, mid = score.chord(bar)
        root = root + 12 if root < 38 else root
        for side in (-1, 1):
            chord = [root, root + 7, root + 12] if side < 0 else [root + 12, *[m for m in mid if (m - root) % 12 in (3, 4, 7, 10, 11)][:2]]
            for q, d, f in hits:
                for j, n in enumerate(chord):
                    ledger.note(who, score.at(bar, q), n, d * score.U)
                    near = min({m for m, _ in notes_}, key=lambda m: abs(m - n))
                    path, off = notes_[(near, 1 + (bar + (side > 0)) % 2)]
                    x, _ = sf.read(path, dtype="float32")
                    k = np.arange(0, min(len(x) - 2, (d * score.U + .15) * SR * 2), 2 ** ((n - near - off / 100) / 12))
                    y = np.interp(k, np.arange(len(x)), x).astype("f")[: round((d * score.U + .1) * SR)]
                    put(out, trim(y / (y.std() + 1e-9), .004, .12), score.at(bar, q) + .004 * j, 20 * np.log10(f * (1, .7, .8)[j % 3]) - 32, .95 * side)
    out = np.tanh(out * 2.2) / 2.2
    return fx(band(out, 170, 5600), bell(420, -2), bell(1100, -2.5), shelf(3000, -2), comp(-30, 3, 15, 160))


def tired(y, side, top=3600, chest=1.5, air=3000, dry=.45, seconds=1.9, dark=3800):
    """An acoustic guitar left to ring through a tired amplifier, one player a side: no attack, all body. y: the guitar. side: 0 or 1."""
    y = fx(y, comp(-32, 5, 12, 260))
    x = np.tanh(y.mean(1, keepdims=True) * 30) * .16
    x = fx(np.repeat(band(x, 130, top), 2, 1), bell(420, chest), bell(1100, -2.5), shelf(air, -4))
    return dry * x + .8 * room(x, seconds, .9 + .1 * side, dark)
