"""Mix First Light, the second print of Stay Till the Static, without altering take one."""

import sys

import numpy as np

from soundings import SR
from soundings.dsp import band, put, room, spread, trim
from tools.band import keys
from tools.tide.model import bell, comp, fx, shelf
from .arrange import print_bus
from .first_light import DEST, SIZE, U
from .first_light_space import blank, gain, slice_at, stem, tape, target, unsteady
from .static_mix import master, export
from .first_light_finish import console, detail, rides


def hands():
    guitar = stem("Acoustic")
    # Replace the open major chord at "now" by its minor answer. Crossfade
    # in the preceding bar so the fretting hand can release the chord first.
    cut = blank()
    put(cut, stem("close"), tape(16) - 0.35, -0.6, -0.25)
    cut = fx(band(cut, 99, 14900), bell(300, -1.4), shelf(2400, 1.5), comp(-24, 2.5, 14, 145))
    cut += 0.73 * room(cut, 1.54, 0.8, 5800)
    gain(cut, [(18, -70), (18.72, -37), (18.92, 2), (19.81, 2), (20.11, -40), (20.4, -70)])
    gain(
        guitar,
        [
            (0, 1.6),
            (0.85, 0.6),
            (2, 0.25),
            (5, 0.07),
            (9, 0),
            (10, -1.2),
            (16, -1),
            (17, 1),
            (18.76, 1),
            (18.94, -63),
            (19.85, -63),
            (19.99, -0.5),
            (21, 0),
            (24, -1.4),
            (28, -1.2),
            (29, 0.3),
            (31, 1.14),
        ],
    )
    guitar = fx(guitar + cut, bell(460, -1.6), bell(1370, -0.9), shelf(3900, 0.85))
    # Different grips from a second guitar at capo six. The highest pairs
    # fill in the empty upbeats and widen at the ends of the two refrains.
    other = stem("high")
    other = fx(
        band(other, 165, 14900), bell(690, -3.2), bell(1700, -1.1), shelf(4900, 2.8), comp(-24, 2.3, 15, 148)
    )
    gain(
        other,
        [
            (0, -3.9),
            (0.4, -6),
            (1, -9),
            (2, -10),
            (5, -8),
            (8, -6),
            (9, -6),
            (10, -6.6),
            (13.9, -6.4),
            (14, -4.3),
            (16, -6),
            (17, -9),
            (19, -11),
            (21, -8.4),
            (22, -10),
            (23.9, -5.2),
            (26, -4),
            (28, -5.6),
            (29, -10),
            (30, -7),
            (31, -5.7),
        ],
    )
    far = blank()
    put(far, other, 0.008, 0, 0.82)
    far += 0.59 * room(other, 1.81, 0.96, 6450)
    return guitar, far


def rhythm():
    bass = stem("Bass")
    gain(
        bass,
        [
            (9, 0.3),
            (10, 0.8),
            (16, 0.5),
            (17, 0),
            (18.8, 0),
            (18.94, -70),
            (19.84, -70),
            (19.99, -0.1),
            (22, -0.1),
            (24, 1),
            (28, 0.4),
            (29, -1),
        ],
    )
    pocket = keys.play(
        "bass_electric",
        [
            (tape(i, u) + 0.013, p, d * U, v)
            for i, u, p, d, v in [
                (0, 0, 30, 4.64, 0.39),
                (1, 0, 29, 3.75, 0.34),
                (2, 0, 34, 3.7, 0.31),
                (3, 0, 32, 3, 0.31),
                (4, 0, 30, 4.52, 0.4),
                (5, 0, 29, 3.01, 0.43),
                (5, 4.53, 32, 0.75, 0.31),
                (9, 0, 32, 2.7, 0.41),
                (11, 4.43, 37, 1.4, 0.55),
                (13, 4.5, 32, 0.88, 0.49),
                (14, 4.52, 37, 1.2, 0.53),
                (19, 0, 33, 4.9, 0.74),
                (19, 5, 37, 0.7, 0.41),
                (25, 4.55, 32, 0.83, 0.57),
                (26, 5, 41, 0.74, 0.58),
            ]
        ],
        SIZE / SR,
        seed=540,
    )
    low = keys.play(
        "sub_synth",
        [
            (tape(b) + 0.03, p, d * U, a)
            for b, p, d, a in [
                (-2, 30, 5.94, 0.52),
                (-1, 32, 5.46, 0.62),
                (0, 30, 4.1, 0.42),
                (1, 29, 4, 0.35),
                (4, 30, 3.65, 0.31),
                (6, 39, 3.1, 0.38),
                (8, 32, 4.1, 0.43),
                (17, 34, 5.2, 0.49),
                (19, 33, 4, 0.48),
                (24, 29, 4.2, 0.37),
                (29, 34, 4.44, 0.28),
                (31, 37, 5.9, 0.36),
            ]
        ],
        SIZE / SR,
        seed=1,
    )
    bass += 1.12 * np.tanh(2.7 * band(pocket, 40, 2000)) / 2 + low
    bass = fx(bass, bell(108, -1.1), bell(660, 1.4), comp(-18, 1.32, 28, 136))
    per = stem("wheel")
    return bass, drum_room(stem("Kit"), per), 0.38 * per


