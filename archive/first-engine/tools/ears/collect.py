"""Window, match and embed every clip set; results cached under lab/ears/sets/.

    .venv-ears/bin/python -m tools.ears.collect real ours damage sketch [--models clap,mert]
    .venv-ears/bin/python -m tools.ears.collect variant:<name>

Sets
  real    GuitarSet mic takes (6 players x 60 takes), 2 windows each
  ours    our engine playing the same GuitarSet scores, windows at the same times
  damage  real windows (1 per comp take, every 3rd take = 30) with graded damage
  sketch  build/sketch/*-guitar.wav and lab/listen/Tracks/01 Acoustic.flac
"""

import argparse
import sys
import time
import numpy as np
from . import LAB, ROOT
from . import clips as C
from .damage import DAMAGE
from .embed import embed

SETS = LAB / "sets"
K = 2


def windows_for(stem):
    SETS.mkdir(parents=True, exist_ok=True)
    f = SETS / "windows.npz"
    if not hasattr(windows_for, "w"):
        windows_for.w = dict(np.load(f, allow_pickle=True)["w"].item()) if f.exists() else {}
    if stem not in windows_for.w:
        windows_for.w[stem] = C.active_windows(C.gs_real(stem), K)
        np.savez(f, w=np.array(windows_for.w, dtype=object))
    return windows_for.w[stem]


def save(name, clips, meta, models):
    SETS.mkdir(parents=True, exist_ok=True)
    out = SETS / f"{name}.npz"
    have = dict(np.load(out, allow_pickle=True)) if out.exists() else {}
    for m in models:
        t = time.time()
        have[m] = embed(m, clips, C.SR)
        print(f"{name} {m} {len(clips)} clips {time.time() - t:.0f}s", file=sys.stderr, flush=True)
    for k in meta[0]:
        have[k] = np.array([x[k] for x in meta])
    np.savez(out, **have)


def real_set(models):
    cl, meta = [], []
    for stem, player, kind in C.gs_index():
        x = C.gs_real(stem)
        st = windows_for(stem)
        for a, w in zip(st, C.cut(x, st)):
            cl.append(w)
            meta.append(dict(stem=stem, player=player, kind=kind, start=a))
    save("real", cl, meta, models)


def ours_set(models, variant="base", every=1, kind=None):
    cl, meta = [], []
    for i, (stem, player, k) in enumerate(C.gs_index()):
        if kind and k != kind:
            continue
        if i % every:
            continue
        y = C.gs_render(stem, variant)
        if y is None:
            continue
        st = windows_for(stem)
        if variant != "base":
            st = st[:1]  # variants: first window of each take only (CPU budget)
        for a, w in zip(st, C.cut(y, st)):
            cl.append(w)
            meta.append(dict(stem=stem, player=player, kind=k, start=a))
    save("ours" if variant == "base" else f"variant-{variant}", cl, meta, models)


def damage_stems():
    comp = [s for s in C.gs_index() if s[2] == "comp" and windows_for(s[0])]
    return comp[::3]


def damage_set(models):
    base = []
    for stem, player, kind in damage_stems():
        x = C.gs_real(stem)
        a = windows_for(stem)[0]
        base.append((stem, player, a, x[a : a + int(C.WIN * C.SR)]))
    for name, (f, levels) in DAMAGE.items():
        for lev in levels:
            cl, meta = [], []
            for stem, player, a, w in base:
                cl.append(C.loudnorm(f(w, lev)))
                meta.append(dict(stem=stem, player=player, kind="comp", start=a, level=lev))
            save(f"damage-{name}-{lev}", cl, meta, models)


def sketch_set(models):
    paths = sorted((ROOT / "build" / "sketch").glob("*-guitar.wav")) + [ROOT / "lab" / "listen" / "Tracks" / "01 Acoustic.flac"]
    cl, meta = [], []
    for p in paths:
        x = C.load(p)
        st = C.active_windows(x, 30)
        for a, w in zip(st, C.cut(x, st)):
            cl.append(w)
            meta.append(dict(stem=p.stem, player=-1, kind="sketch", start=a))
    save("sketch", cl, meta, models)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("sets", nargs="+")
    ap.add_argument("--models", default="clap,mert")
    ap.add_argument("--every", type=int, default=1)
    a = ap.parse_args()
    models = a.models.split(",")
    for s in a.sets:
        if s == "real":
            real_set(models)
        elif s == "ours":
            ours_set(models)
        elif s == "damage":
            damage_set(models)
        elif s == "sketch":
            sketch_set(models)
        elif s == "notes":
            pass
        elif s.startswith("variant:"):
            ours_set(models, s.split(":", 1)[1], a.every, kind="comp")


