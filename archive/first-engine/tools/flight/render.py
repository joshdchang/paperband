"""Rebuild every layer from the clock, modal equations and vibrating strings."""

import sys
import numpy as np
import soundfile as sf
from soundings.dsp import db, band, trim
from tools.tide import air, answer, pulse
from tools.tide.model import (
    N,
    SR,
    at,
    setlevel,
    fx,
    bell,
    shelf,
    finish,
    level,
)
from tools.tide.mix import assemble, ride, meter
from tools.tide.render import audio
from . import OUT, DEST, hands, lyric, ensemble


def generate():
    for key, fn in [
        ("oak", hands.steel),
        ("double", lambda: hands.steel(N, True)),
        ("left", hands.electric),
        ("right", lambda: hands.electric(N, True)),
        ("air", air.current),
        ("bend", air.bend),
        ("mist", air.arrangement),
        ("bass", pulse.bottom),
        ("drums", pulse.drums),
        ("high", answer.headroom),
        ("answer", answer.answer),
        ("keys", answer.windows),
        ("orchestra", ensemble.section),
        ("brass", lambda: ensemble.section(False)),
        ("greatdrum", ensemble.drums),
    ]:
        x = fn()
        assert x.shape == (N, 2) and np.isfinite(x).all()
        np.save(OUT / (key + ".npy"), x)
        print(key, flush=True)
    x, y = lyric.lead()
    np.save(OUT / "line.npy", x)
    np.save(OUT / "harmony.npy", y)


def load(k, n=N):
    if k == "guide":
        k = "line"
    return np.load(OUT / (k + ".npy"), mmap_mode="r")[:n].copy()


