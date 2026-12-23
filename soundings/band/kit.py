"""Recorded drums.

    from soundings.band import kit
    one = kit.hit("kick_soft", 0.8, np.random.default_rng(1))       # (n, 2) float32, 48 kHz
    stems = kit.play([(0.0, "kick_soft", .8), (0.6, "snare", .7)], seconds=4)

Each hit picks among the recorded takes closest in loudness to what the velocity
asks for, never one of the last takes used, then trims the remaining difference.
"""

from collections import defaultdict, deque
from functools import lru_cache

import numpy as np

from .bank import SR, add, db, highpass, index, loudness, read, tail, tilt

# sound: folder, stem, microphone mix (dB, pan -1..1), semitones, low cut Hz,
#        longest tail s, level at velocity 1 (dB RMS over the first 100 ms)
SOUNDS = {
    # The marching kick rings at 68-75 Hz as recorded; slowed 4 semitones it sits at 54-60.
    "kick_soft": ("kick_soft", "kick", {"reso": (0, 0), "beater": (-9, 0)}, -4, 25, 1.4, -11),
    "kick": ("kick_tight", "kick", {"kickmic": (0, 0), "mid": (4, 0)}, -2, 28, 0.7, -11),
    "snare": ("snare", "snare", {"top": (0, 0), "btm": (1, 0), "oh": (-2, 0)}, 0, 70, 1.3, -15),
    "snare_low": ("snare_low", "snare", {"top": (0, 0), "btm": (-1, 0), "oh": (0, 0)}, 0, 60, 1.7, -14),
    "rim": ("rim", "rim", {"snaremic": (0, 0), "oh": (-4, 0)}, 0, 120, 1.0, -22),
    "clap": ("clap", "clap", {"main": (0, 0)}, 0, 200, 1.3, -20),
    "clap_group": ("clap", "clap", {"main": (0, 0)}, 0, 200, 1.6, -19),
    "clap_dry": ("snap", "clap", {"main": (0, 0)}, 0, 200, 0.8, -25),
    "snap": ("snap", "clap", {"main": (0, 0)}, 0, 250, 0.7, -30),
    "hat": ("hat", "hat", {"oh": (0, 0.2)}, 0, 400, 0.6, -32),
    "hat_half": ("hat", "hat", {"oh": (0, 0.2)}, 0, 400, 1.6, -30),
    "hat_open": ("hat", "hat", {"oh": (0, 0.2)}, 0, 400, 3.0, -31),
    "hat_pedal": ("hat", "hat", {"oh": (0, 0.2)}, 0, 400, 0.8, -33),
    "shaker": ("shaker", "shaker", {"close": (0, -0.3), "mid": (0, -0.3)}, 0, 500, 0.5, -33),
    "shaker_up": ("shaker", "shaker", {"close": (0, -0.3), "mid": (0, -0.3)}, 0, 500, 0.5, -35),
    "tambourine": ("tambourine", "tambourine", {"main": (0, 0.3)}, 0, 500, 1.2, -25),
    "tom": ("floor_tom", "tom", {"mid": (0, -0.2), "kickmic": (-3, -0.2), "oh": (-3, -0.2)}, -2, 40, 2.4, -14),
    "mallet": ("mallet", "mallet", {"main": (0, 0)}, 0, 25, 3.5, -14),
    "mallet_muted": ("mallet", "mallet", {"main": (0, 0)}, 0, 25, 1.0, -14),
    "brush": ("brush", "brush", {"top": (0, 0), "btm": (3, 0)}, 0, 90, 1.1, -20),
}
ALIASES = {"hat_closed": "hat", "open_hat": "hat_open", "rimshot": "rim", "cross_stick": "rim", "floor_tom": "tom", "kick_tight": "kick"}
CHOKES = {"hat", "hat_pedal", "hat_half", "hat_open"}  # one pair of cymbals: a new hit stops the old
SWUNG = {"shaker", "shaker_up", "hat_pedal"}  # the sound builds up to its beat: play() starts it early
GROUPS = sorted({s[1] for s in SOUNDS.values()})
RANGE = 34.0  # dB per decade of velocity: 0.5 -> -10 dB, 0.25 -> -20 dB
_recent = defaultdict(lambda: deque(maxlen=2))


def level_at(name, velocity):
    return SOUNDS[name][6] + RANGE * np.log10(max(0.02, min(1.0, velocity)))


@lru_cache(maxsize=None)
def takes(name):
    """[(recorded level, take id, {mic: row})], softest first."""
    folder, *_ = SOUNDS[name]
    out = defaultdict(dict)
    for row in index(folder):
        if row["sound"] == name:
            out[row["take"]][row["mic"]] = row
    mics = set(SOUNDS[name][2])
    whole = {k: v for k, v in out.items() if mics <= set(v)}
    return sorted((loudness(_mix(name, t), 0.0, 0.1), t) for t in whole), whole


