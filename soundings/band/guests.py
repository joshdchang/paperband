"""Players who are not part of the usual band. keys.play and kit.play call them by name, with the same notes as everybody else.

    harmonium accordion      reeds and a bellows      bellows=[(seconds, 0-1), ..]
    piano_felt               close, hammers and all   pedal=[(down, up), ..]
    tape_flutes tape_strings a strip of tape per key
    synth_bass synth_poly    made in code             filter=[(seconds, 0-1), ..]
    stomps claps_all         a roomful of people      (kit.play)

Left alone, each one phrases for itself: the bellows lean into a chord and ease before the next, the pedal comes up when the bass moves.
A control given by the song replaces that. Every recording is in banks/guests; the two synths are the only sounds here that are not recordings."""

from functools import lru_cache

import numpy as np
from numba import njit

from ..dsp import render_voice, room
from ..players.tape import passband
from .bank import SR, add, db, highpass, index, lowpass, read, tail
from .keys import FULL, RANGE, _even, _sustain

STEP = 240  # samples between two points of a control: 5 ms
STRIKE = 0.06  # notes starting closer together than this are one chord


# what a hand, a foot or a pair of lungs does


def grid(seconds):
    return np.arange(int(seconds * SR) // STEP + 3) * STEP / SR


def wander(rng, n, seconds):
    """A slow drift with no pattern to it, about 1 either way, changing over roughly this many seconds."""
    k = max(3, int(seconds * SR / STEP))
    w = np.hanning(k + 2)[1:-1]
    return np.convolve(rng.normal(size=n + k), w / np.sqrt((w**2).sum()), "valid")[:n]


def chords(notes):
    """Notes that start together: [(start, end, how hard, [notes])]."""
    out = []
    for n in sorted(notes):
        if out and n[0] - out[-1][0][0] < STRIKE:
            out[-1].append(n)
        else:
            out.append([n])
    return [(c[0][0], max(t + d for t, _, d, _ in c), float(np.mean([v for *_, v in c])), c) for c in out]


def leaned(notes, t, rng, start=0.62, end=0.72, peak=0.55):
    """Pressure over time from somebody who phrases: soft into a phrase, leaning somewhere past the middle of its chords, easing before the next, gone when nothing is held.
    A chord that follows another without a gap starts from wherever the last one left off."""
    p, left = np.zeros(len(t)), None
    rows = chords(notes)
    for i, (a, z, v, _) in enumerate(rows):
        nxt = rows[i + 1][0] if i + 1 < len(rows) else 1e9
        z = min(z, nxt)
        long = z - a
        lean = np.clip((long - 0.25) / 1.2, 0, 1)  # a short chord is one push, a long one is a phrase
        top = a + long * (peak + rng.uniform(-0.25, 0.25))
        lo, hi = (1 - (1 - k) * lean * rng.uniform(0.4, 1.3) for k in (start, end))
        lo = lo if left is None else left
        left = hi if nxt - z < 0.12 else None
        on = (t >= a) & (t < z)
        p[on] = v * np.interp(t[on], [a, a + 0.6 * (top - a), top, z], [lo, 0.5 * (lo + 1) + 0.12 * lean, 1, hi])
        if nxt - z > 0.02:
            late = (t >= z) & (t < min(nxt, z + 0.35))
            p[late] = v * hi * np.exp(-(t[late] - z) / 0.09)
    k = np.hanning(15)
    return np.convolve(p, k / k.sum(), "same")


def drawn(points, t):
    a = np.array(sorted(points), float)
    return np.interp(t, a[:, 0], a[:, 1])


def nearest(rows, midi, turn=0):
    """The recordings of the closest note; when there is only one, a neighbour takes every other turn."""
    order = sorted(rows, key=lambda r: abs(r["midi"] - midi))
    best = [r for r in order if r["midi"] == order[0]["midi"]]
    if len(best) == 1:
        best += [r for r in order[1:3] if abs(r["midi"] - midi) <= 2][:1]
    return best[turn % len(best)]


def held(folder, row, midi, seconds, pre=0.03):
    """One recording at this pitch for as long as it is wanted, at the level all instruments share. If it is long enough it is left as it was played; only a loop is evened out first."""
    y, lead = read(folder, row, 2 ** ((midi - row["midi"] - row["cents"] / 100) / 12), min(seconds, 24.0), pre)
    ease = -3.0 * max(0.0, (midi - 72) / 12)
    n = int(seconds * SR)
    return (y[:n] if len(y) >= n else _sustain(_even(y), n)) * np.float32(db(FULL + ease - row["level"])), lead


def bent(y, cents, gain):
    """The same sound with its pitch and its level drawn by hand, a point every STEP samples."""
    n = len(y) - 8
    ctl = np.stack([2 ** (cents / 1200), gain], 1).astype("f")
    k = n // STEP + 3
    ctl = np.concatenate([ctl[:k], np.repeat(ctl[-1:], max(0, k - len(ctl)), 0)])
    return np.stack([render_voice(np.ascontiguousarray(y[:, c]), ctl, STEP, n, 0.0) for c in (0, 1)], 1)


def smooth(x, n):
    """A control at one point every STEP samples, as one value a sample."""
    return np.interp(np.arange(n), np.arange(len(x)) * STEP, x).astype("f")[:, None]


# reeds and a bellows

REEDS = dict(
    harmonium=dict(low=36, high=79, speak=0.07, scoop=14, sag=5, pump=1.25, air=-44, off=0.1, spread=0.035, dull=0.15, key=-34),
    accordion=dict(low=45, high=81, speak=0.012, scoop=6, sag=2, pump=0, air=-52, off=0.05, spread=0.005, dull=0.5, key=-51, beat=2.8),
)


def reeds(name, notes, seconds, seed=0, bellows=None):
    """Pressure is shared by every reed that is open: more of it is louder, brighter and a little flat, and low reeds need longer to speak.
    An accordion's bellows turn round every few seconds, at the start of a chord if there is one; whoever works a harmonium pumps, and you can hear each push.
    Fingers don't land or leave together, and on a harmonium the ones that two chords share stay down."""
    how, rng = REEDS[name], np.random.default_rng(seed)
    t, n = grid(seconds + 1), int(seconds * SR)
    p = leaned(notes, t, rng) if bellows is None else drawn(bellows, t) * 0.8
    p = p * (1 + 0.05 * wander(rng, len(t), 0.5))
    if how["pump"]:
        at, push = 0.0, np.ones(len(t))
        while at < t[-1]:  # one stroke of the hand after another: a shove, a sag, and the moment it turns round
            stroke, deep = how["pump"] * rng.uniform(0.6, 1.6), rng.uniform(0.04, 0.26)
            u = (t - at) / stroke
            on = (u >= 0) & (u < 1)
            push[on] = 1 - deep * np.interp(u[on], [0, rng.uniform(0.15, 0.4), 0.8, 1], [1, -0.4, 0.3, 1])
            at += stroke
        p = p * np.convolve(np.pad(push, 6, "edge"), np.hanning(15)[1:-1] / 7, "valid")
    turns, last = [], 0.0
    if not how["pump"]:
        for a, z, *_ in chords(notes):
            if a - last > 1.6:
                turns.append(a)
                last = a
            while z - last > 4.2:
                last += rng.uniform(2.8, 4.0)
                turns.append(last)
        for a in turns:
            p = p * (1 - 0.55 * np.exp(-0.5 * ((t - a + 0.01) / 0.022) ** 2))
    p = np.clip(p, 0.0, 1.2)
    out, count = np.zeros((n, 2), "f"), {}
    rows = [r for r in index(name) if r["part"] == ""]
    lets_go = [r for r in index(name) if r["part"] == "off"]
    keys = [r for r in index("piano_noise") if r["part"] == "key"]
    for when, midi, long, v in _tied(notes) if how["pump"] else sorted(notes):
        if not how["low"] <= midi <= how["high"]:
            raise ValueError(f"{name} covers midi {how['low']}-{how['high']}, not {midi}")
        count[midi] = count.get(midi, int(rng.integers(2))) + 1
        row = nearest(rows, midi, count[midi])
        long, start = max(0.08, long + rng.normal(0, 1.8 * how["spread"])), when + rng.normal(0, how["spread"])
        y, lead = held(name, row, midi, long + how["off"] + 0.05)
        if "beat" in how:  # two reeds a note, one a little sharp: real ones swell against each other about three times a second (five CC0 clips of people playing), and it hides that ours are loops
            other = sorted((r for r in rows if r is not row), key=lambda r: abs(r["midi"] - midi))[int(rng.integers(2))]
            hz = 440 * 2 ** ((midi - 69) / 12)
            z, _ = held(name, other, midi + 12 * np.log2(1 + how["beat"] * rng.uniform(0.75, 1.25) / hz), long + how["off"] + 0.05)
            m = min(len(y), len(z))
            y = 0.8 * y[:m] + rng.uniform(0.42, 0.6) * z[:m]
        k = max(0, round((start - lead) * SR / STEP))
        mine = p[k : k + len(y) // STEP + 3]
        mine = np.concatenate([mine, np.repeat(mine[-1:] if len(mine) else [0.0], max(0, len(y) // STEP + 3 - len(mine)))])
        soft = np.clip(mine * (1 + (0.14 if how["pump"] else 0.13) * wander(rng, len(mine), 0.8 if how["pump"] else 0.45)), 0.02, 1.2)  # no two reeds take the wind alike
        cents = -how["sag"] * (soft - 0.6) * 2 + 1.5 * wander(rng, len(mine), 1.5) - how["scoop"] * rng.uniform(0.5, 1.5) * np.exp(-np.arange(len(mine)) * STEP / SR / 0.05)
        bright = smooth(np.clip(how["dull"] + 1.05 * soft, 0, 1), len(y))
        f0 = 440 * 2 ** ((midi - 69) / 12)
        y = lowpass(y, max(500, 2.2 * f0), 1) * (1 - bright) + y * bright
        speak = how["speak"] * (1 + 1.4 * np.clip((60 - midi) / 24, 0, 1)) * (1.6 - soft[min(len(soft) - 1, 8)]) * rng.uniform(0.6, 1.6)
        gain = db(RANGE * np.log10(soft)) * (0.75 + 0.5 * v / max(v, soft.max(), 0.05) * 0.5)
        y = bent(y, cents, gain)
        a = max(64, int(speak * SR))
        y[:a] *= np.sin(np.linspace(0, np.pi / 2, a, dtype="f"))[:, None] ** 2
        off = int((lead + long) * SR)
        if off < len(y):
            if lets_go:  # the button coming up, recorded
                q = nearest(lets_go, midi)
                z, _ = read(name, q | {"onset": 0}, 2 ** ((midi - q["midi"]) / 12), 0.4, 0.0)
                here = np.sqrt((y[max(0, off - 2400) : off] ** 2).mean()) / (np.sqrt((z[:1200] ** 2).mean()) + 1e-9)
                add(out, tail(z * np.float32(here * db(rng.uniform(-10, -2)))), start - lead + off / SR)
                fall = int(0.012 * SR)
            else:
                fall = int(how["off"] * SR)
            env = np.zeros(len(y) - off, "f")
            m = min(len(env), fall)
            env[:m] = np.cos(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2
            y[off:] *= env[:, None]
        add(out, tail(y, 0.01), start - lead)
        for at, less in ((start - 0.012, 0), (start + long, 4)):  # the key itself
            z, ahead = read("piano_noise", keys[int(rng.integers(len(keys)))], 2 ** rng.uniform(-0.9, -0.3), 0.3, 0.01)
            z = passband(z - z.mean(0), 90, 3200)
            add(out, tail(z * np.float32(db(how["key"] - less + rng.normal(0, 4)) / (np.abs(z).max() + 1e-9)), 0.1), at - ahead)
    # air: what leaks round the valves while the bellows move, and a breath when they turn
    hiss = rng.normal(size=(n, 2)).astype("f")
    hiss = passband(hiss, 350, 3800, 1)
    move = p + sum((0.8 * np.exp(-0.5 * ((t - a) / 0.05) ** 2) for a in turns), np.zeros(len(t)))
    return tail(out + hiss / hiss.std() * smooth(move**0.7, n) * np.float32(db(how["air"])))


def _tied(notes):
    """Notes that two chords in a row share are held through."""
    out = []
    for a, _, _, c in chords(notes):
        for t, m, d, v in c:
            old = next((r for r in out if r[1] == m and len(c) > 2 and abs(r[0] + r[2] - a) < 0.12), None)
            if old:
                old[2] = t + d - old[0]
            else:
                out.append([t, m, d, v])
    return out


# a piano with the lid off and felt over the strings


def felt(notes, seconds, seed=0, pedal=None, close=1.0):
    """Two sets of recordings from inside one piano: dampers down, and dampers up with every other string answering. The strip of felt takes the top off, more of it the softer the key goes
    down, so what the hands and feet do is nearly as loud as the note. pedal: [(down, up), ..] in seconds; [] never uses it. close: how much of the keys and pedal is heard."""
    rng, n = np.random.default_rng(seed), int(seconds * SR)
    out, turn = np.zeros((n, 2), "f"), {}
    notes = sorted(notes)
    if pedal is None:  # up as the harmony moves, which is when the left hand does, and down again just behind it
        moves = [t for i, (t, m, *_) in enumerate(notes) if m < 57 and (i == 0 or t - max([a for a, b, *_ in notes[:i] if b < 57], default=-9) > 0.55)] or [t for t, *_ in chords(notes)][::2]
        end = max((t + d for t, _, d, _ in notes), default=0) + 0.6
        pedal = [(a + rng.uniform(0.05, 0.12), b + rng.uniform(-0.01, 0.03)) for a, b in zip(moves, [*moves[1:], end])]
    noise = {k: [r for r in index("piano_noise") if r["part"] == k] for k in ("on", "off", "key")}

    def hear(row, when, level, speed=1.0, long=0.9):
        y, lead = read("piano_noise", row, speed, long, 0.02)
        y = passband(y - y.mean(0), 45, 2600)
        add(out, tail(y * np.float32(db(level) / (np.abs(y).max() + 1e-9)), 0.2), when - lead)

    for i, (a, b) in enumerate(pedal):
        if close:
            hear(noise["on"][int(rng.integers(4))], a, -38 + 20 * np.log10(close) + rng.normal(0, 1.5), 2 ** rng.normal(0, 0.06))
            hear(noise["off"][int(rng.integers(4))], b, -36 + 20 * np.log10(close) + rng.normal(0, 1.5), 2 ** rng.normal(0, 0.06))
    for when, midi, long, v in notes:
        if not 24 <= midi <= 100:
            raise ValueError(f"piano_felt covers midi 24-100, not {midi}")
        v = float(np.clip(v * rng.uniform(0.92, 1.07), 0.03, 1))
        down = next((b for a, b in pedal if a <= when < b), None)
        under = next((b for a, b in pedal if a <= when + long < b), None)
        stop = max(when + long, down or 0, under or 0)
        part = "up" if down else "down"
        turn[midi] = turn.get(midi, int(rng.integers(2))) + 1
        row = nearest([r for r in index("piano_felt") if r["part"] == part and r["layer"] == int(v + rng.normal(0, 0.05) > 0.5)], midi, turn[midi])
        f0 = 440 * 2 ** ((midi - 69) / 12)
        fall = 0.45 - 0.2 * (midi - 24) / 76
        y, lead = read("piano_felt", row, 2 ** ((midi - row["midi"] - row["cents"] / 100) / 12), min(stop - when + fall + 0.1, 16.0), 0.004)
        y = highpass(y, max(28, 0.55 * f0))
        # the hammer and the key before the string speaks stay as they are; only the string is behind the felt
        cut = max(3.0 * f0, 750 + 2100 * v)
        soft = lowpass(lowpass(y, cut, 1), 1.9 * cut + 900, 2)
        y = soft + close * 0.75 * (y - soft) * np.exp(-np.arange(len(y), dtype="f") / SR / 0.02)[:, None]
        lead += 0.045  # recordings start with the hammer on its way
        at = int((lead + 0.01) * SR)
        ref = 10 * np.log10(np.mean(y[at : at + int(0.35 * SR)] ** 2) + 1e-12)
        ease = -2.5 * max(0.0, (midi - 72) / 12)
        y *= np.float32(db(FULL + RANGE * np.log10(v) + ease - ref + rng.normal(0, 0.7)))
        off = int((lead + stop - when) * SR)
        if midi < 90 and off < len(y):
            env = db(-60 * np.arange(len(y) - off) / SR / fall).astype("f")
            m = min(len(env), int(0.03 * SR))
            env[:m] = 1 + (env[:m] - 1) * np.sin(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2
            y[off:] *= env[:, None]
        add(out, tail(y, 0.05), when - lead + rng.normal(0, 0.003))
        if close:
            row = noise["key"][int(rng.integers(len(noise["key"])))]
            hear(row, when + long + 0.01, -40 + 20 * np.log10(close) + 5 * (v - 0.5) + rng.normal(0, 2), 2 ** ((midi - 60) / 60 + rng.normal(0, 0.05)), 0.35)
    air = passband(rng.normal(size=(n, 2)).astype("f"), 120, 3000, 1)
    return tail(out + air / air.std() * np.float32(db(-66)) * close)


# one strip of tape under every key

TAPES = dict(tape_flutes=dict(low=55, high=91, top=6500, level=0), tape_strings=dict(low=43, high=88, top=9000, level=-1))


@lru_cache(maxsize=256)
def strip(name, midi, machine=0):
    """What was recorded for this key, once, a long time ago: eight seconds with its own start, its own level and its own idea of the pitch. Never looped."""
    rng, seconds = np.random.default_rng([midi, len(name), machine]), 8.0
    n = int((seconds + 0.2) * SR)
    y = np.zeros(n, "f")
    if name == "tape_flutes":
        takes = [("flute", r, 1.0) for r in sorted(index("flute"), key=lambda r: (abs(r["midi"] - midi), r["take"]))[machine: machine + 2]]
    else:
        part = "cello" if midi < 55 else "viola" if midi < 64 else "violin"
        close = sorted((r for r in index("strings") if r["part"] == part), key=lambda r: (abs(r["midi"] - midi), r["layer"]))[machine: machine + 3]
        takes = [("strings", r, 0.8) for r in close]
    for folder, row, g in takes:
        speed = 2 ** ((midi - row["midi"] - row["cents"] / 100 + rng.normal(0, 0.06)) / 12)
        x, _ = read(folder, row, speed, seconds + 0.2, 0.05)
        x = _sustain(x, n) if len(x) < n else x[:n]
        add_at = int(rng.uniform(0, 0.03) * SR)
        x = x.mean(1) / (10 ** (row["level"] / 20)) * g
        y[add_at:] += x[: n - add_at]
    y = passband(y, 110, TAPES[name]["top"], 1)
    e = np.sqrt(np.convolve(y**2, np.ones(4800, "f") / 4800, "same") + 1e-9)
    y = y * (e / np.median(e)) ** -0.45  # recorded hot, and levelled as they were
    y = np.tanh(1.3 * y / (2.6 * y.std())) * db(rng.normal(0, 1.6))
    return (y / np.sqrt(np.mean(np.tanh(1.3 * np.linspace(-1, 1, 99)) ** 2))).astype("f")


def tape(name, notes, seconds, seed=0, wide=.85, pedal=None):
    """The part played twice on the same machine on two different days, one to each side, with a foot on the volume pedal: that is how such keys stand on Feels Like, Wildest Dreams and Watch, where
    what is different between the two speakers is within 2 or 3 dB of what they share, and a held note moves by 2 to 4 dB. pedal: [(seconds, 0-1)], the foot."""
    n, t = int(seconds * SR), grid(seconds + 1)
    foot = drawn(pedal, t) if pedal else np.convolve(leaned(notes, t, np.random.default_rng(seed + 5), .5, .6, .5), np.hanning(41) / 20, "same") / max(np.mean([r[3] for r in notes]), .05)
    foot = smooth(np.clip(.38 + .68 * foot + .05 * wander(np.random.default_rng(seed + 9), len(t), .4), .15, 1.1), n)
    one, two = (_machine(name, notes, seconds, seed + 100 * j, j) for j in (0, 1))
    sides = np.stack([one * np.sqrt(1 + wide) + two * np.sqrt(1 - wide), one * np.sqrt(1 - wide) + two * np.sqrt(1 + wide)], 1) * np.float32(.72)
    return tail(sides * foot)


def _machine(name, notes, seconds, seed, machine):
    """Pressing a key pulls its tape past its head from the beginning, every time; after eight seconds there is no more tape. All the keys share one motor, so they waver together,
    and each strip slips a little on its own. How hard the key is held only presses the tape closer."""
    how, rng, n = TAPES[name], np.random.default_rng(seed), int(seconds * SR)
    t = grid(seconds + 9)
    motor = 6.5 * np.sin(2 * np.pi * 0.72 * t + rng.uniform(0, 6)) + 4 * wander(rng, len(t), 0.7) + 2.2 * np.sin(2 * np.pi * 7.1 * t)
    out = np.zeros(n, "f")
    for when, midi, long, v in sorted(notes):
        if not how["low"] <= midi <= how["high"]:
            raise ValueError(f"{name} covers midi {how['low']}-{how['high']}, not {midi}")
        x = strip(name, midi, machine)
        long = min(long, 8.0 - 0.1)
        m = min(int((long + 0.09) * SR), len(x) - 4000)
        k = max(0, round(when * SR / STEP))
        slip = 5 * wander(rng, m // STEP + 3, 1.2) - 45 * np.exp(-np.arange(m // STEP + 3) * STEP / SR / 0.025)
        u = np.arange(m // STEP + 3) * STEP / SR
        gain = np.clip(u / 0.012, 0, 1) * np.clip((long + 0.07 - u) / 0.07, 0, 1) * (1 + 0.05 * wander(rng, len(u), 0.3))
        y = render_voice(x, np.stack([2 ** ((motor[k : k + len(u)] + slip) / 1200), gain], 1), STEP, m, 0.0)
        y = lowpass(y, 2600 + 8000 * v, 1)
        thud = lowpass(rng.normal(size=2400).astype("f"), 180) * np.exp(-np.arange(2400, dtype="f") / 420)
        y[:2400] += thud / np.abs(thud).max() * 0.012
        hiss = passband(rng.normal(size=m).astype("f"), 900, 7000, 1)
        y += hiss / hiss.std() * db(-54) * smooth(gain, m)[:, 0]
        i = round((when + rng.normal(0, 0.013)) * SR)
        a, b = max(0, -i), min(m, n - i)
        if b > a:
            out[i + a : i + b] += y[a:b] * db(FULL + 12 * np.log10(max(v, 0.05)) + how["level"])
    return passband(out, 90, 11000, 1)


# a synthesiser with a warm-up time


@njit(cache=True)
def saws(freq, width, phase, shape):
    """One oscillator, band-limited. shape: 0 a saw, 1 a pulse."""
    out = np.empty(len(freq), np.float32)
    for i in range(len(freq)):
        d = freq[i]
        phase += d
        phase -= np.floor(phase)

        def edge(p):
            if p < d:
                p = p / d
                return p + p - p * p - 1
            if p > 1 - d:
                p = (p - 1) / d
                return p * p + p + p + 1
            return 0.0
        y = 2 * phase - 1 - edge(phase)
        if shape:
            q = phase + width[i]
            q -= np.floor(q)
            y -= 2 * q - 1 - edge(q)
        out[i] = y
    return out


@njit(cache=True)
def ladder(x, cutoff, res, drive):
    """Four stages in a row, each one bending as a transistor does, and what comes out fed back to the start. Run twice a sample. cutoff in Hz."""
    out = np.empty(len(x), np.float32)
    a = b = c = d = last = 0.0
    for i in range(len(x)):
        g = 1 - np.exp(-2 * np.pi * min(cutoff[i], 15000.0) / 96000)
        for k in (0.5, 1.0):
            u = np.tanh(drive * (last + (x[i] - last) * k) - res * d)
            a += g * (u - np.tanh(a))
            b += g * (np.tanh(a) - np.tanh(b))
            c += g * (np.tanh(b) - np.tanh(c))
            d += g * (np.tanh(c) - np.tanh(d))
        last = x[i]
        out[i] = d * (1 + 0.5 * res)
    return out


def synth(name, notes, seconds, seed=0, filter=None):
    """Nothing holds still: every oscillator drifts, no two notes get the same filter, and the filter follows how hard and how long a note is held.
    filter: [(seconds, 0-1)], a hand on the knob; half way is where the player would leave it."""
    rng, n, bass = np.random.default_rng(seed), int(seconds * SR), name == "synth_bass"
    t = grid(seconds + 4)
    hand = drawn(filter, t) if filter else np.full(len(t), 0.5) + 0.05 * wander(rng, len(t), 2.5)
    heat = 3 * wander(rng, len(t), 3.0)  # the whole box, in cents
    out, before, notes = np.zeros((n, 2), "f"), None, sorted(notes)
    for i, (when, midi, long, v) in enumerate(notes):
        if bass and i + 1 < len(notes):
            long = min(long, notes[i + 1][0] - when + 0.01)  # one voice
        fall = 0.09 if bass else 0.55
        m = int((long + fall * 2.2) * SR)
        u = np.arange(m // STEP + 3) * STEP / SR
        k = max(0, round(when * SR / STEP))
        knob, warm = (np.interp(np.arange(len(u)) + k, np.arange(len(t)), z) for z in (hand, heat))
        slide = 100 * (before - midi) * np.exp(-u / 0.022) if bass and before is not None and when - notes[i - 1][0] - notes[i - 1][2] < 0.04 else 0
        before = midi
        f0 = 440 * 2 ** ((midi - 69) / 12)
        y = np.zeros(m, "f")
        side = np.zeros(m, "f")
        for j, (octave, level, shape) in enumerate([(0, 0.75, 0), (0, 0.55, 1), (-1, 0.7, 1)] if bass else [(0, 0.6, 0), (0, 0.6, 0), (0, 0.35, 1), (-1, 0.3, 1)]):
            apart = (rng.normal(0, 3) if bass else (-6.5, 6.5, 0, 0)[j] + rng.normal(0, 2)) + (2.5 if bass else 5.5) * wander(rng, len(u), 1.7 if bass else .8) + warm + slide
            hz = np.interp(np.arange(m), np.arange(len(u)) * STEP, f0 * 2 ** octave * 2 ** (apart / 1200)) / SR
            width = 0.5 + 0.17 * np.sin(2 * np.pi * rng.uniform(0.2, 0.5) * np.arange(m) / SR + rng.uniform(0, 6))
            z = level * saws(hz, width, rng.uniform(), shape)
            y += z
            if not bass:
                side += z * (1, -1, 0.3, 0)[j]
        noise = lowpass(rng.normal(size=m).astype("f"), 5000, 1) * 0.02
        rise, sink, keep = (0.004, 0.24 + 0.2 * rng.uniform(), 0.32) if bass else (0.05 + 0.25 * (1 - v), 1.4, 0.6)
        env = np.minimum(1 - np.exp(-u * 3 / rise), 1) * (keep + (1 - keep) * np.exp(-np.maximum(0, u - rise) / sink))
        env = np.where(u < long, env, np.interp(long, u, env) * np.exp(-(u - long) / (fall / 3)))
        open_ = (np.log2(170 / 55) + 2.1 * v + 1.6 * v * env / max(env.max(), 1e-3)) if bass else (np.log2(260 / 55) + 1.7 * v + 1.5 * v * env + 0.12 * wander(rng, len(u), 0.8))
        cutoff = 55 * 2 ** (open_ + (0 if bass else .5) + 0.45 * np.log2(f0 / (65 if bass else 262)) + 3.6 * (knob - 0.5) + rng.normal(0, 0.09))
        cut = np.interp(np.arange(m), np.arange(len(u)) * STEP, cutoff)
        amp = np.minimum(1 - np.exp(-u * 4 / (0.005 if bass else rise)), 1) * ((0.72 + 0.28 * np.exp(-u / 0.5)) if bass else 1.0)
        amp = np.where(u < long, amp, np.interp(long, u, amp) * np.exp(-(u - long) / (fall / 3)))
        amp = smooth(np.convolve(np.pad(amp, 1, "edge"), [0.25, 0.5, 0.25], "valid"), m)[:, 0]
        res, drive = (0.9, 1.5) if bass else (0.55, 0.8)
        mid = ladder((y + noise).astype("f"), cut, res, drive) * amp
        both = np.stack([mid, mid], 1)
        if not bass:
            edge = ladder(side.astype("f"), cut * 0.9, res, drive) * amp * 0.95
            both = both + np.stack([edge, -edge], 1)
        ref = np.sqrt((mid[int(0.02 * SR) : int(0.5 * SR)] ** 2).mean()) + 1e-9
        both *= np.float32(db(FULL + RANGE * np.log10(max(v, 0.05)) - 1.5 * max(0, (midi - 72) / 12)) / ref) if bass else np.float32(0.9 * db(FULL + RANGE * np.log10(max(v, 0.05))) / (np.sqrt((mid**2).max()) / 2.2 + 1e-9))
        add(out, tail(both.astype("f"), 0.02), when + rng.normal(0, 0.002 if bass else 0.004))
    if not bass:
        out = _ensemble(out, rng)
    return tail(highpass(out, 28))


def _ensemble(x, rng):
    """Two short delays that never stop moving, as the old string machines had."""
    n = len(x)
    s = np.arange(n) / SR
    y = 0.62 * x
    for c in (0, 1):
        for rate, deep in ((0.45, 1.7), (5.1, 0.13)):
            at = np.arange(n) - (9 + 3 * c + deep * np.sin(2 * np.pi * rate * s + rng.uniform(0, 6))) * SR / 1000
            y[:, c] += (0.38, -0.38)[c] * np.interp(at, np.arange(n), x.mean(1), left=0)
    return y.astype("f")


# a roomful of people

CROWD = dict(stomps=("stomp", -13.0), claps_all=("clap", -19.0))


@lru_cache(maxsize=2048)
def _one(file, speed):
    row = next(r for r in index("people") if r["file"] == file)
    y, lead = read("people", row, speed, 0.9, 0.004)
    y = highpass(y.mean(1), 38 if row["sound"] == "stomp" else 220)
    return y / np.sqrt((y[int(lead * SR) :][: int(0.12 * SR)] ** 2).mean() + 1e-12), lead


def crowd(name, events, seconds, seed=0, size=0.8):
    """Everybody in the room does it once for each event [(seconds, how hard)]. Each person is somebody: their own shoes or hands, recorded by themselves, their own place in the room,
    their own habit of being early or late, and never the same take twice running. In a soft one some of them hardly bother."""
    sound, level = CROWD[name]
    rng = np.random.default_rng([seed, len(name)])
    rows = [r for r in index("people") if r["sound"] == sound]
    everyone = sorted({r["who"] for r in rows})
    out = np.zeros((int(seconds * SR), 2), "f")
    places = rng.permutation(np.linspace(-0.85, 0.85, len(everyone)))
    who = [dict(takes=[r for r in rows if r["who"] == k], late=rng.normal(0, 0.011), pan=p, far=rng.uniform(0, 1), size=2 ** (rng.normal(0, 0.8) / 12), last=None) for k, p in zip(everyone, places)]
    for when, v in sorted(events):
        loose, keen = rng.normal(0, 0.006), rng.uniform(0.45, 1.05)
        v = v * rng.uniform(0.72, 1.12)  # a room never puts the same weight into two steps
        for w in who:
            mine = v * rng.uniform(0.45, 1.2)
            if rng.uniform() > (0.55 + 1.2 * v if sound == "stomp" else keen * (0.6 + 0.6 * v)):  # some have a glass in the other hand
                continue
            ranked = sorted(w["takes"], key=lambda r: r["level"])
            at = int(np.clip(mine * len(ranked) + rng.normal(0, 0.25 * len(ranked)), 0, len(ranked) - 1))
            take = ranked[at]
            if take["file"] == w["last"] and len(ranked) > 1:
                take = ranked[at - 1]
            w["last"] = take["file"]
            y, lead = _one(take["file"], round(w["size"] * 2 ** (rng.choice([-2.4, -1.2, -0.5, 0, 0.6, 1.4]) / 12), 5))  # never quite the same board
            if sound == "clap":  # cupped or flat, and never twice the same way
                y = lowpass(y, rng.uniform(1600, 9000), 1) * rng.uniform(0.8, 1.3)
            y = lowpass(y, 9000 - 4500 * w["far"] - 2500 * (1 - mine), 1)
            if sound == "stomp":  # hard ones are short and all floor: a chest of drawers is what is left between 200 and 600 Hz
                y = y - passband(y[:, None], 210, 620, 1)[:, 0] * 0.55 * min(1, 1.2 * mine)
                y = y * np.exp(-np.maximum(0, np.arange(len(y), dtype="f") / SR - lead - 0.05) / (0.16 - 0.1 * min(1, mine)))
            g = db(level + 26 * np.log10(max(0.05, mine)) - 5 * w["far"] - 10 * np.log10(len(who)) + 2)
            add(out, y[:, None] * np.sqrt([1 - w["pan"], 1 + w["pan"]]).astype("f"), when - lead + (w["late"] + rng.normal(0, 0.013)) * (1.25 - 0.75 * min(1, v) if sound == "stomp" else 1.35) + 0.006 * w["far"] + loose, g)  # the harder feet are meant, the more they agree; hands never quite do
    if sound == "stomp":  # heard from across the floor: the knock and the room, and little of the weight, which up close is somebody walking over the microphone
        out = highpass(out, 75)
        return tail(out * 0.8 + 0.95 * size * room(highpass(out, 140), 0.6 + 0.6 * size, 0.6, 4200))
    return tail(out + 0.5 * size * room(out, 0.55 + 0.5 * size, 0.55, 4500))


def play(name, notes, seconds, seed=0, **how):
    if name in REEDS:
        return reeds(name, notes, seconds, seed, **how)
    if name in TAPES:
        return tape(name, notes, seconds, seed, **how)
    if name.startswith("synth"):
        return synth(name, notes, seconds, seed, **how)
    return felt(notes, seconds, seed, **how)
