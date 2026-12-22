"""Play GuitarSet's own annotated performances through our guitar engine.

Run with the project environment (it needs the native DSP kernel):
    .venv/bin/python -m tools.ears.render [--variant NAME] [--limit N] [stems...]

The renderer takes from GuitarSet only what a score would carry: for every
string, the note, its onset and its end. Loudness per strum is estimated from
the real take's level at each attack, and down/up from the order the strings
were struck. Everything that makes the sound (string, body, pick, room, the
sketch engine's mix chain) is ours. So a real take and its render share
notes, timing, voicing and dynamics, and differ in sound.

Variants are causal experiments: each one changes one thing in our render
without editing tools/ice or tools/sketch (they monkeypatch or post-process).
"""

import argparse
import json
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
from soundings.dsp import db, band, put, room
from tools.tide.model import fx, bell, shelf, comp, level
from tools.ice import maple_voice
from tools.ice.maple import Pluck
from tools.sketch.engine import STANDARD

ROOT = Path(__file__).resolve().parents[2]
ANN = ROOT / "assets" / "guitarset" / "annotation"
MIC = ROOT / "assets" / "guitarset" / "mic"
OUT = ROOT / "build" / "ears" / "r2"
SR = 48000


def score(stem):
    d = json.loads((ANN / f"{stem}.jams").read_text())
    notes = []
    for a in d["annotations"]:
        if a["namespace"] != "note_midi":
            continue
        s = int(a["annotation_metadata"]["data_source"])
        for x in a["data"]:
            notes.append((x["time"], x["duration"], x["value"], s))
    notes.sort()
    return notes, d["file_metadata"]["duration"]


def strums(notes, window=0.05):
    groups = []
    for n in notes:
        if groups and n[0] - groups[-1][0][0] < window:
            groups[-1].append(n)
        else:
            groups.append([n])
    return groups


def attack_levels(stem, groups):
    """Level of the real take just after each strum, in dB relative to the take."""
    x, sr = sf.read(MIC / f"{stem}_mic.wav", dtype="float32")
    out = []
    for g in groups:
        a = int(g[0][0] * sr)
        seg = x[a : a + int(0.04 * sr)]
        out.append(10 * np.log10(np.mean(seg**2) + 1e-10) if len(seg) else -80.0)
    out = np.array(out)
    return out - np.median(out)


def plucks(stem, quantise_time=0.0, exact_pitch=False):
    notes, dur = score(stem)
    groups = strums(notes)
    lev = attack_levels(stem, groups)
    out, lifts = [], []
    state = [None] * 6
    for g, L in zip(groups, lev):
        strings = [n[3] for n in g]
        down = len(g) < 2 or np.corrcoef(np.arange(len(g)), strings)[0, 1] >= 0
        force = float(np.clip(0.62 + L / 22.0, 0.28, 1.1))
        new = list(state)
        for t, d, m, s in g:
            new[s] = round(m)
        if state != new and any(state):
            lifts.append((g[0][0] - 0.08, force, tuple(state), tuple(new)))
        state = new
        for t, d, m, s in g:
            pitch = m if exact_pitch else round(m)
            if quantise_time:
                t = round(t / quantise_time) * quantise_time
            w = 1.0 if len(g) < 3 else 0.85 + 0.3 * np.random.default_rng(int(t * 1e4) + s).random()
            out.append([s, pitch, bool(down), min(1.2, force * w), t, t + d, 0.07, 0.0])
    # A string stops when the same string is struck again.
    per = {}
    for p in out:
        per.setdefault(p[0], []).append(p)
    for line in per.values():
        line.sort(key=lambda p: p[4])
        for a, b in zip(line, line[1:]):
            if b[4] < a[5]:
                a[5], a[6] = b[4] + 0.009, 0.022
    ps = [Pluck(*p) for p in out if p[5] > p[4] + 0.03]
    ps.sort(key=lambda p: p.start)
    return ps, lifts, dur


def chain(take, n, wet=1.0, seed=0, rt=1.3, size=0.74):
    """The sketch engine's guitar mix chain (tools/sketch/engine.py guitar()), copied."""
    y = np.zeros((n, 2), "f")
    put(y, take, 0, 0, -0.12)
    direct = fx(band(y, 67, 15800), bell(231, 0.14), bell(453, -1.39), bell(1764, -1.19), shelf(7610, -1.9))
    near = np.zeros_like(direct)
    for dt, lev, p in [(0.0067, -20.0, -0.68), (0.0131, -21.0, 0.7), (0.0215, -20.3, -0.44), (0.038, -23, 0.42)]:
        put(near, direct[:, ::-1], dt, lev, p)
    y = direct + wet * (band(near, 110, 9520) + 0.9 * room(direct, rt, size, 6900))
    y *= db(-19.5 - level(y))
    return fx(y, comp(-18, 1.6, 25, 111))


VARIANTS = {}


def variant(f):
    VARIANTS[f.__name__] = f
    return f


@variant
def base(ctx):
    return ctx


