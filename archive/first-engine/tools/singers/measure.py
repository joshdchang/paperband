"""What singers do, and how much of it the hand-set line used to do.

    python -m tools.singers.measure

`table` turns phrases into note rows; the fit and the evaluation use it too.
"""

from collections import defaultdict
import pickle
import numpy as np
from . import gesture
from .corpus import HOP, LAB
from .gesture import AT


def marks(group):
    """A take's own full voice (90th percentile, as in carry.measured) and usual brightness."""
    v = [~np.isnan(r["midi"]) for r in group]
    level = np.concatenate([r["level"][k] for r, k in zip(group, v)])
    shine = np.concatenate([r["centre"][k] for r, k in zip(group, v)])
    return np.quantile(level, 0.9), (shine.mean(), max(shine.std(), 1e-3))


def table(rows=None, hop=HOP):
    """One dict per usable phrase: rows, context, extras and who sang it."""
    rows = rows if rows is not None else pickle.loads((LAB / "corpus.pkl").read_bytes())
    takes = defaultdict(list)
    for r in rows:
        takes[r["take"]].append(r)
    span = defaultdict(list)
    for r in rows:
        span[r["song"]] += [e["midi"] for e in r["notes"]]
    out, seen = [], set()
    for group in takes.values():
        if not any((~np.isnan(r["midi"])).any() for r in group):
            continue
        loud, bright = marks(group)
        for r in group:
            # The same file sits in more than one GTSinger folder: 134 of the 3,119 used here.
            mark = (r["singer"], r["index"], hash(r["level"].tobytes()))
            if mark in seen:
                continue
            seen.add(mark)
            if r["wrong"] > 0.34 or np.isnan(r["midi"]).all():
                continue
            y, more, slow, force, shine = gesture.read(r, hop, loud, bright)
            keep = np.array([m["ok"] for m in more])
            if keep.mean() < 0.6:
                continue
            notes = [(e["midi"], e["how"]) for e in r["notes"]]
            low, high = np.quantile(span[r["song"]], [0.05, 0.95])
            x = gesture.context(notes, [m["seconds"] for m in more], low, high)
            out.append(dict(x=x, y=y, more=more, keep=keep, raw=r, slow=slow, force=force, shine=shine, low=low, high=high, **{k: r[k] for k in ("set", "singer", "song", "take", "tech", "lang")}))
    return out


def quarter(v, q=(0.1, 0.5, 0.9), k=0):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return " / ".join(f"{x:.{k}f}" for x in np.quantile(v, q)) if len(v) else "-"


def moves(p):
    """Each change of pitch: size, 10 to 90% time, when it is half done, how far past it goes."""
    n = p["raw"]["notes"]
    for j in range(1, len(n)):
        if not (p["keep"][j] and p["keep"][j - 1]):
            continue
        step = n[j]["midi"] - n[j - 1]["midi"]
        d, e = p["more"][j]["seconds"], p["more"][j - 1]["seconds"]
        if abs(step) < 1 or d < 0.2 or e < 0.15:
            continue
        on = n[j]["on"]
        a, b = round((on - min(0.2, e * 0.6)) / HOP), round((on + min(0.3, d * 0.7)) / HOP)
        y = (p["slow"][a:b] - n[j - 1]["midi"]) / step
        past = np.flatnonzero(y > 0.9)
        if not len(past):
            continue
        hi = past[0]
        under = np.flatnonzero(y[:hi] < 0.1)
        lo = under[-1] if len(under) else np.nan
        half = np.flatnonzero(y[: hi + 1] < 0.5)
        yield step, (hi - lo) * HOP * 1e3, ((half[-1] if len(half) else 0) + a) * HOP * 1e3 - on * 1e3, (y[hi:].max() - 1) * abs(step) * 100, n[j]["how"]


