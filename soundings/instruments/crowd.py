"""A roomful of people who stamp and clap. small_kit.py plays them, each as a stem of its own."""
from functools import lru_cache

import numpy as np

from .. import SR
from ..recordings import index, read
from ..sound import add, db, fade, highpass, lowpass, passband, room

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
            g = np.float32(db(level + 26 * np.log10(max(0.05, mine)) - 5 * w["far"] - 10 * np.log10(len(who)) + 2))
            add(out, y[:, None] * np.sqrt([1 - w["pan"], 1 + w["pan"]]).astype("f"), when - lead + (w["late"] + rng.normal(0, 0.013)) * (1.25 - 0.75 * min(1, v) if sound == "stomp" else 1.35) + 0.006 * w["far"] + loose, g)  # the harder feet are meant, the more they agree; hands never quite do
    if sound == "stomp":  # heard from across the floor: the knock and the room, and little of the weight, which up close is somebody walking over the microphone
        out = highpass(out, 75)
        return fade(out * 0.8 + 0.95 * size * room(highpass(out, 140), 0.6 + 0.6 * size, 0.6, 4200), 0, .02)
    return fade(out + 0.5 * size * room(out, 0.55 + 0.5 * size, 0.55, 4500), 0, .02)
