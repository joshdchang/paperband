"""Stay Till the Static · Reprise. Print against the preserved First Light session."""

import sys

import numpy as np
import soundfile as sf

from soundings import SR
from soundings.dsp import auto, band, put, room, spread, trim
from tools.band import kit
from tools.tide.model import bell, comp, fx, shelf

from . import opening
from .arrange import Band, print_bus
from .first_light import DEST, START
from .first_light_finish import console
from .first_light_mix import drum_room
from .first_light_space import blank, gain, stem, tape
from .static import SONG, N
from .static_band import drum_score
from .static_mix import export, load, master
from .strum import EXTRA, FOLDER, LENGTH, when

PREVIOUS = DEST / "print"


def read(p):
    x, s = sf.read(p, dtype="float32", always_2d=True)
    assert s == SR and x.shape[1] == 2
    return x


def empty():
    return np.zeros((LENGTH, 2), "f")


def ride(y, points):
    return auto(y, [(when(i), v) for i, v in points])


def slide(x):
    y = empty()
    y[EXTRA:] = x
    return y


def first_light(name):
    return read(PREVIOUS / "Tracks" / f"{name}.wav")


def guitars():
    # Separate fingers, strings and clocks. Both takes span the entire
    # acoustic passage. On the repeat, the right guitar picks out the tune.
    neck = read(FOLDER / "neck.wav")
    answer = read(FOLDER / "answer.wav")
    low = empty()
    high = empty()
    put(low, neck, START, -2.1, -0.42)
    put(high, answer, START + 0.016, -5, 0.71)
    ride(
        low,
        [
            (-4, -5),
            (-2, -5),
            (-0.07, -4.9),
            (0, -5),
            (1.68, -5.5),
            (2, -7.2),
            (4, -6.7),
            (5.6, -7.2),
            (6, -6.4),
            (8.5, -5.55),
            (9, -6.5),
            (9.58, -9),
            (9.94, -70),
        ],
    )
    ride(
        high,
        [
            (-4, -5),
            (-2.2, -5.8),
            (-0.06, -6.4),
            (0, -10.4),
            (0.85, -9.9),
            (1, -11.7),
            (1.7, -11.2),
            (2, -13.8),
            (5, -12.8),
            (5.35, -10.6),
            (5.84, -10.8),
            (6, -14.1),
            (7.51, -12.5),
            (8, -11),
            (8.4, -10),
            (9, -11.9),
            (9.6, -14),
            (9.94, -70),
        ],
    )
    high = fx(high, comp(-26, 2, 9, 129))
    for y in [low, high]:
        y[: round(6.73 * SR)] = 0
        y += 0.54 * room(band(y, 195, 6900), 1.44, 0.82, 5700)
    return low, high


def source(name, points):
    x = first_light(name)
    return ride(slide(x), points)


def acoustic_section():
    low, high = guitars()
    bus = {"Acoustic": low, "High": high}
    # Keep a little of the original electric bend just behind the answer.
    for name, points in {
        "Electric": [(-0.03, -90), (0.06, -14), (0.94, -7.8), (1.9, -1.2), (2.6, 0)],
        "Bass": [(-0.04, -90), (0, -6), (1, -4.5), (2, -2.4), (3, 0)],
        "Strings": [(0, -90), (0.5, -5), (1.8, -1), (3, 0)],
        "Radio": [(0.2, -90), (1, -8), (2, 0)],
        "Reverse": [(0, -90), (0.4, 0)],
        "Guide": [(0, -90), (0.6, 0)],
        "Voices": [(0, -90), (0.6, 0)],
    }.items():
        bus[name] = source(name, points)
    # In the two exposed gaps the wharf clicks had come through the
    # receiver. Let the pitched part of the transmission carry them.
    ride(
        bus["Radio"],
        [
            (5, -1),
            (7, -5),
            (9, -9),
            (10, -8),
            (12, -1),
            (16, -5),
            (20, -5),
            (21.8, -8),
            (22, 0),
            (26, 0),
            (28, -5),
            (29, -4),
            (30, 0),
        ],
    )
    ride(bus["Reverse"], [(9, 0), (9.43, -1.7), (9.8, -2.8), (10, 0), (21, -1.7), (22, 0), (23.55, -1), (24, 0)])
    return bus