def drum_room(kit, per):
    # A short, rounded thump under the downbeat. Same second, lighter
    # touch throughout, even when it is felt through the strings alone.
    thump = blank()
    r = np.random.default_rng(9897)
    for i in range(-2, 29):
        if i in {-1, 9, 16, 21, 22}:
            continue
        chorus = 10 <= i < 16 or 24 <= i < 29
        for u, vol in [(0, 0), (1, -8.4)]:
            if i == 23:
                u += 3
            t = np.arange(round(0.51 * SR)) / SR
            phase = 2 * np.pi * (52.2 * t + 1.4 * (1 - np.exp(-t * 27)))
            boom = trim(np.tanh(1.32 * np.sin(phase) + 0.21 * np.sin(phase * 2)) * np.exp(-t * 10.4), 0.004, 0.14)
            v = -17.5 if chorus else -31 if i < 5 else -25 if 6 <= i <= 8 or i == 23 else -29
            put(thump, boom, tape(i, u) + 0.006 + r.normal(0.0, 0.0015), v + vol)
    snap = band(kit, 620, 13400)
    back = room(snap + per * 0.54, 2.02, 1.03, 6650)
    gain(back, [(0, -8), (6, -6), (9, 0), (12, -1), (15, 1), (17, -5), (22, -4), (24, 1), (27, 2), (28.8, -7)])
    kit = fx(kit, bell(126, 1.1), bell(890, -1.5), shelf(6400, 1.1))
    kit = kit + 0.48 * back + 0.91 * thump
    return kit


def voices():
    # Parallel paths from the exact same phrasing. Keep the wordless lead
    # near in the verse and let the amp and answering voices come closer.
    guide = stem("Guide")
    warm = stem("breath")
    warm = fx(band(warm, 135, 10500), bell(480, -2), bell(880, -1.7), shelf(2850, 1.35), comp(-24, 2, 17, 140))
    gain(
        warm,
        [
            (1, -0.3),
            (4, -1.5),
            (9, -1.4),
            (10, -3),
            (14, -2),
            (16, -1.4),
            (17, -2.5),
            (18, -0.4),
            (21, -0.7),
            (22, 1),
            (24, -3),
            (28, -1.7),
            (29, 0.75),
            (30, -5),
        ],
    )
    guide = fx(guide, bell(725, -1.43), bell(1820, -1.24), shelf(3650, -0.5))
    # An old, far-off signal of the next chorus under the opening. The
    # answer to 'a beat behind' is exactly one dotted quarter late.
    far = blank()
    source = slice_at(guide, 10, 12, 0.013)
    put(far, trim(source, 0.16, 0.59), tape(-3), -2, -0.13)
    put(far, trim(slice_at(guide, 20, 10.7), 0.3, 0.91), tape(20, 3), -6, 0.52)
    put(far, trim(slice_at(guide, 22, 6), 0.27, 0.8), tape(23, 0), -9, -0.61)
    put(far, trim(slice_at(guide, 29, 5.7), 0.53, 0.94), tape(30, 0), -8, 0.39)
    far = band(unsteady(far, 114, 2.06), 420, 2400)
    far += 1.57 * room(far, 3.31, 0.89, 4700)
    far = target(far, -29.5)
    gain(
        guide,
        [
            (0, -5),
            (4, -4.7),
            (8, -3.5),
            (10, -2.3),
            (14, -1.7),
            (17, -3.1),
            (18, -5.3),
            (21, -3.8),
            (22, -5.2),
            (23.85, -2.75),
            (26, -1.9),
            (28.83, -2),
            (29, -5),
        ],
    )
    y = guide + warm * 0.69
    y = fx(y, comp(-17, 1.6, 16, 116))
    lift = room(band(y, 440, 6800), 3.05, 1.23, 6600)
    gain(
        lift,
        [
            (0, -10),
            (5, -9),
            (5.8, -5),
            (6, -9),
            (8, -8),
            (9.7, -3),
            (10, -8),
            (13.5, -6),
            (14, -4),
            (16, -6),
            (17, -4),
            (18, -13),
            (21, -6),
            (22, -16),
            (23.3, -7),
            (24, -4),
            (28.74, -4),
            (28.95, -15),
            (29.6, -9),
            (30, -3),
        ],
    )
    return y + lift * 0.6, far


