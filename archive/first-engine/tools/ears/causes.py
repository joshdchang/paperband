"""Rank causes: how much does changing one property of our render move the distance?

    .venv-ears/bin/python -m tools.ears.causes [--models clap,mert]

For each variant set (lab/ears/sets/variant-*.npz, one window per even comp take)
it compares with the base render at exactly the same windows:
  dKID   change in KID to real (held-out-player reference, averaged over players);
         negative = closer to real
  dP     change in the mean probability, from a probe trained on the other takes
         (real vs our base engine), that a window is ours; negative = more real
  gap%   share of the base-to-floor KID gap that the change closes
Also prints the 'impose' sets: real windows given one of our properties.
"""

import argparse
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from . import LAB
from .metrics import Space, kid, dist

SETS = LAB / "sets"


def load(n):
    return dict(np.load(SETS / f"{n}.npz", allow_pickle=True))


def sel(d, mask):
    return {k: v[mask] for k, v in d.items()}


def pp_kid(m, real, test, sp):
    out = []
    for p in range(6):
        t = test[m][test["player"] == p]
        if len(t) >= 4:
            out.append(dist(sp, t, real[m][real["player"] != p]))
    return float(np.mean(out))


def main(models):
    real, ours = load("real"), load("ours")
    variants = sorted(f.stem[len("variant-"):] for f in SETS.glob("variant-*.npz"))
    res = {}
    for m in models:
        sp = Space(real[m])
        floor = []
        for p in range(6):
            floor.append(dist(sp, real[m][real["player"] == p], real[m][real["player"] != p]))
        floor = float(np.median(floor))
        r = res[m] = {"floor": floor, "variants": {}}
        for v in variants:
            d = load(f"variant-{v}")
            if m not in d:
                continue
            keys = set(zip(d["stem"], d["start"]))
            b = sel(ours, np.array([(s, a) in keys for s, a in zip(ours["stem"], ours["start"])]))
            held = set(d["stem"])
            # probe trained on takes the variant does not contain
            tr_r = sel(real, ~np.isin(real["stem"], list(held)))
            tr_o = sel(ours, ~np.isin(ours["stem"], list(held)))
            clf = make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=3000))
            clf.fit(np.vstack([tr_r[m], tr_o[m]]), np.r_[np.zeros(len(tr_r[m])), np.ones(len(tr_o[m]))])
            kb, kv = pp_kid(m, real, b, sp), pp_kid(m, real, d, sp)
            pb, pv = clf.predict_proba(b[m])[:, 1].mean(), clf.predict_proba(d[m])[:, 1].mean()
            # share of the mean real->ours offset (standardised space) the change removes
            rz = sp.z(real[m][np.isin(real["stem"], list(held))]).mean(0)
            u = sp.z(b[m]).mean(0) - rz
            axis = 1 - (sp.z(d[m]).mean(0) - rz) @ u / (u @ u)
            r["variants"][v] = dict(base=kb, kid=kv, dkid=kv - kb, gap=(kb - kv) / (kb - floor), axis=float(axis), p_base=float(pb), p=float(pv), dp=float(pv - pb), n=len(d[m]))
        imp = {}
        for f in sorted(SETS.glob("impose-*.npz")):
            d = load(f.stem)
            if m not in d:
                continue
            keys = set(zip(d["stem"], d["start"]))
            c = sel(real, np.array([(s, a) in keys for s, a in zip(real["stem"], real["start"])]))
            o = sel(ours, np.array([(s, a) in keys for s, a in zip(ours["stem"], ours["start"])]))
            u = sp.z(o[m]).mean(0) - sp.z(c[m]).mean(0)
            toward = (sp.z(d[m]).mean(0) - sp.z(c[m]).mean(0)) @ u / (u @ u)
            imp[f.stem[len("impose-"):]] = dict(clean=pp_kid(m, real, c, sp), kid=pp_kid(m, real, d, sp), toward_ours=float(toward), to_ours=dist(sp, o[m], d[m]), clean_to_ours=dist(sp, o[m], c[m]))
        r["impose"] = imp
    (LAB / "causes.json").write_text(json.dumps(res, indent=1, default=float))
    for m, r in res.items():
        print(f"\n== {m}  (real-vs-real floor MMD {r['floor']:.2f}) ==")
        print(f"{'variant':16s} {'base':>6s} {'MMD':>6s} {'dMMD':>6s} {'gap%':>5s} {'axis%':>6s} {'P base':>6s} {'P':>5s} {'dP':>6s}")
        for v, x in sorted(r["variants"].items(), key=lambda kv: kv[1]["dkid"]):
            print(f"{v:16s} {x['base']:6.2f} {x['kid']:6.2f} {x['dkid']:+6.2f} {100 * x['gap']:5.0f} {100 * x['axis']:6.0f} {x['p_base']:6.2f} {x['p']:5.2f} {x['dp']:+6.2f}")
        for v, x in r["impose"].items():
            print(f"impose {v:12s} to real {x['clean']:.2f} -> {x['kid']:.2f} | to ours {x['clean_to_ours']:.2f} -> {x['to_ours']:.2f} | moves {100 * x['toward_ours']:.0f}% along real->ours offset")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="clap,mert")
    main(ap.parse_args().models.split(","))
