"""How far is a rendered acoustic guitar from recorded acoustic guitar?

    .venv-ears/bin/python -m tools.ears.score <file-or-folder> [--glob '*-guitar.wav'] [--models clap,mert]

For every file (and for a folder, all files pooled) it prints, per model:
  MMD   RBF kernel distance (squared MMD x100; 0 = same, 200 = disjoint) of the
        file's 5 s windows to 716 GuitarSet windows, with the real-vs-real floor beside it: a held-out
        real player's windows, same count, against the other five players
        (median and 90th percentile over 200 draws).
  P     a linear probe's probability that a window is our engine, trained on
        GuitarSet takes vs our engine playing the same scores; beside it the
        held-out median for real takes and for our renders.
Read MMD against the floor: at or under the floor's 90th percentile means the
measure cannot tell it from a different real player on this guitar and mic.
See tools/ears/README.md for what the measure can and cannot separate.
"""

import argparse
import json
import sys
import numpy as np
from . import LAB
from . import clips as C
from .embed import embed
from .metrics import Space, kid, dist, probe_auc

SETS = LAB / "sets"


def _floor(m, real, sp, n, draws=200):
    f = LAB / "floors.json"
    cache = json.loads(f.read_text()) if f.exists() else {}
    k = f"{m}:{n}"
    if k not in cache:
        rng = np.random.default_rng(0)
        vals = []
        for _ in range(draws):
            p = rng.integers(6)
            own = np.flatnonzero(real["player"] == p)
            pick = rng.choice(own, min(n, len(own)), replace=False)
            vals.append(dist(sp, real[m][pick], real[m][real["player"] != p]))
        cache[k] = [float(np.median(vals)), float(np.percentile(vals, 90))]
        f.write_text(json.dumps(cache))
    return cache[k]


def _probe(m, real, ours):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    x = np.vstack([real[m], ours[m]])
    y = np.r_[np.zeros(len(real[m])), np.ones(len(ours[m]))]
    g = np.r_[real["stem"], ours["stem"]]
    auc, pred = probe_auc(x, y, g)
    clf = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=3000)).fit(x, y)
    return clf, float(np.median(pred[y == 0])), float(np.median(pred[y == 1])), auc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--models", default="clap,mert")
    ap.add_argument("--glob", default="*", help="file pattern inside a folder, e.g. '*-guitar.wav'")
    a = ap.parse_args()
    real = dict(np.load(SETS / "real.npz", allow_pickle=True))
    ours = dict(np.load(SETS / "ours.npz", allow_pickle=True))
    paths = C.files(a.target, a.glob)
    wins = {}
    for p in paths:
        x = C.load(p)
        st = C.active_windows(x, 12)
        if st:
            wins[p] = C.cut(x, st)
    if not wins:
        sys.exit("no playing 5 s windows found")
    rows = list(wins.items())
    if len(rows) > 1:
        rows.append((f"ALL ({len(rows)} files)", [w for v in wins.values() for w in v]))
    print(f"{'file':34s} {'model':5s} {'n':>3s} {'MMD':>7s} {'floor med/p90':>14s} {'x floor':>7s} {'P(ours)':>8s} {'real/ours':>10s}")
    for m in a.models.split(","):
        sp = Space(real[m])
        clf, pr, po, auc = _probe(m, real, ours)
        emb = {p: embed(m, w, C.SR) for p, w in wins.items()}
        for name, w in rows:
            e = emb[name] if name in emb else np.vstack(list(emb.values()))
            n = len(e)
            d = dist(sp, e, real[m]) if n > 1 else float("nan")
            fm, f90 = _floor(m, real, sp, n)
            pp = float(np.median(clf.predict_proba(e)[:, 1]))
            label = name if isinstance(name, str) else name.name
            print(f"{label[:34]:34s} {m:5s} {n:3d} {d:7.2f} {fm:6.2f}/{f90:6.2f} {d / f90:7.1f} {pp:8.2f} {pr:4.2f}/{po:4.2f}")
        print(f"   ({m}: probe held-out AUC real vs our engine on the same scores = {auc:.3f})")


if __name__ == "__main__":
    main()
