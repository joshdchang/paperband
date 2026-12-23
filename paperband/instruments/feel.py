"""Move grid-perfect drum events the way recorded drummers do (numbers in feel.json).

    events = feel.humanize(events, bpm=100, amount=0.5, seed=1)

Each hit gets its sixteenth's average lateness, a drift that carries from one hit to the
next, and its sixteenth's accent. `amount` 1 is the full spread of the measured
drummers, who play looser against the click than a pop record; 0.5 is the default.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

LIKE = {"kick_soft": "kick", "kick_tight": "kick", "mallet": "kick", "mallet_muted": "kick", "snare_low": "snare", "brush": "snare", "clap": "snare", "clap_group": "snare", "clap_dry": "snare", "snap": "snare", "hat_half": "hat", "hat_pedal": "hat", "hat_closed": "hat", "shaker": "hat", "shaker_up": "hat", "tambourine": "hat"}


@lru_cache(maxsize=1)
def table():
    return json.loads(Path(__file__).with_name("feel.json").read_text())


def humanize(events, bpm, amount=0.5, seed=0):
    data, rng = table(), np.random.default_rng(seed)
    step = 60 / bpm / 4
    sd, carry = data["timing_sd_ms"] / 1000 * amount, data["carry"]
    drift, last, out = 0.0, None, []
    for t, name, v in sorted(events):
        if last is None or t - last > 0.01:  # hits struck together drift together
            drift = carry * drift + np.sqrt(1 - carry**2) * rng.normal(0, sd)
            last = t
        rows = data["drums"][LIKE.get(name, name)] if LIKE.get(name, name) in data["drums"] else [None] * 16
        cell = rows[round(t / step) % 16]
        late = accent = 0.0
        if cell and cell["per_bar"] >= 0.05:
            late = np.clip(cell["late_ms"], -12, 12) / 1000 * amount
            accent = (cell["vel"] - np.mean([r["vel"] for r in rows if r and r["per_bar"] >= 0.05])) * 0.5 * amount
        flam = rng.normal(0, 0.002 * amount)  # two hands never land at quite the same instant
        out.append((max(0.0, t + late + np.clip(drift, -2 * sd, 2 * sd) + flam), name, float(np.clip(v + accent + rng.normal(0, 0.06 * amount), 0.05, 1.0))))
    return out
