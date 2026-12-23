"""What people's breath does to a tube -> banks/tubes/<name>.npz, which soundings/instruments/tube.py plays: single notes of a trumpet, flutes, clarinets and saxophones, each taken apart into its overtones and
its air. An overtone is kept as it moved, loudness and phase, two hundred and fifty times a second against the first one, so everything a held note does within half a tone of each overtone (the grain of the lips, the
flutter of a reed) is still there when it is played on another pitch. What is left over is air, kept as how loud it was in each of twenty-four bands.

    python -m banks.tools.blown RAW [trumpet ..]        RAW holds iowa/ and vcsl/ as fetched (banks/README.md says from where)"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr
from scipy.signal import stft

SR, HOP, PARTS = 48000, 192, 48
BANDS = np.geomspace(90, 16000, 25)
NAME = {n: i for i, n in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())} | {"C#": 1, "D#": 3, "F#": 6, "G#": 8, "A#": 10}
LOUD = dict(pp=0, p=0, mf=1, ff=2, f=2)
midi_of = lambda s: 12 * (int(s[-1]) + 1) + NAME[s[:-1][0].upper() + s[1:-1]]


def load(p):
    x, sr = sf.read(p, dtype="float32", always_2d=True)
    x = x.mean(1)
    return soxr.resample(x, sr, SR, "VHQ") if sr != SR else x


def pieces(x, most):
    """A chromatic scale with rests between -> [(from, to)]."""
    e = 10 * np.log10(np.convolve(x ** 2, np.ones(2400) / 2400, "same")[::240] + 1e-12)
    floor = np.percentile(e, 5)
    on = e > max(floor + 10, np.percentile(e, 90) - 38)
    d = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    runs = [[a, b] for a, b in d.reshape(-1, 2)]
    joined = []
    for a, b in runs:
        if joined and a - joined[-1][1] < 30:
            joined[-1][1] = b
        else:
            joined.append([a, b])
    joined = [r for r in joined if r[1] - r[0] > 80]
    return [(max(0, a * 240 - 9600), min(len(x), b * 240 + 9600)) for a, b in joined]


def heard(x, cut, lo, hi):
    """{midi: (from, to)} when a scale didn't come apart into as many notes as it has: each piece by the pitch it makes, the longest of each."""
    out = {}
    for a, b in cut:
        c = a + int(np.argmax(np.convolve(x[a:b] ** 2, np.ones(9600), "same")))
        z = x[max(0, c - 6000): c + 6000]
        r = np.fft.irfft(np.abs(np.fft.rfft(z * np.hanning(len(z)), 1 << 15)) ** 2)
        low, high = (int(SR / (440 * 2 ** ((m - 69) / 12))) for m in (hi + 1.5, lo - 1.5))
        m = 69 + 12 * np.log2(SR / (low + np.argmax(r[low:high])) / 440)
        if abs(m - round(m)) < .45 and lo <= round(m) <= hi and b - a > out.get(round(m), (0, SR))[1] - out.get(round(m), (0, SR))[0]:
            out[round(m)] = (a, b)
    return out


def nearest_f0(x, midi):
    """The pitch close to where it should be, from the overtones that add up."""
    e = np.convolve(x ** 2, np.ones(4800), "same")
    c = int(np.argmax(e)); z = x[max(0, c - 12000): c + 12000]
    n = 1 << 18
    s, best = np.abs(np.fft.rfft(z * np.hanning(len(z)), n)), (-1e9, 0)
    for cents in np.arange(-90, 91, 3):
        f = 440 * 2 ** ((midi + cents / 100 - 69) / 12)
        k = np.arange(1, 9) * f * n / SR
        v = sum(np.log(s[int(q) - 6: int(q) + 7].max() + 1e-6) for q in k if q < n / 2 - 9)
        best = max(best, (v, f))
    return best[1]


def apart(x, midi):
    """dict(f0 a value a step, c [steps, parts] complex against the first overtone, air [steps, bands] dB)."""
    f0 = nearest_f0(x, midi)
    n = len(x)
    grid = np.arange(0, n - HOP, HOP)
    wide = int(2 * round(2.0 * SR / f0))
    win = np.hanning(wide + 1)[:-1]; win /= win.sum()
    pad = np.pad(x, (wide, wide))
    at = grid[:, None] + np.arange(wide)[None] + wide - wide // 2
    seg = (pad[at] * win).astype("complex64")
    t = np.arange(-wide, n + wide)
    f = np.full(len(grid), f0)
    for turn in range(4):
        phase = 2 * np.pi * np.cumsum(np.interp(t, grid, f)) / SR
        base = np.exp(-1j * phase[at]).astype("complex64")
        p, up, down = seg.copy(), 0., 1e-12
        for k in range(1, 7):
            p *= base
            if k * f0 > 6000:
                break
            u = p.sum(1)
            step = np.zeros(len(u), "complex128")
            step[1:-1] = u[2:] * np.conj(u[:-2])
            up, down = up + np.abs(step) * np.angle(step) / k, down + np.abs(step)
        slope = up / down / (2 * HOP) * SR / 2 / np.pi
        w = np.hanning(9 if turn < 3 else 5); w /= w.sum()
        f = np.clip(f + np.convolve(slope, w, "same"), f0 * .8, f0 * 1.25)
    phase = 2 * np.pi * np.cumsum(np.interp(t, grid, f)) / SR
    base = np.exp(-1j * phase[at]).astype("complex64")
    K = min(PARTS, int(15500 / f0))
    c, p = np.zeros((len(grid), K), "complex64"), seg
    for k in range(K):
        p = p * base
        c[:, k] = 2 * p.sum(1)
    back = np.zeros(n, "f")
    here = np.exp(1j * phase[wide: wide + n]).astype("complex64")
    q = np.ones(n, "complex64")
    for k in range(K):
        q *= here
        amp = np.interp(np.arange(n), grid, c[:, k].real) + 1j * np.interp(np.arange(n), grid, c[:, k].imag)
        back += (amp * q).real.astype("f")
    left = x - back
    fr, _, z = stft(left, SR, nperseg=768, noverlap=768 - HOP, boundary="even", padded=True)
    power = np.abs(z.T[: len(grid)]) ** 2
    air = np.stack([10 * np.log10(power[:, (fr >= a) & (fr < b)].sum(1) + 1e-12) if ((fr >= a) & (fr < b)).any() else np.full(len(power), -120.) for a, b in zip(BANDS, BANDS[1:])], 1)
    turn = np.exp(-1j * np.angle(c[:, :1]) * np.arange(1, K + 1)[None])
    return dict(midi=midi, f0=f.astype("f"), c=(c * turn).astype("complex64"), air=air.astype("f"), left=left, back=back)


