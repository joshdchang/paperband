"""One sung note as numbers, and back again.

A note is described at fixed places: seven in its opening quarter second, two
across its middle, five in its closing quarter second. Shorter notes squeeze
the same places closer together. At each place sit the pitch against the page
and the loudness of the voice, with brightness and vibrato depth at fewer.
`read` takes them from a performance. `draw` turns them back into curves.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

OPEN = np.array([0, 0.1, 0.22, 0.36, 0.54, 0.76, 1.0])
CLOSE = np.array([1.0, 0.7, 0.45, 0.25, 0.1])
HALF = 0.25
SOME = [0, 3, 6, 8, 11]  # places where the slower qualities are read
SHAKE = [6, 7, 8, 9]
BEFORE = np.array([-0.12, -0.08, -0.045, -0.02])
AFTER = np.array([0.0, 0.03, 0.07, 0.12, 0.2])
HOW = ("open", "cut", "buzz", "glide", "hum")


def places(d):
    """Seconds after the onset for a note of d seconds."""
    h = min(d / 2, HALF)
    return np.r_[OPEN * h, h + (d - 2 * h) * np.array([1 / 3, 2 / 3]), d - CLOSE * h]


NAMES = [f"pitch{i}" for i in range(14)] + [f"force{i}" for i in range(14)] + [f"bright{i}" for i in SOME] + [f"shake{i}" for i in SHAKE] + ["late", "lips"]
AT = {k: np.array([i for i, n in enumerate(NAMES) if n.startswith(k)]) for k in ("pitch", "force", "bright", "shake", "late", "lips")}


def vibrato(pitch, hop, a, b, window=0.36):
    """Depth, rate and phase of a steady 4 to 8 Hz swing between frames a and b.

    A sine and a parabola are fitted to each third of a second, so a slide is
    never counted as a swing. A swing counts when the sine explains most of
    what the parabola leaves.
    """
    m = round(window / hop)
    depth = np.zeros(len(pitch))
    swing = np.zeros(len(pitch))
    weight = np.zeros(len(pitch)) + 1e-9
    rates, sure = [], []
    if b - a < m:
        return depth, swing, np.nan
    t = (np.arange(m) - m / 2) * hop
    base = np.stack([np.ones(m), t, t**2], 1)
    q = np.linalg.qr(base)[0]
    freqs = np.arange(4.0, 8.01, 0.25)
    bank = []
    for f in freqs:
        s = np.stack([np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)], 1)
        s2 = s - q @ (q.T @ s)
        bank.append((np.linalg.qr(s2)[0], np.linalg.pinv(s2), s))
    hann = np.hanning(m + 2)[1:-1]
    for k in range(a, b - m + 1, max(1, round(0.02 / hop))):
        y = pitch[k : k + m]
        r = y - q @ (q.T @ y)
        total = (r**2).sum() + 1e-9
        gain = [((u.T @ r) ** 2).sum() / total for u, _, _ in bank]
        i = int(np.argmax(gain))
        # The fit's own slope can hide in a slow sine, so ends of the range do not count.
        good = gain[i] > 0.7 and 0 < i < len(freqs) - 1
        if good:
            c = bank[i][1] @ r
            depth[k : k + m] += hann * np.hypot(*c)
            swing[k : k + m] += hann * (bank[i][2] @ c)
            rates.append(freqs[i])
            sure.append(np.hypot(*c))
        weight[k : k + m] += hann
    return depth / weight, swing / weight, float(np.average(rates, weights=sure)) if rates else np.nan


def fill(x):
    ok = ~np.isnan(x)
    return np.interp(np.arange(len(x)), np.flatnonzero(ok), x[ok]) if ok.any() else np.zeros(len(x))


def read(ph, hop, loud, bright):
    """Every note of a phrase as a row of NAMES. loud and bright are the take's own marks.

    Returns rows, extra measurements per note, and the curves with vibrato taken out.
    """
    notes = ph["notes"]
    pitch = fill(ph["midi"])
    voiced = ~np.isnan(ph["midi"])
    amp = np.where(voiced, 10 ** ((ph["level"] - loud) / 20), 0.0)
    force = gaussian_filter1d(amp, 0.012 / hop) ** 0.75
    shine = gaussian_filter1d((ph["centre"] - bright[0]) / bright[1], 4)
    n = len(pitch)
    lay = np.array([e["on"] - e["due"] for e in notes])
    lay = lay - np.median(lay)
    rows, more = [], []
    slow = pitch.copy()
    for j, e in enumerate(notes):
        on = e["on"]
        end = notes[j + 1]["on"] if j + 1 < len(notes) else e["off"]
        a, b = round(on / hop), min(n, round(end / hop))
        edge = round(0.07 / hop)
        depth, swing, rate = vibrato(pitch, hop, a + edge, b - edge // 2)
        slow -= swing
        at = np.clip((on + places(end - on)) / hop, 0, n - 1)
        near = np.arange(n)
        row = [np.interp(at, near, slow) - e["midi"], np.interp(at, near, force), np.interp(at[SOME], near, shine), np.interp(at[SHAKE], near, depth)]
        body = slice(a, max(a + 1, b))
        v = voiced[body]
        mid = np.median(pitch[body][v]) - e["midi"] if v.sum() > 5 else 9.0
        rows.append(np.r_[np.concatenate(row), lay[j] * 1e3, np.log(max(on - e["lips"], 0.004))])
        x = np.arange(n) * hop - on
        clear = ph["clear"][body]
        more.append(dict(
            seconds=end - on, ok=abs(mid) < 1.0 and v.mean() > 0.5, off=mid, rate=rate,
            before=np.r_[np.interp(BEFORE, x, slow) - e["midi"], np.interp(BEFORE, x, force)],
            after=np.r_[np.interp(e["off"] - on + AFTER, x, slow) - e["midi"], np.interp(e["off"] - on + AFTER, x, force)],
            over=e["off"] - (e["due"] + np.median([f["on"] - f["due"] for f in notes]) + e["long"]),
            clear=float(np.nanmedian(clear)) if v.any() else np.nan, tilt=float(np.median(ph["tilt"][body][v])) if v.any() else np.nan,
            first_shake=float(np.argmax(depth[body] > 0.1) * hop) if (depth[body] > 0.1).any() else np.nan,
        ))
    return np.array(rows), more, slow, force, shine


def context(notes, seconds, low, high):
    """What the page says around each note. notes: (midi, manner) in order."""
    p = np.array([m for m, _ in notes], float)
    how = [h or "same" for _, h in notes]
    n = len(p)
    d = np.asarray(seconds, float)
    step = np.r_[0, np.diff(p)]
    ahead = np.r_[np.diff(p), 0]
    first = np.arange(n) == 0
    last = np.arange(n) == n - 1
    ld = np.log(np.clip(d, 0.05, 4) / 0.3)
    prev = np.r_[0, ld[:-1]]
    after = np.r_[ld[1:], 0]
    where = np.cumsum(np.r_[0, d[:-1]]) / max(d.sum(), 1e-6)
    height = (p - p.mean()) / 5
    song = (p - (low + high) / 2) / 5
    up, dn = np.maximum(step, 0) / 4, np.maximum(-step, 0) / 4
    nu, nd = np.maximum(ahead, 0) / 4, np.maximum(-ahead, 0) / 4
    cols = [np.ones(n), first, last, first & last, up, dn, up**2, dn**2, step > 0.5, step < -0.5, nu, nd, nu**2, nd**2, ahead > 0.5, ahead < -0.5,
            ld, ld**2, np.maximum(ld, 0), prev, after, ld * first, ld * last, up * ld, dn * ld, nu * ld, nd * ld, up * prev, dn * prev,
            where, where**2, height, song, height**2, np.full(n, np.log(n / 6)), np.full(n, np.log(max(d.sum(), 0.2) / 2)), song * ld]
    for k in ("open", "cut", "buzz", "glide", "hum"):
        cols.append([h == k for h in how])
    for k in ("cut", "buzz", "glide", "hum"):
        cols.append([j + 1 < n and how[j + 1] == k for j in range(n)])
    cols += [first * np.array([h == "cut" for h in how]), first * np.array([h == "open" for h in how])]
    return np.stack([np.asarray(c, float) for c in cols], 1)