def taps():
    # A knuckle on the soundboard. Use only a few short, damped body
    # modes, without an air or noise component, even in the reflections.
    pulse = blank()
    rng = np.random.default_rng(912)
    for i in (3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 18, 19, 20, 23, 24, 25, 26, 27):
        thick = 10 <= i < 16 or i >= 23
        for j in [3, 4.5] if i in (3, 7, 12, 19, 25) else [3]:
            t = np.arange(round(SR * 0.19)) / SR
            speed = rng.uniform(0.979, 1.021) * (1.19 if j == 4.5 else 1)
            wave = sum(
                vol * np.sin(2 * np.pi * t * f * speed) * np.exp(-decay * t)
                for f, vol, decay in [
                    (176, 0.84, 29),
                    (323, 0.56, 42),
                    (487, 0.73, 51),
                    (771, 0.4, 64),
                    (1138, 0.35, 83),
                    (1853, 0.22, 122),
                ]
            )
            v = (-23.7 if thick else -29.6) - (6.7 if j == 4.5 else 0.0)
            put(
                pulse,
                trim(wave, 0.0015, 0.05),
                tape(i, j) + 0.021 + rng.normal(0, 0.002),
                v,
                0.17 if j == 3 else -0.35,
            )
    return pulse + 0.51 * room(pulse, 1.03, 0.83, 4400)


def drums():
    # Reconstruct the kit before its old ambience. No shakers or hi-hats
    # reach the room, the overheads, or the common reverb return.
    b = Band(SONG, N)
    drum_score(b)
    acoustic = {"kick", "kick_soft", "tom", "rim", "mallet_muted", "mallet", "snare"}
    b.hits = [h for h in b.hits if h[1] in acoustic]
    _, rear, metal = b.drums()
    assert not np.any(metal)
    back = blank()
    put(back, rear, START)
    back = fx(back, shelf(3900, -4.7), comp(-20, 2.5, 4, 95))
    gain(
        back,
        [
            (0, -8),
            (8, -6.6),
            (10, -4),
            (14, -3.1),
            (16, -2.85),
            (18, -7.5),
            (21, -7.5),
            (23.3, -5.3),
            (24, -3.1),
            (28, -2.85),
        ],
    )
    wood = taps()
    kick = blank()
    put(kick, load("kick"), START, 0.4)
    base = drum_room(kick + back, wood)
    base = fx(base, bell(165, 1.55), bell(1300, 0.74), shelf(6800, -2))
    gain(
        base,
        [
            (0, -1.6),
            (8, -1.3),
            (9, -0.3),
            (10, 0.15),
            (16, 0.04),
            (17, -1.35),
            (21, -1.35),
            (23.88, 0.18),
            (28, 0.18),
        ],
    )
    close = blank()
    rng = np.random.default_rng(148)
    for i in [10, 11, 12, 13, 14, 15, 23, 24, 25, 26, 27]:
        big = i >= 24 or i in (14, 15)
        for key, v, lay, side in [
            ("snare_low", 0.81 if big else 0.63, 0.027, -0.095),
            ("clap_dry", 0.59 if big else 0.41, 0.013, 0.28),
        ]:
            note = kit.hit(key, v, rng)[: round(0.172 * SR)].copy()
            put(close, trim(note, 0.001, 0.12), tape(i, 3) + lay, -4.9, side)
    close = band(close, 119, 7100)
    close += 0.62 * room(band(close, 485, 5650), 1.61, 1.04, 5400)
    for name, y in [("Drums", base), ("Body", wood), ("Pulse", close)]:
        print_bus(FOLDER, name, y)


def play_over(name):
    # Keep the old rides over phrases. Measure the earlier fader level
    # once per bar, never moving the gain during an individual stroke.
    y = blank()
    if name == "Acoustic":
        g = read(FOLDER / "broad.wav")
        d = read(FOLDER / "double.wav")
        g = fx(band(g, 87, 14300), bell(250, -1.5), bell(710, -1.7), shelf(2750, 2.8), comp(-24, 3, 14, 134))
        d = fx(band(d, 148, 13200), shelf(2400, 1.8), comp(-24, 3, 14, 144))
        put(y, g, START, 0, -0.36)
        put(y, d, START + 0.009, -4.8, 0.73)
        y += 0.83 * room(band(y, 201, 8100), 1.65, 0.76, 5740)
        y = fx(y, bell(262, -2.2, 1.7), bell(1050, -0.5), shelf(7600, 1.25))
    else:
        g = read(FOLDER / "top.wav")
        g = fx(band(g, 165, 14900), bell(690, -3.2), bell(1700, -1.1), shelf(4900, 2.9), comp(-24, 2.3, 15, 148))
        put(y, g, START + 0.008, 0, 0.82)
        y += 0.59 * room(y[:, ::-1].copy(), 1.81, 0.96, 6450)
        y = fx(y, bell(275, -4.25, 1.51), bell(1110, 0.65), shelf(7300, 1.25))
    old = first_light(name)
    points = []
    for i in range(10, 32):
        sl = slice(round((tape(i) - 0.06) * SR), round((tape(i + 1) - 0.06) * SR))
        dif = 20 * np.log10((old[sl].std() + 1.0e-6) / (y[sl].std() + 1.0e-6))
        dif = float(np.clip(dif, -17, 5))
        points.extend([(i - 0.025, dif), (i + 0.82, dif)])
    return gain(y, points)


