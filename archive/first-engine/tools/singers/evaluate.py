"""Whole singers and whole songs held out.

    python -m tools.singers.evaluate

For each singer or song in turn the model is learned without them, then sings
their notes. The line it draws and the line the old rules drew go through the
same reading as the real performance. Onsets are the singer's own here,
because only a few songs have a page to be late against (see timing.py).
"""

from concurrent.futures import ProcessPoolExecutor
import json
import numpy as np
from scipy.stats import wasserstein_distance
from . import gesture
from .corpus import HOP, LAB
from .gesture import AT
from .singer import Singer

DRAWS = 6
MOST = 60
ONLY = ()


class Steady(Singer):
    def _onsets(self, due, lips, rng):
        return due


def page(p):
    """A phrase as a sketch would ask for it, starting at 0.5 s."""
    e = p["raw"]["notes"]
    t0 = e[0]["on"] - 0.5
    ends = [f["on"] for f in e[1:]] + [e[-1]["off"]]
    return [(f["on"] - t0, f["midi"], b - f["on"], f["how"] is not None or p["set"] == "vocadito") for f, b in zip(e, ends)], t0


def reread(pitch, force, notes, loud):
    """Read a drawn line exactly as a recording is read."""
    amp = np.maximum(force, 0) ** (1 / 0.75)
    ph = dict(midi=np.where(force > 0.03, pitch, np.nan), level=20 * np.log10(amp + 1e-6), centre=np.zeros(len(pitch)), clear=np.zeros(len(pitch)), tilt=np.zeros(len(pitch)),
              notes=[dict(on=a, due=a, long=d, off=a + d, lips=a, midi=m, how=None) for a, m, d, _ in notes])
    if np.isnan(ph["midi"]).all():
        return None
    y, more, slow, f, _ = gesture.read(ph, HOP, loud, (0.0, 1.0))
    return dict(y=y, more=more, slow=slow, force=f, keep=np.array([m["ok"] for m in more]))


def features(got, notes):
    """The measured quantities a listener would call phrasing. Pitch in cents, loudness in dB."""
    out = {}
    put = lambda k, v: out.setdefault(k, []).append(float(v))
    y = got["y"]
    p, f, s = y[:, AT["pitch"]] * 100, y[:, AT["force"]], y[:, AT["shake"]] * 100
    db = 20 / 0.75 * np.log10(np.maximum(f, 0.03))
    n = len(notes)
    for j, (_, m, d, _) in enumerate(notes):
        if not got["keep"][j]:
            continue
        step = m - notes[j - 1][1] if j else 0
        if j == 0:
            put("pitch at a phrase's first vowel, cents", p[j, 0])
        elif step >= 1:
            put("pitch at the vowel after a rise, cents", p[j, 0])
            put("pitch 90 ms after a rise, cents", np.interp(0.09, gesture.places(d), p[j]))
        elif step <= -1:
            put("pitch at the vowel after a fall, cents", p[j, 0])
            put("pitch 90 ms after a fall, cents", np.interp(0.09, gesture.places(d), p[j]))
        else:
            put("dip into a repeated note, cents", p[j, :4].min())
        put("settled pitch against the page, cents", np.median(p[j, 5:10]))
        if d > 0.5:
            put("slope across a held note, cents", p[j, 9] - p[j, 6])
            put("vibrato depth on a held note, cents", s[j].max())
            put("held note without vibrato", s[j].max() < 8)
        put("loudest point in a note, 0 to 1", db[j].argmax() / 13)
        put("range inside a note, dB", np.quantile(db[j], 0.9) - np.quantile(db[j], 0.1))
        put("dip at the start of a syllable, dB", db[j, 0] - db[j].max())
        put("loudness of a note, dB", 20 / 0.75 * np.log10(max(np.median(f[j]), 0.03)))
        if j and got["keep"][j - 1]:
            put("loudness step between notes, dB", 20 / 0.75 * np.log10(max(np.median(f[j]), 0.03) / max(np.median(f[j - 1]), 0.03)))
        if j == n - 1:
            put("pitch at the end of a phrase, cents", got["more"][j]["after"][0] * 100)
            put("level at the end of a phrase, dB", 20 / 0.75 * np.log10(max(got["more"][j]["after"][5], 0.03)))
    return out


def merge(into, new):
    for k, v in new.items():
        into.setdefault(k, []).extend(v)


def score(real, draws, ok):
    """Energy score: how far the draws land from the truth, less how far apart they are. And one draw's miss."""
    x = np.stack(draws)[:, ok]
    far = np.sqrt(np.mean((x - real[ok]) ** 2, 1))
    k = len(x)
    apart = [np.sqrt(np.mean((x[i] - x[j]) ** 2)) for i in range(k) for j in range(i)]
    return far.mean() - 0.5 * np.mean(apart) * 1.0, far.mean(), np.sqrt(np.mean((x.mean(0) - real[ok]) ** 2)), np.std(real[ok]), np.mean(x.std(1))


