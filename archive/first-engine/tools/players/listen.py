"""How hard each string was struck, and how good the annotated onsets are.

One microphone hears all six strings, so a string is measured only at the
partials nobody else is sounding. Its level is compared with the ordinary
level of that string at that fret, which takes the guitar's own response out
and leaves the hand.

    python -m tools.players.listen      writes lab/players/levels.npz
"""

from concurrent.futures import ProcessPoolExecutor
import warnings
import numpy as np
import soundfile as sf
from scipy import signal
from .guitarset import DATA, ROOT, load

OUT = ROOT / "lab/players/levels.npz"
SPAN = 4096
PARTIALS = 14
CLEAR = 24.0  # Hz between partials before the window can tell them apart
OPEN = (40, 45, 50, 55, 59, 64)


def hz(p):
    return 440 * 2 ** ((p - 69) / 12)


def attack(high, sr, t):
    """The steepest rise of the bright band near an annotated onset."""
    a, b = round((t - 0.04) * sr), round((t + 0.04) * sr)
    if a < 0 or b > len(high):
        return np.nan
    x = high[a:b]
    i = int(np.argmax(np.diff(x)))
    # A second hearing of the onset counts only when the string clearly speaks.
    if i <= 80 or x[i : i + 200].max() < 4 * np.median(x[: i - 40]):
        return np.nan
    return (a + i) / sr


def take_levels(take):
    path = DATA / "mic" / (take.name + "_mic.wav")
    y, sr = sf.read(path, dtype="float32")
    y = y if y.ndim == 1 else y.mean(1)
    window = np.hanning(SPAN).astype("f")
    window /= window.sum() / 2
    sos = signal.butter(3, 2500, "high", fs=sr, output="sos")
    high = np.abs(signal.sosfiltfilt(sos, y))
    k = np.hanning(89)
    high = np.log(np.convolve(high, k / k.sum(), "same") + 1e-5)
    high = np.exp(high)
    on = np.array([n.onset for n in take.notes])
    off = on + [n.duration for n in take.notes]
    freq = hz(np.array([n.pitch for n in take.notes]))
    rows = np.full((len(on), PARTIALS), np.nan, "f")
    marks = np.full(len(on), np.nan)
    h = np.arange(1, PARTIALS + 1)
    for i, n in enumerate(take.notes):
        a = round(n.onset * sr)
        x = y[a : a + SPAN]
        if len(x) < SPAN:
            continue
        spec = np.abs(np.fft.rfft(x * window))
        others = [j for j in np.flatnonzero((on < on[i] + 0.07) & (off > on[i] + 0.01)) if j != i and take.notes[j].string != n.string]
        taken = np.concatenate([freq[j] * np.arange(1, 40) for j in others]) if others else np.array([-1e9])
        for q, f in enumerate(h * freq[i]):
            if np.abs(taken - f).min() < CLEAR or f > 9000:
                continue
            b = round(f / sr * SPAN)
            rows[i, q] = 20 * np.log10(spec[max(1, b - 1) : b + 3].max() + 1e-7)
        near = np.abs(on - on[i])
        near[i] = 1
        if near.min() > 0.12:
            marks[i] = attack(high, sr, n.onset)
    times = np.array([s.time for s in take.strokes])
    heard = np.array([attack(high, sr, t) for t in times])
    heard[np.flatnonzero(np.diff(times) < 0.1) + 1] = np.nan
    return take.name, rows, marks, heard


def reference(takes, rows):
    """Ordinary level of each partial, by string and fret, over all players."""
    s = np.concatenate([[n.string for n in t.notes] for t in takes])
    p = np.concatenate([[round(n.pitch) for n in t.notes] for t in takes])
    x = np.concatenate(rows)
    ref = np.zeros((6, 22, PARTIALS))
    wide = np.zeros((6, PARTIALS))
    for k in range(6):
        wide[k] = np.nanmedian(x[s == k], 0)
        fret = p - OPEN[k]
        for f in range(22):
            here = x[(s == k) & (fret == f)]
            count = np.isfinite(here).sum(0)
            mid = np.where(count > 0, np.nanmedian(here, 0) if len(here) else 0, wide[k])
            # A fret nobody plays borrows from the rest of its string.
            ref[k, f] = (count * mid + 8 * wide[k]) / (count + 8)
    return ref


def main():
    # A note with no partial to itself has no level. That is an answer, not a fault.
    warnings.filterwarnings("ignore", "All-NaN|Mean of empty")
    takes = load() + load(solo=True)
    with ProcessPoolExecutor(4) as pool:
        found = {name: (r, m, h) for name, r, m, h in pool.map(take_levels, takes, chunksize=4)}
    # Which strings a player leans on is the thing to measure, so the ordinary
    # level comes from the single-line solos, where any string is a melody.
    solos = [t for t in takes if t.solo]
    gain = {}
    for t in takes:
        gain[t.name] = 0.0
    for _ in range(4):
        ref = reference(solos, [found[t.name][0] - gain[t.name] for t in solos])
        for t in takes:
            r = found[t.name][0]
            k = np.array([n.string for n in t.notes])
            f = np.clip([round(n.pitch) - OPEN[n.string] for n in t.notes], 0, 21)
            gain[t.name] = float(np.nanmedian(r - ref[k, f]))
    out = {}
    for t in takes:
        r, m, heard = found[t.name]
        k = np.array([n.string for n in t.notes])
        f = np.clip([round(n.pitch) - OPEN[n.string] for n in t.notes], 0, 21)
        d = r - ref[k, f] - gain[t.name]
        level = np.where(np.isfinite(d).sum(1) >= 2, np.nanmedian(d, 1), np.nan)
        out[t.name + "/level"] = level.astype("f")
        # The same string judged twice from different partials. What the two
        # halves agree on is the hand; what they do not is this measurement.
        out[t.name + "/odd"] = np.nanmedian(d[:, 0::2], 1).astype("f")
        out[t.name + "/even"] = np.nanmedian(d[:, 1::2], 1).astype("f")
        out[t.name + "/heard"] = heard
        out[t.name + "/attack"] = m
    np.savez_compressed(OUT, **out)
    print(len(takes), "takes", round(float(np.mean([np.isfinite(out[t.name + "/level"]).mean() for t in takes])), 3), "of notes measured")


if __name__ == "__main__":
    main()
