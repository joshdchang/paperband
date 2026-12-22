"""Who plays. PLACEHOLDER: three people doing the least a band can do, to show the pattern. Write your own.

Each player walks the bars, asks section(bar) where it is, and returns (samples, 2) or a dict of stems."""
import numpy as np

from soundings.players import acoustic, drums as big_kit, electric  # noqa: F401
from soundings.sound import bell, both, comp, fx, humanize, keys, shelf, soft_kit  # noqa: F401
from .score import SCORE, STOPS, TUNE  # noqa: F401

s, SECONDS = SCORE, SCORE.N / 48000


def piano():
    rng, notes = np.random.default_rng(3), []
    for bar in range(s.total):
        name, k = s.section(bar)
        low, mid = s.chord(bar)
        for q, hard in ((0, .5), (2.5, .38)) if name != "lift" else ((0, .66), (1.5, .5), (2.5, .58), (3.5, .45)):
            for j, m in enumerate(mid):
                notes.append((s.at(bar, q) + .009 * j + rng.normal(0, .004), m, s.long(bar, q, min(1.4, s.meter(bar) - q)), hard * rng.uniform(.92, 1.05)))
    return fx(keys("piano_soft", notes, SECONDS, seed=1), bell(300, -2))


def bass():
    notes = []
    for bar in range(s.total):
        name, k = s.section(bar)
        if name == "lift":
            low = s.chord(bar)[0]
            notes += [(s.at(bar), low, s.long(bar, 0, 2.4), .8), (s.at(bar, 2.5), low, s.long(bar, 2.5, 1.3), .65)]
    return fx(keys("bass_electric", notes, SECONDS, seed=2), bell(250, -2.5), comp(-20, 4, 9, 80))


def drums():
    rng, hits = np.random.default_rng(4), []
    for bar in range(s.total):
        name, k = s.section(bar)
        if name in ("open", "end"):
            continue
        beat = [(0, "kick", .8), (2, "kick", .75)] if name == "verse" else [(0, "kick", .95), (1, "snare", .8), (1.5, "kick", .7), (2.5, "kick", .85), (3, "snare", .85)]
        beat += [(e / 2, "hat", .55 if e % 2 == 0 else .35) for e in range(8)] if name == "lift" else []
        hits += [(s.at(bar, q) + rng.normal(0, .0025), what, hard * rng.uniform(.94, 1.04)) for q, what, hard in beat]
    got = soft_kit.play(hits, SECONDS, seed=5)
    return {k: got.get(k, np.zeros((s.N, 2), "f")) for k in ("kick", "snare", "hat")}


PLAYERS = dict(piano=piano, bass=bass, drums=drums)