NOTE = 1.0


def band16(x):
    """NSynth is 16 kHz: every note set is limited to the same 8 kHz band."""
    import librosa
    y = librosa.resample(librosa.resample(x, orig_sr=C.SR, target_sr=16000, res_type="soxr_hq"), orig_sr=16000, target_sr=C.SR, res_type="soxr_hq")
    return np.pad(y, (0, max(0, int(NOTE * C.SR) - len(y))))[: int(NOTE * C.SR)].astype("f")


def isolated_gs_notes():
    from .diag import notes as ann
    out = []
    for stem, player, kind in C.gs_index():
        ns = ann(stem)
        st = np.array([n[0] for n in ns])
        for t, d, m, s in ns:
            if 40 <= round(m) <= 84 and d > 0.5 and np.sum((st > t - 0.3) & (st < t + NOTE)) == 1:
                out.append((stem, player, t, round(m)))
    return out


def notes_sets(models):
    import json
    meta = json.loads((ROOT / "assets/nsynth/guitar_acoustic/nsynth-test/examples.json").read_text())
    cl, mt = [], []
    for p in sorted((ROOT / "assets/nsynth/guitar_acoustic/nsynth-test/audio").glob("*.wav")):
        m = meta[p.stem]
        if 40 <= m["pitch"] <= 84:
            cl.append(C.loudnorm(band16(C.load(p))))
            mt.append(dict(stem=p.stem, player=int(p.stem.split("_")[2].split("-")[0]), kind="nsynth", start=m["pitch"]))
    save("notes-nsynth", cl, mt, models)
    cl, mt = [], []
    for p in sorted((ROOT / "build/ears/nsynth-ours").glob("*.wav")):
        cl.append(C.loudnorm(band16(C.load(p))))
        mt.append(dict(stem=p.stem, player=-1, kind="ours", start=meta[p.stem]["pitch"]))
    save("notes-ours-nsynth", cl, mt, models)
    iso = isolated_gs_notes()
    for name, get in (("notes-gs", C.gs_real), ("notes-gs-ours", C.gs_render)):
        cl, mt = [], []
        cache = {}
        for stem, player, t, m in iso:
            if stem not in cache:
                cache = {stem: get(stem)}
            x = cache[stem]
            if x is None:
                continue
            a = int((t - 0.02) * C.SR)
            cl.append(C.loudnorm(band16(x[a : a + int(NOTE * C.SR)])))
            mt.append(dict(stem=stem, player=player, kind="note", start=m))
        save(name, cl, mt, models)


if __name__ == "__main__" and "notes" in sys.argv:
    notes_sets(sys.argv[sys.argv.index("--models") + 1].split(",") if "--models" in sys.argv else ["clap", "mert"])


def impose_sets(models):
    from .damage import IMPOSE
    for name, f in IMPOSE.items():
        cl, meta = [], []
        for stem, player, kind in damage_stems():
            x = C.gs_real(stem)
            a = windows_for(stem)[0]
            cl.append(C.loudnorm(f(x[a : a + int(C.WIN * C.SR)])))
            meta.append(dict(stem=stem, player=player, kind="comp", start=a))
        save(f"impose-{name}", cl, meta, models)
    for name in ("real_plate", "real_chain"):  # rendered by tools.ears.render impose
        cl, meta = [], []
        for stem, player, kind in damage_stems():
            y = C.gs_render(stem, name)
            if y is None:
                continue
            a = windows_for(stem)[0]
            cl.append(C.loudnorm(y[a : a + int(C.WIN * C.SR)]))
            meta.append(dict(stem=stem, player=player, kind="comp", start=a))
        save(f"impose-{name}", cl, meta, models)


if __name__ == "__main__" and "impose" in sys.argv:
    impose_sets(sys.argv[sys.argv.index("--models") + 1].split(",") if "--models" in sys.argv else ["clap", "mert"])
