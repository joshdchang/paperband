"""One bass that is the whole band, and a kick like a door.

low    a long tone that starts with a thump, slides the way a finger would, growls when it is leaned on, and shuts dead. Two parts: the floor (one place, clean, under 110 Hz)
       and the grain (its own overtones, wide), so that the bottom stays still while the size of it changes.
door   a heavy door closing in a small stone room: a thud that drops from 130 Hz to 46, wood, a latch

This is the modern way of making a bottom and not a stand-in for a real bass: bass and kick are one instrument, the kick has the first 60 ms and the bass comes up behind it."""
import numpy as np
from scipy.signal import butter, sosfilt

from .. import SR, ledger
from ..sound import band, put, room
from . import instrument


def _curve(path, t):
    """Pitch along a path of (seconds in, midi, seconds it takes to get there): straight in pitch, soft at both ends."""
    y = np.full(len(t), float(path[0][1]))
    for (_, was, _), (a, m, take) in zip(path, path[1:]):
        q = np.clip((t - a) / max(take, .004), 0, 1)
        y += (m - was) * (q * q * (3 - 2 * q))
    return y


def low(seconds, notes, drive=1.6, grain=.5, wide=.012, thump=5.0, shut=.045, seed=4, who="bass"):
    """notes: [(seconds, path, seconds long, 0-1)], path = [(0, midi, 0), (when, midi, how long the slide takes), ...]. -> (floor, grain), (samples, 2) each."""
    n, rng = round(seconds * SR), np.random.default_rng(seed)
    floor, upper = np.zeros(n, "f"), np.zeros((n, 2), "f")
    for t0, path, d, v in notes:
        ledger.note(who, t0, path[-1][1], d)
        m = round((d + shut) * SR)
        t = np.arange(m) / SR
        pitch = _curve(path, t) + thump * v * np.exp(-t / .016)
        # the tail fades slowly and is closed by hand: silence after it is part of the part
        env = np.minimum(t / .006, 1) * (.72 + .28 * np.exp(-t / .22)) * np.exp(-t / 3.2) * np.clip((d + shut - t) / shut, 0, 1) ** 1.3
        turn = 2 * np.pi * np.cumsum(440 * 2 ** ((pitch - 69) / 12)) / SR
        x = np.sin(turn) + .1 * np.sin(2 * turn + .5)
        a = round(t0 * SR)
        if a < 0 or a >= n:
            continue
        z = min(m, n - a)
        floor[a: a + z] += (np.tanh(x * (1 + .5 * drive * v)) * env * v)[:z].astype("f")
        for side, off in ((0, -1), (1, 1)):  # the overtones are a second player of the same line, a hair apart in each ear
            w = turn * (1 + off * wide / 12) + .4 * off
            pull = env * v * (1 + .5 * np.exp(-t / .12))
            g = np.tanh(3.2 * drive * pull * (np.sin(w) + .35 * np.sin(2 * w + .9)) + .55 * pull) - np.tanh(.55 * pull)
            g += .22 * np.tanh(6 * drive * pull * np.sin(w * 2 + .3)) * pull
            upper[a: a + z, side] += (g * np.clip(env * v * 3, 0, 1))[:z].astype("f")
    floor = sosfilt(butter(4, 118, fs=SR, output="sos"), floor).astype("f")
    upper = band(upper, 115, 2600)
    return np.repeat(floor[:, None], 2, 1) * .3, upper * .3 * grain


def door(seconds, events, seed=6, size=.35, deep=46.0):
    """events: [(seconds, 0-1)]"""
    n, rng = round(seconds * SR), np.random.default_rng(seed)
    out = np.zeros((n, 2), "f")
    for t0, v in events:
        t = np.arange(round(.42 * SR)) / SR
        f = deep + (118 * v) * np.exp(-t / .021) + 30 * np.exp(-t / .07)
        thud = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (.085 + .04 * v)) * np.minimum(t / .0012, 1)
        wood = sum(a * np.sin(2 * np.pi * h * rng.uniform(.985, 1.015) * t + rng.uniform(0, 6)) * np.exp(-t / d) for h, a, d in ((187, .34, .03), (311, .2, .02), (524, .13, .013), (890, .08, .008)))
        slap = sosfilt(butter(2, [700, 5200], fs=SR, btype="bandpass", output="sos"), rng.standard_normal(len(t))) * np.exp(-t / .0045) * .5
        y = np.tanh(1.7 * v * (thud + wood * v + slap * v * v)) * .62 * v ** .4
        put(out, y.astype("f"), t0)
    return out + .22 * room(band(out, 140, 5000), .45, size, 4200)


@instrument("trapdoor_bass", 24, 60, ways=("slide",))
def play(notes, seconds, seed=4, drive=1.6, grain=.5, wide=.012, thump=5.0):
    """The bass that is the whole band: a clean floor under 110 Hz and its own growl, wide, over it. "slide": from the note before it, the way a finger would. grain: how much of the growl."""
    was, rows = None, []
    for at, key, long, hard, how in sorted(notes):
        rows.append((at, [(0, was, 0), (0, key, .09)] if "slide" in how and was is not None else [(0, key, 0)], long, hard))
        was = key
    return .5 * sum(low(seconds, rows, drive, grain, wide, thump, seed=seed))