def fold(task):
    import pickle

    from . import before
    from .fit import learn
    from .timing import learn as clock

    # The old rules at a tenth of audio rate: same curves, ten times quicker.
    before.SR = 4800
    kind, name = task
    t = pickle.loads((LAB / "table.pkl").read_bytes())
    field = "singer" if kind != "crowd" else "set"
    test = [p for p in t if p[field] == name]
    train = [p for p in t if p[field] != name and p["set"] != "vocadito"]
    if ONLY:
        train = [p for p in train if p["lang"] in ONLY]
    m = learn(train)
    m.update(clock(), late_wait=np.zeros(2))
    s = Steady({k: np.asarray(v) for k, v in m.items()})
    rng = np.random.default_rng(5)
    test = [p for p in test if len(p["y"]) >= 3]
    test = [test[i] for i in rng.permutation(len(test))[:MOST]]
    others = [p for p in train if len(p["y"]) >= 3]
    others = [others[i] for i in rng.permutation(len(others))[:400]]
    feat = dict(real={}, learned={}, rules={}, others={})
    direct = {k: [] for k in ("learned", "rules")}
    for p in others:
        merge(feat["others"], features(p, page(p)[0]))
    # One held-out performer keeps one temper through a draw, as a singer does.
    owns = [s.someone(rng) for _ in range(DRAWS)]
    for i, p in enumerate(test):
        notes, t0 = page(p)
        merge(feat["real"], features(p, notes))
        long = notes[-1][0] + notes[-1][2] + 0.4
        grid = np.arange(int(long / HOP))
        at = grid + round(t0 / HOP)
        inside = (at >= 0) & (at < len(p["slow"]))
        a, b = round((notes[0][0]) / HOP), min(len(grid), round((notes[-1][0] + notes[-1][2]) / HOP))
        ok = inside & (grid >= a) & (grid < b)
        raw = p["raw"]["midi"][np.clip(at, 0, len(p["slow"]) - 1)]
        real_f = p["force"][np.clip(at, 0, len(p["slow"]) - 1)]
        clean = ok & ~np.isnan(raw) & (np.abs(raw - np.interp(grid * HOP, [q[0] for q in notes], [q[1] for q in notes])) < 7)
        got = dict(learned=[], rules=[])
        for k in range(DRAWS):
            u = s.perform([notes], long, np.random.default_rng([i, k]), own=owns[k])
            got["learned"].append((u.pitch[: len(grid)], u.force[: len(grid)]))
            r = before.rules([notes], round(long * 4800), seed=1000 * i + k, steady=True)
            got["rules"].append((r.pitch[::24][: len(grid)], r.effort[::24][: len(grid)]))
        for who, d in got.items():
            if clean.sum() > 40:
                direct[who].append(np.r_[score(np.nan_to_num(raw) * 100, [q[0] * 100 for q in d], clean), score(real_f, [q[1] for q in d], ok)])
            for q in d[:3]:
                z = reread(q[0], q[1], notes, 0.0)
                if z:
                    merge(feat[who], features(z, notes))
    # The learned line sits on the scale of a take's full voice. The rules' own is set the same way.
    row = {}
    for k, v in feat["real"].items():
        if len(v) < 15:
            continue
        q = lambda w: [float(a) for a in np.quantile(feat[w][k], [0.1, 0.5, 0.9])]
        row[k] = dict(learned=wasserstein_distance(v, feat["learned"][k]), rules=wasserstein_distance(v, feat["rules"][k]), others=wasserstein_distance(v, feat["others"][k]), real=q("real"), l=q("learned"), r=q("rules"), n=len(v))
    return dict(kind=kind, name=name, rows=row, direct={k: np.mean(v, 0).tolist() for k, v in direct.items()}, wins=float(np.mean(np.array(direct["learned"])[:, 0] < np.array(direct["rules"])[:, 0])), wins_f=float(np.mean(np.array(direct["learned"])[:, 5] < np.array(direct["rules"])[:, 5])))


def main():
    import pickle

    t = pickle.loads((LAB / "table.pkl").read_bytes())
    who = sorted({(p["set"], p["singer"]) for p in t if p["set"] != "vocadito"})
    tasks = [("singer" if s == "gtsinger" else "song", n) for s, n in who] + [("crowd", "vocadito")]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(fold, tasks))
    (LAB / "evaluate.json").write_text(json.dumps(got))
    show(got)


def show(got):
    keys = list(got[0]["rows"])
    print("| | learned | hand-set | other singers | learned closer |\n| --- | ---: | ---: | ---: | ---: |")
    for k in keys:
        r = [g["rows"][k] for g in got if k in g["rows"]]
        if len(r) < 4:
            continue
        m = [np.mean([x[c] for x in r]) for c in ("learned", "rules", "others")]
        print(f"| {k} | " + " | ".join(f"{v:.2f}" if v < 10 else f"{v:.0f}" for v in m) + f" | {sum(x['learned'] < x['rules'] for x in r)} of {len(r)} |")
    print("\n| held out | pitch, learned | pitch, hand-set | phrases won | loudness, learned | loudness, hand-set | phrases won |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for g in got:
        a, b = g["direct"]["learned"], g["direct"]["rules"]
        print(f"| {g['name']} | {a[0]:.0f} | {b[0]:.0f} | {g['wins']:.0%} | {a[5]:.3f} | {b[5]:.3f} | {g['wins_f']:.0%} |")
    names = ["energy", "one draw", "mean of draws", "real spread", "drawn spread"]
    for w in ("learned", "rules"):
        v = np.mean([g["direct"][w] for g in got], 0)
        print(w, {n: round(float(x), 1) for n, x in zip(names, v[:5])}, {n: round(float(x), 3) for n, x in zip(names, v[5:])})


if __name__ == "__main__":
    main()
