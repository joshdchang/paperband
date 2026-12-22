"""Instrumental print and a separate piano take of the vocal melody."""

import sys
import numpy as np
from soundings import SR, score, engine, pulse, space, bows, horizon, keys, wharf
from soundings.dsp import room, spread, band, auto, db, trim, put
from soundings.export import audio, compress, attribution
from soundings.engine import fx, comp, peak, shelf, print_mix
from .line import OUT, chart, song, flat, guide
from .guitars import acoustic_take, electric_take, norm


def upright(s, at, n):
    out = np.zeros((n, 2), "f")

    def strike(q, ch, d, g):
        for i, p in enumerate(ch):
            y = keys.piano(p, 0.49, at(q + d) - at(q), True)
            put(
                out,
                y,
                at(q) + 0.022 * i,
                g - 0.86 * i,
                max(-0.38, min(0.34, (p - 60) / 33)),
            )

    for beat in (16, 112):
        for j, ch in enumerate(
            (
                (47, 54, 62),
                (45, 54, 62),
                (43, 50, 59),
                (42, 50, 57),
                (47, 54, 62),
                (45, 52, 61),
                (44, 52, 59),
                (43, 50, 59),
            )
        ):
            if j in (1, 6) and beat == 16:
                continue
            strike(beat + 4 * j, ch, 3.42, -27.6 if j < 4 else -26.5)
        strike(beat + 13.46, (66, 69), 1.72, -27.18)
        strike(beat + 30.41, (62, 67), 1.24, -28)
    for q, notes in [
        (48, [52, 59, 62]),
        (52, [50, 59, 66]),
        (56, [43, 50, 59]),
        (60, [43, 50, 58]),
        (144, [43, 50, 59]),
        (148, [43, 50, 58]),
    ]:
        strike(q, notes, 1.06 if q == 60 else 3.82, -24.36)
    for beat in (64, 152, 208):
        for j, ch in enumerate(
            (
                (50, 57, 62),
                (46, 54, 61),
                (47, 54, 62),
                (43, 50, 59),
                (42, 50, 57),
                (45, 52, 61),
                (40, 52, 59),
                (43, 50, 58 if beat == 152 else 59),
            )
        ):
            strike(
                beat + j * 4,
                ch,
                3.71 if j < 7 else 2.32,
                -25.47 if j % 2 or beat != 208 else -23.19,
            )
        for a, p, d, g in [
            (5.4, 66, 0.63, -24.4),
            (6.0, 64, 0.82, -27.3),
            (12.95, 71, 0.54, -25.7),
            (13.48, 69, 0.45, -27.16),
            (14.02, 66, 0.91, -26.2),
            (21.46, 64, 1.51, -26.13),
        ]:
            strike(beat + a, [p], d, g)
    for j, ch in enumerate(
        (
            (46, 53, 57),
            (48, 55, 59),
            (50, 57, 62),
            (42, 50, 57),
            (43, 50, 59),
            (45, 52, 62),
        )
    ):
        strike(184 + j * 4, ch, 3.94 if j < 5 else 1.04, -21.75)
    for a, p, d, g in [
        (185.56, 69, 1.63, -24.22),
        (187.5, 65, 1.88, -23.13),
        (190.43, 67, 1.18, -23.16),
        (194, 66, 1.26, -23.9),
        (199.26, 69, 1.63, -23.47),
        (202, 67, 1.68, -24.24),
        (209.5, 69, 0.49, -23),
        (210, 74, 1.58, -24.13),
        (247.42, 69, 1.45, -24.37),
        (248, 62, 4.7, -20.9),
    ]:
        strike(a, [p], d, g)
    return out + 0.48 * room(band(out, 180, 4520), 2.6, 1.43, 4880)


