"""Two recorded kits.

play(...)       a big, roomy rock kit (Big Rusty Drums, Karoryfer, CC0): every piece through its own microphone plus a pair overhead
soft_kit.play   the smaller, drier studio kit with claps, snaps, shaker, tambourine, brushes and mallets: import it from soundings.sound

An event is (seconds, name, how hard 0-1). Harder picks a harder recorded hit, not a louder copy of the same one."""
import json
from collections import defaultdict
from functools import lru_cache

import numpy as np

from .. import BANKS, SR
from ..sound import put

HOME = BANKS / "drums"
NAMES = dict(
    kick="kick_24-kick", snare="snare_14-center", crack="snare_14-rimshot", edge="snare_14-edge", hat="hihat_14-tc", hat_loose="hihat_14-lc",
    hat_half="hihat_14-ho", hat_open="hihat_14-open", foot="hihat_14-chik", crash="crash_17-cr", crash2="crash_sizzle_17-cr", ride="ride_22-rd",
    bell="ride_22-bl", wash="ride_22-ed", tom1="tom_14-center", tom2="tom_15-center", floor="tom_18-center")
PAN = dict(hat=.35, crash=.45, crash2=-.5, ride=-.35, tom1=.25, tom2=-.05, floor=-.4)


def group(n):
    if n.startswith(("hat", "foot")):
        return "hat"
    if n in ("snare", "crack", "edge"):
        return "snare"
    if n.startswith(("tom", "floor")):
        return "toms"
    return "kick" if n == "kick" else "cymbals"


@lru_cache(None)
def bank():
    out = defaultdict(list)
    for i in range(3):
        for k, v in json.loads((HOME / f"index{i}.json").read_text()).items():
            name, layer, take = k.rsplit("_", 2)
            out[name].append((int(layer), int(take), k, v))
    return {k: sorted(v, key=lambda r: r[:2]) for k, v in out.items()}


@lru_cache(400)
def wave(key, mic):
    return np.load(HOME / f"{key}_{mic}.npy")


def play(events, seconds, seed=0, length=None):
    """-> {"kick", "snare", "wires", "toms", "hat", "cymbals", "over"}, only the ones that were played.
    length: {name: seconds} to stop a sound early."""
    rng, n, last, length = np.random.default_rng(seed), round(seconds * SR), {}, length or {}
    out = defaultdict(lambda: np.zeros((n, 2), "f"))
    events = sorted(events)
    hats = [t for t, k, _ in events if group(k) == "hat"]
    for t, name, v in events:
        rows = bank()[NAMES[name]]
        low, top = min(r[0] for r in rows), rows[-1][0]
        want = low + np.clip(v, 0, 1) * (top - low)
        pool = sorted(rows, key=lambda r: (abs(r[0] - want), rng.random()))[:4]
        pool = [r for r in pool if r[2] != last.get(name)]
        _, _, key, info = pool[int(rng.integers(len(pool)))]
        last[name] = key
        ref = np.median([r[3]["level"] for r in rows if r[0] >= top - 1])
        gain = 20 * np.log10(.06 / ref) + 9 * np.log2(max(.08, v)) - 20 * np.log10(info["level"] / ref) * .5
        kind, cut = group(name), length.get(name)
        if kind == "hat":  # one pair of cymbals: the next hit stops this one
            after = next((h for h in hats if h > t + .01), None)
            cut = min(cut or 9, after - t + .012) if after else cut
        for mic in info["mics"]:
            y = wave(key, mic)
            if cut:
                y = y[: round(cut * SR)].copy()
                m = min(len(y), round(.05 * SR if kind != "hat" else 700))
                y[-m:] *= np.linspace(1, 0, m, dtype="f")[:, None] ** 1.5
            if mic == "oh":
                put(out["over"], y, t, gain)
            else:
                put(out[kind if mic != "btm" else "wires"], y.mean(1), t, gain, PAN.get(name, 0) * (kind != "snare"))
    return dict(out)
