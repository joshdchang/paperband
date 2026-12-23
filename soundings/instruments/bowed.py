"""A cello and a violin, made of single recorded bows: note by note (bows), or one close cello singing long lines, its hand sliding on the string (cello)."""
from functools import lru_cache, partial

import numpy as np
import soundfile as sf
import soxr

from .. import BANKS, SR, ledger
from ..sound import band, put, render_voice, silence, trim
from . import instrument, onebow  # noqa: F401  onebow: the single players, and how a cello sings
from .playing import FULL, RANGE

HAVE = dict(vc=(43, 47, 50, 53, 57, 60, 64, 67), vn=(62, 66, 69, 72, 76, 79))


@lru_cache(None)
def bow_take(note, name="vc"):
    return sf.read(BANKS / "bows" / f"{name}{note}.flac", dtype="float32")


def bows(notes, n, name="vc", low=75, high=4800, lift=1.0, grow=None):
    """Each note from the nearest recording: [(seconds, midi, seconds long, dB)]. lift: how much every note swells in its middle. grow: seconds it takes to arrive, for long notes that
    should not be noticed starting."""
    out = silence(n)
    for j, (at, p, long, g) in enumerate(notes):
        near = min(HAVE[name], key=lambda m: abs(p - m))
        raw, sr = bow_take(near, name)
        ledger.note(name, at, p, long)
        long += .16
        i = round((.16 + .05 * (j % 4)) * sr)
        y = soxr.resample(raw[i: i + int(sr * (long * 1.3 + .1))], sr * 2 ** ((p - near) / 12), SR)[: round(long * SR)]
        long = len(y) / SR
        y = trim(band(y, low, high), min(grow if grow else .16, .6 * long if grow else .3 * long), min(.35, .4 * long))
        swell = (1 + .35 * np.sin(np.pi * np.linspace(0, 1, len(y))) * lift).astype("f")
        y = y * (swell[:, None] if y.ndim == 2 else swell)
        put(out, y, at - .07, g - 20 * np.log10(y.std() + 1e-9), .1 * np.sin(j))
    return out


def play(name, notes, seconds, seed=0, lift=1.0, grow=None):
    """One bow for each note. lift: how much a note swells in its middle. grow: seconds a note takes to arrive."""
    return bows([(at, key, long, FULL + RANGE * np.log10(max(.05, hard))) for at, key, long, hard in notes], round(seconds * SR), name, 75 if name == "vc" else 180, 4800 if name == "vc" else 9000, lift, grow)


instrument("cello", 36, 74)(partial(play, "vc"))
instrument("violin", 55, 91)(partial(play, "vn"))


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