def playback(at, n):
    # Ghost of the hook on a nearly erased soundtrack. Return it on the bridge.
    out = np.zeros((n, 2), "f")
    rng = np.random.default_rng(420)
    parts = flat(song()[2:3])[:8]
    for t0, rate, gain in (
        (1.14, 0.871, -36.97),
        (at(182.64), 0.82, -35.68),
        (at(249.86), 0.95, -31.64),
    ):
        length = round(4.52 * SR)
        t = np.arange(length, dtype="f") / SR
        noise = band(rng.standard_normal(length).astype("f"), 1820, 12310)
        x = noise * 0.052
        for q, p, d, _ in parts:
            start = 0.432 + (q - 62.5) * 0.56 * rate
            note = keys.piano(p + 12, 0.47, d * 0.51 + 0.23, True)
            k = round(SR * start)
            x[k : k + len(note)] += note[: len(x) - k]
        inds = (
            t * SR
            + 46 * np.sin(9.7 * t)
            + 6.7 * np.sin(50.5 * t)
            + 0.63 * np.sin(117 * t)
        )
        sound = np.interp(inds, np.arange(length), x).astype("f")
        sound = band(np.tanh(sound * 2.42), 590, 3080, 3)
        sound = trim(sound, 0.63, 0.53)
        put(out, norm(sound, 0.21), t0, gain, 0.23)
        put(out, norm(sound, 0.21), t0 + 0.119, gain - 5.61, -0.62)
    return out + 0.49 * room(out, 2.61, 1.59, 4460)


def track(s, at, n):
    out = {
        "acoustic": acoustic_take(s, at, n),
        "electric": electric_take(s, at, n),
        "water": space.render(s, at, n),
        "bows": bows.render(s, at, n),
        "tide": horizon.render(s, at, n),
    }
    out.update(pulse.render(s, at, n))
    return out


