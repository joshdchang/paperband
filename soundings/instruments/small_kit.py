"""The smaller, drier studio kit, with claps, snaps, shaker, tambourine, brushes and mallets: instruments.play("small_kit", [(0.0, "kick_soft", .8), (0.6, "snare", .7)], seconds=4)

Each hit picks among the recorded takes closest in loudness to what the velocity
asks for, never one of the last takes used, then trims the remaining difference.
"""

from collections import defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from .. import SR
from ..measure import loudness
from ..recordings import index, read, remembered
from ..sound import add, db, fade, highpass, tilt
from . import instrument


@dataclass(frozen=True)
class Drum:
    """folder: where its recordings are. stem: which track it goes to. mics: how loud each microphone is and where it stands, (dB, pan). level: how loud it is hit as hard as it can be, dB over its first tenth of a second.
    low: nothing under this, Hz. long: seconds until it is faded out. semitones: how far it is slowed down."""
    folder: str
    stem: str
    mics: dict
    level: float
    low: float
    long: float
    semitones: int = 0


SOUNDS = dict(
    # The marching kick rings at 68-75 Hz as recorded; slowed 4 semitones it sits at 54-60.
    kick_soft=Drum("kick_soft", "kick", dict(reso=(0, 0), beater=(-9, 0)), level=-11, low=25, long=1.4, semitones=-4),
    kick=Drum("kick_tight", "kick", dict(kickmic=(0, 0), mid=(4, 0)), level=-11, low=28, long=0.7, semitones=-2),
    snare=Drum("snare", "snare", dict(top=(0, 0), btm=(1, 0), oh=(-2, 0)), level=-15, low=70, long=1.3),
    snare_low=Drum("snare_low", "snare", dict(top=(0, 0), btm=(-1, 0), oh=(0, 0)), level=-14, low=60, long=1.7),
    rim=Drum("rim", "rim", dict(snaremic=(0, 0), oh=(-4, 0)), level=-22, low=120, long=1.0),
    clap=Drum("clap", "clap", dict(main=(0, 0)), level=-20, low=200, long=1.3),
    clap_group=Drum("clap", "clap", dict(main=(0, 0)), level=-19, low=200, long=1.6),
    clap_dry=Drum("snap", "clap", dict(main=(0, 0)), level=-25, low=200, long=0.8),
    snap=Drum("snap", "clap", dict(main=(0, 0)), level=-30, low=250, long=0.7),
    hat=Drum("hat", "hat", dict(oh=(0, 0.2)), level=-32, low=400, long=0.6),
    hat_half=Drum("hat", "hat", dict(oh=(0, 0.2)), level=-30, low=400, long=1.6),
    hat_open=Drum("hat", "hat", dict(oh=(0, 0.2)), level=-31, low=400, long=3.0),
    hat_pedal=Drum("hat", "hat", dict(oh=(0, 0.2)), level=-33, low=400, long=0.8),
    shaker=Drum("shaker", "shaker", dict(close=(0, -0.3), mid=(0, -0.3)), level=-33, low=500, long=0.5),
    shaker_up=Drum("shaker", "shaker", dict(close=(0, -0.3), mid=(0, -0.3)), level=-35, low=500, long=0.5),
    tambourine=Drum("tambourine", "tambourine", dict(main=(0, 0.3)), level=-25, low=500, long=1.2),
    tom=Drum("floor_tom", "tom", dict(mid=(0, -0.2), kickmic=(-3, -0.2), oh=(-3, -0.2)), level=-14, low=40, long=2.4, semitones=-2),
    mallet=Drum("mallet", "mallet", dict(main=(0, 0)), level=-14, low=25, long=3.5),
    mallet_muted=Drum("mallet", "mallet", dict(main=(0, 0)), level=-14, low=25, long=1.0),
    brush=Drum("brush", "brush", dict(top=(0, 0), btm=(3, 0)), level=-20, low=90, long=1.1))
CHOKES = {"hat", "hat_pedal", "hat_half", "hat_open"}  # one pair of cymbals: a new hit stops the old
SWUNG = {"shaker", "shaker_up", "hat_pedal"}  # the sound builds up to its beat: play() starts it early
GROUPS = sorted({s.stem for s in SOUNDS.values()})
RANGE = 34.0  # dB per decade of velocity: 0.5 -> -10 dB, 0.25 -> -20 dB
_recent = defaultdict(lambda: deque(maxlen=2))


def level_at(name, velocity):
    return SOUNDS[name].level + RANGE * np.log10(max(0.02, min(1.0, velocity)))


