"""The song as numbers a picture can follow, as `paperband film listen` wrote them down.

b(k) is the second bar k starts, env("lead", t) how loud that player is at t (0..1), start("chorus") when a section begins,
said("static", 2) when that word is sung for the third time."""

import json
import re
import sys

import numpy as np

from . import HERE


def read(name=""):
    global S, E, BAR, B0, END, N
    home = HERE / name
    if not (home / "song.json").exists():
        sys.exit(f"no {home / 'song.json'}: run paperband film listen first")
    S = json.loads((home / "song.json").read_text())
    with np.load(home / "env.npz") as kept:
        E = dict(kept)
    BAR, B0, END = S["bar"], S["first"], S["end"]
    N = int(np.ceil(END * 12 - 1e-6)) * 2  # film frames: two for each drawing, and never shorter than the sound


def use(name):
    """Take the times from film/NAME/ instead of film/. A folder with several films can hold several cuts of the song. Call it before importing the stage."""
    assert "paperband.video.stage" not in sys.modules, "call use() first: the stage has already read the other times"
    read(name)


read()


def b(k):
    """Seconds at bar k, counted from 0. Follows the score's bars when it has them, so a song that slows down stays in time."""
    bars = S.get("bars")
    if not bars or not 0 <= k <= len(bars) - 1:
        return B0 + k * BAR if not bars or k < 0 else bars[-1] + (k - len(bars) + 1) * BAR
    return float(np.interp(k, range(len(bars)), bars))


def env(who, t, w=2):
    """0..1 loudness, smoothed over w frames either side. An unknown name falls back to the whole mix."""
    e = E[who] if who in E else E["mix"]
    i = int(t * 24)
    return float(e[max(0, i - w) : i + w + 1].mean()) if 0 <= i < len(e) else 0.0


def start(section):
    return S["sections"][section][0]


def bare(text):
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).split()


def said(what, nth=0):
    """When a word, or a few words in a row, is sung for the nth time (from 0). Songs that only have timed lines answer with the line's start."""
    want = bare(what)
    words = [(t, *bare(w)) for t, w in S.get("words", []) if bare(w)]
    hits = [words[i][0] for i in range(len(words) - len(want) + 1) if [w[1] for w in words[i : i + len(want)]] == want]
    hits = hits or [t for t, line in S.get("lines", []) if " ".join(want) in " ".join(bare(line))]
    assert len(hits) > nth, f'"{what}" is sung {len(hits)} times'
    return hits[nth]


def lerp(a, c, u):
    return a + (c - a) * np.clip(u, 0, 1)


def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)
