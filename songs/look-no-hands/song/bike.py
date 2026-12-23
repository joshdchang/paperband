"""The bike. A card in the spokes is a flap, and then another flap; from about thirty a second on it is a note. So the bass here is one real recording of a
flapper wheel (USC optical library, CC0), cut into its separate flaps and fired as fast as the note needs: 65.4 a second is C.

Everything asks speed(): how many spokes go past the card each second, at any moment of the song."""
from functools import lru_cache

import numpy as np
from soundings import ledger
from soundings.world.field import found
from soundings import SR
from soundings.sound import band, bell, fx, put, room, shelf, silence, trim
from .score import SCORE as s

SPOKES = 36
RATE = 400
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


@lru_cache(None)
def flaps():
    """The separate flaps in the recording, lined up on their start, same strength."""
    x = found("wheel").mean(1)
    h = 48
    e = np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1))
    e = np.convolve(e, np.ones(4) / 4, "same")
    hits, last = [], -999
    for i in range(12, len(e) - 40):
        near = e[max(0, i - 90): i + 90].max()
        if i - last > 95 and e[i] > .5 * near and near > .09 * e.max() and e[i] > 2.2 * e[max(0, i - 12): i - 4].mean() + 1e-5:
            hits.append(i)
            last = i
    out = []
    for i in hits:
        a = max(0, i * h - 96)
        y = x[a: a + round(.17 * SR)].copy()
        y[:60] *= np.linspace(0, 1, 60)
        out.append((y / (np.abs(y).max() + 1e-9)).astype("f"))
    return out


def speed():
    """Spokes a second at RATE steps a second. Notes glide into each other, because a wheel can't jump."""
    n = round(s.N / SR * RATE) + 2
    t = np.arange(n) / RATE
    want = np.zeros(n)
    here = lambda a, z: (t >= a) & (t < z)
    for name, (b, k) in s.form.items():
        for bar in range(b, b + k):
            low = s.chord(bar)[0]
            if name in ("open", "coast", "hill", "roll", "end"):
                continue
            low += 12 if name in ("verse2",) and low < 32 else 0
            want[here(s.at(bar), s.at(bar + 1))] = np.log2(hz(low))
    log = lambda *pts: np.interp(t, [p[0] for p in pts], [np.log2(p[1]) for p in pts])
    E, V = s.S("open"), s.S("verse")
    # setting off: each push on the pedal is a little faster than the last
    a, z = s.at(E, 1), s.at(V)
    i = here(a, z)
    u = (t[i] - a) / (z - a)
    beat = (t[i] - s.at(0)) / s.U
    want[i] = np.log2(3) + (np.log2(hz(28)) - np.log2(3)) * (1 - (1 - u) ** 1.7) + .1 * np.sin(2 * np.pi * beat - 1.2) * (1 - u)
    # hands off, feet still: it runs down until it is a tick on every half beat of the slow time
    slow = 2 / s.long(s.S("hill"), 0, 1)
    a, z = s.at(s.S("coast")), s.at(s.S("hill"))
    i = here(a, z)
    u = (t[i] - a) / (z - a)
    want[i] = np.log2(hz(41)) + (np.log2(slow) - np.log2(hz(41))) * (.75 * u + .25 * u ** 2)
    for bar in range(8):
        b = s.S("hill", bar)
        want[here(s.at(b), s.at(b + 1))] = np.log2(2 / s.long(b, 0, 1))
    slow = 2 / s.long(s.S("hill", 7), 0, 1)
    # the hill has hold of it
    a, z = s.at(s.S("roll")), s.at(s.S("chorus3"))
    i = here(a, z)
    u = (t[i] - a) / (z - a)
    want[i] = np.log2(slow) + (np.log2(hz(36)) - np.log2(slow)) * u ** 1.25
    # and the lawn at the end
    a = s.at(s.S("end"))
    i = t >= a
    want[i] = np.log2(hz(36)) - (t[i] - a) * .84
    k = np.exp(-1 / (.018 * RATE))
    out, v = np.empty(n), want[0]
    smooth = want.copy()
    for name in ("verse", "pre", "chorus", "turn", "verse2", "pre2", "chorus2", "chorus3", "last"):  # 60 ms from one note to the next
        x, y = s.edges(name)
        j = np.flatnonzero(here(x, y))
        v = want[j[0]]
        for q in j:
            v = want[q] + (v - want[q]) * k
            smooth[q] = v
    out = np.exp2(smooth)
    out[t < s.at(E, 1)] = 0
    return t, out


