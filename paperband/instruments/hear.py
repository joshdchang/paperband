"""Everything that can be played, and what one of them sounds like.

paperband instruments                      all of them: what they reach, how their notes can be played, what else they can be told
paperband instruments NAME ..              a phrase on each, up through what it reaches and every way it can be played, in the room a song would put it in: build/instruments/NAME.wav
paperband instruments NAME drive=18 ..     the same with any of its settings changed"""
import ast
import sys

import numpy as np
import soundfile as sf

from .. import ROOT, SR, instruments
from ..measure import level
from ..mixer import ROOMS
from ..sound import db


def table():
    for name in instruments.names():
        one = instruments.find(name)
        reach = " ".join(one.struck) if one.struck else f"midi {one.low}-{one.high}"
        print(f"{name:15s} {reach}" + (f"; ways: {' '.join(one.ways)}" if one.ways else "") + (f"; settings: {' '.join(f'{k}={v!r}' for k, v in one.settings.items())}" if one.settings else ""))
        if one.about:
            print(" " * 16 + one.about.splitlines()[0])


def phrase(one):
    """Low to high, soft to hard, then a chord, then the same note in every way there is."""
    if one.struck:
        rows = [(.1 + .3 * i, k, .6) for i, k in enumerate(one.struck)]
        start = rows[-1][0] + .8
        return rows + [(start + .15 * i, one.struck[i % min(3, len(one.struck))], .2 + .1 * i) for i in range(8)], start + 3
    keys = np.linspace(one.low + 2, one.high - 2, 7).round().astype(int).tolist()
    rows = [(.1 + .5 * i, k, .55, .25 + .1 * i) for i, k in enumerate(keys)]
    middle, t = keys[3], 4.0
    rows += [(t, middle + up, 1.6, .55) for up in (0, 4, 7) if middle + up <= one.high]
    for i, way in enumerate(("", *one.ways)):
        rows += [(t + 1.9 + 1.2 * i, middle, .5, .6), (t + 2.4 + 1.2 * i, min(one.high, middle + 2), .6, .6, way)]
    return rows, t + 3.8 + 1.2 * len(one.ways)


def hear(name, **settings):
    one = instruments.find(name)
    rows, seconds = phrase(one)
    y = instruments.play(name, rows, seconds, 1, **settings)
    y = sum(y.values()) if isinstance(y, dict) else y
    y = y + .12 * ROOMS["hall"](y) + .1 * ROOMS["near"](y)
    y = y * db(min(-20 - level(y), -1 - 20 * np.log10(np.abs(y).max() + 1e-9)))
    out = ROOT / "build/instruments" / f"{name}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, y, SR, subtype="PCM_24")
    print(out)


if __name__ == "__main__":
    asked = [a for a in sys.argv[1:] if "=" not in a]
    said = {}
    for k, _, v in (a.partition("=") for a in sys.argv[1:] if "=" in a):
        try:
            said[k] = ast.literal_eval(v)
        except (ValueError, SyntaxError):
            said[k] = v
    for name in asked:
        hear(name, **said)
    if not asked:
        table()
