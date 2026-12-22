"""Learns singer.npz: how notes on a page become a sung line.

    python -m tools.singers.fit

Each number that describes a sung note (gesture.NAMES) is a mean that depends
on the page, a spread that also depends on the page, and a draw. The draws of
neighbouring notes are tied three ways: what is constant for a singer, what
lasts a phrase, and what passes from one note to the next.
"""

import numpy as np
from . import gesture
from .gesture import AT
from .again import shared
from .corpus import HOP, LAB
from .singer import PATH, blocks, near, normal, spread

LEVELS = np.r_[0.001, 0.005, np.linspace(0.01, 0.99, 99), 0.995, 0.999]
SHAPE = np.r_[AT["pitch"], AT["force"], AT["bright"], AT["shake"], AT["lips"]]


def ridge(x, y, w=None, keep=3.0):
    w = np.ones(len(x)) if w is None else w
    k = keep * np.eye(x.shape[1])
    k[0, 0] = 1e-6
    return np.linalg.solve((x * w[:, None]).T @ x + k, (x * w[:, None]).T @ y)


def positive(c, floor=0.0):
    v, u = np.linalg.eigh((c + c.T) / 2)
    return (u * np.maximum(v, floor)) @ u.T


def scores(v, q, rng):
    """Normal scores against a table of quantiles. A pile at zero is spread over its share."""
    top = np.searchsorted(q, v, "right")
    low = np.searchsorted(q, v, "left")
    p = np.interp(v, q + np.arange(len(q)) * 1e-9, LEVELS)
    flat = top - low > 1
    if flat.any():
        a, b = LEVELS[np.minimum(low[flat], len(q) - 1)], LEVELS[np.maximum(top[flat] - 1, 0)]
        p[flat] = a + (b - a) * rng.random(flat.sum())
    return normal(np.clip(p, 0.0005, 0.9995))


def weights(phrases):
    """Every singer counts by the square root of how much there is of them."""
    size = {}
    for p in phrases:
        size[p["singer"]] = size.get(p["singer"], 0) + p["keep"].sum()
    mean = np.mean([np.sqrt(v) for v in size.values()])
    return {k: mean / np.sqrt(v) for k, v in size.items()}


def lags(z, groups, k, w):
    """Average of z[j] z[j+k]' inside phrases, only between notes that were read well."""
    a, b, ws = [], [], []
    for g, keep, s in groups:
        n = g.stop - g.start
        ok = [i for i in range(n - k) if keep[i] and keep[i + k]]
        a += [g.start + i for i in ok]
        b += [g.start + i + k for i in ok]
        ws += [w[s]] * len(ok)
    ws = np.array(ws)
    return (z[a] * ws[:, None]).T @ z[b] / ws.sum(), len(a)


