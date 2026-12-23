"""Reeds and a bellows: a harmonium and an accordion."""
from functools import partial

import numpy as np

from .. import SR
from ..recordings import index, read
from ..sound import add, db, fade, hz, lowpass, passband
from . import instrument
from .hold import colour, life
from .playing import RANGE, STEP, bent, chords, drawn, grid, held, leaned, nearest, smooth, wander

REEDS = dict(
    harmonium=dict(low=36, high=79, speak=0.07, scoop=14, sag=5, pump=1.25, air=-44, off=0.1, spread=0.035, dull=0.15, key=-34),
    accordion=dict(low=45, high=81, speak=0.012, scoop=6, sag=2, pump=0, air=-52, off=0.05, spread=0.005, dull=0.5, key=-51, beat=2.8, alive=1.15),
)


def pumping(t, stroke, rng):
    """One stroke of the hand after another: a shove, a sag, and the moment it turns round. stroke: seconds, about."""
    at, push = 0.0, np.ones(len(t))
    while at < t[-1]:
        long, deep = stroke * rng.uniform(0.6, 1.6), rng.uniform(0.04, 0.26)
        u = (t - at) / long
        on = (u >= 0) & (u < 1)
        push[on] = 1 - deep * np.interp(u[on], [0, rng.uniform(0.15, 0.4), 0.8, 1], [1, -0.4, 0.3, 1])
        at += long
    return np.convolve(np.pad(push, 6, "edge"), np.hanning(15)[1:-1] / 7, "valid")


def turnings(notes, rng):
    """When an accordion's bellows go the other way: every few seconds, at the start of a chord if there is one."""
    turns, last = [], 0.0
    for a, z, *_ in chords(notes):
        if a - last > 1.6:
            turns.append(a)
            last = a
        while z - last > 4.2:
            last += rng.uniform(2.8, 4.0)
            turns.append(last)
    return turns


def beaten(name, how, rows, row, midi, long, y, rng):
    """Two reeds a note, one a little sharp: real ones swell against each other about three times a second (five CC0 clips of people playing), and it hides that ours are loops."""
    other = sorted((r for r in rows if r is not row), key=lambda r: abs(r["midi"] - midi))[int(rng.integers(2))]
    z, _ = held(name, other, midi + 12 * np.log2(1 + how["beat"] * rng.uniform(0.75, 1.25) / hz(midi)), long)
    m = min(len(y), len(z))
    return 0.8 * y[:m] + rng.uniform(0.42, 0.6) * z[:m]


def breathing(y, how, midi, v, wind, lead, long, rng):
    """A held reed under the pressure of the moment: louder, brighter and a little flat with more of it. wind: that pressure, one value every STEP samples from where y begins."""
    m = len(y) // STEP + 3
    wind = np.concatenate([wind[:m], np.repeat(wind[-1:] if len(wind) else [0.0], max(0, m - len(wind)))])
    soft = np.clip(wind * (1 + (0.14 if how["pump"] else 0.13) * wander(rng, m, 0.8 if how["pump"] else 0.45)), 0.02, 1.2)  # no two reeds take the wind alike
    cents = -how["sag"] * (soft - 0.6) * 2 + 1.5 * wander(rng, m, 1.5) - how["scoop"] * rng.uniform(0.5, 1.5) * np.exp(-np.arange(m) * STEP / SR / 0.05)
    bright = smooth(np.clip(how["dull"] + 1.05 * soft, 0, 1), len(y))
    y = lowpass(y, max(500, 2.2 * hz(midi)), 1) * (1 - bright) + y * bright
    speak = how["speak"] * (1 + 1.4 * np.clip((60 - midi) / 24, 0, 1)) * (1.6 - soft[min(m - 1, 8)]) * rng.uniform(0.6, 1.6)
    gain = db(RANGE * np.log10(soft)) * (0.75 + 0.5 * v / max(v, soft.max(), 0.05) * 0.5)
    if "alive" in how:  # its recordings are short, so they move as a harmonium's long ones do; a harmonium has that already
        loud, sway, parts = life("harmonium", midi, m, rng, how["alive"])
        y = colour(y, hz(midi), parts, RANGE * np.log10(soft), begin=0.035, lead=lead, stop=lead + long)
        cents, gain = cents + sway, gain * db(loud)
    y = bent(y, cents, gain)
    a = max(64, int(speak * SR))
    y[:a] *= np.sin(np.linspace(0, np.pi / 2, a, dtype="f"))[:, None] ** 2
    return y