def main():
    import json

    t = [p for p in table() if p["set"] != "vocadito"]
    print(len(t), "phrases,", sum(int(p["keep"].sum()) for p in t), "notes")
    m = [v for p in t for v in moves(p)]
    print("\n| change of pitch | count | 10 to 90% ms | half done, ms from the vowel | past the note, cents |\n| --- | ---: | ---: | ---: | ---: |")
    for name, lo, hi in (("up 1 to 2", 1, 2), ("up 3 to 4", 3, 4), ("up 5 to 7", 5, 7), ("up 8 or more", 8, 30), ("down 1 to 2", -2, -1), ("down 3 to 4", -4, -3), ("down 5 to 7", -7, -5), ("down 8 or more", -30, -8)):
        v = [q for q in m if lo <= q[0] <= hi]
        print(f"| {name} | {len(v)} | {quarter([q[1] for q in v])} | {quarter([q[2] for q in v])} | {quarter([q[3] for q in v])} |")
    firsts = [(p["y"][0], p["raw"]["notes"][0]["how"]) for p in t if p["keep"][0]]
    low = -np.array([y[AT["pitch"][:3]].min() for y, _ in firsts]) * 100
    print("\nphrase starts: from below by over 50 cents", f"{np.mean(low > 50):.0%}", "by over 150", f"{np.mean(low > 150):.0%}", "depth when so, cents", quarter(low[low > 50]))
    print("\n| note length | notes | no vibrato | depth cents, when there | starts after ms | rate Hz | last third over first |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for lo, hi in ((0.45, 0.7), (0.7, 1), (1, 1.5), (1.5, 2.5), (2.5, 9)):
        v = [(y[AT["shake"]] * 100, q) for p in t for y, q, k in zip(p["y"], p["more"], p["keep"]) if k and lo <= q["seconds"] < hi]
        deep = np.array([a.max() for a, _ in v])
        w = [x for x, z in zip(v, deep) if z > 8]
        print(f"| {lo} to {hi} s | {len(v)} | {np.mean(deep <= 8):.0%} | {quarter([a.max() for a, _ in w])} | {quarter([q['first_shake'] * 1e3 for _, q in w])} | {quarter([q['rate'] for _, q in w], k=1)} | {quarter([np.log2((a[3] + 1) / (a[0] + 1)) for a, _ in w], k=1)} |")
    print("\n| singer | notes | settled pitch sd, cents | scoop into phrases, cents | held notes without vibrato | vibrato depth | loudness of notes, dB 10 to 90 | range inside a note, dB | phrase end, cents |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    dbs = lambda f: 20 / 0.75 * np.log10(np.maximum(f, 0.03))
    for s in sorted({p["singer"] for p in t}):
        g = [p for p in t if p["singer"] == s]
        y = np.concatenate([p["y"][p["keep"]] for p in g])
        sec = np.array([q["seconds"] for p in g for q, k in zip(p["more"], p["keep"]) if k])
        sh = y[sec > 0.7][:, AT["shake"]].max(1) * 100
        f = dbs(y[:, AT["force"]])
        fi = np.array([-p["y"][0][AT["pitch"][:3]].min() * 100 for p in g if p["keep"][0]])
        en = [p["more"][-1]["after"][0] * 100 for p in g if p["keep"][-1]]
        se = np.median(y[:, AT["pitch"][5:10]], 1) * 100
        print(f"| {s} | {len(y)} | {np.subtract(*np.quantile(se, [0.84, 0.16])) / 2:.0f} | {quarter(fi)} | {np.mean(sh <= 8):.0%} | {quarter(sh[sh > 8])} | {np.subtract(*np.quantile(np.median(f, 1), [0.9, 0.1])):.1f} | {np.median(np.quantile(f, 0.9, 1) - np.quantile(f, 0.1, 1)):.1f} | {quarter(en)} |")
    # Loudness against height, place in the phrase, brightness and breath, inside each singer.
    rows = []
    for p in t:
        n = len(p["y"])
        mid = np.mean([e["midi"] for e in p["raw"]["notes"]])
        for j, (y, q, k) in enumerate(zip(p["y"], p["more"], p["keep"])):
            if k and n > 3:
                rows.append((p["singer"], dbs(np.median(y[AT["force"]])), p["raw"]["notes"][j]["midi"], p["raw"]["notes"][j]["midi"] - mid, j / (n - 1), y[AT["bright"]][1:4].mean(), q["clear"], q["tilt"], np.log(q["seconds"])))
    who = np.array([r[0] for r in rows])
    v = np.array([r[1:] for r in rows], float)
    v = v[:, :]
    for s in set(who):
        v[who == s] -= np.nanmean(v[who == s], 0)
    ok = np.isfinite(v).all(1) & (v[:, 0] > -20)
    v, who = v[ok], who[ok]
    slope = lambda a, b: (np.polyfit(v[:, a], v[:, b], 1)[0], np.corrcoef(v[:, a], v[:, b])[0, 1])
    print("\nloudness per semitone, dB: %.2f (r %.2f); against the phrase's own middle: %.2f (r %.2f)" % (*slope(1, 0), *slope(2, 0)))
    print("a 10 dB louder note: tilt above 2 kHz %+.1f dB (r %.2f), clearer voice %+.1f dB (r %.2f)" % (10 * slope(0, 6)[0], slope(0, 6)[1], 10 * slope(0, 5)[0], slope(0, 5)[1]))
    place = [np.mean(v[(np.abs(v[:, 3] + 0.5 - c) < 0.1), 0]) for c in (0.1, 0.3, 0.5, 0.7, 0.9)]
    print("loudness across a phrase, dB, fifths:", np.round(place, 1))
    last = np.array([p["more"][-1]["after"][5:] for p in t if p["keep"][-1]])
    print("level after the last vowel, dB at 0 30 70 120 200 ms (median):", np.round(np.median(dbs(last), 0), 1))
    clear = [(p["more"][-1]["clear"] - np.nanmedian([q["clear"] for q in p["more"]])) for p in t if len(p["more"]) > 3]
    print("clarity of a phrase's last note against its others, dB:", quarter(clear, k=1))
    g = json.loads((LAB / "evaluate.json").read_text())
    print("\n| 10th / middle / 90th | real | learned | old rules | real width over old |\n| --- | ---: | ---: | ---: | ---: |")
    for k in g[0]["rows"]:
        r = [f["rows"][k] for f in g if k in f["rows"]]
        q = {w: np.median([x[w] for x in r], 0) for w in ("real", "l", "r")}
        d = 2 if np.abs(q["real"]).max() < 3 else 0 if "cents" in k else 1
        print(f"| {k} | " + " | ".join(" / ".join(f"{a:.{d}f}" for a in q[w]) for w in ("real", "l", "r")) + f" | {(q['real'][2] - q['real'][0]) / max(q['r'][2] - q['r'][0], 1e-9):.1f} |")


if __name__ == "__main__":
    main()