# The engine's modal kernel refuses a partial at or above Nyquist, which stiff
# wound strings reach above about fret 12 (GuitarSet plays low E at fret 14).
# Partials above 22 kHz are dropped: inaudible, and removed at 44.1 kHz anyway.
NYQUIST = (
    "    f = k * fund * np.sqrt(1 + stiff * (k**2 - 1))\n",
    "    f = k * fund * np.sqrt(1 + stiff * (k**2 - 1))\n    k = k[f < 0.46 * SR]\n    f = f[: len(k)]\n",
)


def patched_voice(edits):
    """A private copy of tools/ice/maple_voice with source edits applied.

    Each edit is (old, new) and must match exactly once, so a change in the
    engine source fails loudly instead of silently testing nothing."""
    import inspect
    import types
    src = inspect.getsource(maple_voice)
    for old, new in edits:
        if src.count(old) != 1:
            raise ValueError(f"edit does not match once: {old[:60]!r}")
        src = src.replace(old, new)
    mod = types.ModuleType("maple_voice_patched")
    mod.__dict__.update({"__package__": "tools.ice", "__name__": "tools.ice.maple_voice_patched"})
    exec(compile(src, "maple_voice_patched", "exec"), mod.__dict__)
    return mod


def render(stem, name="base", out=OUT):
    ctx = dict(quantise_time=0.0, exact_pitch=False, wet=1.0, post=None, edits=[], plucks=None, rt=1.3, size=0.74)
    ctx = VARIANTS[name](ctx)
    ps, lifts, dur = plucks(stem, ctx["quantise_time"], ctx["exact_pitch"])
    if ctx["plucks"]:
        ps = ctx["plucks"](ps)
    n = round((dur + 1.0) * SR)
    mv = patched_voice([NYQUIST] + ctx["edits"])
    mv.OPEN = tuple(STANDARD)
    take = mv.render_hand(ps, lifts, n, 0, [])
    y = chain(take, n, ctx["wet"], rt=ctx["rt"], size=ctx["size"])
    if ctx["post"]:
        y = ctx["post"](y)
    dst = out / name
    dst.mkdir(parents=True, exist_ok=True)
    sf.write(dst / f"{stem}.wav", y.astype("f"), SR, subtype="PCM_24")
    return dst / f"{stem}.wav"


def stems(kind="comp"):
    return sorted(p.stem[: -len("_mic")] for p in MIC.glob(f"*_{kind}_mic.wav"))


def nsynth_notes():
    """Our engine playing each NSynth acoustic-guitar note (pitch 40-84) alone."""
    meta = json.loads((ROOT / "assets/nsynth/guitar_acoustic/nsynth-test/examples.json").read_text())
    dst = OUT.parent / "nsynth-ours"
    dst.mkdir(parents=True, exist_ok=True)
    for name, m in sorted(meta.items()):
        if not name.startswith("guitar_acoustic") or not 40 <= m["pitch"] <= 84:
            continue
        p = m["pitch"]
        s = max(i for i, o in enumerate(STANDARD) if o <= p and (p - o <= 12 or i == 5))
        if p - STANDARD[s] > 12:
            s = 5
        force = 0.3 + 0.7 * (m["velocity"] - 25) / 102
        n = round(4.0 * SR)
        rng = np.random.default_rng(hash(name) % 2**32)
        ps = [Pluck(s, p, True, force, 0.05, 3.0 + rng.uniform(0, 0.4), 0.3, 0.0)]
        maple_voice.OPEN = tuple(STANDARD)
        take = maple_voice.render_hand(ps, [], n, 0, [])
        y = chain(take, n)
        sf.write(dst / f"{name}.wav", y[int(0.05 * SR) - 200 :].astype("f"), SR, subtype="PCM_24")


def impose_real(stems):
    """Real takes pushed through our body plate, and through our mix chain."""
    from tools.ice.maple_voice import plate
    from scipy import signal as ss
    for stem in stems:
        x, sr = sf.read(MIC / f"{stem}_mic.wav", dtype="float32")
        x = ss.resample_poly(x, 160, 147).astype("f")  # 44.1 -> 48 kHz
        for name, f in (("real_plate", lambda z: ss.oaconvolve(z, plate(0))[: len(z)]),
                        ("real_chain", lambda z: chain(z.astype("f"), len(z)))):
            dst = OUT / name
            dst.mkdir(parents=True, exist_ok=True)
            y = f(x)
            sf.write(dst / f"{stem}.wav", np.asarray(y, "f"), SR, subtype="PCM_24")


if __name__ == "__main__":
    import tools.ears.variants  # noqa: F401  registers the causal experiments

    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="base")
    ap.add_argument("--kind", default="comp")
    ap.add_argument("--every", type=int, default=1, help="take every k-th stem")
    ap.add_argument("--nsynth", action="store_true")
    ap.add_argument("stems", nargs="*")
    a = ap.parse_args()
    if a.stems and a.stems[0] == "impose":
        impose_real(a.stems[1:])
        sys.exit()
    if a.nsynth:
        nsynth_notes()
        sys.exit()
    todo = a.stems or stems(a.kind)[:: a.every]
    for i, s in enumerate(todo):
        if (OUT / a.variant / f"{s}.wav").exists():
            continue
        import tools.ears.render as R  # the module the variants registered into
        R.render(s, a.variant)
        if i % 10 == 0:
            print(a.variant, i, len(todo), file=sys.stderr, flush=True)