def faders(s, at, n, x):
    x["piano"] = upright(s, at, n)
    x["tape"] = playback(at, n)

    def ride(k, data):
        auto(x[k], [(at(q), g) for q, g in data])

    ride(
        "acoustic",
        [
            (0, 0.88),
            (9, 1.24),
            (13, 1.39),
            (15.44, 0.18),
            (16, -13.6),
            (23, -15),
            (29, -11),
            (32, -4.63),
            (47, -3.29),
            (48, -1.62),
            (59, -1.62),
            (64, -1.62),
            (91, -2.3),
            (96, -1.93),
            (110, -7.16),
            (112, -3.86),
            (122, -3.89),
            (130, -3.2),
            (144, -1.55),
            (152, -2.4),
            (166, -1.93),
            (182, -1.54),
            (200, -3.64),
            (208, -1.91),
            (232, -2.43),
            (246, -1.62),
            (248, 1.24),
        ],
    )
    ride(
        "electric",
        [
            (0, -6),
            (15, -5.66),
            (16, 1.11),
            (20, 0.14),
            (32, -1.94),
            (48, -1.02),
            (58, -2.22),
            (62, -3.5),
            (64, -2.08),
            (80, -2.77),
            (92, -2.14),
            (96, -0.34),
            (109, -1.09),
            (112, -6.39),
            (119, -4.64),
            (126, -1.81),
            (143, -2.04),
            (152, -2.5),
            (177, -1.57),
            (184, -3.97),
            (196, -4.37),
            (204, -2.71),
            (208, -0.71),
            (210, -1.37),
            (228, -1.63),
            (240, -0.39),
            (246, -0.76),
        ],
    )
    ride(
        "drums",
        [
            (16, -69),
            (31.72, -57),
            (32, -4.83),
            (42, -4.42),
            (48, -5.29),
            (57, -3.08),
            (60, -4.42),
            (64, -1.85),
            (66, -2.24),
            (94, -2.74),
            (96, -1.13),
            (109, -1.86),
            (112, -8.93),
            (119, -7.84),
            (120, -4.06),
            (142, -3.89),
            (148, -3.47),
            (152, -2.22),
            (182, -2.43),
            (200, -5.96),
            (204, -4.47),
            (208, -4.69),
            (210, -1.08),
            (217, -2.11),
            (239, -1.83),
            (240, -1.49),
        ],
    )
    ride(
        "bass",
        [
            (16, -16.36),
            (24, -12.1),
            (31, -10.9),
            (32, -6.87),
            (44, -6.53),
            (48, -5.99),
            (59, -4.72),
            (63, -5.16),
            (64, -4.89),
            (80, -4.67),
            (96, -4.72),
            (108, -4.31),
            (112, -8.98),
            (120, -5.77),
            (136, -5.84),
            (152, -4.57),
            (181, -4.44),
            (200, -6.46),
            (205, -6.23),
            (210, -4.22),
            (216, -4.49),
            (240, -4.51),
        ],
    )
    ride(
        "water",
        [
            (-16, -2.4),
            (-0.42, -1.86),
            (0, -1.59),
            (6, 0.23),
            (13, -0.56),
            (19, -0.7),
            (27, -1.47),
            (80, -0.63),
            (94, 0),
            (96, 1.62),
            (107, 0.77),
            (113, -1.07),
            (194, -1.7),
            (198, -2.13),
            (203, -1.74),
            (240, -0.15),
            (248, -1.91),
            (256, -2.75),
        ],
    )
    ride(
        "tide",
        [
            (0, -4.02),
            (8, -0.49),
            (16, -1.77),
            (44, -0.28),
            (64, 0.26),
            (93, 1.15),
            (106, 0.8),
            (112, -1.1),
            (144, -0.47),
            (152, 0.09),
            (184, -0.19),
            (196, -0.81),
            (209, 0.82),
            (224, 0.03),
            (246, -1.23),
        ],
    )
    ride(
        "bows",
        [
            (0, -0.24),
            (43, -1.21),
            (48, 0.53),
            (60, -0.73),
            (64, -0.09),
            (84, -0.49),
            (94, -0.84),
            (96, 0.66),
            (111, -0.11),
            (117, -0.68),
            (148, -0.64),
            (152, -0.16),
            (181, -0.28),
            (184, -1.57),
            (197, -0.94),
            (204, -0.75),
            (208, -7.08),
            (209.57, -4.52),
            (210, 0.37),
            (242, 0.42),
        ],
    )
    ride(
        "shore",
        [
            (-16, -0.35),
            (15, 0.08),
            (16, -7.87),
            (30, -6.36),
            (32, -4.34),
            (57, -4.18),
            (61, -1.92),
            (64, -5.56),
            (109, -5.24),
            (111, -0.97),
            (118, -2.6),
            (120, -4.61),
            (164, -5.32),
            (184, -1.02),
            (200, -4.62),
            (246, -4.81),
            (249, -2.84),
        ],
    )
    # Empty space at the speed of the pick, in the mid band, for the eventual vocal.
    # Let the open A string ring above the low D, with less box resonance
    # under the return strokes. Ride out of the close stereo pair at the verse.
    end = round(at(16) * SR)
    close = x["acoustic"][:end]
    detail = fx(
        close,
        peak(148, -5.24, 1.9),
        peak(460, -3.12, 1.18),
        peak(667, -3.02, 1.42),
        peak(219, 1.31, 1.14),
        peak(4781, 3.21, 1.16),
        shelf(8070, -3),
    )
    w = np.clip((end - np.arange(end, dtype="f")) / (0.29 * SR), 0, 1)[:, None]
    close += w * (spread(detail, 1.23) * db(0.89) - close)
    x["bass"] = fx(x["bass"], peak(223, -1.63), comp(-16, 1.87, 24, 138))
    x["drums"] = fx(
        x["drums"], peak(540, -1.08), shelf(6280, 2.75), comp(-13.6, 1.84, 23, 108)
    )
    x["acoustic"] = fx(
        x["acoustic"], peak(923, -1.72), peak(282, 0.6), shelf(7730, -1.5)
    )
    x["electric"] = fx(
        x["electric"],
        peak(1774, -1.98),
        peak(462, -3.61),
        peak(297, 1.17),
        peak(1320, 1.42),
        shelf(3950, -2.01),
    )
    s["turns"] = [
        [q, "electric", d, g]
        for q, d, g in [
            (16, 1.74, -34.8),
            (48, 2.1, -30.3),
            (60, 1.85, -26.56),
            (64, 1.46, -25.88),
            (96, 1.93, -26.02),
            (112, 1.54, -30.1),
            (152, 2.6, -25.8),
            (204, 2.84, -27.3),
            (210, 1.69, -24.87),
            (240, 1.56, -25.17),
        ]
    ]
    from soundings.direction import anticipate

    x["reverse"] = anticipate(s, at, {"lead": x["piano"], "electric": x["electric"]})
    wharf.bind(
        s,
        at,
        dict(
            lead=x["piano"],
            guitar=x["acoustic"],
            edge=x["electric"],
            distance=x["water"],
            horizon=x["tide"],
            strings=x["bows"],
            shore=x["shore"],
        ),
    )
    direct = band(
        x["drums"] * 0.38
        + x["acoustic"] * 0.53
        + x["electric"] * 0.72
        + x["piano"] * 0.79,
        144,
        8580,
    )
    x["room"] = engine._early(direct) + 0.355 * room(direct, 1.82, 1.28, 7620)
    levels = [
        (-16, 0.36),
        (-1, 0.12),
        (0, 1.46),
        (8, 1.19),
        (15, 0.53),
        (16, 0.42),
        (22, 0.16),
        (31, 0.49),
        (32, -0.17),
        (47, 0.11),
        (48, -0.46),
        (60, -0.71),
        (61, -1.7),
        (64, 1.02),
        (67, 0.04),
        (90, 0.05),
        (96, 0.2),
        (110, 0.17),
        (112, 1.04),
        (119, 0.34),
        (120, -0.04),
        (146, -0.01),
        (151, 0.12),
        (152, 0.64),
        (161, 0.09),
        (182, 0.46),
        (184, 0.34),
        (194, 0.17),
        (202, -0.14),
        (206, -0.46),
        (209, -0.37),
        (210, 1.26),
        (217, 0.7),
        (235, 0.55),
        (245, 0.23),
        (248, 1.31),
        (255, 0.3),
    ]
    for y in x.values():
        auto(y, [(at(q), v) for q, v in levels])
    return x