def mix():
    parts, _ = assemble(load)
    x = parts["electric"]
    ride(
        x,
        [
            (0, -1),
            (14, -2.7),
            (16, -0.47),
            (26, -0.41),
            (32, 0.11),
            (48, 0.82),
            (65, -0.69),
            (66, 0.47),
            (80, -0.59),
            (94, -0.8),
            (96, 0.43),
            (110, 0.06),
            (115, 0.32),
            (147, -0.5),
            (151, 0.39),
            (158, -0.83),
            (180, -0.58),
            (204, -0.16),
            (210, 0.19),
            (217, -0.66),
            (247, -0.41),
        ],
    )
    x = parts["acoustic"]
    x[:] = fx(x, bell(484, -1.1), bell(213, 1.1), shelf(5260, 0.9))
    ride(
        x,
        [
            (0, 0.6),
            (4, 0.1),
            (13, 0.42),
            (16, 0.52),
            (32, 0.53),
            (56, 0.84),
            (66, 0.95),
            (74, -0.33),
            (97, 0.55),
            (113, 0.45),
            (144, 0.44),
            (167, -0.24),
            (206, 0.4),
            (225, -0.02),
        ],
    )
    # The new electric player takes over the old fingerpicked leads.
    ride(
        parts["answer"],
        [
            (0, -3),
            (12, -9),
            (16, -7),
            (23, -3.6),
            (26, -1.9),
            (31, -2.63),
            (53, -0.89),
            (64, -2),
            (89, -2.61),
            (94, -15.5),
            (111, -12.95),
            (115, -1.43),
            (143, -0.91),
            (196, -2.31),
            (232, -0.43),
            (238, -14.6),
            (247, -10.24),
            (248, -0.96),
        ],
    )
    parts["strings"] *= db(-1.64)
    parts["upper"] *= db(-1.23)
    parts["keys"] *= db(0.46)
    parts["glide"] *= db(0.21)
    d = load("double")
    setlevel(d, at(66), at(94), -26.72)
    ride(
        d,
        [
            (0, -4.5),
            (47, -5.61),
            (57, -4.4),
            (66, 1.21),
            (70, -0.24),
            (112, -3.4),
            (144, -4.3),
            (152, 1.46),
            (167, 0.53),
            (209, 1.27),
            (221, 1.17),
        ],
    )
    parts["high-acoustic"] = d
    strings = setlevel(load("orchestra"), at(66), at(94), -22.82)
    ride(
        strings,
        [
            (-16, -2.21),
            (-6, -1.02),
            (0, -1.63),
            (10, -3.81),
            (21, -2.15),
            (31, -1.64),
            (48, -0.81),
            (56, 0.47),
            (62, -3.02),
            (66, 0.42),
            (87, 0.33),
            (96, 0.17),
            (117, -1.68),
            (140, -0.54),
            (152, 0.32),
            (176, 0.47),
            (184, 1.6),
            (197, 2.32),
            (204, 1.72),
            (210, 0.64),
            (238, 0.32),
            (246, 0.41),
        ],
    )
    parts["divisi"] = strings
    brass = setlevel(load("brass"), at(66), at(94), -26.21)
    ride(
        brass,
        [
            (-14, -0.79),
            (0, -0.18),
            (61, -0.62),
            (66, 0.67),
            (80, 0.46),
            (152, 0.62),
            (184, 1.39),
            (193, 1.99),
            (210, 0.54),
            (232, 0.31),
        ],
    )
    parts["horns"] = brass
    impact = setlevel(load("greatdrum"), at(66), at(95), -22.63)
    ride(
        impact,
        [
            (0, -2),
            (54, -1.7),
            (60, -2.08),
            (66, 0.38),
            (91, -0.53),
            (96, 0.62),
            (144, -0.7),
            (152, 0.17),
            (172, 0.19),
            (182, -0.16),
            (184, -1.63),
            (193, 0.02),
            (202, 0.83),
            (205, -1.98),
            (210, 1.12),
            (240, 0.56),
        ],
    )
    parts["toms"] = impact
    g = load("line")
    ride(
        g,
        [
            (12, -2.26),
            (16, -2.56),
            (31, -1.78),
            (40, -1.27),
            (49, -1.81),
            (58, -1.44),
            (62, -2.41),
            (65, -1.66),
            (66, 1.1),
            (73, 0.97),
            (92, 0.86),
            (111, -2.72),
            (122, -3.02),
            (127, -2.33),
            (140, -1.54),
            (149, -1.73),
            (151, -0.83),
            (152, 0.87),
            (178, 0.98),
            (183, -0.46),
            (188, -0.72),
            (196, -0.17),
            (204, 0.55),
            (206, -2.14),
            (209, -1.95),
            (210, 0.65),
            (237, 0.84),
            (246, -2.08),
        ],
    )
    # The bend lives behind the chords. The vowels on the highest
    # notes keep their presence as the ensemble broadens.
    for k in ("electric", "divisi", "strings", "high-acoustic", "upper"):
        x = parts[k]
        mid = (x[:, 0] + x[:, 1]) * 0.5
        shade = band(mid, 370, 1870) * 0.195
        x -= shade[:, None]
    ride(
        parts["electric"],
        [
            (0, -0.42),
            (16, 0.17),
            (31, 0.42),
            (50, 0.55),
            (65, 0.23),
            (91, -0.38),
            (95, -0.51),
            (99, -0.4),
            (110, 0.02),
            (149, -0.02),
            (184, -0.26),
            (231, -0.1),
            (238, -0.63),
            (242, -1.14),
            (249, -0.2),
        ],
    )
    ride(
        parts["tide"],
        [
            (0, 0),
            (80, -0.1),
            (183, -2.18),
            (195, -2.05),
            (204, -1.1),
            (210, 0),
            (250, -0.31),
        ],
    )
    ride(
        g,
        [
            (12, 0),
            (25, 0.21),
            (41, 0.79),
            (54, 1.11),
            (62, -0.34),
            (65, -0.44),
            (66, 2.29),
            (68, 2.62),
            (71, 1.84),
            (82, 1.92),
            (94, 1.51),
            (111, -0.22),
            (121, 0.43),
            (134, 0.22),
            (146, 0.39),
            (152, 1.78),
            (167, 2.11),
            (181, 1.41),
            (183, 0.84),
            (193, 0.46),
            (201, 1.38),
            (205, 2.14),
            (206.5, -0.22),
            (209, -0.12),
            (210, 2.11),
            (212, 2.43),
            (219, 1.87),
            (231, 1.91),
            (235, 2.12),
            (239, 1.08),
            (246, -0.4),
        ],
    )
    h = load("harmony")
    # These melodic tones live separately from every accompanying track.
    return parts, g, h


def print_it(save_stems=True):
    parts, g, h = mix()
    meter(parts | {"lead": g, "harmony": h})
    y = sum(parts.values())
    for k, z in [("Full-melody", y + g + h), ("Backing", y)]:
        m = finish(z, -13.77)
        print(k, level(m), np.max(abs(m)), flush=True)
        audio(DEST, k, m, 320, True)
        if k == "Full-melody":
            b = trim(m[round(39.78 * SR) : round(63.74 * SR)], 0.182, 0.72)
            c = trim(m[round(111.2 * SR) : round(147.4 * SR)], 0.12, 0.61)
            audio(DEST, "Chorus", b, 256)
            audio(DEST, "Ferry-to-last-chorus", c, 256)
    np.save(OUT / "cue.npy", g)
    if save_stems:
        studio = OUT / "studio"
        studio.mkdir(exist_ok=True)
        data = parts | {"harmony": h, "melody": g}
        scale = db(-5.9) / max(
            np.max(np.abs(x)) for x in [y, y + g + h, *data.values()]
        )
        for j, (name, z) in enumerate(data.items(), 1):
            f = studio / f"{j:02d} {name}.flac"
            sf.write(f, z * scale, SR, subtype="PCM_24")
            assert sf.info(f).frames == N
        (studio / "gain.txt").write_text(str(float(scale)))


if __name__ == "__main__":
    if "--mix" not in sys.argv:
        generate()
    print_it("--listen" not in sys.argv)