def panorama():
    old = stem("Signal")
    slide = stem("draw")
    # Leave the melody in focus when it arrives. The same four notes
    # come back in the open over the ringing last chord.
    gain(
        old,
        [
            (0, -4),
            (1.36, -4.5),
            (2, -7),
            (5, -4),
            (9, -6),
            (13, -4),
            (16, -4),
            (17, -5),
            (20, -3),
            (24, -6),
            (29, -6),
            (30, -1),
            (31, 0),
        ],
    )
    gain(
        slide,
        [
            (-3, -10),
            (-1, -8),
            (-0.12, -10),
            (-0.02, -23),
            (0.18, -13),
            (0.9, -7),
            (2, -6),
            (6, -7),
            (9, -7),
            (10, -12),
            (12, -9),
            (13, -6),
            (14, -8),
            (16, -7),
            (17, -7),
            (18, -8),
            (21, -7),
            (22, -10),
            (23, -7),
            (24, -8),
            (27, -9),
            (28.85, -11),
            (29, -17),
            (29.92, -12),
            (30, -6.2),
            (31, -6),
            (32, -5),
        ],
    )
    slide = fx(band(slide, 315, 6800), bell(805, -1.7))
    return old + 0.88 * slide


def bows():
    bows = stem("Strings")
    arc = stem("arc")
    gain(
        arc,
        [
            (-3, -1),
            (-2, 0.7),
            (-1, 2.5),
            (-0.22, 3),
            (-0.083, 2.4),
            (-0.045, -23),
            (0.024, -36),
            (0.8, -7),
            (3, -6),
            (7, -5),
            (9, -5),
            (9.91, -5),
            (9.981, -13),
            (10.14, -5.5),
            (13, -5),
            (14, -4),
            (16, -4),
            (17, -6),
            (18, -3.5),
            (20, -3),
            (21, -5),
            (22, -8),
            (23.6, -2.6),
            (24, -4),
            (27, -3),
            (28.63, -4),
            (28.98, -22),
            (29.5, -25),
            (30, -4),
            (31, -2),
        ],
    )
    y = spread(band(arc, 83, 10300), 1.24)
    y = fx(y, bell(360, -2.2), shelf(2800, -1.5))
    y += 0.89 * room(band(y, 230, 8200), 3.61, 1.28, 5600)
    gain(
        y,
        [
            (-0.085, 0),
            (-0.02, -14),
            (0.2, -15),
            (0.95, 0),
            (9, 0),
            (21, 0),
            (28.92, 0),
            (29, -12),
            (29.75, -10),
            (30, 0),
        ],
    )
    return 0.85 * bows + y


def tracks():
    g, h = hands()
    bass, kit, per = rhythm()
    main, far = voices()
    steel = panorama()
    strings = bows()
    ghost = stem("velvet")
    snow = 0.76 * stem("weather") + 0.78 * stem("broadcast")
    back = stem("pull")
    gain(
        back,
        [
            (-3, -1),
            (-1, -2),
            (-0.1, -1.5),
            (0.12, -4),
            (9, -3),
            (10, -2),
            (14, -4),
            (16, -4),
            (19, -3),
            (22, -3),
            (23.81, -2),
            (24, -2.8),
            (28, -2),
        ],
    )
    # A single space shared by the band. Use the incoming kick to clear
    # the first 120 ms of the low mids on every strong downbeat.
    wash = room(band(g + h + 0.7 * strings + 0.6 * steel + 0.39 * kit, 290, 7600), 2.84, 1.21, 6500)
    wash = 0.53 * spread(wash, 1.2) + ghost * 0.81
    for i in [6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 24, 25, 26, 27, 28]:
        a = round((tape(i) - 0.024) * SR)
        t = np.arange(round(0.36 * SR)) / SR
        env = np.interp(t, [0, 0.024, 0.092, 0.24, 0.36], [1, 0.59, 0.67, 0.94, 1]).astype("f")
        wash[a : a + len(t)] *= env[:, None]
        strings[a : a + len(t)] *= (env * 0.52 + 0.48)[:, None]
    return dict(
        Guide=main,
        Voices=far,
        Acoustic=g,
        High=h,
        Electric=steel,
        Bass=bass,
        Drums=kit,
        Wood=per,
        Strings=strings,
        Air=wash,
        Reverse=back,
        Radio=snow,
    )


def print_take(folder, stems, source=None):
    bus = rides(detail(tracks()) if source is None else source)
    band_mix = sum(x for k, x in bus.items() if k not in {"Guide", "Voices"})
    y = master(console(band_mix + bus["Guide"] + bus["Voices"]))
    export(folder / "mix", y, "Stay Till the Static · First Light")
    for k, x in bus.items():
        if not stems:
            print(k, round(20 * np.log10(x.std()), 1), round(float(abs(x).max()), 3), flush=True)
        else:
            (folder / "Tracks").mkdir(exist_ok=True)
            print_bus(folder / "Tracks", k, x)
    if stems:
        export(folder / "band", master(console(band_mix)), "Stay Till the Static · First Light · Instrumental")


if __name__ == "__main__":
    print_take(DEST / sys.argv[1], "stems" in sys.argv[2:])
