"""Print the original opening, the new middle and the return on one clock."""

import sys

import numpy as np
import soundfile as sf

from soundings import SR
from soundings.dsp import auto, db, put, trim
from tools.tide.model import fx, shelf

from .arrange import print_bus
from .first_light_finish import console
from .full_phrasing import TAKES, check
from .full_rhythm import ride
from .full_song import BEGIN, DELTA, FRAMES, PRINT, RAW, SHORT, at
from .full_space import track
from .static_mix import export, master


def blank():
    return np.zeros((FRAMES, 2), "f")


def read(path):
    y, s = sf.read(path, dtype="float32")
    assert s == SR
    return y


def guide(old):
    y = blank()
    put(y, trim(old[: 20 * SR], 0, 2.1))
    for name, _, _, start, *rest in TAKES:
        raw = read(RAW / (name + ".wav"))
        assert len(raw) == round(rest[0] * SR)
        put(y, raw, start)
    # The long wordless response and original coda have no consonants.
    solo = track("Guide")
    a = round((at(44) - 0.32 - BEGIN) * SR)
    b = round((at(52) - 0.45 - BEGIN) * SR)
    put(y, trim(solo[a:b], 0.067, 0.173), a / SR + BEGIN, -0.47)
    z = read(SHORT.audio.parent / "response.wav")
    auto(z, [(79, 0), (84, 0.34), (89, 0.91)])
    put(y, z, DELTA / SR, 1.52)
    auto(
        y,
        [
            (80, 0),
            (86.1, 0.4),
            (87.83, 0.65),
            (89.25, 1.13),
            (91.68, 1.42),
            (92.2, 0.43),
            (96, 0),
            (130, 0),
            (131, 0.4),
            (138, 0),
            (139.52, 0.42),
            (144.95, 0.38),
            (145.35, 0),
        ],
    )
    return y


def stem(path):
    name = path.stem
    old = read(path)
    if name == "Guide":
        return guide(old)
    assert len(old) == SHORT.frames
    y = blank()
    cut = round(at(22) * SR)
    j = cut - round(0.031 * SR)
    amt = 0.19 if name in ("Acoustic", "High", "Air", "Electric", "Strings", "Mallet", "Cello") else 0.112
    y[:j] = trim(old[:j], 0, amt)
    j = cut - round(0.29 * SR)
    y[j + DELTA :] = trim(old[j:], 0.229, 0)
    if name == "Radio":
        return y
    new = track(name)
    if name == "High":
        new += track("lights") * db(0.35)
    if name == "Cello":
        new *= db(-2.9)
    if name == "Voices":
        new *= db(-2.35)
    if name == "Mallet":
        new *= db(-2.4)
    if name == "Strings":
        ride(
            new,
            [
                (22, 1),
                (29, 1.35),
                (32, -1.29),
                (36, -0.24),
                (43, 0.05),
                (44, -1.8),
                (48, -1.47),
                (51, -1.5),
                (52, 0.5),
            ],
        )
    if name == "Bass":
        ride(new, [(22, -0.57), (31, -1.2), (35, 0), (44, 0.45), (50, 0.94), (52, 0)])
        # Move the fingers in from the bridge for the octave pickups.
        # Keep the body of each note under the mellow attack.
        new = fx(new, shelf(455, -2.8))
        for t, d in [
            (100.33, 0.34),
            (104.60, 0.35),
            (106.93, 0.47),
            (113.52, 0.38),
            (117.64, 0.34),
            (127.45, 0.69),
        ]:
            a = round((t - BEGIN - 0.057) * SR)
            n = round((d + 0.124) * SR)
            x = new[a : a + n]
            r = np.interp(np.arange(n) / SR, [0, 0.05, d + 0.057, d + 0.124], [0, 1, 1, 0])[:, None]
            x += (fx(x, shelf(268, -7.6)) * db(-1.24) - x) * r
    if name == "Drums":
        ride(
            new,
            [(22, -0.6), (31, -0.35), (32, -1.28), (34, -0.45), (36, 0), (44, -0.25), (51, -0.44), (52, 0)],
        )
    if name == "Acoustic":
        ride(
            new,
            [
                (22, 0.35),
                (32, 0.31),
                (36, 0.75),
                (40, 1.12),
                (44, 0.38),
                (52, 0.05),
                (56, -1),
                (59, -0.85),
                (61, -1.65),
            ],
        )
    put(y, trim(new, 0.03, 0.31), BEGIN)
    return y


def common(name, y):
    y = master(console(y))
    # Leave the opening exactly as heard. Rejoin the released, room-only
    # end after the final performance has cleared the bus compressor.
    short = read(SHORT.audio / (name + ".wav"))
    a, b = round(20.25 * SR), round(22.48 * SR)
    m = np.sin(np.linspace(0, np.pi * 0.5, b - a, dtype="f"))[:, None] ** 2
    y[:a] = short[:a]
    y[a:b] = short[a:b] * (1 - m) + y[a:b] * m
    a, b = round(86.83 * SR), round(88.41 * SR)
    m = np.sin(np.linspace(0, np.pi * 0.5, b - a, dtype="f"))[:, None] ** 2
    y[a + DELTA : b + DELTA] = short[a:b] * m + y[a + DELTA : b + DELTA] * (1 - m)
    y[b + DELTA :] = short[b:]
    return y


def run(args):
    check()
    files = sorted((SHORT.audio / "Tracks").glob("*.wav"))
    assert len(files) == 15
    backing = blank()
    vocals = blank()
    for f in files:
        if "recall" in args or ("punch" in args and f.stem not in ("Guide", "Bass")):
            y = read(PRINT / "Tracks" / f.name)
        else:
            y = stem(f)
            if "stems" in args:
                print_bus(PRINT / "Tracks", f.stem, y)
        dst = vocals if f.stem in ("Guide", "Voices") else backing
        dst += y
    for title, mark in [("mix", ""), ("band", " · Instrumental")]:
        if title == "band" and "band" not in args:
            continue
        buf = backing + vocals if title == "mix" else backing
        final = common(title, buf)
        export(PRINT / title, final, "Stay Till the Static" + mark)
    if "practice" in args:
        practice = master(console(backing * db(-2.95) + vocals * db(2.5)), goal=-16)
        export(PRINT / "practice", practice, "Stay Till the Static · Vocal guide")


if __name__ == "__main__":
    run(sys.argv[1:])