def later(bus):
    # The low hand keeps its quick returns under both wider strums.
    # Give the middle line the same pulse, played into the other palm.
    for name in ["Acoustic", "High"]:
        clean = ride(
            slide(play_over(name)),
            [
                (9.55, -90),
                (9.86, -39),
                (9.965, -2.4),
                (10, -1.7),
                (15, -1.8),
                (16, -1),
                (17, -2.7),
                (18, -3.6),
                (19, -1.5),
                (20, -3.4),
                (21, -0.5),
                (23, -1),
                (24, -1.2),
                (27, -1.9),
                (28, -1),
                (29, 0),
                (30, -1.9),
                (31, -1.2),
            ],
        )
        bus[name] += fx(clean, shelf(3200, -2.5), bell(960, -1.8))
    rhythm = empty()
    put(rhythm, read(FOLDER / "refrain.wav"), when(10) - 0.35 + 0.004, 0, 0.25)
    ride(
        rhythm,
        [
            (10, -10),
            (12, -10.2),
            (13, -10.6),
            (14, -9.1),
            (15, -9),
            (16, -11),
            (17, -10.5),
            (18, -10.2),
            (18.96, -12.5),
            (19.7, -13.1),
            (20, -10.2),
            (21, -15.4),
            (22, -18.5),
            (23, -12),
            (23.5, -10.3),
            (24, -8.8),
            (27, -8),
            (28, -9.4),
            (28.75, -16),
            (29, -70),
        ],
    )
    bus["Acoustic"] += fx(rhythm, bell(291, -1.8), shelf(3450, -0.8))
    line = empty()
    put(line, read(FOLDER / "reply.wav"), when(30) - 0.35 + 0.015, -14.9, 0.47)
    bus["High"] += line + 1.04 * room(band(line, 350, 7100), 1.91, 0.9, 6200)


def tracks():
    bus = acoustic_section()
    later(bus)
    for name in ["Drums", "Pulse", "Body"]:
        layer = slide(read(FOLDER / f"{name}.wav"))
        if name == "Drums":
            ride(layer, [(-0.08, -90), (0, -9), (2, -4.5), (5, 0)])
        elif name == "Pulse":
            ride(layer, [(10, -2.9), (14, -1.8), (23, -2.3), (24, -1.4), (27, -1.5)])
        bus[name] = layer
    # Use a fresh room. The radio wash in the introduction and the
    # stretched guitar harmonics still belong to the same space.
    group = bus["Acoustic"] + bus["High"] + 0.7 * bus["Strings"] + 0.6 * bus["Electric"] + 0.34 * bus["Drums"]
    wash = room(band(group, 286, 7420), 2.84, 1.21, 6410)
    wash = spread(wash, 1.2)
    ride(
        wash,
        [
            (-4, -13),
            (-1, -11.2),
            (0, -8.6),
            (1.5, -8.2),
            (6, -6.9),
            (9, -6.4),
            (10, -5.7),
            (17, -6.4),
            (19, -6.7),
            (21, -6),
            (24, -5.4),
            (28, -6),
            (30, -5.7),
        ],
    )
    haze = ride(slide(stem("velvet")), [(4, -90), (8, -8.1), (9.5, -1.95)])
    wash += haze
    for i in [6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 24, 25, 26, 27, 28]:
        a = round((when(i) - 0.024) * SR)
        t = np.arange(round(0.36 * SR)) / SR
        env = np.interp(t, [0, 0.024, 0.092, 0.24, 0.36], [1, 0.59, 0.67, 0.94, 1]).astype("f")
        wash[a : a + len(t)] *= env[:, None]
    bus["Air"] = fx(wash, bell(315, -3.55), shelf(990, 1.37))
    # The new scene has its own room. Print its decay onto the
    # individual channels, including the harmonic over the first strum.
    intro = opening.play()
    assert intro.keys() <= bus.keys()
    for name in bus:
        x = np.pad(bus[name], ((opening.LEAD, 0), (0, 0)))
        if name in intro:
            x[: opening.OPEN_SIZE] += intro[name]
        bus[name] = x
    return bus


def print_mix(bus, folder, stems=False):
    folder.mkdir(exist_ok=True, parents=True)
    accompaniment = sum(v for k, v in bus.items() if k not in ("Guide", "Voices"))
    for name, x, suffix in [
        ("mix", accompaniment + bus["Guide"] + bus["Voices"], ""),
        ("band", accompaniment, " · Instrumental"),
    ]:
        if name == "band" and not stems:
            break
        y = master(console(x))
        export(folder / name, y, "Stay Till the Static · Reprise" + suffix)
    if stems:
        (folder / "Tracks").mkdir(exist_ok=True)
        for name, x in bus.items():
            print_bus(folder / "Tracks", name, x)


if __name__ == "__main__":
    if "drums" in sys.argv:
        drums()
    if "draft" in sys.argv or "print" in sys.argv:
        dest = FOLDER / ("master" if "print" in sys.argv else "draft")
        print_mix(tracks(), dest, "print" in sys.argv)
