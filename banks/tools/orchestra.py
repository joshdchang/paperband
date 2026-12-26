"""Cut the orchestra: find where every fetched note begins, what pitch it is and how loud, take the silence off, and write banks/orchestra. Run orchestra_fetch.py first.

nice python banks/tools/orchestra.py [names]    only some of them again
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

RAW, OUT = Path.home() / ".cache/soundings-fetch/raw/orchestra", Path(__file__).parents[1] / "orchestra"  # with the grand piano in a folder of its own inside it, because piano.py wants a bank that is only a piano
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
WRITTEN = dict(grand=0, harp=0, violin=0)  # these call middle C C4; everybody else in the two libraries calls it C3
KEEP = dict(grand=14., harp=8., cymbal=11., bass_drum=5., timpani=5.)
HIT = ("bass_drum", "cymbal")
POLISH = ("violins", "violins_tremble", "violas", "cellos", "basses", "violin", "flute", "flute_plain", "violins_short", "violas_short", "cellos_short")  # notes whose rosin and breath are turned down between the overtones


def polish(x, sr, f0, much=9., n=None):
    """The same note with `much` dB less of whatever lies between its overtones. Where the overtones stand so close that a vibrato fills the gaps, nothing changes."""
    n = n or (8192 if f0 < 150 else 4096)
    f, _, z = signal.stft(x.T, sr, nperseg=n, noverlap=n * 3 // 4)
    k = np.maximum(1, np.round(f / f0))
    wide = np.maximum(2.5 * sr / n, k * f0 * (2 ** (42 / 1200) - 1))
    off = np.clip((np.abs(f - k * f0) - wide) / (1.5 * sr / n), 0, 1)
    off[f < .5 * f0] = 1
    _, y = signal.istft(z * 10 ** (-much * off / 20)[None, :, None], sr, nperseg=n, noverlap=n * 3 // 4)
    return y.T[: len(x)].astype("f")


def named(what, f):
    m = re.search(r"_([A-G])(#?)(\d)_", f.name)
    return STEP[m[1]] + bool(m[2]) + 12 * int(m[3]) + 12 + WRITTEN.get(what, 12)


def clear(spec, res, f0):
    """How much of the sound a note at f0 would explain, in dB, and where its overtones say it is."""
    got, votes = 0., []
    for k in range(1, 13):
        lo, hi = int(f0 * k * 2 ** (-70 / 1200) / res), int(f0 * k * 2 ** (70 / 1200) / res) + 2
        if hi >= len(spec):
            break
        i = lo + int(np.argmax(spec[lo:hi]))
        got += spec[i] ** 2
        if 0 < i < len(spec) - 1:
            a, b, c = np.log(spec[i - 1:i + 2] + 1e-12)
            d = .5 * (a - c) / (a - 2 * b + c + 1e-12)
            votes.append((spec[i], 1200 * np.log2((i + np.clip(d, -.5, .5)) * res / (f0 * k))))
    w = np.array([v[0] for v in votes])
    c = np.array([v[1] for v in votes])
    order = np.argsort(c)
    return got, float(c[order][np.searchsorted(np.cumsum(w[order]), w.sum() / 2)])


def one(job):
    what, f, name = job
    x, sr = sf.read(f, dtype="float32", always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    x = signal.sosfiltfilt(signal.butter(2, 25, "high", fs=sr, output="sos"), x, axis=0)
    m = np.sqrt((x ** 2).mean(1))
    hop = int(.004 * sr)
    e = np.sqrt(np.convolve(m[: len(m) // hop * hop].reshape(-1, hop).__pow__(2).mean(1), np.ones(3) / 3, "same"))
    short = what.endswith(("short", "pluck")) or what in ("grand", "harp", "timpani", *HIT)
    top = e.max() if short else np.percentile(e, 80)
    floor = np.percentile(e, 4)
    on = int(np.argmax(e > max(top * (.05 if short else .1), floor * 2.5))) * hop
    on = max(0, on - (0 if not short else hop))
    a = max(0, on - int(.03 * sr))
    y = x[a: a + int(KEEP.get(what, 12.) * sr) + on - a]
    gone = np.flatnonzero(np.convolve((y ** 2).mean(1), np.ones(hop) / hop, "same") > (top * 10 ** (-55 / 20)) ** 2)
    y = y[: gone[-1] + 1].copy() if len(gone) else y.copy()
    end = min(len(y) // 4, int(.05 * sr))
    y[-end:] *= (np.cos(np.linspace(0, np.pi / 2, end)) ** 2)[:, None]
    row = dict(what=what, file=name, sr=sr, onset=on - a, layer=0, source=f.name)
    v = re.search(r"v[l]?(\d)", f.name)
    row["layer"] = int(v[1]) if v else dict(p=1, mf=2, f=3).get((re.search(r"_(p|mf|mp|f|ff|pp|fff)\d?\.wav$", f.name) or [0, "mf"])[1], 2)
    if what not in HIT:
        z = y[on - a:].mean(1)
        z = z[int(.02 * sr if short else .4 * sr):][: int((.5 if short else 2.5) * sr)]
        n = 1 << 19
        spec = np.abs(np.fft.rfft(z * np.hanning(len(z)), n))
        spec /= np.sqrt((spec ** 2).sum()) + 1e-9
        if what == "timpani":
            lo, hi = int(60 * n / sr), int(260 * n / sr)
            k = lo + int(np.argmax(spec[lo:hi]))
            row["midi"], row["cents"] = 0, 0.
            midi = 69 + 12 * np.log2(k * sr / n / 440)
            row["midi"], row["cents"] = round(midi), round(100 * (midi - round(midi)), 1)
        else:
            say = named(what, f)
            best = {d: clear(spec, sr / n, 440 * 2 ** ((say + d - 69) / 12)) for d in (-12, 0, 12)}
            row["midi"], row["cents"], row["sure"] = say, round(best[0][1], 1), [round(best[d][0], 3) for d in (-12, 0, 12)]
        if what in POLISH:
            y = polish(y, sr, 440 * 2 ** ((row["midi"] + row["cents"] / 100 - 69) / 12), n=2048 if short and row["midi"] > 50 else 4096 if short else None)
    body = y[on - a:][: int(.4 * sr)] if short else y[on - a + int(.3 * sr):][: int(2.5 * sr)]
    row["level"] = round(float(10 * np.log10((body ** 2).mean() + 1e-12)), 2)
    row["long"] = round((len(y) - row["onset"]) / sr, 2)
    peak = np.abs(y).max()
    gain = min(1., .95 / peak)
    row["level"] = round(row["level"] + 20 * np.log10(gain), 2)
    if what == "clarinet" and row["midi"] > 86:  # not the note it says
        return None
    sf.write(OUT / name, y * gain, sr, subtype="PCM_16" if what not in ("grand",) else "PCM_24")
    return row


if __name__ == "__main__":
    (OUT / "grand").mkdir(parents=True, exist_ok=True)
    jobs = []
    old = [r for r in json.loads((OUT / "index.json").read_text()) if r["what"] not in sys.argv[1:]] if sys.argv[1:] else []
    for folder in sorted(f for f in RAW.iterdir() if not sys.argv[1:] or f.name in sys.argv[1:]):
        for i, f in enumerate(sorted(folder.glob("*.wav"))):
            jobs.append((folder.name, f, ("grand/" if folder.name == "grand" else "") + f"{folder.name}_{i:03d}.flac"))
    with ProcessPoolExecutor(6) as pool:
        rows = sorted(old + [r for r in pool.map(one, jobs, chunksize=8) if r], key=lambda r: r["file"])
    (OUT / "index.json").write_text(json.dumps(rows, indent=0) + "\n")
    (OUT / "grand/index.json").write_text(json.dumps([r | dict(file=r["file"].split("/")[1]) for r in rows if r["what"] == "grand"], indent=0) + "\n")
    for w in sorted({r["what"] for r in rows}):
        mine = [r for r in rows if r["what"] == w]
        if "midi" in mine[0]:
            c = np.array([r["cents"] for r in mine])
            odd = [(r["source"], r["sure"]) for r in mine if "sure" in r and r["sure"][1] < .8 * max(r["sure"])]
            print(f"{w:18s}{len(mine):4d}  {min(r['midi'] for r in mine)}-{max(r['midi'] for r in mine)}  cents {c.min():.0f} {np.median(c):.0f} {c.max():.0f}  long {np.median([r['long'] for r in mine]):.1f}  odd {odd[:4]}")
