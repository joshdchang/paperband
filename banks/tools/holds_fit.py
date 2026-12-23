"""How real held notes move -> soundings/instruments/holds.npz: not a rule for wobble, but the movement itself of notes that people held, partial by partial, for soundings/instruments/hold.py to lend to ours.

    python -m banks.tools.holds_fit                      the movement inside a note, from the banks
    python -m banks.tools.holds_fit phrases FOLDER       the course of whole notes in played music, from FOLDER/harp, FOLDER/sax and FOLDER/mix

From the CC0 banks horns, strings, harmonica, harmonium and flute (banks/README.md). Every steady stretch of three seconds or more, fifty times a second:
    loud   dB of the whole note round its own slow average
    cents  pitch round its own average
    parts  dB of partials 1 to 16, each round its own average and with `loud` taken out
Also how a note begins (ms until each partial is within 6 dB of where it settles) and how much brighter louder is. No sound is stored, only these curves.
The phrases are 104 CC0 clips of FSD50K (listed in banks/README.md): every note of .6 s and more that is one pitch, its loudness at 25 places from its start to its end."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from soundings import SR
from soundings.recordings import index, read

RATE, PARTS = 50, 16
FAMILY = dict(horns=lambda r: r["part"], strings=lambda r: r["part"], harmonica=lambda r: f"harmonica_{r['part']}", harmonium=lambda r: "harmonium", flute=lambda r: "flute")
smooth = lambda x, seconds: np.apply_along_axis(lambda c: np.convolve(np.pad(c, len(w := np.hanning(2 * int(seconds * RATE / 2) + 3)[1:-1]) // 2, "edge"), w / w.sum(), "valid"), 0, x)


def track(y, f0):
    """(cents, dB of each partial) fifty times a second, by turning each partial down to nothing and seeing what is left. y mono at SR."""
    step, wide, on = SR // RATE, int(SR * max(.05, 4 / f0)), SR // 200
    grid = np.arange(wide, len(y) - wide, step)
    at = grid[:, None] + np.arange(wide)[None] - wide // 2
    win = np.hanning(wide).astype("f")
    win /= win.sum()

    here, after = y[at] * win, y[at + on] * win
    phase = 2 * np.pi * f0 * np.arange(len(y)) / SR
    for _ in range(2):  # the pitch from the first partials, then again along it, so that high ones stay inside the window
        slope, weight = np.zeros(len(grid)), np.full(len(grid), 1e-12)
        a, b = (np.exp(-1j * phase[at + s]).astype("complex64") for s in (0, on))
        p, q = here.astype("complex64"), after.astype("complex64")
        for k in range(1, 5):
            p, q = p * a, q * b
            if k * f0 < 5000:
                u, v = p.sum(1), q.sum(1)
                w = np.abs(u * v)
                slope += w * np.angle(v * np.conj(u)) / k / on
                weight += w
        phase = phase + np.cumsum(np.interp(np.arange(len(y)), grid, slope / weight))
    f = np.gradient(phase)[grid] * SR / 2 / np.pi
    a, p, amps = np.exp(-1j * phase[at]).astype("complex64"), here.astype("complex64"), np.zeros((len(grid), PARTS))
    for k in range(1, PARTS + 1):
        p *= a
        if k * f0 < 15000:
            amps[:, k - 1] = np.abs(p.sum(1))
    return 1200 * np.log2(np.maximum(f, 1) / f0), 20 * np.log10(amps + 1e-7)


def one(job):
    folder, row = job
    try:
        y, lead = read(folder, row, 1.0, 14, .03)
        y = y.mean(1)
        y = np.pad(y, (SR // 10, 0))
        f0 = 440 * 2 ** ((row["midi"] + row["cents"] / 100 - 69) / 12)
        cents, dB = track(y, f0)
    except Exception as why:
        print(row["file"], why, file=sys.stderr)
        return None
    power = 10 * np.log10((10 ** (dB / 10)).sum(1))
    body = np.median(power[RATE // 2:])
    on = np.nonzero(power > body - 7)[0]
    if len(on) < 3 * RATE:
        return None
    a, z = on[0] + int(.45 * RATE), on[-1] - int(.5 * RATE)
    if z - a < 2.2 * RATE:
        return None
    floor = np.percentile(dB, 2, axis=0)
    level = dB[a:z].mean(0)
    alive = (level > level.max() - 48)
    start = [int(np.argmax(dB[:, k] > level[k] - 6)) * 1000 / RATE - (lead + .1) * 1000 + 1000 * max(.05, 4 / f0) if alive[k] else np.nan for k in range(PARTS)]
    loud = power[a:z]
    slow = smooth(loud[:, None], 3.0)[:, 0]
    parts = dB[a:z] - loud[:, None]
    parts = np.where(alive, parts - smooth(parts, 3.0), 0)
    return dict(family=FAMILY[folder](row), midi=row["midi"], layer=row["layer"], loud=loud - slow, swell=slow - slow.mean(), cents=cents[a:z] - np.median(cents[a:z]), parts=np.clip(parts, -15, 15), alive=alive, level=level, start=start, floor=floor)


def pitched(x, rate=24000, hop=240, w=1024):
    """(Hz, how unsure 0-1) every 10 ms: YIN."""
    n = (len(x) - 3 * w) // hop
    hz, unsure = np.zeros(n), np.ones(n)
    for a in range(0, n, 400):
        fr = x[np.arange(a, min(n, a + 400))[:, None] * hop + np.arange(3 * w)[None]]
        r = np.fft.irfft(np.fft.rfft(fr, 8192) * np.conj(np.fft.rfft(fr[:, :w], 8192)), 8192)[:, : 400]
        c = np.cumsum(np.pad(fr**2, ((0, 0), (1, 0))), 1)
        e = c[:, w: w + 400] - c[:, :400]
        d = e[:, :1] + e - 2 * r
        d = d * np.arange(400) / np.maximum(np.cumsum(d, 1), 1e-9)
        d[:, :12] = 9
        for i, row in enumerate(d):
            low = np.nonzero(row < .18)[0]
            k = int(low[0]) if len(low) else int(np.argmin(row))
            while k + 1 < 399 and row[k + 1] < row[k]:
                k += 1
            p, q, s = row[max(0, k - 1)], row[k], row[min(399, k + 1)]
            hz[a + i], unsure[a + i] = rate / (k + .5 * (p - s) / (p - 2 * q + s + 1e-12)), q
    return hz, unsure


def notes_in(path, rate=24000, hop=240, w=1024):
    x, sr = sf.read(path, always_2d=True)
    x = x.mean(1)[: sr * 12]
    g = np.gcd(sr, rate)
    x = np.pad(resample_poly(x, rate // g, sr // g), (w, 3 * w))
    if len(x) < rate:
        return []
    hz, unsure = pitched(x)
    m, n, out, i = 12 * np.log2(np.maximum(hz, 20)), len(hz), [], 0
    loud = 10 * np.log10((x[np.arange(n)[:, None] * hop + np.arange(w)[None] + w // 2] ** 2).mean(1) + 1e-10)
    while i < n - 50:
        j = i
        if unsure[i] < .2 and loud[i] > loud.max() - 35:
            while j < n - 1 and unsure[j] < .35 and abs(m[j + 1] - np.median(m[max(i, j - 60): j + 1])) < .8 and loud[j] > loud[max(i, j - 300): j + 1].max() - 22:
                j += 1
        if j - i >= 60:
            soft = np.convolve(np.pad(loud[i: j], 5, "edge"), (h := np.hanning(13)[1:-1]) / h.sum(), "valid")
            curve = np.interp(np.linspace(0, j - i - 1, 25), np.arange(j - i), soft)
            out.append(((j - i) / 100, curve - curve.max()))
            i = j + 3
        i += 1
    return out


def phrases(folder):
    path = Path(__file__).resolve().parents[2] / "soundings/instruments/holds.npz"
    out = dict(np.load(path)) if path.exists() else {}
    for kind, some in dict(reed=["harp"], blown=["sax", "harp"], bowed=["mix"]).items():
        files = [f for d in some for f in sorted((Path(folder) / d).iterdir()) if f.suffix in (".wav", ".flac")]
        with ProcessPoolExecutor(2) as pool:
            got = [r for rows in pool.map(notes_in, files) for r in rows]
        out[kind + ".seconds"] = np.array([a for a, _ in got], "f")
        out[kind + ".curve"] = np.clip(np.round(np.array([c for _, c in got]) * 4), -127, 0).astype(np.int8)
        A = out[kind + ".curve"] / 4
        print(kind, len(got), "notes; loudest in the first tenth:", round(float((A.argmax(1) < 3).mean()), 2), "median dB:", np.median(A, 0)[::3])
    np.savez_compressed(path, **out)


def main():
    jobs = [(k, r) for k in FAMILY for r in index(k)]
    with ProcessPoolExecutor(2) as pool:
        got = [g for g in pool.map(one, jobs, chunksize=4) if g]
    out, about = {}, {}
    for fam in sorted({g["family"] for g in got}):
        some = [g for g in got if g["family"] == fam]
        q = lambda x: np.clip(np.round(x), -127, 127).astype(np.int8)
        out[fam + ".loud"] = q(np.concatenate([g["loud"] for g in some]) * 8)
        out[fam + ".cents"] = q(np.clip(np.concatenate([g["cents"] for g in some]), -60, 60) * 2)
        out[fam + ".parts"] = q(np.concatenate([g["parts"] for g in some]) * 8)
        out[fam + ".ends"] = np.cumsum([len(g["loud"]) for g in some])
        out[fam + ".midi"] = np.array([g["midi"] for g in some])
        P = np.concatenate([np.where(g["alive"], g["parts"], np.nan) for g in some])
        near = [np.corrcoef(g["parts"][:, k], g["parts"][:, k + 1])[0, 1] for g in some for k in range(8) if g["alive"][k] and g["alive"][k + 1]]
        fast = lambda x: x - smooth(x[:, None], .4)[:, 0]
        about[fam] = dict(notes=len(some), seconds=round(sum(len(g["loud"]) for g in some) / RATE), loud=round(float(np.mean([g["loud"].std() for g in some])), 2), loud_fast=round(float(np.mean([fast(g["loud"]).std() for g in some])), 2),
                          cents=round(float(np.mean([g["cents"].std() for g in some])), 1), parts=[round(float(v), 1) for v in np.nanstd(P, 0)], neighbours=round(float(np.nanmean(near)), 2),
                          start=[None if np.isnan(v) else round(float(v)) for v in np.nanmedian([g["start"] for g in some], 0)])
        print(fam, json.dumps(about[fam]), flush=True)
    path = Path(__file__).resolve().parents[2] / "soundings/instruments/holds.npz"
    old = {k: v for k, v in np.load(path).items() if k.endswith((".seconds", ".curve"))} if path.exists() else {}
    np.savez_compressed(path, **old, **out)
    print(path, path.stat().st_size // 1000, "kB")


if __name__ == "__main__":
    phrases(sys.argv[2]) if sys.argv[1:2] == ["phrases"] else main()
