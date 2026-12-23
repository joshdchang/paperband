"""How loud each part of a kick's and a snare's spectrum is on records, beside our own strokes -> soundings/instruments/drummer.json. Only numbers leave the records.

    python -m banks.tools.drummer_fit kick=<drums.wav>,<drums.wav>.. snare=<drums.wav>,..       stems split from the records"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

EDGES = np.geomspace(35, 16000, 28)
HZ = np.sqrt(EDGES[:-1] * EDGES[1:])
B = dict(low=(35, 110), body=(150, 420), crack=(2000, 5000))


def strokes(x, sr):
    """Seconds of (kicks, snares) in a drum stem: a kick has the low and little crack, a snare has crack and body together."""
    hop = round(.003 * sr)
    level = {k: 20 * np.log10(np.sqrt((sosfiltfilt(butter(3, b, "band", fs=sr, output="sos"), x)[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-7) for k, b in B.items()}
    ref = {k: np.percentile(e, 99.5) for k, e in level.items()}
    sharp = np.convolve(level["body"] + level["crack"] + level["low"], np.ones(3) / 3, "same")
    rise = np.r_[np.zeros(10), sharp[10:] - sharp[:-10]]
    kick, snare, last = [], [], -9
    for i in range(12, len(rise) - 25):
        t = i * hop / sr - .018
        if rise[i] > 25 and rise[i] == rise[i - 12: i + 13].max() and t - last > .06 and t > 0:
            last, top = t, {k: e[i - 6: i + 16].max() - ref[k] for k, e in level.items()}
            if top["low"] > -9 and top["crack"] < -8:
                kick.append(t)
            elif top["crack"] > -9 and top["body"] > -10:
                snare.append(t)
    return kick, snare


def spectrum(x, sr, times):
    w = round(.12 * sr)
    fade, f, rows = np.hanning(2 * w)[w:], np.fft.rfftfreq(16384, 1 / sr), []
    for t in times:
        a = round(t * sr)
        if a + w < len(x):
            p = np.abs(np.fft.rfft(x[a: a + w] * fade, 16384)) ** 2
            q = np.array([p[(f >= lo) & (f < hi)].sum() for lo, hi in zip(EDGES[:-1], EDGES[1:])])
            rows.append(10 * np.log10(q / q.sum() + 1e-7))
    return np.median(rows, 0)


def main(argv):
    from soundings.instruments import drummer
    drummer.shape.cache_clear()
    flat = {k: dict(hz=HZ.tolist(), db=[0.] * len(HZ)) for k in ("kick", "snare")}
    drummer.table = lambda: flat
    out = {}
    for which, names in (a.split("=") for a in argv):
        got = []
        for name in names.split(","):
            y, sr = sf.read(name, dtype="float32", always_2d=True)
            t = strokes(y.mean(1), sr)[which == "snare"]
            got.append(spectrum(y.mean(1), sr, t))
            print(which, len(t), "strokes", " ".join(f"{v:.0f}" for v in got[-1]))
        rng = np.random.default_rng(1)
        ours = drummer.play([(.2 + .6 * i, which, float(rng.uniform(.6, .9))) for i in range(40)], 25, 1)[which].mean(1)
        mine = spectrum(ours, 48000, [.195 + .6 * i for i in range(40)])
        want = np.mean(got, 0)
        gap = want - mine
        if which == "snare":  # a kick is often under it on a record
            gap[EDGES[1:] < 130] = np.interp(0, [0], [gap[EDGES[1:] >= 130][0]]) * .5
        top = np.searchsorted(HZ, 3000 if which == "kick" else 7000)  # above that a hat or a cymbal is on top of nearly every stroke
        gap[top:] = np.interp(np.arange(top, len(gap)), [top, len(gap)], [gap[top - 1], 0])
        gap = np.convolve(np.pad(gap, 1, "edge"), (.25, .5, .25), "valid")
        gap = np.clip(gap - np.average(gap, weights=10 ** (want / 10)), -16, 12)
        print(which, "ours", " ".join(f"{v:.0f}" for v in mine), "\n  change", " ".join(f"{v:+.0f}" for v in gap))
        out[which] = dict(hz=[round(float(v)) for v in HZ], db=[round(float(v), 1) for v in gap], records=len(got))
    (Path(__file__).parents[2] / "soundings/instruments/drummer.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