def singer(at, n, shift=0):
    g = guide(flat(song()), at, n, shift)
    # Keep the melody intelligible as the arrangement opens up. Leave
    # space around the pickup, which begins before each downbeat.
    automation = [
        (15, 3.63),
        (30, 3.51),
        (32, 4.35),
        (45, 4.47),
        (49, 5.71),
        (58, 6.5),
        (62, 3.2),
        (63, 4.16),
        (64, 8.02),
        (90, 8.1),
        (94, 6.8),
        (111, 3.57),
        (119, 4.4),
        (130, 5.14),
        (147, 6.02),
        (150, 3.7),
        (152, 8.39),
        (179, 8.3),
        (183, 4.41),
        (199, 4.96),
        (204, 6.1),
        (206, 2.44),
        (209, 3.81),
        (210, 8.8),
        (239, 8.48),
        (246, 6.34),
        (248, 3.54),
    ]
    auto(g, [(at(q), level) for q, level in automation])
    return g


def prepare(s, at, n, from_source):
    names = ("electric", "acoustic", "drums", "bass", "water", "bows", "tide", "shore")
    if from_source:
        OUT.mkdir(parents=True, exist_ok=True)
        for k, x in track(s, at, n).items():
            np.save(OUT / (k + ".npy"), x)
    return faders(s, at, n, {k: np.load(OUT / (k + ".npy")) for k in names})


def render(from_source):
    s = chart()
    at = score.clock(s)
    n = round(SR * (at(256) + s["tail"]))
    bed = prepare(s, at, n, from_source)
    fixed = sum(bed.pop(k) for k in ("drums", "shore"))
    tonal = sum(bed.values())
    del bed
    np.save(OUT / "fixed.npy", fixed)
    np.save(OUT / "pitched.npy", tonal)
    y = tonal + fixed
    g = singer(at, n)
    credits = (
        attribution(s)
        + " | Opening stereo strum by deadrobotmusic, CC0. https://freesound.org/s/610011/"
    )
    for k, x, name, goal in [
        ("Backing", y, "Instrumental", -14.6),
        ("Guide", y + g, "Sing the piano line", -14.0),
    ]:
        master = print_mix(x, goal)
        f = OUT / ("Call-Me-In-" + k + ".wav")
        audio(f, master, "Call Me In · " + name, credits)
        compress(f, f.with_suffix(".mp3"), 320)
        print(
            f.name,
            master.shape,
            engine.loudness(master),
            np.max(abs(master)),
            flush=True,
        )


if __name__ == "__main__":
    render("all" in sys.argv)
