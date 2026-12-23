"""Single long bows, cut, tuned and listed, and the box they were played on worked out from them.

    python -m banks.tools.bowed cello FOLDER     Samples/sus of github.com/sfzinstruments/karoryfer-bigcat.cello (CC0): banks/onebow/cello
    python -m banks.tools.bowed violin FOLDER    Iowa's Violin.arco.*.aiff ("may be downloaded and used for any projects, without restrictions"): banks/onebow/violin
    python -m banks.tools.bowed viola FOLDER

The box: a string under a bow gives overtones that fall 6 dB an octave, whatever note it plays; what every note has in common at one frequency is the wood and the air in it. All notes are solved together
(each with a level and a slope of its own), 24 points an octave. On the cello 3 dB is left over. It goes to soundings/instruments/boxes.npz."""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr
from scipy.signal import fftconvolve
from scipy.sparse import coo_matrix, vstack
from scipy.sparse.linalg import lsqr

from soundings import BANKS, ROOT, SR

STEPS = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
LAYER = dict(p=0, mp=1, mf=2, f=3, pp=0, ff=3)
BOXES = ROOT / "soundings/instruments/boxes.npz"


def pitch(x, sr, near, wide=1.27):
    """wide: how far from its label it may be; the labels of a chromatic scale cut into notes can be a few out."""
    f0 = 440 * 2 ** ((near - 69) / 12)
    size = max(int(sr / f0 * 8), 600)
    lags = np.arange(int(sr / f0 / wide), int(sr / f0 * wide) + 2)
    got = []
    for a in range(int(.4 * sr), len(x) - size - lags[-1] - 1, max(int(.03 * sr), (len(x) - sr) // 50)):
        s, W = x[a: a + size], np.lib.stride_tricks.sliding_window_view(x[a + lags[0]: a + lags[-1] + size], size)
        r = (W @ s) / (np.sqrt((W ** 2).sum(1)) * np.linalg.norm(s) + 1e-12)
        i = int(np.clip(np.argmax(r), 1, len(r) - 2))
        p, q, u = r[i - 1: i + 2]
        got.append(sr / (lags[i] + .5 * (p - u) / (p - 2 * q + u)))
    middle = float(np.median(got))
    return middle if wide < 1.1 else pitch(x, sr, 69 + 12 * np.log2(middle / 440), 1.03)


def partials(x, sr, f0, top=9000):
    a, size = x[int(.5 * sr): int(3.5 * sr)], 8192 if f0 > 150 else 16384
    a = np.pad(a, (0, max(0, size - len(a))))
    P = np.mean([np.abs(np.fft.rfft(a[i: i + size] * np.hanning(size))) ** 2 for i in range(0, len(a) - size + 1, size // 4)], 0)
    f, K = np.fft.rfftfreq(size, 1 / sr), np.arange(1, int(top / f0) + 1)
    return K, np.array([10 * np.log10(P[(np.abs(f - k * f0) < max(.015 * k * f0, 1.5 * sr / size)) & (np.abs(f - k * f0) < .45 * f0)].sum() + 1e-16) for k in K])


def solve(rows, step=24, lo=50, hi=12000, smooth=3.0):
    G, T = int(np.log2(hi / lo) * step) + 3, len(rows)
    grid = lo * 2 ** (np.arange(G) / step)
    I, J, V, b = [], [], [], []
    for t, (f0, K, L) in enumerate(rows):
        for k, l in zip(K, L):
            pos, w = np.log2(f0 * k / lo) * step, 1 if l > L.max() - 55 else .2
            i, u = int(pos), pos % 1
            I += [len(b)] * 4
            J += [i, i + 1, G + t, G + T + t]
            V += [w * (1 - u), w * u, w, w * np.log2(f0 * k / 700)]
            b.append(w * (l + 6.02 * np.log2(k)))
    A = coo_matrix((V, (I, J)), shape=(len(b), G + 2 * T))
    s = smooth * np.where(grid[1:-1] < 1.6 * min(r[0] for r in rows), 3, 1)
    n = np.arange(G - 2)
    S = coo_matrix((np.r_[s, -2 * s, s], (np.r_[n, n, n], np.r_[n, n + 1, n + 2])), shape=(G - 2, G + 2 * T))
    R = coo_matrix((np.tile([.02, 1.5], T), (np.arange(2 * T), np.stack([G + np.arange(T), G + T + np.arange(T)], 1).ravel())), shape=(2 * T, G + 2 * T))
    x = lsqr(vstack([A, S, R]).tocsr(), np.r_[b, np.zeros(G - 2 + 2 * T)], iter_lim=3000)[0]
    box, top = x[:G].copy(), (grid > 5000) & (grid < 6500)
    box[grid > 6500], box[grid < .95 * min(r[0] for r in rows)] = box[top].mean(), box[grid >= .95 * min(r[0] for r in rows)][0]
    return grid, box - box.max(), float(np.sqrt(np.mean((A @ x - np.array(b)) ** 2)))


def cello(folder):
    for p in sorted(Path(folder).glob("*.wav")):
        note, octave, how, way = re.match(r"([A-Z]b?)(\d)_(\w+)_(\w)", p.stem).groups()  # d and g: dol and gora, down and up
        x, sr = sf.read(p, always_2d=True)
        yield x.mean(1), sr, (int(octave) + 2) * 12 + STEPS[note], LAYER[how], way == "d", ""


def iowa(folder, name):
    for p in sorted(Path(folder).glob(f"{name}.arco.*.aiff")):
        bits = p.stem.split(".")
        how, on = next(b for b in bits if b in LAYER), next(b for b in bits if b.startswith("sul"))[3:]
        note, octave = re.match(r"([A-G]b?)(\d)", bits[-1]).groups()
        first, stop = (int(octave) + 1) * 12 + STEPS[note], {"C": 48, "G": 55, "D": 62, "A": 69, "E": 76}[on] + 12
        x, sr = sf.read(p, always_2d=True)
        x, hop = x.mean(1), sr // 100
        e = 10 * np.log10(np.convolve([np.mean(x[i: i + hop] ** 2) for i in range(0, len(x) - hop, hop)], np.ones(5) / 5, "same") + 1e-12)
        on_ = e > max(np.percentile(e, 5) + 9, e.max() - 42)
        k = 0
        for a, z in np.flatnonzero(np.diff(np.r_[0, on_, 0])).reshape(-1, 2):
            if z - a < 80:
                continue
            if first + k <= stop:
                yield x[max(0, a * hop - hop): z * hop], sr, first + k, LAYER[how], bool(k % 2), on
            k += 1


def scratch(name):
    """Into index.json, for every bow as it is heard: what lies between its overtones, dB under the whole, in its first .15 s and once it is going."""
    from soundings.instruments import onebow
    path, size = BANKS / "onebow" / name / "index.json", 1 << 17
    f, rows = np.fft.rfftfreq(size, 1 / SR), json.loads(path.read_text())

    def one(r):
        x, f0, got = onebow.string(name, r["file"])[: 2 * SR], 440 * 2 ** ((r["midi"] - 69) / 12), []
        x = fftconvolve(x, onebow.box(name))[: len(x)]
        for a, z, near in ((0, .15, 18), (.6, 1.6, 3)):
            s = x[int(a * SR): int(z * SR)]
            P = np.abs(np.fft.rfft(s * np.hanning(len(s)), size)) ** 2
            between = (np.abs(f - np.round(f / f0) * f0) > np.maximum(near, f * .012)) & (f > f0 * 1.4) & (f < 8000)
            got.append(round(float(10 * np.log10(P[between].sum() / P[(f > 60) & (f < 8000)].sum() + 1e-9)), 1))
        return r | dict(scratch=got)
    with ThreadPoolExecutor(3) as ex:
        rows = list(ex.map(one, rows))
    path.write_text(json.dumps(rows))


def main(name, folder):
    out, rows, found = BANKS / "onebow" / name, [], list(cello(folder) if name == "cello" else iowa(folder, name.title()))
    out.mkdir(parents=True, exist_ok=True)

    def one(q):
        turn, (x, sr, midi, layer, down, on) = q
        f0 = pitch(x, sr, midi)
        true = 69 + 12 * np.log2(f0 / 440)
        file = f"{turn:03d}_{on}{round(true)}_{layer}{'d' if down else 'u'}.flac"  # numbered: two of the scales may share a note
        sf.write(out / file, soxr.resample(x, sr, SR), SR, subtype="PCM_24")
        return dict(file=file, midi=round(float(true), 3), key=round(true), layer=layer, down=down, on=on, seconds=round(len(x) / sr, 2)), (f0, *partials(x, sr, f0))
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(one, enumerate(found)))
    good = [r for r in rows if r[0]["seconds"] > 1]
    print(name, len(good), "bows; left out", [(r[0]["file"], r[0]["midi"]) for r in rows if r not in good][:12])
    (out / "index.json").write_text(json.dumps([r[0] for r in good]))
    hz, box, left = solve([r[1] for r in good])
    was = dict(np.load(BOXES)) if BOXES.exists() else {}
    np.savez(BOXES, **{**was, "hz": hz.astype("f4"), name: box.astype("f4")})
    scratch(name)
    print("left over", round(left, 2), "dB. The box:", " ".join(f"{hz[i]:.0f}:{box[i]:.0f}" for i in range(0, len(hz), 5)))


if __name__ == "__main__":
    scratch(sys.argv[2]) if sys.argv[1] == "scratch" else main(*sys.argv[1:])
