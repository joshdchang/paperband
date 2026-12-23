"""One cello, close, singing long lines made of single recorded bows."""
from functools import lru_cache

import numpy as np
import soundfile as sf

from .. import BANKS, SR, ledger
from ..sound import band, put, render_voice, trim


@lru_cache(None)
def bow_take(n):
    return sf.read(BANKS / "bows" / f"vc{n}.flac", dtype="float32")


def cello(score, rows, who="cello"):
    """rows: [(section, bar, [(beat, midi)], beat it stops, dB)]. The slides are the player's hand moving on the string."""
    at, S = score.at, score.S
    out = np.zeros((score.N, 2), "f")
    for j, (sec, k, line, stop, v) in enumerate(rows):
        a, z = at(S(sec, k), line[0][0]) - .12, at(S(sec, k), stop) + .1
        n = round((z - a) * SR)
        for (q, p), end in zip(line, [*(b for b, _ in line[1:]), stop]):
            ledger.note(who, at(S(sec, k), q), p, (end - q) * score.U)
        t = np.arange(0, n + 96, 48) / SR
        mean = np.average([p for _, p in line])
        base = min((43, 47, 50, 53, 57, 60, 64, 67), key=lambda b: abs(mean - b))
        raw, sr = bow_take(base)
        pitch = np.full(len(t), float(line[0][1]))
        for (_, was), (b, p) in zip(line, line[1:]):
            q = at(S(sec, k), b) - a
            pitch += (p - was) * (.5 - .5 * np.cos(np.pi * np.clip((t - q + .07) / (.11 + .012 * abs(p - was)), 0, 1)))
        begin = round((.2 + .05 * (j % 6)) * sr)
        rate = 2 ** ((pitch - base) / 12) * sr / SR
        src = raw[begin:]
        need = int(rate.sum() * 48) + 4800
        while len(src) < need:  # turn the bow round
            f = round(.35 * sr)
            m = np.sin(np.linspace(0, np.pi / 2, f, dtype="f")) ** 2
            src = np.concatenate([src[:-f], src[-f:] * (1 - m) + raw[begin:begin + f] * m, raw[begin + f:]])
        swell = np.interp(t, [0, .3, (z - a) * .6, z - a], [.55, .9, 1, .7])
        y = render_voice(src, np.stack([rate, swell], 1).astype("f"), 48, n)
        y = trim(band(y[:, None], 105, 3600)[:, 0].astype("f"), min(.3, .25 * (z - a)), min(.4, .3 * (z - a)))
        put(out, y, a, v - 30 - 20 * np.log10(y.std() + 1e-9), -.28 + .08 * np.sin(j))
    return out
