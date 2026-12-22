"""Does the learned hand play like a guitarist it has never heard?

    python -m tools.players.evaluate    writes lab/players/heldout.json

Each player in turn is left out. A hand is learned from the other five, then
given that player's plan: the same places, directions and chords, with nothing
about how they were played. The numbers that used to be written into the
sketch engine get the same plan. Both are heard through the same measurement
error as the real takes, and each is scored by how far its distribution lies
from the player's own (earth mover's distance, in the unit of the quantity).
`others` is the distance from the five other real players to this one: how
different one guitarist is from the rest.
"""

import json
import warnings
import numpy as np
from scipy.stats import wasserstein_distance
from .fit import MARK, STROKE, covariance, learn, rows, straight, strummed
from .guitarset import FRAME, PLAYERS, ROOT
from .hand import Hand, Planned, Struck, loudness

DRAWS = 4


def planned(part):
    return [Planned(r["time"], r["slot"], r["bar"], r["kind"], tuple(r["grip"]) if r["kind"] != "pluck" else tuple(int(k) for k in r["strings"])) for r in part]


def written(plan, rng):
    """The timing and force that were hand-set in tools/sketch/engine.py."""
    out = []
    lean = {}
    now = rng.normal(0, 0.004)
    for b in range(max(p.bar for p in plan) + 1):
        now = lean[b] = 0.6 * now + rng.normal(0, 0.0035)
    for p in plan:
        i = p.slot * 2
        accent = 1.0 if i == 0 else 0.9 if i == 4 else 0.74 if i % 2 == 0 else 0.62
        when = p.time + lean[p.bar] + rng.normal(0, 0.0045) - 0.006 * (i == 0)
        gap = rng.uniform(0.014, 0.023)
        use = list(p.strings)
        len(use)
        if p.kind == "down":
            if i:
                use = [k for k in use if k >= 2] if sum(k >= 2 for k in use) >= 3 else use[-3:]
                accent *= 0.82
        elif p.kind == "up":
            use = use[::-1][:3]
            accent *= 0.74
            gap *= 0.8
        else:
            gap = rng.uniform(0.004, 0.011)
            accent *= 1.05 if use[0] < 2 else 0.88
        centre = p.strings[0] + 1.2 if p.kind != "up" else 4.3
        stroke = []
        for order, k in enumerate(use):
            weight = 0.5 + 0.6 * np.exp(-0.5 * ((k - centre) / 1.3) ** 2) if p.kind != "pluck" else 1.0
            force = min(accent * weight * rng.uniform(0.85, 1.14), 1.2)
            stroke.append(Struck(k, when + gap * order + rng.normal(0, 0.002), float(loudness(force))))
        out.append(stroke)
    return out


def heard(part, played, noise, rng):
    """A performance as GuitarSet would have annotated it."""
    out = []
    for r, stroke in zip(part, played):
        stroke = sorted(stroke, key=lambda s: s.string)
        n = len(stroke)
        shared = np.sqrt(max(0.0, STROKE[n > 1] - MARK**2 / n))
        on = np.array([s.time for s in stroke]) * 1e3 + rng.normal(0, shared) + rng.normal(0, MARK, n)
        on = np.round(on / (FRAME * 1e3)) * FRAME * 1e3
        db = np.array([s.level for s in stroke]) + rng.normal(0, np.sqrt(noise), n)
        out.append(dict(r, on=on, strings=np.array([s.string for s in stroke]), db=db, offset=on.mean() - r["time"] * 1e3))
    return out


def lag(x, t, a, b):
    """How much of an offset is still there after a to b seconds."""
    d = t[None] - t[:, None]
    k = (d > a) & (d <= b)
    m = x[:, None] * x[None]
    return m[k]


def measure(takes, fast):
    m = {}

    def add(key, x):
        m.setdefault(key, []).extend(np.atleast_1d(x)[np.isfinite(np.atleast_1d(x))])

    near, again, close = [], [], []
    for part, quick in zip(takes, fast):
        o = np.array([r["offset"] for r in part])
        o = np.where(np.abs(o - np.nanmedian(o)) < 45, o, np.nan)
        o = o - np.nanmean(o)
        np.array([r["time"] for r in part])
        beat = np.array([r["time"] * r["bpm"] / 60 for r in part])
        add("timing against the beat, ms", o)
        add("error of each step, ms", np.diff(o)[np.diff(beat) <= 1.01])
        size = np.nanvar(o)
        d = beat[None] - beat[:, None]
        oo = o[:, None] * o[None]
        ok = np.isfinite(oo)
        near.append(np.nanmean(oo[ok & (d > 0) & (d < 0.8)]) / size)
        kind = np.array([r["kind"] for r in part])
        same = (np.abs(d % 4) < 1e-6) & (d > 3) & (kind[:, None] == kind[None])
        if (ok & same).sum() > 30:
            again.append(np.nanmean(oo[ok & same]) / size - np.nanmean(oo[ok & ~same & (d > 3)]) / size)
        loud = np.array([np.nanmean(r["db"]) if np.isfinite(r["db"]).any() else np.nan for r in part])
        loud = loud - np.nanmean(loud)
        add("stroke level, dB", loud)
        add("level change to next stroke, dB", np.diff(loud))
        ll = loud[:, None] * loud[None]
        okl = np.isfinite(ll)
        if (okl & same).sum() > 30:
            close.append(np.nanmean(ll[okl & same]) / np.nanvar(loud) - np.nanmean(ll[okl & ~same & (d > 3)]) / np.nanvar(loud))
        for r in part:
            k, on = r["strings"], r["on"]
            if r["kind"] == "pluck":
                if len(k) == 2:
                    add("two plucked strings apart, ms", on[1] - on[0])
                continue
            line = np.polyfit(k, on, 1)
            if quick:
                add(f"{r['kind']}stroke, ms per string", line[0] * (1 if r["kind"] == "down" else -1))
            if len(k) >= 4:
                add("unevenness within a sweep, ms", on - np.polyval(line, k))
            db = r["db"] - np.nanmean(r["db"])
            for s, x in zip(k, db):
                add(("string balance, dB", r["kind"], int(s)), x)
            add("strings caught", len(k))
            add("lowest string caught", int(k[0]))
            add("highest string caught", int(k[-1]))
    m["share of an offset left half a beat on"] = float(np.mean(near))
    m["timing that returns with the bar"] = float(np.mean(again))
    m["accents that return with the bar"] = float(np.mean(close))
    return m


