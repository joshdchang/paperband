"""The common pulse of the two refrains and the top end of the guitars."""

import numpy as np
from soundings import SR
from soundings.dsp import band, db, put, room, trim
from tools.tide.model import bell, comp, fx, shelf
from tools.band import kit
from .first_light import SIZE
from .first_light_space import blank, gain, slice_at, tape, target


def lift():
    """A hand changes from rubbing across 6/8 to striking the same rhythm."""
    r = np.random.default_rng(321)
    hits = []
    # The original shaker has a brush on every sixteenth. Sharpen the
    # triplet underneath it. Second refrain opens up at the third 'stay'.
    for b in [*range(2, 9), *range(10, 16), 18, 19, 20, 23, 24, 25, 26, 27]:
        big = b >= 24 or b in (14, 15)
        chorus = 10 <= b < 16 or b >= 23
        for j, a in enumerate([0.70, 0.47, 0.55, 0.86, 0.45, 0.62]):
            if b == 23 and j < 3 or b == 13 and j > 3 or b in (4, 19, 20) and j >= 4:
                continue
            off = r.normal(0.006, 0.005)
            if not chorus:
                hits.append((tape(b, j) + off, "shaker_up" if j % 2 else "shaker", a * (0.5 if b < 6 else 0.64)))
            elif j not in (0, 3):
                hits.append((tape(b, j) + off, "hat_pedal" if j == 2 else "hat", a * (1.13 if big else 0.89)))
        if chorus:
            hits.append((tape(b, 3) + 0.027, "snare_low", 0.81 if big else 0.63))
            hits.append((tape(b, 3) + 0.013, "clap_dry", 0.66 if big else 0.52))
            if big:
                hits.append((tape(b, 5.5) - 0.005, "tambourine", 0.44))
    for b, t, v in [
        (10, 0, 0.55),
        (14, 0, 0.63),
        (15, 4.5, 0.55),
        (23, 4.5, 0.57),
        (24, 0, 0.8),
        (25, 4.5, 0.59),
        (26, 0, 0.69),
        (27, 4.5, 0.56),
        (28, 0, 0.53),
    ]:
        hits.append((tape(b, t) - 0.012, "hat_open", v))
    parts = kit.play(hits, SIZE / SR, seed=148)
    tone = band(parts["snare"] + 0.92 * parts["clap"], 113, 12900)
    metal = band(parts["shaker"] + parts["tambourine"] + parts["hat"], 3100, 17400)
    metal = fx(metal, shelf(7800, 2), comp(-28, 1.8, 12, 120))
    # Just one reverse cymbal. The other lift comes from the hands.
    sw = band(kit.hit("hat_open", 0.81, r), 3900, 15000)
    put(metal, trim(sw[::-1], 0.75, 0.05), tape(24) - len(sw) / SR - 0.024, -2, 0.41)
    wide = room(band(tone + metal, 540, 11200), 1.75, 1.13, 6300)
    return 0.58 * tone + metal + 0.64 * wide


