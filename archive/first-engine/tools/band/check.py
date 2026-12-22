"""Measure every instrument and print markdown tables (nobody here can listen).

    python -m tools.band.check            # needs librosa (lab/listen-deps) for pYIN
"""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import signal

from .bank import BANK, SR, loudness

sys.path.append(str(BANK.parents[1] / "lab" / "listen-deps"))
from . import keys, kit  # noqa: E402
from .measure import cents_off, centroid, hz, jump, mono, share  # noqa: E402

BARS = {"vibraphone", "marimba", "glockenspiel"}
VELOCITIES = (0.25, 0.6, 0.95)


def pyin_cents(y, midi, start):
    import librosa

    rate = 48000 if midi > 84 else 12000
    m = mono(y)[int(start * SR) : int((start + 1.0) * SR)].astype(float)
    m = librosa.resample(m, orig_sr=SR, target_sr=rate) if rate != SR else m
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f, voiced, _ = librosa.pyin(m, fmin=float(hz(midi - 1.5)), fmax=float(hz(midi + 1.5)), sr=rate, frame_length=int(max(2048, 2 ** np.ceil(np.log2(rate * 8 / hz(midi - 1.5))))), resolution=0.02, max_transition_rate=2)
    f = f[voiced]
    return float(1200 * np.log2(np.median(f) / hz(midi))) if len(f) > 3 else None


def steps(y, skip=0.06):
    """Worst sample-to-sample break after the attack, against its own surroundings."""
    d = np.abs(np.diff(mono(y).astype(float), n=3))
    n = int(0.005 * SR)
    peak = d[: len(d) // n * n].reshape(-1, n).max(axis=1)
    around = signal.medfilt(peak, 11) + 1e-6
    r = (peak / around)[int(skip * SR / n) :]
    return float(r.max()), float((np.argmax(r) + skip * SR / n) * n / SR)


def one(job):
    name, midi = job
    voice = keys.VOICES[name]
    held = 3.0 if voice.sustain else 1.4
    out = []
    for v in VELOCITIES:
        y, lead = keys.note(name, midi, held, v)
        at = lead + (1.0 if voice.sustain else 0.08)
        off = lead + held
        out.append({
            "v": v,
            "fft": cents_off(y[int(lead * SR) :], SR, midi, bar=name in BARS, start=1.0 if voice.sustain else 0.08, length=1.2),
            "pyin": pyin_cents(y, midi, at),
            "level": loudness(y, *((1.0, 1.5) if voice.sustain else (lead, 0.4))),
            "bright": centroid(y, SR),
            "first": float(np.abs(y[0]).max()),
            "last": float(np.abs(y[-1]).max()),
            "off": jump(y, SR, off, width=0.004) if midi < voice.undamped else 0.0,
        })
    return name, midi, out


def tonal():
    jobs = [(n, m) for n, v in keys.VOICES.items() for m in range(v.low, v.high + 1)]
    got = {}
    with ProcessPoolExecutor(4) as ex:
        for name, midi, out in ex.map(one, jobs, chunksize=6):
            got.setdefault(name, []).append((midi, out))
    print("| instrument | midi | notes x vel | worst cents, FFT | worst cents, pYIN | pYIN over 10 | level spread across pitch (sd dB) | level v .25/.6/.95 | brightness Hz v .25/.6/.95 | not brighter | step at note-off, worst | first/last sample |")
    print("| --- | --- | ---: | ---: | ---: | --- | ---: | --- | --- | --- | ---: | --- |")
    for name, rows in got.items():
        flat = [(m, r) for m, o in rows for r in o]
        fft = [abs(r["fft"]) for _, r in flat if r["fft"] is not None]
        py = [(m, r["v"], r["pyin"]) for m, r in flat if r["pyin"] is not None]
        over = [f"{m}@{v}:{c:+.0f}" for m, v, c in py if abs(c) > 10]
        lv = np.array([[r["level"] for r in o] for _, o in rows])
        br = np.array([[r["bright"] for r in o] for _, o in rows])
        dull = [m for (m, _), b in zip(rows, br) if not (b[0] < b[1] < b[2])]
        spread = np.std(lv + 3 * np.maximum(0, (np.array([m for m, _ in rows])[:, None] - 72) / 12), axis=0).max()
        print(f"| {name} | {rows[0][0]}-{rows[-1][0]} | {len(flat)} | {max(fft):.1f} | {max(abs(c) for *_, c in py):.1f} (of {len(py)}) | {len(over)} {' '.join(over[:6])} | {spread:.2f} | {' / '.join(f'{x:.0f}' for x in lv.mean(0))} | {' / '.join(f'{x:.0f}' for x in np.median(br, 0))} | {len(dull)}/{len(rows)} {dull[:8]} | {max(r['off'] for _, r in flat):.1f} | {max(r['first'] for _, r in flat):.5f} / {max(r['last'] for _, r in flat):.5f} |", flush=True)


def loops():
    print("\n| looped note held 40 s | worst step after the attack (x its surroundings) | at s | same measure on 8 s, no loop used | level drift dB |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for name in ("strings", "pad"):
        for midi in range(36, 89, 6):
            y, _ = keys.note(name, midi, 40.0, 0.5)
            z, _ = keys.note(name, midi, 4.0, 0.5)
            a, t = steps(y[: int(40 * SR)], 1.0)
            b, _ = steps(z[: int(4 * SR)], 1.0)
            e = [loudness(y, s, 1.0) for s in range(2, 39)]
            print(f"| {name} {midi} | {a:.1f} | {t:.1f} | {b:.1f} | {max(e) - min(e):.1f} |", flush=True)


def drums():
    print("\n| sound | takes | peak Hz | <100 Hz | 100-500 | 500-5k | >5 kHz | brightness v .3 / .9 Hz | level v .3 / .6 / .9 dB | two hits in a row alike (corr) | beat after start ms | last sample |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |")
    for name in kit.SOUNDS:
        rng = np.random.default_rng(3)
        many = {v: [kit.hit(name, v, rng) for _ in range(10)] for v in (0.3, 0.6, 0.9)}
        h = many[0.9]
        spec = np.mean([np.abs(np.fft.rfft(mono(y), 2**17)) ** 2 for y in h], axis=0)
        f = np.fft.rfftfreq(2**17, 1 / SR)
        sh = lambda lo, hi: np.mean([share(y, SR, lo, hi) for y in h])  # noqa: E731
        alike = max(float(np.corrcoef(mono(a)[:4800], mono(b)[:4800])[0, 1]) for a, b in zip(h, h[1:]))
        print(f"| {name} | {len(kit.takes(name)[0])} | {f[spec.argmax()]:.0f} | {sh(0, 100):.2f} | {sh(100, 500):.2f} | {sh(500, 5000):.2f} | {sh(5000, 24000):.2f} | {np.mean([centroid(y, SR) for y in many[0.3]]):.0f} / {np.mean([centroid(y, SR) for y in h]):.0f} | {' / '.join(f'{np.mean([loudness(y, 0, 0.1) for y in many[v]]):.0f}' for v in many)} | {alike:.3f} | {1000 * np.mean([kit.beat(y) for y in h]):.0f} | {max(np.abs(y[-1]).max() for y in h):.5f} |", flush=True)


if __name__ == "__main__":
    what = sys.argv[1:] or ["drums", "loops", "tonal"]
    for w in what:
        globals()[w]()
