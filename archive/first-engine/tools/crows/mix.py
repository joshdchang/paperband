"""Print aligned performances. Keep vocal ambience separate for the sing-along."""

import sys

import numpy as np
import soundfile as sf

from soundings.dsp import band, db, limit, put, room, spread, trim
from tools.tide.model import bell, comp, fx, shelf

from .chart import DIR, OUT, SR, TITLE, at, cut, gate, ride, s

FILE = OUT.name
TRACKS = DIR / "Tracks"
STRINGS = ["Guitar", "High", "Dirty", "Upbeats", "Highwire", "Scatter", "Swing"]
BAND = STRINGS + ["Bass", "Kick", "Backbeat", "Knocks", "Whistle", "Room"]
RENDERS = {"mix": FILE, "sing": "Sing-along", "band": "Instrumental", "guitars": "Guitars"}
TITLES = {
    "mix": TITLE,
    "sing": TITLE + " · Sing along",
    "band": TITLE + " · Instrumental",
    "guitars": TITLE + " · Guitars",
}


def stage():
    TRACKS.mkdir(parents=True, exist_ok=True)

    def write(name, x):
        assert len(x) == round(s.seconds * SR) and np.isfinite(x).all()
        dest = TRACKS / (name + ".wav")
        sf.write(dest.with_suffix(".tmp.wav"), x, SR, subtype="FLOAT")
        dest.with_suffix(".tmp.wav").replace(dest)
        print(name, round(20 * np.log10(abs(x).max()), 2), flush=True)

    # A slightly smaller first statement. Go wide on the answers, pull back
    # on each new question. The last title has a different high note.
    guide = s.mix({"Close": -0.59, "Mouth": -15.6})
    guide = fx(guide, bell(1015, -0.84), bell(372, -0.77), shelf(2250, -0.57), comp(-16.5, 1.61, 11, 89))
    send = s.empty()
    # Slap returns first in the opposite ear. Only the specified syllables
    # feed this delay, so the next line keeps its own consonants.
    for b, u, d, g, pan in [
        (6, 1.03, 1.13, -17.1, 0.44),
        (10, 1.49, 1.07, -16.7, -0.54),
        (11, 1.21, 1.43, -18.1, 0.54),
        (15, 0.11, 2, -14.21, 0.56),
        (26, 0.11, 1.56, -18.6, -0.46),
        (31, 0.24, 2.7, -14.1, 0.53),
        (34, 0.67, 2.46, -16.3, -0.46),
        (37, 1.12, 1.31, -18.25, 0.39),
        (43, 0.39, 1.68, -16.22, -0.46),
        (47, 0.99, 1.19, -15.01, -0.66),
        (59, -0.39, 1.92, -16.89, 0.47),
        (63, 0.92, 1.71, -13.9, 0.53),
        (66, 0.83, 2.4, -14.33, 0.43),
        (69, 0.71, 1.41, -12.41, -0.61),
        (70, 0.7, 1.46, -11.96, 0.54),
        (71, 0.76, 1.98, -12.11, -0.62),
        (74, 0.48, 1.75, -12.58, 0.43),
        (87, 0.89, 1.97, -13.14, 0.5),
        (90, 0.65, 2.43, -11.76, -0.4),
    ]:
        chunk = trim(cut(guide, b + u / 4, b + (u + d) / 4), 0.018, 0.063)
        put(send, chunk, at(b, u + 0.76), g, pan)
        put(send, chunk[:, ::-1], at(b, u + 1.51), g - 4.54, -pan)
    send = band(send, 379, 3610)
    guide += send + 0.64 * spread(room(band(guide * 0.53 + send, 179, 3870), 1.08, 0.81, 4120), 1.3)
    ride(
        guide,
        [
            (0, -0.17),
            (8, -0.07),
            (11, 0.47),
            (12, 0.61),
            (18, 1.11),
            (19, 0.09),
            (20, 0.97),
            (26, 1.17),
            (27, 0.36),
            (28, 0.78),
            (34, 1.16),
            (35, -0.67),
            (36, 0.11),
            (37.9, 0.42),
            (38.21, -0.77),
            (38.7, -0.83),
            (39, 0.61),
            (44, 0.77),
            (50, 1.11),
            (52, 1.46),
            (59, 1.1),
            (63, 1.14),
            (66, 1.24),
            (67.61, -0.93),
            (71, -0.28),
            (72, 0.37),
            (74, 1.12),
            (75.12, -1.24),
            (76.34, -1.26),
            (76.65, 1.23),
            (82, 1.6),
            (84, 1.47),
            (90, 1.38),
        ],
    )
    ride(
        guide,
        [
            (4, 0.31),
            (7, 0.74),
            (11, 0.82),
            (12, 0.96),
            (18, 0.65),
            (19, 0.23),
            (20, 1.21),
            (25, 1.07),
            (27, 0.29),
            (28, 1.27),
            (33, 1.58),
            (35, 0.23),
            (36, 0.78),
            (38, 0.22),
            (39, 0.68),
            (43, 1.1),
            (51, 0.67),
            (52, 1.36),
            (57, 1.2),
            (59, 0.81),
            (60, 1.48),
            (66, 1.61),
            (67.33, 0.18),
            (71, 0.24),
            (74, 0.77),
            (75, 0.08),
            (76.35, 0.19),
            (76.55, 1.53),
            (79, 1.26),
            (83, 0.85),
            (84, 1.68),
            (89, 1.41),
            (90, 1.16),
        ],
    )
    write("Guide", guide)
    del guide, send
    group = s.part("Ohs")
    ride(
        group,
        [
            (0, -0.47),
            (3, -1.31),
            (4, -3),
            (19, -2.21),
            (20, -0.31),
            (25, -1.07),
            (33, -0.61),
            (35, 0.18),
            (36, -2.58),
            (48, -2.41),
            (52, -0.42),
            (60, -0.13),
            (67, 0.57),
            (68, -2.01),
            (72, -1.42),
            (76, 0.25),
            (84, 0.57),
            (90, 0.84),
        ],
    )
    group += db(-2.94) * s.part("Answer")
    write("Ohs", group)
    del group
    call = s.part("Teeth")
    ride(
        call,
        [
            (0, -1.69),
            (2, -0.47),
            (4, -1.6),
            (7, -2.9),
            (20, -1.78),
            (25, -0.02),
            (27, 0.06),
            (29, -3.46),
            (33, -2.76),
            (35, -1.47),
            (40, -3.71),
            (50, -2.11),
            (55, -1.31),
            (58, 0.22),
            (60, -0.83),
            (64, -1.41),
            (69, -2.13),
            (72, -2.34),
            (74, -1.62),
            (79, -0.68),
            (82, 0.44),
            (84, -2.04),
            (89, -1.62),
            (91, -1.17),
        ],
    )
    last = s.part("LastCall")
    gate(last, -60, [(58.9, 60.82)])
    call += db(-4.03) * last
    del last
    write("Whistle", call)
    shared = call * 0.66
    del call
    level = {
        "Guitar": -1.43,
        "High": -1.96,
        "Dirty": -2.34,
        "Upbeats": -4.04,
        "Highwire": -7.16,
        "Swing": -5.04,
        "Scatter": -7.88,
        "Bass": -2.31,
        "Kick": 1.67,
        "Backbeat": 0.58,
        "Knocks": -2.06,
    }
    for name in STRINGS + ["Bass", "Kick", "Backbeat", "Knocks"]:
        x = s.part(name) * db(level[name])
        if name == "Dirty":
            x += s.part("Pickup")
        if name not in ("Knocks", "Scatter"):
            gate(x, -49, [(38.077, 38.586)], 0.043)
        if name in ("Guitar", "High", "Upbeats", "Highwire", "Dirty"):
            if name == "Guitar":
                x = fx(x, bell(881, -0.86), shelf(3890, -0.76))
            if name == "Highwire":
                ride(
                    x,
                    [
                        (0, -0.81),
                        (2, -1.24),
                        (4, 0),
                        (14, 0.46),
                        (23, 0.48),
                        (26, -1.66),
                        (30, 0.09),
                        (34, -0.57),
                        (37, -1),
                        (38, -3.24),
                        (39, -2.86),
                        (41, 0.42),
                        (44, 0.19),
                        (57, 0.04),
                        (58, -1.83),
                        (59, -0.47),
                        (66, 0.41),
                        (74, -0.33),
                        (79, 0.56),
                        (83, -0.11),
                        (91, 1.46),
                    ],
                )
            for b in [18, 50]:
                gate(x, -5.56 if b == 18 else -3.34, [(b + 0.053, b + 0.88)], 0.043)
            for b in [26, 58, 82]:
                gate(x, -5.63 if name != "Highwire" else -2.24, [(b + 0.282, b + 0.614)], 0.057)
            gate(x, -4.76, [(38.59, 38.95)], 0.014)
            if name in ("Guitar", "High", "Upbeats"):
                ride(
                    x,
                    [
                        (0, -0.22),
                        (3, -0.27),
                        (4, -0.64),
                        (8, -0.69),
                        (12, -0.54),
                        (17, 0.05),
                        (23, 0.23),
                        (28, -0.24),
                        (35, -0.26),
                        (36, -0.89),
                        (43, -0.74),
                        (44, -0.47),
                        (51, 0.14),
                        (52, 0.11),
                        (60, 0.24),
                        (68, -1.08),
                        (71, -0.48),
                        (72, 0.26),
                        (75, 0.31),
                        (76, 0.41),
                        (80, 0.45),
                        (84, 0.38),
                        (89, 0.77),
                        (91, 0.31),
                    ],
                )
        if name == "Backbeat":
            x = fx(x, bell(184, 1.13), shelf(3440, 1.31))
            gate(x, -13.6, [(50.034, 50.842)], 0.022)
            x = limit(x, -1.91, 0.002, 0.046)
        if name == "Kick":
            x += s.part("Steps")
            ride(
                x,
                [
                    (0, 0.46),
                    (3, 0.4),
                    (4, -0.11),
                    (10, -0.23),
                    (16, 0.36),
                    (19, 0.11),
                    (21, 0.47),
                    (30, 0.49),
                    (36, 0.08),
                    (44, 0.36),
                    (52, 0.34),
                    (61, 0.33),
                    (68, -0.79),
                    (73, 0.32),
                    (76, 0.51),
                    (84, 0.87),
                    (91, 0.78),
                ],
            )
        if name == "Bass":
            x += s.part("Walk")
            x = fx(x, bell(115, -0.94), bell(681, 1.02), shelf(1570, 1.23))
            x += band(np.tanh(9.3 * x), 168, 2470) * 0.039
        if name == "Swing":
            ride(
                x,
                [
                    (0, -0.67),
                    (12, -1.12),
                    (18, -1.76),
                    (20, -1.01),
                    (27, -0.49),
                    (28, 0),
                    (35, 0.68),
                    (44, -1.3),
                    (52, -0.06),
                    (60, 0.28),
                    (67, 0.39),
                    (69, -1.93),
                    (72, 0),
                    (76, 1.41),
                    (84, 1.22),
                    (90, 0.89),
                ],
            )
        if name == "Knocks":
            ride(x, [(0, 0), (18, 0), (35, -0.56), (38, 0.79), (40, 0), (50, -0.62), (91, -0.39)])
            gate(x, -48, [(58.9, 59.98)])
            x = limit(x, -2.22, 0.002, 0.047)
        if name not in ("Bass", "Kick"):
            shared += x * (0.37 if name in ("Swing", "Highwire") else 0.93 if name == "Backbeat" else 0.79)
        write(name, x)
    # A common room carries some of the chord across the band stops. The
    # longest gaps still go dry. The double-time hand stays at the front.
    wall = band(shared, 197, 7560)
    send = s.empty()
    put(send, wall[:, ::-1], 0.033, -21.4, -0.33)
    put(send, wall, 0.061, -24.71, 0.4)
    space = spread(room(wall, 0.81, 0.69, 5470), 1.29)
    wall = send + 0.83 * space + 0.33 * spread(room(band(wall, 411, 4810), 1.58, 1.17, 4430), 1.41)
    ride(
        wall,
        [
            (0, -0.83),
            (3, 0.91),
            (4, -2.77),
            (8, -2.36),
            (12, 0.37),
            (15, 0.91),
            (17, 0.57),
            (18, -1.28),
            (19, -1.36),
            (22, 0.92),
            (27, 0.11),
            (32, 1.63),
            (35, 2.31),
            (36, -2.61),
            (38, -1.78),
            (39, 0.44),
            (43, 0.83),
            (47, 1.86),
            (50, 0.06),
            (54, 1.24),
            (59, 0.41),
            (60, 1.83),
            (67, 1.45),
            (68, -2.3),
            (72, -1.1),
            (75, -1.32),
            (76, -0.11),
            (79, 1.42),
            (83, 0.19),
            (84, 1.77),
            (90, 2.3),
            (91, 0.31),
        ],
    )
    write("Room", wall)


def render(mode, proof=False):
    tracks = {"mix": BAND + ["Ohs", "Guide"], "sing": BAND + ["Ohs"], "band": BAND, "guitars": STRINGS}[mode]
    x = s.empty()
    for name in tracks:
        x += s.part("Tracks/" + name)
    if mode != "guitars":
        x = fx(x, bell(383, -0.66), bell(2416, -0.32), shelf(4370, 0.98))
    goal = {"mix": -13.97, "sing": -15.08, "band": -15.19, "guitars": -16.41}[mode]
    return s.demo(
        "Flight-2" if proof else RENDERS[mode],
        x,
        goal=goal,
        title=TITLES[mode],
        tail=0.71,
        store=DIR if proof else OUT,
    )


if __name__ == "__main__":
    if "stage" in sys.argv:
        stage()
    if "proof" in sys.argv:
        render("mix", True)
    for mode in RENDERS:
        if mode in sys.argv or "all" in sys.argv:
            render(mode)
