"""Handwritten parts for the two refrains of Stay Till the Static."""

from soundings.dsp import band, room
from tools.tide.model import fx, bell, comp
from .arrange import Band, print_bus, airwaves
from .static import SONG, N, OUT


def drum_score(b):
    hit = b.strike
    # A close click, then its distant echo. The kick takes it up much later.
    for i in [1, 3, 5, 6, 7, 8, 18, 19, 20]:
        hit(i, 3, "snap", 0.52 if i < 6 else 0.65, 0.023)
        if i in [3, 7, 19]:
            hit(i, 4.5, "rim", 0.31, 0.022)
    for i in [6, 7, 8, 18, 19, 20]:
        hit(i, 0, "kick", 0.52 if i < 18 else 0.55)
    hit(8, 4.5, "kick", 0.48)
    hit(9, 0, "mallet_muted", 0.36)
    # Group accents follow the lyric. Let the downbeat before 'gone' vanish.
    for i, kicks in {
        10: [0, 2.5, 4.5],
        11: [0, 4],
        12: [0, 2.5, 4.5],
        13: [0, 2],
        14: [0, 2.5, 4.5],
        15: [0, 2, 4.5, 5.5],
        16: [0, 3],
        17: [0],
        23: [3, 5],
        24: [0, 2.5, 4.5],
        25: [0, 2, 4, 5.5],
        26: [0, 2.5, 4.5],
        27: [0, 1.5, 2.5, 4.5],
        28: [0, 3],
    }.items():
        big = i in [14, 15, 24, 25, 26, 27, 28]
        v = 0.94 if big else 0.84 if i != 23 else 0.67
        for u in kicks:
            force = v * (1 if u == 0 else 0.7 if u > 5 else 0.81)
            hit(i, u, "kick", force)
            if u == 0 and (big or i in [10, 12, 17]):
                hit(i, u, "kick_soft", force * 0.67, 0.011)
        if i in [16, 17, 28]:
            continue
        hit(i, 3, "rim", 0.86 if not big else 0.58, 0.015)
        hit(i, 3, "snap", 0.82, 0.034)
        if i not in [13, 23]:
            hit(i, 3, "snare", 0.79 if big else 0.57, 0.023)
        if big:
            hit(i, 3, "clap_group", 0.76 if i > 20 else 0.59, 0.043)
            hit(i, 3.04, "tambourine", 0.67)
        if i in [11, 14, 25, 27]:
            hit(i, 5.45, "snare", 0.38, 0.03)
        for j in range(12):
            u = j / 2
            if (i == 13 and j > 7) or (i == 23 and j < 6):
                continue
            v = (0.81, 0.48, 0.63, 0.49, 0.73, 0.49, 0.85, 0.51, 0.61, 0.48, 0.74, 0.54)[j]
            hit(i, u, "shaker_up" if j % 2 else "shaker", v * (0.95 if big else 0.77), 0.015 if j % 2 else -0.003)
        if big:
            for j in [0, 2, 3, 4, 5]:
                hit(i, j, "hat_half" if i == 27 and j == 5 else "hat", 0.55 if j in [0, 3] else 0.44, 0.005)
    for i, u, v in [
        (9, 4.5, 0.38),
        (13, 4.5, 0.5),
        (13, 5, 0.42),
        (15, 4, 0.44),
        (15, 5, 0.55),
        (21, 0, 0.39),
        (23, 4, 0.5),
        (23, 5, 0.56),
        (27, 4, 0.5),
        (27, 5, 0.6),
        (28, 3, 0.51),
    ]:
        hit(i, u, "tom", v)
    for i in [10, 14, 24, 26]:
        hit(i, 0, "mallet", 0.47 if i < 20 else 0.52)


def rhythm(b):
    drum_score(b)
    for name, y in zip(["kick", "back", "time"], b.drums()):
        print_bus(OUT, name, y)


def bass(b):
    # One descending bass motion through both passes of the refrain.
    # The second time the floor drops a step further at 'stay'.
    roots = {
        6: 39,
        7: 34,
        8: 32,
        10: 30,
        11: 30,
        12: 29,
        13: 37,
        14: 30,
        15: 30,
        16: 29,
        17: 34,
        18: 30,
        19: 29,
        20: 39,
        21: 32,
        23: 30,
        24: 29,
        25: 37,
        26: 39,
        27: 30,
        28: 29,
        29: 34,
        30: 30,
        31: 37,
    }
    for i, p in roots.items():
        v = 0.79 if 10 <= i <= 16 or 24 <= i <= 28 else 0.54
        length = {
            6: 3.1,
            7: 2.3,
            8: 4.6,
            13: 4.4,
            15: 4.1,
            16: 2.7,
            17: 4.7,
            20: 3,
            21: 2.5,
            23: 2.1,
            25: 3.7,
            27: 3.9,
            28: 2.55,
            29: 1.2,
            30: 2.5,
            31: 4,
        }.get(i, 4.25)
        u = 3 if i == 23 else 0
        b.add("bass_electric", i, u, p, length, v, 0.019)
        if i in [10, 11, 12, 13, 14, 15, 16, 17, 24, 25, 26, 27, 28]:
            b.add("sub_synth", i, u, p, length * 0.94, v * 0.82, 0.033)
    for i, u, p, length, v in [
        (7, 4.5, 41, 0.72, 0.47),
        (10, 4.5, 37, 0.83, 0.63),
        (11, 4.5, 42, 0.67, 0.68),
        (11, 5.5, 30, 0.35, 0.58),
        (12, 4.5, 36, 1.2, 0.62),
        (13, 5.5, 32, 0.33, 0.58),
        (14, 4.5, 37, 0.84, 0.73),
        (15, 4.5, 32, 0.6, 0.69),
        (15, 5.3, 30, 0.48, 0.58),
        (16, 3, 41, 1.4, 0.67),
        (18, 5, 32, 0.69, 0.47),
        (19, 4.6, 37, 0.99, 0.49),
        (20, 4.5, 34, 0.72, 0.46),
        (24, 4.5, 36, 1.19, 0.7),
        (25, 4, 44, 0.71, 0.62),
        (25, 5, 37, 0.62, 0.72),
        (26, 4.5, 37, 0.95, 0.69),
        (27, 4, 37, 0.49, 0.6),
        (27, 4.65, 32, 0.43, 0.68),
        (27, 5.4, 30, 0.42, 0.61),
        (28, 3, 41, 1.18, 0.72),
    ]:
        b.add("bass_electric", i, u, p, length, v, 0.01)
    print_bus(OUT, "bass", b.rhythm())


