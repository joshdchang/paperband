"""Make soundings/instruments/guitar/body.npz: what a guitar's body does to the strings, from one struck at the bridge.

    python banks/tools/body.py qualified_selected_impulses.mat

The file is in R. Mores, "Archive for the acoustical documentation of classical Spanish guitars, flamenco guitars and romantic guitars", bridge mobility, Zenodo 4604577, CC BY 4.0.
A small hammer hit each of 65 guitars at three places on the bridge, with a sensor on the bridge and microphones in front. Guitar 19 is used, because of all of them it was the
nearest to a steel-string guitar. It has nylon strings, so its balance (not its detail) is brought to that of one: `steel` in body.npz, the average colour of 375 single notes of
Meta Steel Guitar (CC0) once string and finger were taken out.

air   (3 places, 2 microphones, 9600)  sound for a force on the bridge
give  (9600,)                          how far the bridge moves for a force on it, metres a newton"""
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import loadmat

SR, N, GUITAR = 48000, 16384, 19
F = np.fft.rfftfreq(N, 1 / SR)
OUT = Path(__file__).parents[2] / "soundings" / "guitar" / "body.npz"


def struck(path):
    """(3 places, samples, 6 channels: hammer, two sensors, three microphones)"""
    x = next(v for k, v in loadmat(path).items() if not k.startswith("__"))[GUITAR - 1]
    return np.stack([x[SR * p: SR * p + 14400] for p in range(3)]).astype("f4")


def blow(x):
    h = x[:, 0]
    return max(0, int(np.argmax(np.abs(h) > .3 * np.abs(h).max())) - 10)


def below(x, hz):
    return signal.sosfiltfilt(signal.butter(3, hz, fs=SR, output="sos"), x)


def heard(x):
    out, t = np.zeros((3, 2, 9600)), np.arange(9600) / SR
    for p in range(3):
        on = blow(x[p])
        h = x[p, on: on + 60, 0].copy()
        h[30:] *= np.linspace(1, 0, 30)
        H = np.fft.rfft(h, N)
        for c in (0, 1):
            y = x[p, on: on + 9600, 4 + c].astype(float)
            y -= y[-500:].mean()
            z = np.fft.irfft(np.fft.rfft(y, N) * np.conj(H) / (np.abs(H) ** 2 + (np.abs(H).max() * .03) ** 2), N)[:9600]
            low, mid = below(z, 350), below(z, 1200)
            for q, long in ((low, .16), (mid - low, .055), (z - below(z, 1200), .018)):  # as long as wood rings, and nothing of the room it stood in
                out[p, c] += q * (.5 + .5 * np.cos(np.pi * np.clip((t - long * .5) / long, 0, 1)))
    return out


def balanced(z, f, steel):
    X = np.fft.rfft(z, N, axis=2)
    power = .5 * (np.abs(X) ** 2).mean((0, 1)) + .5 * (np.abs(X.mean(1)) ** 2).mean(0)
    c = np.geomspace(75, 14000, 240)
    bands = [(F > q * 2 ** (-1 / 18)) & (F <= q * 2 ** (1 / 18)) for q in c]
    have = np.array([10 * np.log10(power[k].mean() + 1e-20) if k.any() else np.interp(q, F, 10 * np.log10(power + 1e-20)) for q, k in zip(c, bands)])
    want = np.array([10 * np.log10((10 ** (np.interp(np.linspace(np.log(q) - .04, np.log(q) + .04, 5), np.log(f), steel) / 10)).mean()) for q in c])
    want = np.where((c < 400) & (want > 4), 4 + (want - 4) * .25, want)  # no boom, and no hole under 300 Hz
    want += np.where(c < 300, np.maximum(0, -want) * .5, 0)
    mix = np.clip(np.log2(c / 350) / 1.2, 0, 1)
    want = want * (1 - mix) + np.convolve(np.pad(want, 24, "edge"), np.hanning(49) / 24, "valid") * mix
    d = want - have
    d = np.clip(d - np.average(d[(c > 200) & (c < 2000)]), -16, 16)
    size = 32768
    hz = np.fft.rfftfreq(size, 1 / SR)
    m = np.interp(np.log(np.maximum(hz, 20)), np.log(c), d, left=-14, right=-14) - 18 * np.maximum(0, np.log2(np.maximum(hz, 1) / 14000))
    fold = np.zeros(size)
    fold[0], fold[1: size // 2], fold[size // 2] = 1, 2, 1
    h = np.fft.irfft(np.exp(np.fft.rfft(np.fft.irfft(m / 20 * np.log(10)) * fold)))[:9600]
    y = signal.oaconvolve(z, h[None, None], axes=2)[..., :9600]
    y[..., -960:] *= np.linspace(1, 0, 960)
    return y / np.sqrt((np.abs(np.fft.rfft(y, N, axis=2)[..., (F > 200) & (F < 2000)]) ** 2).mean())


def moved(x):
    size, on = 65536, blow(x[1])
    hz = np.fft.rfftfreq(size, 1 / SR)
    H = np.fft.rfft(x[1, on: on + 60, 0] * 478.8, size)  # newtons
    Y = 0
    for c in (1, 2):
        a = x[1, on: on + 9600, c] * 9217  # metres a second, a second
        a = a - a[-500:].mean()
        a[-3000:] *= np.linspace(1, 0, 3000)
        Y = Y + np.fft.rfft(a, size) * np.conj(H) / (abs(H) ** 2 + (abs(H).max() * .03) ** 2) / 2
    U = Y / -(2 * np.pi * np.maximum(hz, 1)) ** 2 * np.clip((hz - 60) / 25, 0, 1) * np.clip((9000 - hz) / 3000, 0, 1)
    return np.fft.irfft(U, size)[:9600] * np.r_[np.ones(4800), np.linspace(1, 0, 4800)]


if __name__ == "__main__":
    with np.load(OUT) as had:
        f, steel = had["f"], had["steel"]
    x = struck(sys.argv[1])
    np.savez_compressed(OUT, air=balanced(heard(x), f, steel).astype("f4"), give=moved(x).astype("f4"), f=f, steel=steel)