def learn(phrases, seed=0):
    """The whole model of tone and pitch from the given phrases."""
    rng = np.random.default_rng(seed)
    w = weights(phrases)
    y = np.concatenate([p["y"] for p in phrases])[:, SHAPE].copy()
    x = np.concatenate([p["x"] for p in phrases])
    keep = np.concatenate([p["keep"] for p in phrases])
    who = np.concatenate([[p["singer"]] * len(p["y"]) for p in phrases])
    wn = np.array([w[s] for s in who])
    # A syllable that starts without a consonant has no consonant length.
    out = dict(levels=LEVELS)
    warp = np.r_[AT["force"], AT["shake"]]
    page = np.zeros((len(NAMES_), len(LEVELS)))
    for i in warp:
        page[i] = np.quantile(y[keep, i], LEVELS)
        y[:, i] = scores(y[:, i], page[i], rng)
    b = ridge(x[keep], y[keep], wn[keep])
    r = y - x @ b
    # Spread: how much wider some notes are than others, from the size of the misses.
    sx = spread(x)
    g = ridge(sx[keep], np.log(np.abs(r[keep]) + 0.05 * r[keep].std(0)), wn[keep], 30.0)
    u = r / np.exp(sx @ g)
    # Some singers move more than others in everything they do with pitch, or with loudness.
    names = sorted(w)
    count = np.array([(keep & (who == n)).sum() for n in names])
    size = np.sqrt((u[keep] ** 2).mean(0))
    u = u / size
    girth = np.array([[np.log(np.quantile(np.abs(u[keep & (who == n)][:, q]), 0.7)) for q in blocks()] for n in names])
    girth -= np.average(girth, 0, np.sqrt(count))
    for k, q in enumerate(blocks()):
        u[:, q] /= np.exp(girth[[names.index(n) for n in who], k])[:, None]
    size *= (again := np.sqrt((u[keep] ** 2).mean(0)))
    u = u / again
    g[0] += np.log(size)
    shape = np.stack([np.quantile(u[keep, i], LEVELS) for i in range(u.shape[1])])
    z = np.stack([scores(u[:, i], shape[i], rng) for i in range(u.shape[1])], 1)
    groups, at = [], 0
    for p in phrases:
        groups.append((slice(at, at + len(p["y"])), p["keep"], p["singer"]))
        at += len(p["y"])
    means = np.stack([z[keep & (who == s)].mean(0) for s in names])
    big = count >= 100
    singer = np.cov(means[big].T, aweights=np.sqrt(count[big])) if big.sum() > 2 else np.zeros((z.shape[1],) * 2)
    z = z - means[[names.index(s) for s in who]]
    c0 = lags(z, groups, 0, w)[0]
    c1 = lags(z, groups, 1, w)[0]
    far = sum(lags(z, groups, k, w)[0] for k in (4, 5, 6)) / 3
    phrase = positive(far)
    rest0 = positive(c0 - phrase, 0.02)
    a = np.linalg.solve(rest0 + 0.03 * np.eye(len(rest0)), c1 - phrase).T
    fresh = positive(rest0 - a @ rest0 @ a.T, 1e-3)
    out["again"], out["again_pairs"] = shared(phrases, z, groups)
    out.update(mean=b, wide=g, page=page, shape=shape, singer=singer, phrase=phrase, carry=a, first=rest0, fresh=fresh, own=means, girth=girth, girth_tie=np.cov(girth[big].T) if big.sum() > 2 else np.zeros((5, 5)), names=np.array(names))
    # Before the first note and after the last: tied to what that note does.
    for k, end in (("before", 0), ("after", -1)):
        q, t = [], []
        for p in phrases:
            m, e = p["more"][end], p["raw"]["notes"][end]
            if not p["keep"][end]:
                continue
            v = p["y"][end]
            q.append(near(v, k, m["seconds"], p["x"][end]))
            t.append(m[k])
        q, t = np.array(q), np.array(t)
        c = ridge(q, t, None, 1.0)
        miss = t - q @ c
        out[k] = c
        out[k + "_shape"] = np.stack([np.quantile(miss[:, i], LEVELS) for i in range(t.shape[1])])
        out[k + "_tie"] = np.corrcoef(miss.T)
    # Middle of long notes: what is left between the places, a slow wander.
    left = []
    for p in phrases:
        for e, v, m, ok in zip(p["raw"]["notes"], p["y"], p["more"], p["keep"]):
            d = m["seconds"]
            if ok and d > 0.6:
                s = np.arange(0.2, d - 0.2, HOP)
                i = np.minimum(((e["on"] + s) / HOP).astype(int), len(p["slow"]) - 1)
                pl = gesture.places(d)
                left.append(np.stack([p["slow"][i] - e["midi"] - np.interp(s, pl, v[AT["pitch"]]), p["force"][i] - np.interp(s, pl, v[AT["force"]])]))
    for i, k in enumerate(("wander", "waver")):
        v = [q[i] - q[i].mean() for q in left]
        amount = np.median([q.std() for q in v])
        lag = 4
        c = sum((q[lag:] * q[:-lag]).sum() for q in v) / sum((q[:-lag] ** 2).sum() for q in v)
        out[k] = np.array([amount, lag * HOP / -np.log(c)])
    # Rate of the swing: a singer's own, and a little of the note's.
    rates = {}
    for p in phrases:
        for m, ok in zip(p["more"], p["keep"]):
            if ok and np.isfinite(m["rate"]):
                rates.setdefault(p["singer"], []).append(m["rate"])
    own = np.array([np.mean(v) for v in rates.values() if len(v) > 20])
    out["rate"] = np.array([own.mean(), own.std(), np.sqrt(np.mean([np.var(v) for v in rates.values() if len(v) > 20]))])
    # Which consonants begin syllables, first in the phrase and later.
    how = [[0] * 5, [0] * 5]
    for p in phrases:
        for j, e in enumerate(p["raw"]["notes"]):
            if e["how"]:
                how[j > 0][gesture.HOW.index(e["how"])] += w[p["singer"]]
    out["how"] = np.array(how) / np.sum(how, 1, keepdims=True)
    return out


NAMES_ = [gesture.NAMES[i] for i in SHAPE]


def main():
    import pickle

    from .measure import table
    from .timing import learn as clock

    every = table()
    (LAB / "table.pkl").write_bytes(pickle.dumps(every))  # the evaluation reads this
    t = [p for p in every if p["set"] != "vocadito"]
    m = learn(t)
    m.update(clock())
    # How long the vowel waits: the consonant, less its head start on the beat.
    how = np.concatenate([[e["how"] not in (None, "open") for e in p["raw"]["notes"]] for p in t])
    long = np.concatenate([np.exp(p["y"][:, AT["lips"][0]])[[e["how"] not in (None, "open") for e in p["raw"]["notes"]]] for p in t])
    head = -m["late_lead"][0] / 1e3
    m["late_wait"] = np.array([head, float(np.mean(how) * (long.mean() - head))])
    np.savez_compressed(PATH, **{k: (v.astype(np.float32) if v.dtype.kind == "f" else v) for k, v in ((k, np.asarray(v)) for k, v in m.items())})
    print(len(t), "phrases,", sum(p["keep"].sum() for p in t), "notes,", PATH.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
