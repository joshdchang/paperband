"""A humpback as an instrument, and a whole pod as a choir. Both recorded by NOAA and the US Navy off west Maui, 16 Feb 2019 (banks/water).

sing(...)   one long clear cry, taken apart and put back together along any line, gliding from note to note the way whales do
whoop(i)    the call that runs off the top, as recorded
pod(...)    eighty seconds of everybody singing at once, heard through the song's own chords: only what is near a chord note gets through"""
from functools import lru_cache

import numpy as np
from scipy.signal import butter, sosfiltfilt

from .. import SR, ledger
from ..sound import band, comp, fx, put
from .field import found

# A growl, however well tuned, was heard as a revving engine. This is one long clear cry out of the pod instead: (from, to, its own note)
CRY = ("whale-cry", 1.35, 5.55, 72.0)
HARM = 5


@lru_cache(None)
def cry():
    """The cry taken apart: how strong each of its first harmonics is, moment by moment. Everybody else in the water is left out."""
    src, a, z, near = CRY
    x = found(src, a, z - a).mean(1).astype("d")
    w, hop, pad = 4096, 240, 1 << 15
    F = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(x, w // 2), w)[::hop] * np.hanning(w), pad, axis=1))
    cand = np.arange(near - 1.8, near + 1.8, .02)
    hz = 440 * 2 ** ((cand - 69) / 12)
    S = sum(.7 ** (k - 1) * F[:, np.round(hz * k * pad / SR).astype(int)] for k in (1, 2, 3))
    m = cand[S.argmax(1)]
    k = np.hanning(41)
    m = np.convolve(np.pad(m, 20, "edge"), k / k.sum(), "valid")
    phase = 2 * np.pi * np.cumsum(440 * 2 ** ((np.interp(np.arange(len(x)), np.arange(len(m)) * hop, m) - 69) / 12)) / SR
    low = butter(2, 14, fs=SR, output="sos")
    parts = np.stack([sosfiltfilt(low, x * np.exp(-1j * n * phase).real) + 1j * sosfiltfilt(low, x * np.exp(-1j * n * phase).imag) for n in range(1, HARM + 1)])[:, ::48]
    return parts / np.abs(parts[0]).max(), m


def sing(score, lines, who="whale", scoop=4.0, drop=2.5, bright=1.0):
    """lines: [(first bar, [(beat, midi), ...], beats it lasts, dB, pan)]. It rises into a line, leans from note to note and lets go downwards."""
    parts, _ = cry()
    T = parts.shape[1]
    out = np.zeros((score.N, 2), "f")
    for bar, notes, last, gain, pan in lines:
        t0 = score.at(bar, notes[0][0])
        long = score.at(bar, last) - t0
        n = round((long + .5) * SR)
        u = np.arange(0, n + 48, 48) / SR
        m = np.full(len(u), float(notes[0][1]))
        for (b0, a), (b, c) in zip(notes, notes[1:]):
            room_ = score.at(bar, b) - score.at(bar, b0)
            at, wide = score.at(bar, b) - t0, min(.34, .20 + .02 * abs(c - a), .8 * room_ + .05)
            m += (c - a) * (.5 - .5 * np.cos(np.pi * np.clip((u - at + wide * .75) / wide, 0, 1)))
        m -= scoop * (1 - np.clip(u / .38, 0, 1)) ** 2.2
        m -= drop * np.clip((u - long + .15) / .6, 0, 1) ** 1.8
        m += .10 * np.sin(2 * np.pi * 3.3 * u + 1) * np.clip((u - .9) / 1.2, 0, 1)
        phase = 2 * np.pi * np.cumsum(np.interp(np.arange(n), np.arange(len(u)) * 48, 440 * 2 ** ((m - 69) / 12))) / SR
        # its own beginning and end at their own speed, and the middle walked through as slowly as the line needs
        head, tail = min(.6, long * .3), min(.7, long * .35)
        walk = np.interp(np.arange(0, n, 48) / SR, [0, head, max(head + .01, long + .3 - tail), long + .5], [0, head * 1000, T - tail * 1000, T - 1])
        env = np.sin(.5 * np.pi * np.clip(u / .30, 0, 1)) ** 1.4 * np.sin(.5 * np.pi * np.clip((long + .42 - u) / .55, 0, 1)) ** 1.3 * (1 + .25 * np.sin(np.pi * np.clip(u / long, 0, 1)))
        z = np.zeros(n)
        for k in range(HARM):
            c = np.interp(walk, np.arange(T), parts[k].real) + 1j * np.interp(walk, np.arange(T), parts[k].imag)
            c = np.interp(np.arange(n), np.arange(len(c)) * 48, c.real) + 1j * np.interp(np.arange(n), np.arange(len(c)) * 48, c.imag)
            z += bright ** k * (c * np.exp(1j * (k + 1) * phase)).real
        z = (z * np.interp(np.arange(n), np.arange(len(env)) * 48, env)).astype("f")
        put(out, z / (np.abs(z).max() + 1e-9), t0, gain - 20, pan)
        for (b, a), nx in zip(notes, [*notes[1:], (last, 0)]):
            ledger.note(who, score.at(bar, b), a, score.long(bar, b, nx[0] - b))
    return out


WHOOPS = [("whale-pod-a", .55, .75), ("whale-pod-a", 5.0, .65), ("whale-pod-a", 7.45, .60), ("whale-whoop", 0, .85)]


def whoop(i):
    """The one everybody knows: a call that runs off the top. As it was recorded."""
    src, a, long = WHOOPS[i % len(WHOOPS)]
    x = band(found(src, a, long), 170, 3800)
    x = x / (np.abs(x).max() + 1e-9)
    n = len(x)
    return (x * np.interp(np.arange(n), [0, .35 * n, .8 * n, n], [0, .8, 1, 0])[:, None]).astype("f")


def pod(score, play, seed=0, width=.42, floor=.05, who="pod"):
    """play(bar) -> strength 0-1. Two different minutes, left and right."""
    n, w, hop = score.N, 8192, 2048
    f = np.fft.rfftfreq(w, 1 / SR)
    note = 69 + 12 * np.log2(np.maximum(f, 20) / 440)
    masks = {}
    for name, (low, mid) in score.chords.items():
        want = {p % 12 for p in mid}
        d = np.min([np.abs((note - c + 6) % 12 - 6) for c in want], 0)
        masks[name] = np.where((f > 130) & (f < 3600), floor + np.exp(-(d / width) ** 2), 0) * (np.maximum(f, 130) / 400) ** .25
    win = np.hanning(w + 1)[:w]
    out = np.zeros((n + 2 * w, 2))
    frames = np.arange(0, n + w, hop)
    bars = [score.where(max(0, (i - w / 2) / SR)) for i in frames]
    gain = np.array([play(b) for b, _ in bars])
    for side, src in enumerate(("whale-pod-a", "whale-pod-b")):
        x = found(src).mean(1)
        x = np.concatenate([x, x[::-1]])
        for i, (b, _), g in zip(frames, bars, gain):
            if g <= 0:
                continue
            k = i % (len(x) - w)
            out[i: i + w, side] += np.fft.irfft(np.fft.rfft(x[k: k + w] * win) * masks[score.bars[b]]) * win * g
    y = out[w // 2: w // 2 + n].astype("f")
    return fx(y * (.05 / (y[np.abs(y).max(1) > 1e-5].std() + 1e-9)), comp(-30, 2, 40, 300)).astype("f")