def reeds(name, notes, seconds, seed=0, bellows=None):
    """Pressure is shared by every reed that is open: more of it is louder, brighter and a little flat, and low reeds need longer to speak.
    An accordion's bellows turn round every few seconds, at the start of a chord if there is one; whoever works a harmonium pumps, and you can hear each push.
    Fingers don't land or leave together, and on a harmonium the ones that two chords share stay down."""
    how, rng = REEDS[name], np.random.default_rng(seed)
    t, n = grid(seconds + 1), int(seconds * SR)
    p = leaned(notes, t, rng, real=0.0 if how["pump"] else 0.75) if bellows is None else drawn(bellows, t) * 0.8
    p = p * (1 + 0.05 * wander(rng, len(t), 0.5))
    if how["pump"]:
        p = p * pumping(t, how["pump"], rng)
    turns = [] if how["pump"] else turnings(notes, rng)
    for a in turns:
        p = p * (1 - 0.55 * np.exp(-0.5 * ((t - a + 0.01) / 0.022) ** 2))
    p = np.clip(p, 0.0, 1.2)
    out, count = np.zeros((n, 2), "f"), {}
    rows, lets_go = ([r for r in index(name) if r["part"] == part] for part in ("", "off"))
    keys = [r for r in index("piano_noise") if r["part"] == "key"]
    for when, midi, long, v in _tied(notes) if how["pump"] else sorted(notes):
        if not how["low"] <= midi <= how["high"]:
            raise ValueError(f"{name} covers midi {how['low']}-{how['high']}, not {midi}")
        count[midi] = count.get(midi, int(rng.integers(2))) + 1
        row = nearest(rows, midi, count[midi])
        long, start = max(0.08, long + rng.normal(0, 1.8 * how["spread"])), when + rng.normal(0, how["spread"])
        y, lead = held(name, row, midi, long + how["off"] + 0.05)
        if "beat" in how:
            y = beaten(name, how, rows, row, midi, long + how["off"] + 0.05, y, rng)
        y = breathing(y, how, midi, v, p[max(0, round((start - lead) * SR / STEP)):], lead, long, rng)
        off = int((lead + long) * SR)
        if off < len(y):
            if lets_go:  # the button coming up, recorded
                q = nearest(lets_go, midi)
                z, _ = read(name, q | {"onset": 0}, 2 ** ((midi - q["midi"]) / 12), 0.4, 0.0)
                here = np.sqrt((y[max(0, off - 2400) : off] ** 2).mean()) / (np.sqrt((z[:1200] ** 2).mean()) + 1e-9)
                add(out, fade(z * np.float32(here * db(rng.uniform(-10, -2))), 0, .02), start - lead + off / SR)
            env = np.zeros(len(y) - off, "f")
            m = min(len(env), int((0.012 if lets_go else how["off"]) * SR))
            env[:m] = np.cos(np.linspace(0, np.pi / 2, m, dtype="f")) ** 2
            y[off:] *= env[:, None]
        add(out, fade(y, 0, 0.01), start - lead)
        for at, less in ((start - 0.012, 0), (start + long, 4)):  # the key itself
            z, ahead = read("piano_noise", keys[int(rng.integers(len(keys)))], 2 ** rng.uniform(-0.9, -0.3), 0.3, 0.01)
            z = passband(z - z.mean(0), 90, 3200)
            add(out, fade(z * np.float32(db(how["key"] - less + rng.normal(0, 4)) / (np.abs(z).max() + 1e-9)), 0, 0.1), at - ahead)
    # air: what leaks round the valves while the bellows move, and a breath when they turn
    hiss = passband(rng.normal(size=(n, 2)).astype("f"), 350, 3800, 1)
    move = p + sum((0.8 * np.exp(-0.5 * ((t - a) / 0.05) ** 2) for a in turns), np.zeros(len(t)))
    return fade(out + hiss / hiss.std() * smooth(move**0.7, n) * np.float32(db(how["air"])), 0, .02)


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


for name, how in REEDS.items():
    instrument(name, how["low"], how["high"])(partial(reeds, name))