@lru_cache(maxsize=512)
def _mixed(name, take):
    folder, _, mics, semis, low, longest, _ = SOUNDS[name]
    rows = {r["mic"]: r for r in index(folder) if r["sound"] == name and r["take"] == take}
    speed = 2 ** (semis / 12)
    # Microphones keep their recorded time offsets: every one is read from the same instant.
    first = min(rows[m]["onset"] for m in mics)
    total = np.zeros((int(longest * SR), 2), "f")
    for mic, (gain, pan) in mics.items():
        y, _ = read(folder, rows[mic] | {"onset": first}, speed, longest)
        lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], "f") * np.sqrt(2)
        total[: len(y)] += y * lr * np.float32(db(gain))
    total = highpass(total, low)
    total = tail(total, min(0.25, longest / 4))
    total.flags.writeable = False
    return total


def _mix(name, take):
    return _mixed(name, take)


def hit(name, velocity, rng=None, recent=None):
    """One hit as (n, 2) float32 at 48 kHz. The stroke lands within 4 ms of the start."""
    name = ALIASES.get(name, name)
    if name not in SOUNDS:
        raise KeyError(f"no drum called {name!r}; choose from {sorted(SOUNDS)}")
    rng = rng or np.random.default_rng()
    recent = _recent if recent is None else recent
    ranked, _ = takes(name)
    want = level_at(name, velocity)
    # The recording's loudest takes stand for velocity 1.
    top = np.mean([l for l, _ in ranked[-4:]]) if len(ranked) >= 12 else ranked[-1][0]
    offset = SOUNDS[name][6] - top
    order = sorted(ranked, key=lambda r: abs(r[0] + offset - want))
    if len({round(l) for l, _ in ranked}) < 6 or len(ranked) < 12:
        pool = ranked  # one dynamic only: every take is a candidate
    else:
        pool = order[:5]
    fresh = [r for r in pool if r[1] not in recent[name]] or pool
    got, take = fresh[int(rng.integers(len(fresh)))]
    recent[name].append(take)
    trim = want - (got + offset) + rng.normal(0, 0.3)
    y = _mix(name, take) * np.float32(db(offset + trim))
    # A take played softer than it was struck also loses some top, as a real soft hit does.
    return tilt(y, np.clip(0.35 * trim, -9, 3), 1500)


def beat(y):
    """Seconds from the start of a hit to where its loudness first comes within 8 dB of its peak."""
    n = int(0.004 * SR)
    m = (y[: int(0.4 * SR)] ** 2).mean(axis=1)
    e = np.convolve(m, np.ones(n) / n, "same")
    return float(np.argmax(e > e.max() * 0.16) / SR)


def play(events, seconds, seed=0):
    """{group: (n, 2) float32} for events (time s, name, velocity 0-1). Same seed, same audio."""
    rng = np.random.default_rng(seed)
    recent = defaultdict(lambda: deque(maxlen=2))
    n = int(round(seconds * SR))
    stems = {}
    for name in ("stomps", "claps_all"):  # a roomful of people, in guests.py: a stem each
        if some := [(t, v) for t, k, v in events if k == name]:
            from . import guests
            stems[name] = guests.crowd(name, some, seconds, seed)
    events = sorted((t, ALIASES.get(k, k), v) for t, k, v in events if k not in stems)
    for i, (when, name, velocity) in enumerate(events):
        y = hit(name, velocity, rng, recent)
        if name in CHOKES:
            later = next((t for t, k, _ in events[i + 1 :] if k in CHOKES and t > when), None)
            if later is not None and (later - when) * SR < len(y):
                y = tail(y[: int((later - when + 0.03) * SR)].copy(), 0.03)
        stem = stems.setdefault(SOUNDS[name][1], np.zeros((n, 2), "f"))
        add(stem, y, when - (beat(y) if name in SWUNG else 0.0))
    for stem in stems.values():
        tail(stem, 0.02)
    return stems


@lru_cache(maxsize=None)
def thump(seed, v):
    """The floor of a wooden room: the marching drum let down until it is under everything, with a real beater on the front. One channel."""
    rng = np.random.default_rng(seed)
    a = hit("kick_soft", v, rng)
    k = np.arange(0, len(a) - 2, .9)
    a = np.stack([np.interp(k, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1).astype("f")
    b = hit("kick", v, rng)
    y = np.zeros((max(len(a), len(b)), 2), "f")
    y[: len(a)] += a
    y[: len(b)] += .55 * b
    return (y.mean(1) * np.interp(np.arange(len(y)) / SR, [0, .17, .34, .6], [1, .8, .22, 0])).astype("f")
