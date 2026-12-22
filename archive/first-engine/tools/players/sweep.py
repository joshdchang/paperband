"""Time the strings of a sweep from the microphone, apart from the annotation.

    python -m tools.players.sweep

The annotation says a string sounded early or late inside a sweep. This asks
the recording the same question, through partials no other string shares. Only
what both agree on belongs to the hand. fit.py uses the answer as REAL.
"""

import numpy as np
import soundfile as sf
from .guitarset import DATA, load
from .listen import hz

WIDE = 0.0045  # seconds, the standard deviation of the listening window


def rise(y, sr, n, freq, taken):
    """When this string speaks, in ms from its annotated onset."""
    start = round(n.onset * sr)
    half = round(0.012 * sr)
    lags = np.arange(-round(0.03 * sr), round(0.035 * sr), 22)
    if start + lags[0] < half or start + lags[-1] + half + 22 > len(y):
        return None
    u = np.arange(-half, half) / sr
    window = np.exp(-0.5 * (u / WIDE) ** 2)
    seg = np.lib.stride_tricks.sliding_window_view(y[start + lags[0] - half : start + lags[-1] + half + 22], len(u))[::22][: len(lags)] * window
    found = []
    for f in freq * np.arange(1, 24):
        if not 300 < f < 5000 or np.abs(taken - f).min() <= 70:
            continue
        e = np.abs(seg @ np.exp(-2j * np.pi * f * u))
        top = int(np.argmax(e))
        low = e[: top + 1].min()
        if top < 6 or e[top] < 5 * low:
            continue
        under = np.flatnonzero(e[: top + 1] < 0.5 * (e[top] + low))
        found.append(lags[under[-1]] / sr * 1e3)
    return np.median(found) if found else None


def main():
    seen, slopes = [], []
    for t in load():
        sweeps = [s for s in t.strokes if len(s.notes) >= 4 and s.down is not None]
        if t.per != 4 or not sweeps:
            continue
        y, sr = sf.read(DATA / "mic" / (t.name + "_mic.wav"), dtype="float32")
        on = np.array([n.onset for n in t.notes])
        off = on + [n.duration for n in t.notes]
        freq = hz(np.array([n.pitch for n in t.notes]))
        string = np.array([n.string for n in t.notes])
        for s in sweeps:
            got = []
            for n in s.notes:
                i = next(i for i, m in enumerate(t.notes) if m is n)
                others = (on < n.onset + 0.08) & (off > n.onset - 0.05) & (string != n.string)
                r = rise(y, sr, n, freq[i], np.outer(freq[others], np.arange(1, 60)).ravel())
                if r is not None:
                    got.append((n.string, n.onset * 1e3, n.onset * 1e3 + r))
            if len(got) < 4:
                continue
            k, a, b = np.array(got).T
            la, lb = np.polyfit(k, a, 1), np.polyfit(k, b, 1)
            fair = np.sqrt(len(k) / (len(k) - 2))
            seen += list(zip(k, (a - np.polyval(la, k)) * fair, (b - np.polyval(lb, k)) * fair))
            slopes.append((la[0], lb[0]))
    k, a, b = np.array(seen).T
    for i in np.unique(k):
        a[k == i] -= a[k == i].mean()
        b[k == i] -= b[k == i].mean()
    slopes = np.array(slopes)
    print(len(slopes), "sweeps,", len(a), "strings")
    print("ms per string: annotated %.1f, heard %.1f, same direction %.2f" % (*np.median(np.abs(slopes), 0), np.mean(np.prod(np.sign(slopes), 1) > 0)))
    print("unevenness, ms^2: annotated %.1f, shared with the recording %.1f, share %.2f" % (a.var(), np.mean(a * b), np.mean(a * b) / a.var()))


if __name__ == "__main__":
    main()
