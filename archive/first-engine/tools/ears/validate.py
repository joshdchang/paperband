"""Validation and placement: floors, damage response, our renders, note level.

    .venv-ears/bin/python -m tools.ears.validate [--models clap,mert,ast,mfcc]

Writes lab/ears/validation.json and prints compact tables. KID is x1000.
"""

import argparse
import json
import numpy as np
from . import LAB
from .metrics import Space, kid, dist, frechet, probe_auc

SETS = LAB / "sets"


def load(name):
    f = SETS / f"{name}.npz"
    return dict(np.load(f, allow_pickle=True)) if f.exists() else None


def per_player(model, real, test, space, same_windows=False):
    """KID of test windows from player p against real windows of the other players."""
    ks, fs = [], []
    for p in range(6):
        ref = real[model][real["player"] != p]
        t = test[model][test["player"] == p] if (test["player"] >= 0).any() else test[model]
        if len(t) < 4:
            continue
        ks.append(dist(space, t, ref))
        fs.append(frechet(space.p(t)[:, :16], space.p(ref)[:, :16]))
    return np.array(ks), np.array(fs)


def probe(model, a, b):
    """AUC for telling set b from set a, folds grouped by take name."""
    x = np.vstack([a[model], b[model]])
    y = np.r_[np.zeros(len(a[model])), np.ones(len(b[model]))]
    g = np.r_[a["stem"], b["stem"]]
    return probe_auc(x, y, g)[0]


def main(models):
    real = load("real")
    ours = load("ours")
    sketch = load("sketch")
    res = {}
    for m in models:
        if m not in real:
            continue
        sp = Space(real[m])
        r = res[m] = {}
        fk, ff = per_player(m, real, real, sp)
        r["floor"] = dict(kid=fk.tolist(), fd=ff.tolist())
        # Player identity: how separable one real player is from the others.
        aucs = []
        for p in range(6):
            a = {k: v[real["player"] != p] for k, v in real.items()}
            b = {k: v[real["player"] == p] for k, v in real.items()}
            aucs.append(probe(m, a, b))
        r["floor_probe_auc"] = aucs
        for kind in ("comp", "solo"):
            sub = {k: v[real["kind"] == kind] for k, v in real.items()}
            fk2, _ = per_player(m, real, sub, sp)
            r[f"floor_{kind}"] = fk2.tolist()
        if ours is not None and m in ours:
            ok, of = per_player(m, real, ours, sp)
            r["ours"] = dict(kid=ok.tolist(), fd=of.tolist())
            for kind in ("comp", "solo"):
                sub = {k: v[ours["kind"] == kind] for k, v in ours.items()}
                r[f"ours_{kind}"] = per_player(m, real, sub, sp)[0].tolist()
            # matched windows only: real vs our render of the same moments
            r["probe_ours_vs_real"] = probe(m, {k: v[np.isin(real["stem"], ours["stem"])] for k, v in real.items()}, ours)
        if sketch is not None and m in sketch:
            r["sketch"] = {}
            for s in np.unique(sketch["stem"]):
                t = sketch[m][sketch["stem"] == s]
                r["sketch"][str(s)] = dict(n=len(t), kid=dist(sp, t, real[m]))
            r["sketch_all"] = dist(sp, sketch[m], real[m])
            r["probe_sketch_vs_real"] = probe(m, real, sketch)
        # Damage: same 30 real windows, clean vs damaged, each against the other players.
        dmg = {}
        clean = None
        for f in sorted(SETS.glob("damage-*.npz")):
            d = load(f.stem)
            if m not in d:
                continue
            if clean is None:
                keys = set(zip(d["stem"], d["start"]))
                sel = np.array([(s, a) in keys for s, a in zip(real["stem"], real["start"])])
                clean = {k: v[sel] for k, v in real.items()}
                r["damage_clean"] = per_player(m, real, clean, sp)[0].mean()
            dk, _ = per_player(m, real, d, sp)
            dmg[f.stem[len("damage-"):]] = dict(kid=float(dk.mean()), auc=probe(m, clean, d))
        r["damage"] = dmg
        # Note level (8 kHz band, 1 s from the onset)
        ng, ngo, nn, nno = (load(x) for x in ("notes-gs", "notes-gs-ours", "notes-nsynth", "notes-ours-nsynth"))
        if ng is not None and m in ng:
            spn = Space(np.vstack([ng[m], nn[m]]))
            n = r["notes"] = {}
            half = ng["player"] % 2 == 0
            n["gs_half_vs_half"] = dist(spn, ng[m][half], ng[m][~half])
            n["ours_matched_vs_gs"] = dist(spn, ngo[m], ng[m])
            n["ours_nsynth_vs_gs"] = dist(spn, nno[m], ng[m])
            n["nsynth_vs_gs"] = {str(i): dist(spn, nn[m][nn["player"] == i], ng[m]) for i in np.unique(nn["player"])}
            n["nsynth_instr_vs_rest"] = {str(i): dist(spn, nn[m][nn["player"] == i], nn[m][nn["player"] != i]) for i in np.unique(nn["player"])}
            n["ours_nsynth_vs_nsynth"] = dist(spn, nno[m], nn[m])
            n["probe_ours_vs_gs"] = probe(m, ng, ngo)
            n["probe_nsynth_vs_gs"] = probe(m, ng, nn)
            n["probe_oursnsynth_vs_nsynth"] = probe(m, nn, nno)
    (LAB / "validation.json").write_text(json.dumps(res, indent=1, default=float))
    report(res)


