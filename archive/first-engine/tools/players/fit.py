"""Learn a hand from GuitarSet.

    python -m tools.players.fit         writes tools/players/hand.json

Only songs with a straight beat are used: the swung ones have no even place to
measure from. A stroke more than WILD from every place in the beat was meant
for somewhere else, and is left out of the timing.
"""

import json
import numpy as np
from scipy import optimize
from .guitarset import ROOT, load
from .hand import PATH, covariance, place

LEVELS = ROOT / "lab/players/levels.npz"
WILD = 0.045
# Strings scatter about an even sweep. REAL ms of that is in the recording as
# well (sweep.py), so it is the hand's. The rest, MARK ms for one onset, is the
# annotation. The two happen to be the same size.
REAL = 2.1
MARK = 2.1
# Annotation error of a whole stroke, ms^2: what the annotated time and the
# microphone's own attack do not share. One string, then two or more.
STROKE = (40.0, 17.0)


def rows(takes):
    """One row per stroke, with everything the measurements need."""
    with np.load(LEVELS) as z:
        level = {t.name: {k: z[f"{t.name}/{k}"] for k in ("level", "odd", "even")} for t in takes}
    out = []
    for t in takes:
        index = {id(n): i for i, n in enumerate(t.notes)}
        part = []
        for s in t.strokes:
            notes = sorted(s.notes, key=lambda n: n.string)
            i = [index[id(n)] for n in notes]
            k = np.array([n.string for n in notes])
            on = np.array([n.onset for n in notes]) * 1e3
            strum = len(k) >= 3
            slope = np.polyfit(k, on, 1)[0] if len(k) > 1 else np.nan
            down = slope > 0
            # Three strings with no order to them are plucked by three fingers.
            strum = strum and s.down is not None
            db = level[t.name]["level"][i]
            slot = round(s.grid * 4) % 16 / 4
            part.append(
                dict(
                    take=t.name,
                    player=t.player,
                    bpm=t.bpm,
                    time=s.grid * 60 / t.bpm,
                    slot=slot,
                    bar=int(round(s.grid * 4) // 16),
                    kind=("down" if down else "up") if strum else "pluck",
                    where=place(slot),
                    strings=k,
                    on=on,
                    grip=s.grip,
                    offset=(s.offset - t.lag) * 1e3 if abs(s.offset - t.lag) < WILD else np.nan,
                    slope=slope,
                    db=db,
                    odd=level[t.name]["odd"][i],
                    even=level[t.name]["even"][i],
                    loud=np.nanmean(db) if np.isfinite(db).any() else np.nan,
                )
            )
        ok = [r["loud"] for r in part if np.isfinite(r["loud"])]
        for r in part:
            r["loud"] -= np.mean(ok)
            r["db"] = r["db"] - np.mean(ok)
        out.append(part)
    return out


def balance(rows, key, value, players):
    """A mean in which every player counts the same."""
    out = {}
    for r in rows:
        if np.isfinite(r[value]):
            out.setdefault(key(r), {}).setdefault(r["player"], []).append(r[value])
    # A player with a handful of examples gets a handful's say.
    return {k: float(np.average([np.mean(x) for x in v.values()], weights=[len(x) / (len(x) + 20) for x in v.values()])) for k, v in out.items()}


def process(takes, value, noise):
    """Split the wandering of one quantity into drift, repetition and news."""
    sets = []
    for part in takes:
        p = [r for r in part if np.isfinite(r[value])]
        if len(p) < 12:
            continue
        col = {k: [r[k] for r in p] for k in ("time", "slot", "bar", "kind")}
        y = np.array([r[value] for r in p])
        sets.append((col, y - y.mean(), np.array([noise(r) for r in p])))
    size = np.sqrt(np.mean(np.concatenate([y for _, y, _ in sets]) ** 2))

    def unpack(x):
        new, drift, bar, pair, back = np.exp(x)
        return dict(new=new * size, drift=drift * size, bar=bar * size, pair=pair * size, back=back)

    def cost(x):
        part = unpack(x)
        total = 0.0
        for col, y, e in sets:
            k = covariance(part, **col, riff=["r"] * len(y)) + np.diag(part["new"] ** 2 + e)
            # The take's own average is unknown, so it is integrated out.
            k += (10 * size) ** 2
            c = np.linalg.cholesky(k)
            total += np.log(np.diag(c)).sum() + 0.5 * np.sum(np.linalg.solve(c, y) ** 2)
        # A whisper of a prior, only to stop an absent part running to log(0).
        return total + 0.02 * np.sum((x - np.log([0.6, 0.5, 0.3, 0.3, 0.6])) ** 2)

    best = optimize.minimize(cost, np.log([0.6, 0.5, 0.3, 0.3, 0.6]), method="L-BFGS-B", bounds=[(-7, 1.5)] * 4 + [(-3, 4)], options=dict(maxiter=60))
    return {k: float(v) for k, v in unpack(best.x).items()}


def lean(takes):
    flat = [r for t in takes for r in t]
    mean = balance(flat, lambda r: (r["kind"], r["where"]), "offset", None)
    for r in flat:
        r["late"] = r["offset"] - mean[r["kind"], r["where"]]
    out = process(takes, "late", lambda r: STROKE[len(r["strings"]) > 1])
    return out | {"mean": table(mean)}


def table(mean):
    return {k: {w: mean.get((k, w), mean[k, "off"]) for w in ("one", "beat", "off", "late")} for k in ("down", "up", "pluck")}


def strings(takes):
    """Which strings each kind of stroke leans on, and the scatter of one string."""
    lean_ = {k: [[] for _ in range(6)] for k in ("down", "up", "pluck")}
    seen = {}
    for part in takes:
        for r in part:
            ok = np.isfinite(r["db"] + r["odd"] + r["even"])
            if r["kind"] == "pluck":
                for k, d in zip(r["strings"][ok], r["db"][ok]):
                    lean_["pluck"][k].append(d)
            elif ok.sum() >= 3:
                d, a, b = (r[n][ok] - r[n][ok].mean() for n in ("db", "odd", "even"))
                for k, x, y, z in zip(r["strings"][ok], d, a, b):
                    lean_[r["kind"]][k].append(x)
                    seen.setdefault((r["take"], r["kind"], int(k)), []).append((x, y, z, ok.sum()))
    own, both = [], []
    for v in seen.values():
        if len(v) < 5:
            continue
        v = np.array(v)
        d = v[:, :3] - v[:, :3].mean(0)
        fair = np.sqrt(len(v) / (len(v) - 1) * v[:, 3] / (v[:, 3] - 1))
        own += list(d[:, 0] * fair)
        both += list(d[:, 1] * d[:, 2] * fair**2)
    own = np.array(own)
    hand = np.mean(both)
    q = np.quantile(own, np.linspace(0, 1, 101))
    # Keep the shape of the scatter, and only the size both halves agree on.
    q = (q - own.mean()) * np.sqrt(hand / own.var())
    out = {k: [float(np.mean(x)) if len(x) > 20 else 0.0 for x in v] for k, v in lean_.items()}
    out["pluck"] = [x - float(np.mean([d for v in lean_["pluck"] for d in v])) for x in out["pluck"]]
    return out | {"own": [float(x) for x in q]}, float(own.var() - hand), float(hand)


def push(takes, tilt, noise, own):
    flat = [r for t in takes for r in t]
    # Take the strings that happened to be caught out of the stroke's level.
    for r in flat:
        d = r["db"] - np.array(tilt[r["kind"]])[r["strings"]]
        r["loud"] = np.nanmean(d) if np.isfinite(d).any() else np.nan
    mean = balance(flat, lambda r: (r["kind"], r["where"]), "loud", None)
    for r in flat:
        r["force"] = r["loud"] - mean[r["kind"], r["where"]]
    out = process(takes, "force", lambda r: (noise + own) / max(1, np.isfinite(r["db"]).sum()))
    x = np.array([r["force"] for r in flat])
    x = x[np.isfinite(x)]
    x = (x - x.mean()) / x.std()
    p = np.linspace(0.005, 0.995, 34)
    from scipy.stats import norm

    out["shape"] = [[-6.0, float(x.min())]] + [[float(norm.ppf(a)), float(np.quantile(x, a))] for a in p] + [[6.0, float(x.max())]]
    # The scatter of the strings inside a stroke, against how hard it was.
    seen = []
    for r in flat:
        if r["kind"] == "pluck" or not np.isfinite(r["force"]):
            continue
        a, b = (r[n] - np.array(tilt[r["kind"]])[r["strings"]] for n in ("odd", "even"))
        ok = np.isfinite(a + b)
        if ok.sum() >= 3:
            seen.append((r["force"], np.mean((a[ok] - a[ok].mean()) * (b[ok] - b[ok].mean())) * ok.sum() / (ok.sum() - 1)))
    f, v = np.array(sorted(seen)).T
    bins = np.array_split(np.arange(len(f)), 6)
    even = 0.5 * np.polyfit([f[i].mean() for i in bins], np.log([v[i].mean() for i in bins]), 1)[0]
    out |= {"even": float(even), "loose": float(np.mean(np.exp(2 * even * f)) ** -0.5)}
    zero = np.mean([mean["down", w] for w in ("one", "beat", "off")])
    return out | {"mean": {k: {w: v - zero for w, v in m.items()} for k, m in table(mean).items()}}


def strummed(part):
    """Takes played with a pick or the flat of the hand, not finger by finger."""
    many = [r for r in part if len(r["strings"]) >= 3]
    return len(many) >= 12 and np.mean([r["kind"] != "pluck" for r in many]) >= 0.85


def scatter(r):
    k, on = r["strings"], r["on"]
    return (on - np.polyval(np.polyfit(k, on, 1), k)) * np.sqrt(len(k) / (len(k) - 2))


def pace(takes):
    takes = [t for t in takes if strummed(t)]
    flat = [r for t in takes for r in t if r["kind"] != "pluck"]
    per = {}
    for r in flat:
        r["span"] = np.ptp(r["strings"])
        r["slow"] = np.log(max(abs(r["slope"]), 1.0))
        per.setdefault(r["take"], []).append(r)
    x, y, w = [], [], []
    for v in per.values():
        v = [r for r in v if np.isfinite(r["force"])]
        if len(v) < 8:
            continue
        a = np.array([[r["span"] - 3, r["force"], r["kind"] == "up"] for r in v], float)
        b = np.array([r["slow"] for r in v])
        x.append(a - a.mean(0))
        y.append(b - b.mean())
        w.append(b.mean() - 0)
    wide, loud, up = np.linalg.lstsq(np.concatenate(x), np.concatenate(y), rcond=None)[0]
    for r in flat:
        r["easy"] = r["slow"] - wide * (r["span"] - 3) - up * (r["kind"] == "up") - (loud * r["force"] if np.isfinite(r["force"]) else 0)
    means = [np.mean([r["easy"] for r in v]) for v in per.values() if len(v) >= 8]

    def noise(r):
        k = r["strings"]
        return (MARK / np.sqrt(np.sum((k - k.mean()) ** 2)) / max(abs(r["slope"]), 3.0)) ** 2

    out = process([[r for r in t if r["kind"] != "pluck"] for t in takes], "easy", noise)
    # How much faster the end of a full upstroke is than its start.
    gaps = [np.diff(r["on"])[::-1] * -1 for r in flat if r["kind"] == "up" and len(r["strings"]) >= 4 and r["span"] == len(r["strings"]) - 1]
    head = np.mean([g[0] for g in gaps]) / np.mean([g[-1] for g in gaps])
    own = np.array([x for r in flat if len(r["strings"]) >= 4 for x in scatter(r)])
    q = np.quantile(own, np.linspace(0, 1, 101)) * REAL / own.std()
    # x + c x (1 - x) has slope 1 + c at the start and 1 - c at the end, taken
    # over the middle of the first and last of about three gaps.
    c = (1 - head) / (1 + head) * 1.5
    return out | dict(
        mean=dict(down=float(np.mean(means)), up=float(np.mean(means) + up)),
        wide=float(wide),
        loud=float(loud),
        take=float(np.std(means)),
        rush=float(-c),
        own=[float(x) for x in q],
    )


def catch(takes):
    out = {}
    agree = {True: [], False: []}
    for kind in ("down", "up"):
        out[kind] = {}
        inner = []
        for where in ("one", "beat", "off", "late"):
            sizes = {}
            for n in (4, 5, 6):
                count = {}
                for part in takes:
                    for r in part:
                        if r["kind"] != kind or len(r["grip"]) != n or r["where"] != where:
                            continue
                        a = r["grip"].index(r["strings"][0])
                        b = n - 1 - r["grip"].index(r["strings"][-1])
                        count[a, b] = count.get((a, b), 0) + 1
                        if n - a - b > 2:
                            inner.append((n - a - b - len(r["strings"]), n - a - b - 2))
                sizes[str(n)] = [[a, b, c] for (a, b), c in sorted(count.items())]
            out[kind][where] = sizes
        # A place with few examples uses the off-beat of the same direction.
        for where in ("one", "beat", "late"):
            for n in ("4", "5", "6"):
                if sum(c for *_, c in out[kind][where][n]) < 25:
                    out[kind][where][n] = out[kind]["off"][n]
        inner = np.array(inner)
        out[kind]["inside"] = float(inner[:, 0].sum() / inner[:, 1].sum())
    for part in takes:
        p = [r for r in part if r["kind"] != "pluck" and len(r["grip"]) >= 4]
        for i, r in enumerate(p):
            for s in p[i + 1 :]:
                if r["kind"] == s["kind"] and r["grip"] == s["grip"] and r["where"] == s["where"]:
                    same = (r["strings"][0], r["strings"][-1]) == (s["strings"][0], s["strings"][-1])
                    if s["bar"] > r["bar"]:
                        agree[bool(r["slot"] == s["slot"] and s["bar"] - r["bar"] <= 2)].append(same)
    chance, again = np.mean(agree[False]), np.mean(agree[True])
    out["keep"] = float((again - chance) / (1 - chance))
    return out


def pinch(takes):
    near, wide = [], []
    for part in takes:
        for r in part:
            if len(r["strings"]) == 2:
                (near if np.ptp(r["strings"]) == 1 else wide).append(r["on"][1] - r["on"][0])
    q = np.linspace(0, 1, 101)
    return {k: [float(x) for x in np.quantile(v, q)] for k, v in (("near", near), ("wide", wide))}


def learn(takes):
    data = rows(takes)
    out = {"lean": lean(data)}
    out["string"], noise, own = strings(data)
    out["push"] = push(data, out["string"], noise, own)
    out["pace"] = pace(data)
    out["catch"] = catch(data)
    out["pinch"] = pinch(data)
    out["_noise"] = {"level": float(noise), "own": float(own)}
    return out


def neat(x):
    if isinstance(x, dict):
        return {k: neat(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [neat(v) for v in x]
    return round(float(x), 4) if isinstance(x, (float, np.floating)) else int(x)


def straight():
    return [t for t in load() if t.per == 4]


if __name__ == "__main__":
    import warnings

    warnings.filterwarnings("ignore", "Mean of empty")
    hand = neat(learn(straight()))
    text = json.dumps(hand, indent=1)
    import re

    PATH.write_text(re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda m: "[" + " ".join(m[1].split()) + "]", text) + "\n")
    print({k: {a: b for a, b in hand[k].items() if a not in ("shape", "own")} for k in ("lean", "push", "pace", "_noise")})
    print({k: v for k, v in hand["string"].items() if k != "own"}, hand["catch"]["keep"], hand["catch"]["down"]["inside"], hand["catch"]["up"]["inside"])