def bows(b):
    # Sustained common notes across moving bass, and a top line that
    # changes direction under the last upward leap in the melody.
    for i, beat, p, d, v in [
        (3, 3, 56, 6, 0.27),
        (4, 2, 53, 8, 0.25),
        (6, 0, 51, 5.6, 0.22),
        (6, 2, 58, 9, 0.21),
        (7, 0, 53, 5.7, 0.24),
        (8, 0, 51, 6, 0.29),
        (8, 3, 60, 5, 0.32),
        (10, 0, 49, 11, 0.38),
        (10, 0, 58, 11, 0.34),
        (10, 3, 65, 8, 0.27),
        (12, 0, 53, 10.8, 0.36),
        (12, 0, 56, 9, 0.33),
        (12, 4, 63, 3.6, 0.32),
        (13, 2, 61, 3, 0.29),
        (13, 4.5, 56, 1.6, 0.27),
        (14, 0, 54, 11.4, 0.36),
        (14, 0, 61, 11.2, 0.38),
        (14, 1, 70, 4.6, 0.36),
        (15, 0, 68, 2.9, 0.37),
        (15, 3, 66, 2.9, 0.45),
        (16, 0, 57, 5.3, 0.42),
        (16, 0, 63, 5.4, 0.33),
        (16, 0, 65, 4.5, 0.38),
        (17, 0, 58, 4.5, 0.29),
        (17, 0, 61, 6.3, 0.26),
        (18, 1, 53, 9.5, 0.24),
        (20, 1, 54, 5, 0.27),
        (20, 3, 61, 4.6, 0.31),
        (21, 0, 60, 3, 0.4),
        (23, 3, 61, 8.7, 0.34),
        (24, 0, 53, 10.5, 0.48),
        (24, 0, 68, 5.4, 0.47),
        (24, 0, 56, 6.3, 0.36),
        (25, 0, 65, 3, 0.41),
        (25, 3, 63, 2.4, 0.39),
        (25, 1, 56, 4.5, 0.33),
        (26, 0, 51, 5.6, 0.43),
        (26, 0, 58, 11.5, 0.45),
        (26, 0, 61, 11, 0.41),
        (26, 0, 66, 3, 0.38),
        (26, 3, 68, 3.3, 0.4),
        (27, 0, 70, 3.3, 0.44),
        (27, 3, 73, 3, 0.52),
        (27, 0, 54, 5.5, 0.43),
        (28, 0, 53, 4, 0.4),
        (28, 0, 57, 4.1, 0.42),
        (28, 0, 63, 4, 0.44),
        (28, 0, 72, 3.3, 0.39),
        (30, 0, 53, 8.9, 0.2),
        (31, 1, 56, 4.2, 0.18),
    ]:
        b.add("strings", i, beat, p, d, v, -0.115)
    y = b.play("strings")
    y = fx(band(y, 133, 8100), bell(490, -2), bell(2510, -1.7), comp(-19, 1.6, 74, 310))
    print_bus(OUT, "strings", b.sing_space(y + 1.1 * room(y, 2.67, 1.0, 5750), 1.8))


def replies(b):
    # Four notes. Last two never arrive until the space after the line.
    call = [
        (0, 73, 1.6, -0.39, 0),
        (0.98, 70, 1.14, 0.04, -3),
        (2.5, 65, 2.4, -0.18, -1),
        (4.5, 68, 1.4, -0.55, -2),
    ]
    signals = [
        (b.at(0, 0.04), call, 0.34, -16),
        (b.at(1, 0), [(0, 65, 3, -0.08, -3)], -0.48, -16),
        (b.at(13, 3.4), call[:2], 0.49, -18),
        (b.at(17, 2.8), call[:3], -0.36, -18),
        (b.at(24, 1), [(0, 73, 2.5, -1.1, 0), (3, 68, 1.5, -0.05, -1)], 0.57, -21),
        (b.at(25, 3.5), call[:2], -0.57, -17),
        (b.at(30), call, 0.34, -16),
        (b.at(31), [(0, 65, 4.8, -0.08, -2)], -0.45, -16),
    ]
    # The answering guitar is delayed by a dotted beat exactly once.
    for j, (end, following) in enumerate(b.answers(0.43)):
        if end > b.at(10) or j % 2 == 0:
            continue
        gap = (following - end) / b.unit
        signals.append((end + 0.015, [(0, 68 if j != 3 else 65, min(2.4, gap), -0.32, 0)], -0.47, -21))
    signals.append((b.at(21, 4), [(0, 68, 2.25, -0.55, -2)], 0.55, -17))
    print_bus(OUT, "signal", airwaves(b, signals))


if __name__ == "__main__":
    b = Band(SONG, N)
    for lane in (rhythm, bass, bows, replies):
        lane(b)
