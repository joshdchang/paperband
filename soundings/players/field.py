"""Real places and real things. Recordings live in found/ (this song) or in the shared banks. Every one should be recognisable without being told.

soundings field get 1020 3572        fetch from bigsoundbank.com (Joseph Sardin; its licence page says CC0) into found/
soundings field look [1020 ...]      length, quiet floor, loud moments (starts to the millisecond) and strongest pitches of what is there"""
import sys
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr

from .. import BANKS, SONG, SR

FOUND = SONG / "found"
PLACES = ("field", "water", "usc", "trains", "street", "dusk", "records")
SOUND = (".wav", ".flac", ".ogg", ".mp3")


def path(name):
    """This song's own recordings first, then the banks."""
    homes = (FOUND, *(BANKS / k for k in PLACES))
    return next((p for d in homes for p in sorted(d.glob(f"{name}.*")) if p.suffix in SOUND), None) or sys.exit(f"no recording called {name}; try: soundings found get {name}")


@lru_cache(None)
def whole(name):
    """All of a recording, (samples, 2) at 48 kHz."""
    x, sr = sf.read(path(name), dtype="float32", always_2d=True)
    x = soxr.resample(x, sr, SR) if sr != SR else x
    return (np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]).astype("f")


def found(name, begin=0.0, long=None, semis=0.0, peak=None, rms=None):
    """A piece of a recording, (samples, 2). semis bends it (the speed changes too); peak or rms sets its level.
    A steady sound set to rms .1 is about as loud as the singer."""
    x = whole(str(name))[int(begin * SR): int((begin + long) * SR) if long else None].copy()
    if semis:
        k = np.arange(0, len(x) - 2, 2 ** (semis / 12))
        x = np.stack([np.interp(k, np.arange(len(x)), c) for c in x.T], 1).astype("f")
    if peak:
        x *= peak / (np.abs(x).max() + 1e-9)
    if rms:
        x *= rms / (x.std() + 1e-9)
    return x


def look(names):
    for name in names:
        x = whole(name)[: 40 * SR].mean(1)
        w = SR // 20
        e = np.sqrt((x[: len(x) // w * w].reshape(-1, w) ** 2).mean(1))
        runs = []
        for i in np.flatnonzero(e > .3 * e.max()):
            if runs and i - runs[-1][1] <= 2:
                runs[-1][1] = i
            else:
                runs.append([i, i])
        fine = np.sqrt((x[: len(x) // 48 * 48].reshape(-1, 48) ** 2).mean(1))  # 1 ms

        def begins(p, q):
            """Where in this loud moment the sound really starts, so it can be put on a beat."""
            a = max(0, (p - 1) * 50)
            bit = fine[a: (q + 1) * 50]
            return (a + int(np.argmax(bit > .3 * bit.max()))) / 1000
        a = max(0, (int(np.argmax(e)) - 1) * w)
        s = x[a: a + SR // 2]
        F, f, pitch = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 17)), np.fft.rfftfreq(1 << 17, 1 / SR), []
        F[f < 40] = 0
        for _ in range(3):
            k = int(np.argmax(F))
            pitch.append(round(float(69 + 12 * np.log2(max(f[k], 1) / 440)), 1))
            F[np.abs(f - f[k]) < 25] = 0
        print(f"{name}  {len(whole(name)) / SR:5.1f}s  floor {20 * np.log10(np.percentile(e, 8) / e.max() + 1e-9):.0f} dB  strongest notes (midi) {pitch}  loud at", ", ".join(f"{begins(p, q):.3f}-{(q + 1) * .05:.2f}" for p, q in runs[:9]))


def get(names):
    import urllib.request
    FOUND.mkdir(exist_ok=True)
    for name in names:
        assert name.isdigit(), "bigsoundbank ids are four digits, e.g. field-cricket-s1020 is 1020"
        ask = urllib.request.Request(f"https://bigsoundbank.com/UPLOAD/ogg/{name}.ogg", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(ask, timeout=50) as r:
            data = r.read(12_000_000)
        assert data[:4] == b"OggS", f"{name} is not a recording"
        (FOUND / f"{name}.ogg").write_bytes(data)
        print(name, round(len(data) / 1e6, 1), "MB")


if __name__ == "__main__":
    what, *names = sys.argv[1:]
    if what == "get":
        get(names)
    look(names or sorted({p.stem for d in (FOUND, BANKS / "field") for p in d.glob("*.ogg")}))