def detail(bus):
    # Bright side reflections keep the original notes in the middle.
    # Take some of the pick out of the same band as the hum's vowels.
    bus["Acoustic"] = fx(bus["Acoustic"], bell(262, -2.9, 1.7), bell(1100, 1.1), shelf(7600, 2.3))
    bus["High"] = fx(bus["High"], bell(275, -4.65, 1.51), bell(1110, 1.5), shelf(7300, 2.2))
    bus["Air"] = fx(bus["Air"], bell(315, -3.55), shelf(990, 1.37))
    # A light asymmetric parallel saturation on the guide. Keep the
    # fundamental intact when the backing is sparse and let the octave
    # speak as the rhythm section fills the same register as the hum.
    lead = bus["Guide"]
    grain = band(lead, 180, 3900)
    shaper = np.tanh(grain * 7 + 0.24) ** 2
    shine = fx(band(shaper, 430, 8300), bell(880, 1.7), comp(-14, 2.0, 12, 135))
    gain(
        shine,
        [
            (0, -7),
            (6, -5),
            (9, -4),
            (10, -0.5),
            (13, -1),
            (15, 0),
            (17, -7),
            (21, -5),
            (22, -10),
            (23.9, -3),
            (24, -0.2),
            (28, -0.1),
            (29, -9),
        ],
    )
    y = fx(lead, bell(260, -2.45, 1.5), bell(980, 2.2), shelf(2600, 1.9))
    y += 0.085 * shine
    gain(
        y,
        [
            (0, 0.3),
            (6, 0.65),
            (9, 0.95),
            (10, 1.68),
            (13, 1.6),
            (15, 1.75),
            (16, 1.45),
            (17, -0.45),
            (18, 0.32),
            (22, 0.44),
            (24, 1.92),
            (27, 1.96),
            (28.74, 1.9),
            (29, -0.44),
        ],
    )
    bus["Guide"] = y
    bus["Bass"] = fx(bus["Bass"], bell(73, -1.2), bell(129, 1.5), bell(255, -1.7))
    bus["Strings"] = fx(bus["Strings"], bell(284, -2.3), bell(3700, 0.75))
    bus["Drums"] = fx(bus["Drums"], bell(165, 1.55), bell(1300, 1.15), shelf(6800, 2.67))
    bus["Pulse"] = lift() * 0.75
    # The line at the top of the last chorus seems to climb out of
    # the plucked chord. Only this time does the melody get its octave.
    high = blank()
    for b, units, v, p in [
        (13.5, 2.9, -32, 0.41),
        (24, 4.7, -32, -0.41),
        (25, 4.8, -32, 0.47),
        (26, 5.8, -30, -0.52),
        (27, 5.2, -29, 0.53),
        (28, 2.75, -32, 0.31),
    ]:
        # Put two overlapping octave grains on the held note, with the
        # attack tapering off as its shadow grows.
        for u in [0, 3]:
            if u >= units:
                continue
            song = slice_at(lead, b + u / 6, min(3, units - u))
            octave = trim(band(song, 180, 3200)[::2], 0.13, 0.13)
            for j in range(3):
                put(high, target(octave, v - j * 1.1), tape(b, u + j * 0.56) + 0.04, 0, p)
    ghost = band(high, 420, 6700)
    bus["Voices"] += 0.3 * ghost + 1.23 * room(ghost, 2.9, 1.04, 5300)
    # Three reverse pulses on the approach to the first hook. Hold the
    # last one a fraction short of the downbeat, unlike the second hook.
    back = bus["Reverse"]
    gain(
        back,
        [
            (-1, -1),
            (0, -1),
            (8, 0),
            (9.18, -1),
            (9.46, 1.4),
            (9.52, -11),
            (9.71, 2.3),
            (9.77, -8),
            (9.886, 0.9),
            (9.929, -24),
            (9.94, -52),
            (10.25, -52),
            (11, -1),
            (13, -1),
            (17, -3),
            (23, 0),
            (24, -0.3),
            (25, -3),
            (27, -3),
            (29, -4),
        ],
    )
    gain(
        bus["Radio"],
        [
            (-3, -3),
            (-2, -3),
            (-1, -3.2),
            (-0.3, -3.6),
            (0, -1),
            (9, 1),
            (9.72, 1),
            (9.946, -35),
            (10, -36),
            (11, -1),
            (28, -2),
            (29, -2),
        ],
    )
    gain(
        bus["Electric"],
        [
            (-2, -0.4),
            (-1, -0.3),
            (0, -2),
            (3, -0.7),
            (11, -1),
            (22, -1),
            (23.31, -1),
            (24, -3.2),
            (26, -2.2),
            (28, -2.1),
            (29, 0),
            (31, 0.36),
        ],
    )
    return bus


def console(x):
    # Keep the radio in the distance, then open the very top along with
    # the room. Retain the soft last two measures.
    polished = fx(x, bell(265, -1.45, 1.32), bell(1230, 0.95), shelf(9300, 3.42))
    parallel = fx(band(polished, 68, 14300), comp(-23, 3.35, 17, 184))
    return (polished + 0.29 * parallel) * db(-1.4)


def rides(bus):
    # Last rides after auditioning at small-speaker level. The brush
    # catches the backbeat too hard where there's no snare beneath it.
    gain(
        bus["Pulse"],
        [
            (0, -6.7),
            (5.3, -6.8),
            (6, -7.8),
            (8, -5.2),
            (9.15, -5.5),
            (9.97, -0.55),
            (16, -1),
            (17, -6),
            (21, -6.75),
            (23, 0),
            (27, -0.5),
            (28, -0.8),
        ],
    )
    gain(
        bus["Drums"],
        [
            (0, -1.2),
            (8, -1.15),
            (9.11, -0.3),
            (10, 0.15),
            (16, 0.04),
            (17, -1.24),
            (21, -1.2),
            (23.88, 0.18),
            (28, 0.18),
        ],
    )
    gain(
        bus["High"],
        [
            (0, 0.54),
            (1, -0.7),
            (7, 0.25),
            (9, 0.26),
            (10, 1.34),
            (15, 1.14),
            (16, 0),
            (23, 0.2),
            (24, 1.47),
            (28, 1.16),
            (29, 0.3),
            (31, 0.63),
        ],
    )
    gain(
        bus["Acoustic"],
        [
            (0, 0.45),
            (2, 0.2),
            (6, 0.25),
            (10, 0.84),
            (15, 0.85),
            (17, 0.18),
            (22, 0.25),
            (24, 1.07),
            (28, 0.91),
            (29, 0.28),
            (31, 0.1),
        ],
    )
    gain(
        bus["Voices"],
        [
            (-3, -1),
            (-1, 0),
            (1, 0),
            (13.26, -1.2),
            (15, -1.4),
            (18, 1.4),
            (21.06, 1.4),
            (21.82, -2.5),
            (22, -5),
            (23, -5),
            (23.94, -3.8),
            (26, -3.65),
            (27, -2.8),
            (28, -3.05),
            (29, -5),
            (30, -0.5),
        ],
    )
    # Return a little more of the first bend on the last line.
    gain(
        bus["Electric"],
        [(0, 0), (1, 0.4), (5, 1.5), (9, 0.6), (13, 0), (17, 0.95), (23, 0), (28, 0), (30, 1.25), (31, 1.3)],
    )
    return bus