def report(res):
    for m, r in res.items():
        fl = np.array(r["floor"]["kid"])
        print(f"\n== {m}: MMD x100, RBF (lower = closer to real; 0 = same, 200 = disjoint) ==")
        print(f"floor real player vs other players: median {np.median(fl):.2f}  range {fl.min():.2f}..{fl.max():.2f}   player-ID probe AUC {np.mean(r['floor_probe_auc']):.2f}")
        if "ours" in r:
            o = np.array(r["ours"]["kid"])
            print(f"ours (same scores) vs other players: median {np.median(o):.2f}  range {o.min():.2f}..{o.max():.2f}   = {np.median(o) / np.median(fl):.1f}x floor   probe AUC ours-vs-real {r['probe_ours_vs_real']:.3f}")
            print(f"   comp: floor {np.median(r['floor_comp']):.2f} ours {np.median(r['ours_comp']):.2f}   solo: floor {np.median(r['floor_solo']):.2f} ours {np.median(r['ours_solo']):.2f}")
        if "sketch" in r:
            print(f"sketches vs all real: {r['sketch_all']:.2f}  probe AUC {r['probe_sketch_vs_real']:.3f}   " + "  ".join(f"{k[:14]}:{v['kid']:.1f}" for k, v in r["sketch"].items()))
        if r.get("damage"):
            print(f"damage (clean subset {r['damage_clean']:.2f}): " + "  ".join(f"{k}:{v['kid']:.2f}/{v['auc']:.2f}" for k, v in r["damage"].items()))
        if "notes" in r:
            n = r["notes"]
            print(f"notes: gs half-vs-half {n['gs_half_vs_half']:.2f} | nsynth instruments vs gs " + " ".join(f"{v:.1f}" for v in n["nsynth_vs_gs"].values()) + f" | ours matched vs gs {n['ours_matched_vs_gs']:.2f} | ours(nsynth pitches) vs gs {n['ours_nsynth_vs_gs']:.2f}")
            print(f"   nsynth instr vs other instr " + " ".join(f"{v:.1f}" for v in n["nsynth_instr_vs_rest"].values()) + f" | ours vs nsynth {n['ours_nsynth_vs_nsynth']:.2f} | probe AUC ours/gs {n['probe_ours_vs_gs']:.2f} nsynth/gs {n['probe_nsynth_vs_gs']:.2f} ours/nsynth {n['probe_oursnsynth_vs_nsynth']:.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="clap,mert,ast,mfcc")
    main(ap.parse_args().models.split(","))
