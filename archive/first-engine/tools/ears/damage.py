"""Known damage applied to real clips (44.1 kHz mono), at graded severity.

A trustworthy measure must move monotonically with severity, and must not move
for changes a listener would not call damage (level, sample rate path).
"""

import os
import subprocess
import tempfile
import numpy as np
import librosa
import soundfile as sf
from scipy import signal
from .clips import SR, ROOT


def lowpass(x, hz):
    sos = signal.butter(8, hz, fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype("f")


def pink(n, rng):
    w = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    w[1:] /= np.sqrt(f[1:])
    w[0] = 0
    y = np.fft.irfft(w, n)
    return y / y.std()


def noise(x, snr_db, seed=0):
    rng = np.random.default_rng(seed)
    return (x + pink(len(x), rng) * x.std() * 10 ** (-snr_db / 20)).astype("f")


def reverb(x, rt60, wet=0.5, seed=0):
    """Exponentially decaying stereo-free noise tail, a generic diffuse room."""
    rng = np.random.default_rng(seed)
    n = int(rt60 * 1.2 * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-6.91 * t / rt60)
    ir = lowpass(ir.astype("f"), 7000)
    ir[: int(0.01 * SR)] = 0
    ir /= np.sqrt(np.sum(ir**2))
    y = signal.fftconvolve(x, ir)[: len(x)]
    y *= x.std() / max(y.std(), 1e-9)
    return ((1 - wet) * x + wet * y).astype("f")


def codec(x, kbps):
    d = ROOT / "lab" / "ears" / "scratch"
    d.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        a, b, c = (os.path.join(tmp, f) for f in ("a.wav", "b.mp3", "c.wav"))
        sf.write(a, x, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-b:a", f"{kbps}k", b], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", b, "-ar", str(SR), "-ac", "1", c], check=True)
        y, _ = sf.read(c, dtype="float32")
    y = y[: len(x)]
    return np.pad(y, (0, len(x) - len(y))).astype("f")


def griffinlim(x, iters=32):
    """Keep the magnitude spectrogram, rebuild phase: smears attacks, keeps timbre."""
    S = np.abs(librosa.stft(x, n_fft=2048, hop_length=512))
    return librosa.griffinlim(S, n_iter=iters, hop_length=512, n_fft=2048, length=len(x)).astype("f")


def harmonic(x, margin=1.0):
    """Remove the percussive part (pick attacks, fret and finger noise)."""
    S = librosa.stft(x, n_fft=2048, hop_length=512)
    H, _ = librosa.decompose.hpss(S, margin=margin)
    return librosa.istft(H, hop_length=512, length=len(x)).astype("f")


def resample_trip(x):
    y = librosa.resample(x, orig_sr=SR, target_sr=48000, res_type="soxr_hq")
    return librosa.resample(y, orig_sr=48000, target_sr=SR, res_type="soxr_hq").astype("f")[: len(x)]


def gain(x, g_db):
    return (x * 10 ** (g_db / 20)).astype("f")


# name -> (function, [levels], applied before loudness normalisation?)
DAMAGE = {
    "lowpass": (lowpass, [8000, 4000, 2000]),
    "noise": (noise, [40, 30, 20]),
    "reverb": (reverb, [0.4, 1.0, 2.0]),
    "mp3": (codec, [128, 64, 32]),
    "griffinlim": (griffinlim, [64, 16, 4]),
    "harmonic": (harmonic, [1.0, 2.0, 4.0]),
    # trivia: must stay at the floor
    "resample48k": (lambda x, _: resample_trip(x), [0]),
    "gain": (gain, [-12, 12]),
}


# Impose one of our engine's measured properties on real clips.
def _band_eq(x, gains_db):
    from .diag import BANDS
    cen = np.sqrt(BANDS[:-1] * BANDS[1:])
    f = np.r_[0, cen, SR / 2]
    g = np.r_[gains_db[0], gains_db, gains_db[-1]]
    taps = signal.firwin2(4095, f / (SR / 2), 10 ** (g / 20))
    return signal.fftconvolve(x, taps)[2047 : 2047 + len(x)].astype("f")


def ours_eq(x, _=None):
    """Real clip with our long-term spectrum (median ours-minus-real per band)."""
    return _band_eq(x, np.load(ROOT / "lab" / "ears" / "ltas-ours-minus-real.npy"))


def gate(x, below=35.0):
    """Real clip with its quiet passages pushed 25 dB down, as silent as our renders."""
    n = int(0.02 * SR)
    e = np.sqrt(np.convolve(x**2, np.ones(n) / n, "same") + 1e-14)
    thr = np.percentile(e, 95) * 10 ** (-below / 20)
    g = np.clip((e / thr) ** 2, 10 ** (-25 / 20), 1.0)
    g = np.convolve(g, np.ones(n) / n, "same")
    return (x * g).astype("f")


IMPOSE = {"ours_eq": ours_eq, "gate": gate}
