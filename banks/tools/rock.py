"""Turn downloads into the guitar, bass and drums banks: 48 kHz, starts trimmed, true pitch measured.

    python banks/tools/rock.py guitar DOWNLOADS OUT        FreePats FSBS, a direct electric guitar (its .wav files in one folder)
    python banks/tools/rock.py bass DOWNLOADS OUT          Karoryfer Growlybass
    python banks/tools/rock.py drums DOWNLOADS OUT 0|1|2   Karoryfer Big Rusty Drums, a third at a time

All CC0. fetch.py downloads them, with the path of each file written into its name. OUT is the bank's own folder, e.g. banks/guitar."""
import json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf, soxr
D, A = map(Path, sys.argv[2:4]); SR = 48000
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(s): m = re.match(r"([A-G])([#b]?)(-?\d)", s[0].upper() + s[1:]); return 12 * (int(m[3]) + 1) + STEP[m[1]] + {"": 0, "#": 1, "b": -1}[m[2]]
def read(p):
    x, sr = sf.read(p, dtype="float32", always_2d=True)
    return (soxr.resample(x, sr, SR) if sr != SR else x).astype("f")
def start(m, frac=.06): return int(np.argmax(np.abs(m) > frac * np.abs(m[:SR]).max()))
def cents(m, note):
    """Weighted median over the first partials, 0.25 s to 1.6 s in, against equal temperament."""
    s = m[int(.25 * SR):int(1.6 * SR)]
    if len(s) < SR * .3: s = m[int(.03 * SR):]
    F = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 19)); f = np.fft.rfftfreq(1 << 19, 1 / SR); f0 = 440 * 2 ** ((note - 69) / 12); got, w = [], []
    for k in range(1, 7):
        on = (f > k * f0 * 2 ** (-.7 / 12)) & (f < k * f0 * 2 ** (.7 / 12)); i = np.flatnonzero(on)[np.argmax(F[on])]; got.append(1200 * np.log2(f[i] / (k * f0))); w.append(F[i])
    o = np.argsort(got); c = np.cumsum(np.array(w)[o]); return float(np.array(got)[o][np.searchsorted(c, c[-1] / 2)])
def tonal(kind):
    out, info = A, {}; out.mkdir(parents=True, exist_ok=True)
    for p in sorted(D.glob("*.wav")):
        if kind == "guitar": m = re.search(r"bridge__([A-G]#?\d)_s(\d)(_soft)?_0(\d)", p.name); note, tag = midi(m[1]), f"{'soft' if m[3] else 'hard'}_{m[4]}"
        elif "scrape" in p.name: x = read(p).mean(1); np.save(out / f"{p.stem.split('__')[-1]}.npy", x[start(x, .03):][: 2 * SR]); continue
        else: m = re.search(r"__([a-g]b?\d)_(\w+?)_rr(\d)", p.name); note, tag = midi(m[1]) - 12, f"{m[2]}_{m[3]}"
        x = read(p).mean(1); a = start(x); x = x[max(0, a - 48):][: 6 * SR].copy(); x[:48] *= np.linspace(0, 1, 48, dtype="f"); x[-4800:] *= np.linspace(1, 0, 4800, dtype="f")
        info[f"{note}_{tag}"] = dict(cents=round(cents(x, note), 1), level=float(np.sqrt((x[: SR // 4] ** 2).mean()))); np.save(out / f"{note}_{tag}.npy", x)
    (out / "index.json").write_text(json.dumps(info)); v = [i["cents"] for i in info.values()]
    print(kind, len(info), "notes", sorted({int(k.split("_")[0]) for k in info}), "cents %.0f..%.0f" % (min(v), max(v)), [k for k, i in info.items() if abs(i["cents"]) > 35][:8])
def drums(shard):
    """Every microphone of a hit is cut at the same instant, so the room keeps its distance."""
    out, info = A, {}; out.mkdir(parents=True, exist_ok=True); hits = {}
    for p in D.glob("*.flac"):
        m = re.match(r"Samples__(\w+?)__(\w+?)__(\w+?)__.*?_vl(\d+)_rr(\d)", p.name); hits.setdefault((m[1], m[2], int(m[4]), int(m[5])), {})[m[3]] = p
    long = lambda d: 5.5 if d[:3] in ("cra", "rid") else 3 if d[:3] == "tom" else 1.6
    for i, (k, mics) in enumerate(sorted(hits.items())):
        if i % 3 != shard: continue
        x = {m: read(p) for m, p in mics.items()}; near = next(x[m] for m in ("kick", "top", "cl") if m in x).mean(1); a = max(0, start(near, .05) - 24); name = f"{k[0]}-{k[1]}_{k[2]}_{k[3]}"
        for m, y in x.items(): y = y[a:][: int(long(k[0]) * SR)].copy(); n = min(len(y), 4800); y[-n:] *= np.linspace(1, 0, n, dtype="f")[:, None]; np.save(out / f"{name}_{m}.npy", y); 
        info[name] = dict(mics=sorted(x), level=float(np.sqrt((sum(y[a:a + SR // 10].mean(1) if len(y) > a else 0 for y in x.values()) ** 2).mean())))
    (out / f"index{shard}.json").write_text(json.dumps(info)); print("drums", shard, len(info), "hits")
drums(int(sys.argv[4])) if sys.argv[1] == "drums" else tonal(sys.argv[1])