@lru_cache(None)
def ticks():
    """[(seconds, spokes a second just then, which spoke)] for the whole song."""
    t, f = speed()
    rng = np.random.default_rng(5)
    wobble = rng.normal(0, .02, SPOKES)
    out = []
    hill, roll = s.at(s.S("hill")), s.at(s.S("roll"))
    for a, z in ((0, hill), (roll, s.N / SR)):
        i = (t >= a) & (t < z)
        ph = np.cumsum(f[i]) / RATE
        if a == 0:  # land on the first beat of the hill with a whole tick
            c = t[i] >= s.at(s.S("coast"))
            miss = np.ceil(ph[-1]) - ph[-1]
            ph[c] += miss * np.linspace(0, 1, c.sum())
        k = np.arange(1, int(ph[-1]) + 1)
        at = np.interp(k, ph, t[i])
        fs = np.interp(at, t, f)
        out += [(q + wobble[j % SPOKES] / max(v, 1) * min(1, v / 20), v, int(j % SPOKES)) for q, v, j in zip(at, fs, k) if q < hill - .02 or a]
    for bar in range(8):
        for e in range(8):
            out.append((s.at(s.S("hill", bar), e / 2), 2.5, e))
    return sorted(out)


def card():
    """-> card (when it is a note) and tick (when it is a card)."""
    bank = flaps()
    print(f"{len(bank)} flaps")
    n = s.N
    note, tick, fast, push = (np.zeros(n, "f") for _ in range(4))
    rng = np.random.default_rng(3)
    tone = rng.permutation(np.resize(np.arange(len(bank)), SPOKES))
    vol = 10 ** (rng.normal(0, 1.1, SPOKES) / 20)
    bump = np.hanning(round(.0085 * SR)).astype("f")
    over = s.at(s.S("end"), 0)
    for q, v, j in ticks():
        if v < 1.6 and q > over:
            break
        L = int(np.clip(1.5 / v, .016, .17) * SR)
        y = bank[tone[j]][:L].copy()
        m = max(40, L // 3)
        y[-m:] *= np.linspace(1, 0, m, dtype="f") ** 1.5
        a = int(q * SR)
        if a < 0 or a + L >= n:
            continue
        sung = np.clip((v - 14) / 18, 0, 1)  # under 14 a second it is a card, over 32 it is a note
        note[a: a + L] += y * vol[j] * np.sqrt(sung)
        blunt = np.clip((v - 8) / 12, 0, 1)  # a fast card is a blur, not a motor
        loud = y * vol[j] * np.sqrt(1 - sung) * (1 if q < s.at(s.S("hill")) or q > s.at(s.S("roll")) or j % 2 == 0 else .55)
        tick[a: a + L] += loud * (1 - blunt)
        fast[a: a + L] += loud * blunt
        push[a: a + len(bump)] += bump * vol[j] * np.sqrt(sung)
    for name, (b, k) in s.form.items():
        if name not in ("open", "coast", "hill", "roll", "end"):
            for bar in range(b, b + k):
                ledger.note("card", s.at(bar), s.chord(bar)[0], s.long(bar, 0, 4))
    push = band(np.stack([push, push], 1), 34, 420)
    snap = band(np.stack([note, note], 1), 120, 5200)
    snap = fx(snap, bell(420, -3, .8), bell(1500, 2, .8), shelf(4000, -3))
    push, snap = push / (push.std() + 1e-9) * .1, snap / (snap.std() + 1e-9) * .1
    # nearly on both sides, with the two halves of the wheel a hair apart
    snap[:, 1] = np.roll(snap[:, 1], 190)
    t2 = band(np.stack([tick, tick], 1), 140, 11000) + .75 * band(np.stack([fast, fast], 1), 120, 2300)
    return dict(card=push * .85 + snap * .5, tick=t2 + .25 * room(t2, 1.2, .7, 5000))


def ding(root, semis, a, long=1.4, gain=1.0):
    """One stroke of a bicycle bell."""
    y = found(root, a, long, semis)
    y = trim(band(y, 700, 13000), .001, .3)
    return y / np.abs(y).max() * gain


def spin():
    """The freewheel of a ten-speed, very close: what you hear when you stop pedalling."""
    x = found("tenspeed", 17.7, 5.2).mean(1)
    a, z = s.at(s.S("coast")), s.at(s.S("hill"), 3)
    n = round((z - a) * SR)
    rate = np.exp2(-1.5 * np.linspace(0, 1, n))  # and it slows with the wheel
    k = np.cumsum(rate)
    loop = np.concatenate([x, x[::-1]])
    y = np.interp(k % (len(loop) - 1), np.arange(len(loop)), loop).astype("f")
    y /= y.std() + 1e-9
    y *= .1 * np.interp(np.arange(n) / n, [0, .02, .5, 1], [0, 1, .5, 0]).astype("f")
    out = silence(s.N)
    put(out, band(np.stack([y, np.roll(y, 230)], 1), 500, 9000), a)
    # and at the very end, on the lawn
    a = s.at(s.S("end"), 0)
    n = round(4.5 * SR)
    k = np.cumsum(np.exp2(-1.7 * np.linspace(0, 1, n)))
    y = np.interp(k % (len(loop) - 1), np.arange(len(loop)), loop).astype("f")
    y *= .07 / (y.std() + 1e-9) * np.interp(np.arange(n) / n, [0, .05, .4, 1], [0, 1, .4, 0]).astype("f")
    put(out, band(np.stack([y, np.roll(y, 230)], 1), 500, 8000), a)
    return out


PLAYERS = dict(card=card, spin=spin)