@lru_cache(maxsize=None)
def takes(name):
    """[(recorded level, take)], softest first."""
    folder = SOUNDS[name].folder
    out = defaultdict(dict)
    for row in index(folder):
        if row["sound"] == name:
            out[row["take"]][row["mic"]] = row
    mics = set(SOUNDS[name].mics)
    whole = {k: v for k, v in out.items() if mics <= set(v)}
    return remembered(f"small_kit-{name}", folder, (SOUNDS[name], Path(__file__)), (loudness,), lambda: sorted((loudness(_mixed(name, t), 0.0, 0.1), t) for t in whole))


@lru_cache(maxsize=512)
def _mixed(name, take):
    drum = SOUNDS[name]
    folder, mics, longest = drum.folder, drum.mics, drum.long
    rows = {r["mic"]: r for r in index(folder) if r["sound"] == name and r["take"] == take}
    speed = 2 ** (drum.semitones / 12)
    # Microphones keep their recorded time offsets: every one is read from the same instant.
    first = min(rows[m]["onset"] for m in mics)
    total = np.zeros((int(longest * SR), 2), "f")
    for mic, (gain, pan) in mics.items():
        y, _ = read(folder, rows[mic] | {"onset": first}, speed, longest)
        lr = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], "f") * np.sqrt(2)
        total[: len(y)] += y * lr * np.float32(db(gain))
    total = highpass(total, drum.low)
    total = fade(total, 0, min(0.25, longest / 4))
    total.flags.writeable = False
    return total


def hit(name, velocity, rng=None, recent=None):
    """One hit as (n, 2) float32 at 48 kHz. The stroke lands within 4 ms of the start."""
    rng = rng or np.random.default_rng()
    recent = _recent if recent is None else recent
    ranked = takes(name)
    want = level_at(name, velocity)
    # The recording's loudest takes stand for velocity 1.
    top = np.mean([l for l, _ in ranked[-4:]]) if len(ranked) >= 12 else ranked[-1][0]
    offset = SOUNDS[name].level - top
    order = sorted(ranked, key=lambda r: abs(r[0] + offset - want))
    if len({round(l) for l, _ in ranked}) < 6 or len(ranked) < 12:
        pool = ranked  # one dynamic only: every take is a candidate
    else:
        pool = order[:5]
    fresh = [r for r in pool if r[1] not in recent[name]] or pool
    got, take = fresh[int(rng.integers(len(fresh)))]
    recent[name].append(take)
    trim = want - (got + offset) + rng.normal(0, 0.3)
    y = _mixed(name, take) * np.float32(db(offset + trim))
    # A take played softer than it was struck also loses some top, as a real soft hit does.
    return tilt(y, np.clip(0.35 * trim, -9, 3), 1500)


def beat(y):
    """Seconds from the start of a hit to where its loudness first comes within 8 dB of its peak."""
    n = int(0.004 * SR)
    m = (y[: int(0.4 * SR)] ** 2).mean(axis=1)
    e = np.convolve(m, np.ones(n) / n, "same")
    return float(np.argmax(e > e.max() * 0.16) / SR)


@instrument("small_kit", struck=(*SOUNDS, "stomps", "claps_all"))
def play(events, seconds, seed=0):
    """A stem for each kind of drum. "stomps" and "claps_all" are a roomful of people."""
    rng = np.random.default_rng(seed)
    recent = defaultdict(lambda: deque(maxlen=2))
    n = int(round(seconds * SR))
    stems = {}
    for name in ("stomps", "claps_all"):  # a roomful of people, in crowd.py: a stem each
        if some := [(t, v) for t, k, v in events if k == name]:
            from . import crowd
            stems[name] = crowd.crowd(name, some, seconds, seed)
    events = sorted((t, k, v) for t, k, v in events if k not in stems)
    for i, (when, name, velocity) in enumerate(events):
        y = hit(name, velocity, rng, recent)
        if name in CHOKES:
            later = next((t for t, k, _ in events[i + 1 :] if k in CHOKES and t > when), None)
            if later is not None and (later - when) * SR < len(y):
                y = fade(y[: int((later - when + 0.03) * SR)].copy(), 0, 0.03)
        stem = stems.setdefault(SOUNDS[name].stem, np.zeros((n, 2), "f"))
        add(stem, y, when - (beat(y) if name in SWUNG else 0.0))
    for stem in stems.values():
        fade(stem, 0, 0.02)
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