def distance(a, b):
    out = {}
    strings = []
    for k, x in a.items():
        if isinstance(k, tuple):
            if len(x) >= 20 and len(b.get(k, ())) >= 20:
                strings.append((len(x), wasserstein_distance(x, b[k])))
        elif isinstance(x, float):
            out[k] = abs(x - b[k])
        elif len(x) and len(b[k]):
            out[k] = wasserstein_distance(x, b[k])
    w, d = np.array(strings).T
    out["string balance, dB"] = float(np.average(d, weights=w))
    return out


def surprise(takes, hand):
    """Nats per stroke of the real timing under each hand's own idea of timing."""
    total = {"learned": 0.0, "written": 0.0}
    n = 0
    for part in takes:
        p = [r for r in part if np.isfinite(r["offset"])]
        col = {k: [r[k] for r in p] for k in ("time", "slot", "bar", "kind")}
        y = np.array([r["offset"] for r in p])
        e = np.diag([STROKE[len(r["strings"]) > 1] for r in p])
        bar = np.array(col["bar"])
        own = hand.d["lean"]
        models = {
            "learned": (covariance(own, **col, riff=["r"] * len(y)) + np.eye(len(y)) * own["new"] ** 2, [own["mean"][r["kind"]][r["where"]] for r in p]),
            "written": (3.5**2 / (1 - 0.36) * 0.6 ** np.abs(bar[:, None] - bar[None]) + np.eye(len(y)) * 4.5**2, [-6.0 * (r["slot"] == 0) for r in p]),
        }
        for name, (k, mean) in models.items():
            c = np.linalg.cholesky(k + e + 200.0**2)
            total[name] += np.log(np.diag(c)).sum() + 0.5 * np.sum(np.linalg.solve(c, y - np.array(mean)) ** 2) + 0.919 * len(y)
        n += len(y)
    return {k: v / n for k, v in total.items()}


def main():
    warnings.filterwarnings("ignore", "Mean of empty")
    takes = straight()
    report = {}
    for i, out in enumerate(PLAYERS):
        rest = [t for t in takes if t.player != out]
        real = rows([t for t in takes if t.player == out])
        fast = [strummed(p) for p in real]
        learned = learn(rest)
        noise = learned["_noise"]["level"]
        hand = Hand(learned)
        target = measure(real, fast)
        other = rows(rest)
        score = {"others": distance(target, measure(other, [strummed(p) for p in other]))}
        kept = {"real": target}
        for name, play in (("learned", hand.perform), ("written", written)):
            rng = np.random.default_rng(100 + i)
            shown = [heard(p, play(planned(p), rng), noise, rng) for _ in range(DRAWS) for p in real]
            kept[name] = measure(shown, fast * DRAWS)
            score[name] = distance(target, kept[name])
        score["surprise"] = surprise(real, hand)
        score["middle"] = {
            k: {
                n: [round(float(np.median(v[k])), 2), round(float(np.std(v[k])), 2)] if not isinstance(v[k], float) else round(v[k], 3) for n, v in kept.items()
            }
            for k in target
            if not isinstance(k, tuple)
        }
        report[out] = score
    (ROOT / "lab/players/heldout.json").write_text(json.dumps(report, indent=1))
    print("| | learned | hand-set | other players | learned closer |\n| --- | ---: | ---: | ---: | ---: |")
    for k in report["00"]["learned"]:
        a, b, c = (np.array([report[p][n].get(k, np.nan) for p in PLAYERS]) for n in ("learned", "written", "others"))
        print(f"| {k} | {np.nanmean(a):.2f} | {np.nanmean(b):.2f} | {np.nanmean(c):.2f} | {np.sum(a < b)} of {np.isfinite(a).sum()} |")
    for p in PLAYERS:
        print(p, {k: round(v, 2) for k, v in report[p]["surprise"].items()})


if __name__ == "__main__":
    main()