FROM = dict(  # which recordings: a folder, a name to match, and what says the note and how loud
    trumpet=[("iowa/trumpet", r"Trumpet\.novib\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    horn=[("iowa/horn", r"Horn\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    flute=[("iowa/flute", r"Flute\.nonvib\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    altoflute=[("iowa/altoflute", r"AltoFlute\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")], bassflute=[("iowa/bassflute", r"BassFlute\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    clarinet=[("iowa/clarinet", r"BbClar\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    bassclarinet=[("iowa/bassclarinet", r"BassClarinet\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    altosax=[("iowa/altosax", r"AltoSax\.NoVib\.(pp|mf|ff)\.([A-G]b?\d)([A-G]b?\d)")],
    tenorsax=[("vcsl/Aerophones/Reed Aerophones/Tenor Saxophone/Non-Vibrato", r"Main_([A-G]#?\d)_vl(2|3)")])
OCTAVE = dict(tenorsax=12)  # named an octave low


def notes(raw, name):
    out = []
    for folder, like in FROM[name]:
        for p in sorted((raw / folder).iterdir()):
            m = re.search(like, p.name)
            if not m:
                continue
            g = m.groups()
            if len(g) == 3:
                lo, hi = midi_of(g[1]), midi_of(g[2])
                x = load(p)
                cut = pieces(x, hi - lo + 1)
                if len(cut) != hi - lo + 1:
                    out += [(x[a:b], m, LOUD[g[0]], p.name) for m, (a, b) in heard(x, cut, lo, hi).items()]
                    continue
                out += [(x[a:b], lo + i, LOUD[g[0]], p.name) for i, (a, b) in enumerate(cut)]
            else:
                note, how = (g[0], g[1]) if g[0][-1].isdigit() and g[0][0] in "ABCDEFG" else (g[1], g[0])
                out.append((load(p), midi_of(note) + OCTAVE.get(name, 0), LOUD.get(how, int(how) - 2 if how.isdigit() else 1), p.name))
    return out


def one(job):
    x, midi, loud, file = job
    e = np.convolve(x ** 2, np.ones(480) / 480, "same")
    first = int(np.argmax(e > e.max() * 10 ** -4.5))
    x = x[max(0, first - SR // 5): first + 5 * SR]
    d = apart(x, midi)
    a = np.sqrt((np.abs(d["c"]) ** 2).sum(1))
    top = np.percentile(a, 90)
    on = np.flatnonzero(a > .5 * top)
    whole = 20 * np.log10(top)
    f = d["f0"]
    steady = f[on[0]: on[-1]]
    return dict(midi=midi, loud=loud, file=file, level=float(whole), hz=float(np.median(steady)), begins=int(np.argmax(a > .1 * top)), full=int(on[0]), ends=int(on[-1]),
                cents=(1200 * np.log2(np.maximum(f, 1) / np.median(steady))).astype("f2"), c=np.stack([d["c"].real, d["c"].imag], -1).astype("f4") / top, air=(d["air"] - whole).astype("f2"))


def main(raw, names):
    home = Path(__file__).parents[1] / "tubes"
    home.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        for name in names or FROM:
            rows = list(pool.map(one, notes(Path(raw), name)))
            rows.sort(key=lambda r: (r["midi"], r["loud"]))
            parts, at = max(r["c"].shape[1] for r in rows), np.cumsum([0] + [len(r["c"]) for r in rows])
            c = np.zeros((at[-1], parts, 2), "f4")
            for r, a in zip(rows, at):
                c[a: a + len(r["c"]), : r["c"].shape[1]] = r["c"]
            row = {k: np.array([r[k] for r in rows]) for k in ("midi", "loud", "level", "hz", "begins", "full", "ends")} | dict(name=np.array([r["file"] for r in rows]))
            np.savez(home / f"{name}.npz", at=at, c=c.astype("f2"), cents=np.concatenate([r["cents"] for r in rows]), air=np.concatenate([r["air"] for r in rows]), **row)
            print(name, len(rows), "notes", row["midi"].min(), row["midi"].max(), f"{(home / f'{name}.npz').stat().st_size / 1e6:.0f} MB", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
