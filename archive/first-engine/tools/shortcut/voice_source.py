"""Time-varying mixed excitation and the vocal tract for the guide singer.

Synthesis runs at 24 kHz between two 48 kHz interfaces.  Four milliseconds
separate acoustic states. Each one launches its own causal decaying response.
No recording or stored voice units enter the renderer.
"""

from functools import lru_cache
import numpy as np
from scipy import fft, ndimage, signal

FS = 24000
HOP = 96
FFT = 1024
STEP = HOP / FS
FREQ = np.arange(FFT // 2 + 1, dtype="f") * (FS / FFT)
TAU = 2 * np.pi


def drift(rng, n, seconds):
    t = np.arange(n) * STEP / seconds
    return np.interp(t, np.arange(int(t[-1]) + 2), rng.standard_normal(int(t[-1]) + 2))


@lru_cache(maxsize=1)
def pulse_table():
    """Liljencrants-Fant glottal flow derivatives. Solve the two integral
    constraints once across the Rd continuum, from pressed to airy singing.
    Both the derivative and the residual flow vanish at the period boundary.
    """
    rd = np.linspace(0.62, 2.56, 160)
    ta = 0.048 * rd - 0.01
    rk = 0.224 + 0.118 * rd
    rg = rk / 4 * (0.5 + 1.2 * rk) / (0.11 * rd - ta * (0.5 + 1.2 * rk))
    tp = 0.5 / rg
    te = tp * (1 + rk)
    eps = 1 / ta
    for _ in range(20):
        eps = (1 - np.exp(-eps * (1 - te))) / ta
    sh = np.exp(-eps * (1 - te))
    decay_area = 1 / eps - (1 - te) * sh / (1 - sh)
    w = np.pi / tp
    se = np.sin(w * te)
    ce = np.cos(w * te)
    lo, hi = rd * 0 - 8, rd * 0 + 40
    for _ in range(42):
        a = (lo + hi) / 2
        v = (-a * se + w * ce - w * np.exp(-a * te)) / se / (a * a + w * w)
        lo = np.where(v > decay_area, a, lo)
        hi = np.where(v > decay_area, hi, a)
    x = np.linspace(0, 1, 1025)[:, None]
    y = np.where(
        x < te,
        -np.exp((x - te) * a) * np.sin(w * x) / se,
        -(np.exp(-(x - te) * eps) - sh) / (1 - sh),
    )
    gate = np.cumsum(y, axis=0)
    gate /= gate.max(0)
    y /= np.sqrt((y * y).mean(axis=0))
    return y.T.copy(), gate.T.copy()


def excitation(rng, pitch, rd, rough, aspirate, onset):
    n = len(rd)
    u = np.arange((n - 1) * HOP) / HOP

    def run(x):
        return np.interp(u, np.arange(n), x)

    f = 440 * 2 ** ((pitch - 69) / 12)
    base = np.cumsum(run(f / FS))
    a = np.arange(int(base[-1]) + 4)
    # Perturb the *period*, and keep the perturbation small for singing.
    jitter = np.interp(base, a, rng.standard_normal(len(a)))
    ph = np.cumsum(run(f / FS) * (1 + jitter * (0.0027 + 0.006 * run(rough))))
    idx = ph.astype(int)
    x = (ph - idx) * 1024
    j = x.astype(int)
    dx = x - j
    p, g = pulse_table()
    # A little irregular creak at the beginnings of phrases.
    count = idx[-1] + 2
    r = run(rd) + rng.normal(0, 0.031, count)[idx]
    ri = np.clip(np.rint((r - 0.62) / 1.94 * 159), 0, 159).astype(int)
    source = p[ri, j] + dx * (p[ri, j + 1] - p[ri, j])
    gate = g[ri, j]
    shimmer = rng.normal(0, 1, count)[idx]
    source *= (
        1 + 0.025 * shimmer + run(rough) * (0.044 * shimmer + 0.111 * (-1.0) ** idx)
    )
    source += rng.standard_normal(len(ph)) * run(aspirate) * (0.31 + 1.47 * gate)
    return source * run(onset)


@lru_cache(maxsize=1)
def tube_constants():
    # Higher resonances extend the all-pole model out past the singer's band.
    w = TAU / FS * FREQ[None, :]
    return np.cos(w), np.sin(w)


def tract_response(form, bw, nasal, tilt):
    """Minimum-phase envelope of the oral resonators with nasal side branch."""
    c, s = tube_constants()
    f = FREQ[None, :]
    power = np.ones((len(form), len(FREQ)), dtype="f")
    # Conjugate pole pairs. Modulus squared is evaluated in normalized coordinates.
    for j in range(12):
        if j < 4:
            freq = form[:, j : j + 1]
            width = bw[:, j : j + 1]
        elif j < 7:
            freq = (3910, 5180, 6270)[j - 4] + (form[:, 3:4] - 3320) * (
                0.55 if j == 4 else 0.26
            )
            width = (247, 332, 440)[j - 4] + (bw[:, 2:3] - 120) * 0.66
        else:
            freq = (7500, 8500, 9500, 10500, 11500)[j - 7]
            width = (525, 660, 870, 1070, 1330)[j - 7]
        lam = width * np.pi / FS
        co = np.cos(freq * (TAU / FS))
        A = np.cosh(lam)
        B = np.sinh(lam)
        power *= (A - co) ** 2 / ((A * c - co) ** 2 + (B * s) ** 2)
    # Partial velar opening raises a sub-formant and softens the upper tract.
    nz = nasal[:, None]
    power *= 1 + nz * 2.55 / (1 + ((f - 267) / 58) ** 2)
    power /= 1 + nz * 8 / (1 + ((f - 780) / 234) ** 2)
    power /= 1 + nz * 2.47 * f / (f + 1100)
    # Loss through soft tissues and the neck. Small broad presence ridge at F3.
    logmag = np.log(np.maximum(power, 1e-12)) * 0.454
    # Regulate the singer's formant without losing each vowel's tongue position.
    low = logmag[:, 10:46].max(axis=1, keepdims=True)
    high = logmag[:, 99:147].max(axis=1, keepdims=True)
    hump = np.clip(low - high + 0.535, -0.36, 3.7)
    logmag += hump * np.exp(-(((f - 3030) / 980) ** 2))
    logmag += 0.455 * np.exp(-(((f - 1530) / 853) ** 2))
    logmag -= 0.54 * np.exp(-(((f - 4160) / 500) ** 2))
    logmag -= 0.32 * np.exp(-(((f - 310) / 187) ** 2))
    logmag -= np.log1p((f / 9300) ** 8) * 0.7
    logmag += tilt[:, None] * np.log1p(f / 1910)
    cep = fft.irfft(logmag, n=FFT)
    cep[:, 1 : FFT // 2] *= 2
    cep[:, FFT // 2 + 1 :] = 0
    return np.exp(fft.rfft(cep, n=FFT))


def filter_source(source, form, bw, nasal, tilt):
    n = len(form)
    padded = np.pad(source.astype("f"), HOP)
    views = np.lib.stride_tricks.sliding_window_view(padded, 2 * HOP)[::HOP]
    taper = np.sin(np.arange(2 * HOP) * (np.pi / (2 * HOP))).astype("f") ** 2
    y = np.zeros((n - 1) * HOP + FFT, "f")
    for start in range(0, n, 384):
        sl = slice(start, start + 384)
        h = tract_response(
            form[sl].astype("f"),
            bw[sl].astype("f"),
            nasal[sl].astype("f"),
            tilt[sl].astype("f"),
        )
        taps = fft.irfft(h * fft.rfft(views[sl] * taper, n=FFT), n=FFT)
        for i, row in enumerate(taps, start):
            y[i * HOP : i * HOP + FFT] += row
    return y[HOP : HOP + len(source)]


def tract(rng, pitch, rd, rough, aspirate, form, bw, nasal, tilt, level):
    """A pressure envelope and slow vocal effort regulation on voiced energy."""
    source = excitation(rng, pitch, rd, rough, aspirate, np.ones(len(pitch)))
    x = filter_source(source, form, bw, nasal, tilt)
    x = signal.sosfilt(signal.butter(2, 77, fs=FS, btype="highpass", output="sos"), x)
    power = np.mean(x.reshape(-1, HOP) ** 2, axis=1)
    smooth = ndimage.gaussian_filter1d(power, 4.6)
    reg = ((smooth + 0.087) ** (-0.418)) * 0.84
    u = np.arange(len(x)) / HOP
    x *= np.interp(u, np.arange(len(reg)), reg) * np.interp(
        u, np.arange(len(level)), level
    )
    return x
