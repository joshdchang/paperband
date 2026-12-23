"""Whole phrases one player really played, and where every note in them is. Goes to banks/phrases: the takes, and notes.npz.

    python -m banks.tools.phrases violin FOLDER    NN_deadpan_1.wav, NN_normal_1.wav and NN_exaggerated_1.wav of "Expressive Solo Violin" (https://doi.org/10.5281/zenodo.5765676, CC BY 4.0). Piece 07 is left out for good:
                                                   it is the real player ours is held against
    python -m banks.tools.phrases cello FOLDER     the two .wav of "Vibrotactile cello performance dataset" (https://doi.org/10.5281/zenodo.7802367, CC BY 4.0), as j1.wav and j2.wav. j2 from 95 s is left out for the same reason"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr
from numba import njit
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import butter, sosfilt

from paperband import BANKS, SR

from .bowed import partials, solve

H = .005
KNOWN = dict(violin=dict(files="*_1.wav", out="07", hz=(180, 1500), until={}), cello=dict(files="j?.wav", out="-", hz=(60, 900), until={"j2": 95}))


EAR = 16000


def load(p, until):
    sr = sf.info(p).samplerate
    x, _ = sf.read(p, frames=int(until * sr), always_2d=True)
    return soxr.resample(x.mean(1), sr, EAR).astype("f4")


@njit(cache=True)
def yin(x, lo, hi, w, hop):
    n = (len(x) - w - hi) // hop
    f, q, d = np.zeros(n), np.ones(n), np.zeros(hi + 2)
    for i in range(n):
        o, s, best = i * hop, 0., 0
        for t in range(1, hi + 2):
            v = 0.
            for j in range(0, w, 2):
                e = x[o + j] - x[o + j + t]
                v += e * e
            s += v
            d[t] = v * t / s if s > 0 else 1.
        for t in range(lo, hi):
            if d[t] < .15 and d[t] <= d[t + 1]:
                best = t
                break
        if best == 0:
            best = lo + int(np.argmin(d[lo: hi]))
        q[i] = d[best]
        a, b, c = d[best - 1], d[best], d[best + 1]
        den = a - 2 * b + c
        f[i] = best + (.5 * (a - c) / den if den != 0 else 0)
    return f, q


def track(x, lo, hi):
    """Pitch in keys, how unsure of it (0 is sure), and dB, every 5 ms."""
    f, q = yin(x.astype("f8"), int(EAR / hi), int(EAR / lo), int(EAR / lo * 1.5), 80)
    e = np.array([np.mean(x[i * 80: i * 80 + 320] ** 2) for i in range(len(f))])
    return 69 + 12 * np.log2(EAR / np.maximum(f, 1) / 440), q, 10 * np.log10(e + 1e-10)


def notes(m, q, e, least=.09):
    ok, s = (q < .25) & (e > np.percentile(e, 95) - 35), median_filter(m, 41)  # through the vibrato
    out, i, n = [], 0, len(m)
    while i < n:
        if not ok[i]:
            i += 1
            continue
        j, heard = i, [s[i]]
        while j + 1 < n and ok[j + 1] and abs(s[j + 1] - np.median(heard[-60:])) < .6:
            j += 1
            heard.append(s[j])
        if (j - i) * H >= least:
            out.append((i, j, float(np.median(m[i: j + 1]))))
        i = j + 1
    return out


def one(path, lo, hi, until):
    x = load(path, until)
    m, q, e = track(x, lo, hi)
    es, found = gaussian_filter1d(e, 1.5), []
    for a, b, k in notes(m, q, e):
        if found and a - found[-1][1] < 8 and abs(k - found[-1][2]) < .45 and es[found[-1][1] - 4: a + 5].min() > min(es[max(0, a - 30): a].max(), es[a: a + 30].max()) - 5:
            found[-1] = (found[-1][0], b, (found[-1][2] + k) / 2)  # broken by a wobble, one note
        else:
            found.append((a, b, k))
    split = []
    for a, b, k in found:  # the same note bowed again: a hole in the middle
        cuts = [a] + [i for i in range(a + 16, b - 16) if es[i] == es[i - 12: i + 13].min() and es[i] < min(es[max(a, i - 40): i].max(), es[i: min(b, i + 40)].max()) - 6] + [b]
        split += [(p + (p != a), z, float(np.median(m[p: z]))) for p, z in zip(cuts, cuts[1:]) if z - p >= 14]
    top = np.percentile(e, 95)
    split = [n for n in split if es[n[0]: n[1]].max() > top - 26]
    good = q < .35
    clean = np.interp(np.arange(len(m)), np.flatnonzero(good), m[good])
    off = float(np.median([k - round(k) for *_, k in split]))
    high = sosfilt(butter(4, 3500, "high", fs=SR, output="sos"), soxr.resample(*sf.read(path, always_2d=True, dtype="float32"), SR)[:, 0])
    size = round(SR * H)
    high = 10 * np.log10(np.mean(high[: len(high) // size * size].reshape(-1, size) ** 2, 1) + 1e-9)
    knock = high - median_filter(high, 61)  # a finger, a peg, the bow's wood: something struck
    rows = []
    for i, (a, b, k) in enumerate(split):
        before, after = split[i - 1] if i else None, split[i + 1] if i + 1 < len(split) else None
        first, last = before is None or a - before[1] > 30, after is None or after[0] - b > 30
        if first:
            start = a
            while start > 0 and a - start < 11 and es[start - 1] > es[a: a + 20].max() - 26 and (before is None or start > before[1] + 4):
                start -= 1
        else:
            start = before[1] + int(np.argmax(np.abs(clean[before[1]: a + 1] - before[2]) > np.abs(clean[before[1]: a + 1] - k)))
        stop = b
        while last and stop < len(es) - 1 and stop - b < 45 and es[stop] > es[a: b].max() - 32 and (after is None or stop < after[0] - 6):
            stop += 1
        hole = min(es[max(0, start - 12): start].max(initial=-90), es[a: a + 20].max()) - es[max(0, start - 8): a + 6].min()
        rows.append((start * H, stop * H, k - off, first, last, hole, np.percentile(es[a: b], 75) - top, knock[max(0, start - 6): stop].max()))
    for i in range(len(rows) - 1):
        if not rows[i][4]:
            rows[i] = (rows[i][0], rows[i + 1][0], *rows[i][2:])
    return Path(path).stem, np.array(rows), np.stack([clean - off, es - top]).astype("f4")


def main(name, folder):
    how, out = KNOWN[name], BANKS / "phrases" / name
    out.mkdir(parents=True, exist_ok=True)
    paths = [str(p) for p in sorted(Path(folder).glob(how["files"])) if not p.name.startswith(how["out"])]
    with ProcessPoolExecutor(5) as ex:
        found = list(ex.map(one, paths, *zip(*[(*how["hz"], how["until"].get(Path(p).stem, 200)) for p in paths])))
    kept, spectra = {}, []
    for path, (stem, rows, curves) in zip(paths, found):
        x, sr = sf.read(path, always_2d=True)
        x = x[: int(how["until"].get(stem, 200) * sr), 0]  # one microphone: two of them a hand apart are a hollow one
        sf.write(out / f"{stem}.flac", soxr.resample(x, sr, SR), SR, subtype="PCM_16")
        kept[f"{stem}.notes"], kept[f"{stem}.curves"] = rows.astype("f4"), curves
        spectra += [(f0, *partials(x[int(a * sr): int(b * sr)], sr, f0)) for a, b, k, *_ in rows if b - a > .7 for f0 in [440 * 2 ** ((k - 69) / 12)]]
    hz, box, left = solve(spectra)
    np.savez_compressed(out / "notes.npz", hz=hz.astype("f4"), box=box.astype("f4"), **kept)
    print(sum(len(r) for _, r, _ in found), "notes in", len(found), "takes; the box from", len(spectra), "of them, left over", round(left, 2), "dB")


if __name__ == "__main__":
    main(*sys.argv[1:])
