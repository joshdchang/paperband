"""Shortcut • the opening transmission and the players behind the guitar."""

import numpy as np
from soundings.dsp import band, room, spread, trim
from .score import DIR, N, at, bars
from .sky_bow import play
from .sky_weather import weather


def strings():
    """Cello and viola, then two violins. Numbers in the parts are concert MIDI."""
    rng = np.random.default_rng(924063)
    direct = np.zeros((N, 2), "f")
    distant = np.zeros_like(direct)

    def line(seat, gain, end, *part, offset=0, far=False):
        # The last strength belongs to the last bow, not to its release.
        notes = [(at(offset + q), pitch, strength) for q, pitch, strength in part]
        notes.append((at(offset + end), part[-1][1], 0))
        middle = offset + (part[0][0] + end) / 2
        energy = bars[int(middle // 4)].energy
        play(
            distant if far else direct,
            seat,
            notes,
            rng,
            gain - 26,
            0.15 + 0.32 * energy if far else 0.27 + 0.76 * energy,
        )

    # The ninth slips up to G, shared by the next three chords. The low
    # B-C-B pulls away half a breath before the hand reaches the guitar.
    line(0, -5.7, 11.92, (0.9, 47, 0.61), (4.05, 48, 1.04), (8.14, 47, 0.88), far=True)
    line(1, -9.4, 12.48, (2.56, 52, 0.71), (7.68, 55, 1.04), far=True)
    line(2, -9.3, 14.42, (1.52, 66, 0.63), (4.31, 67, 1), (11.47, 69, 0.52), far=True)
    line(3, -12.1, 12.04, (6.75, 71, 1.0), far=True)

    # First verse almost entirely alone. Three players gather in the lift
    # and let go before the first line of the refrain.
    line(1, -12.4, 45.98, (39.34, 62, 0.6), (44.05, 64, 0.91), far=True)
    line(0, -4.6, 61.23, (47.52, 48, 0.68), (52, 52, 0.86), (56.19, 55, 1.16), (60, 54, 0.69))
    line(1, -6.2, 60.47, (52.23, 59, 0.83), (55.7, 62, 1.0))
    line(2, -8.8, 61.86, (56.47, 67, 1), (60.24, 66, 0.74), far=True)

    # Hold the upper D across the turn to D/F#. In the second half the cello
    # meets the chromatic descent of the violins an octave (or two) below.
    def refrain(q, level):
        section = bars[q // 4].section
        opening = section == "chorus2"
        dominant = bars[q // 4 + 7].name == "B7"
        final = section == "last"

        def phrase(seat, g, end, *part):
            line(seat, level + g, end, *part, offset=q)

        first = -0.48 if opening else 3.53
        phrase(
            0,
            -0.7,
            15.84,
            (first, 52 if opening else 50, 0.91),
            (4.32, 50, 1.14) if opening else (6.19, 52, 0.89),
            (8.02, 54, 0.82),
            (11.85, 55, 1.02),
            (13.99, 52, 0.86),
        )
        viola = (
            [(first + 0.23, 55, 0.82), (4.52, 59, 1.08)] if opening else [(first + 0.23, 59, 0.82)]
        )
        phrase(1, -2.4, 16.76, *viola, (8.06, 57, 0.92), (11.94, 59, 0.84), (15.62, 60, 0.73))
        phrase(2, -3.5, 13.28, (first + 0.07, 74, 1.08), (10.51, 69, 0.85), (12.03, 71, 0.63))
        if opening or final:
            phrase(
                3,
                -4.2,
                17.19,
                (first - 0.06, 67, 0.94),
                (8.03, 66, 0.85),
                (12.17, 67, 1.06),
                (16.01, 64, 0.74),
            )

        resolution = [] if final else [(32, 52 if dominant else 50, 0.61)]
        phrase(
            0,
            -0.46,
            31.96 if final else 33.91,
            (15.86, 48, 0.98),
            (20, 50, 0.85),
            (23.97, 52, 1.09),
            (28.13, 51, 1.01),
            *resolution,
        )
        phrase(
            1,
            -2.0,
            32.3,
            (17.03, 55, 0.7),
            (20.12, 59, 0.84),
            (23.96, 57 if dominant else 60, 1.03),
            (28, 59 if dominant else 55, 0.82),
        )
        upper = [(28.05, 71, 0.73)] if dominant else [(32, 71, 0.56)]
        phrase(
            2,
            -3.29,
            33.56,
            (14.94, 74, 0.91),
            (19.99, 71, 0.98),
            (24.28, 76 if dominant else 72, 1.04),
            *upper,
        )
        phrase(
            3,
            -3.52,
            32.82,
            (18.14 if opening or final else 21.83, 67, 0.68),
            (23.84, 64, 0.96),
            (27.93, 66 if dominant else 63, 1.07),
            (31.97, 67 if dominant else 62, 0.63),
        )

    refrain(64, -2.21)

    # A second pass with a little more daylight between gestures.
    line(1, -8.74, 115.47, (103.76, 59, 0.62), (107.98, 60, 0.86), (111.82, 59, 0.79))
    line(2, -9.11, 119.21, (110.53, 74, 0.74), (115.91, 69, 0.69), far=True)
    line(0, -5.33, 134.48, (119.56, 47, 0.91), (124.07, 48, 1), (128.03, 50, 0.95), (132.2, 54, 0.65))
    line(3, -7.23, 135.92, (125.74, 64, 0.98), (128.14, 62, 0.74), (132.02, 66, 0.79))
    line(1, -3.3, 141.73, (134.52, 57, 0.74), (136.44, 60, 1.02), (140.26, 62, 0.84))
    line(2, -4.63, 141.2, (135.62, 67, 0.92), (139.83, 69, 1.06))

    refrain(144, -1.24)

    # Same shortwave signal as the opening, this time from the other side.
    # The order of the two semitones swaps at the A7.
    line(3, -9.12, 188.58, (179.71, 66, 0.71), (184, 67, 0.82), far=True)
    line(0, -3.39, 196.1, (183.83, 48, 0.82), (188, 47, 0.89), (192, 45, 1.05))
    line(
        1,
        -4.12,
        204.31,
        (187.6, 59, 0.81),
        (191.88, 60, 0.93),
        (196.11, 61, 1.05),
        (200.12, 60, 1.02),
    )
    line(
        0,
        0.22,
        204.58,
        (195.76, 52, 0.86),
        (198.46, 55, 1.08),
        (200.16, 52, 1.07),
        (202.83, 50, 0.65),
    )
    line(
        2,
        -2.12,
        204.32,
        (191.61, 64, 0.71),
        (196.03, 67, 1.03),
        (198.45, 69, 1.15),
        (200.06, 72, 0.98),
        (203.93, 74, 0.71),
    )
    line(3, -2.94, 204.27, (198.07, 76, 0.87), (201.81, 79, 1.13))

    refrain(208, 0)
    # The held sus4 and the chromatic turn both resolve in the coda.
    line(
        0,
        -0.71,
        257.93,
        (240, 47, 0.87),
        (244.03, 48, 1.04),
        (247.9, 50, 1.16),
        (254.15, 54, 0.9),
        (256.01, 55, 0.53),
    )
    line(1, -2.9, 255.72, (241.55, 59, 0.97), (243.91, 60, 0.91), (248.16, 62, 1.11))
    line(
        2,
        -3.3,
        257.08,
        (242.04, 67, 0.84),
        (244.21, 64, 0.77),
        (248.03, 67, 1.18),
        (252.37, 66, 0.8),
        (256, 67, 0.64),
    )
    line(3, -3.4, 256.47, (241.01, 74, 0.85), (244.24, 76, 1.12), (248, 74, 1.08), (253.29, 69, 0.73))
    line(0, -8.12, 270.22, (260.04, 50, 0.69), (264.1, 48, 0.92), (268.3, 47, 0.54), far=True)
    line(2, -11.2, 271.59, (261.4, 66, 0.73), (264.21, 67, 0.97), (268.13, 64, 0.63), far=True)

    direct = band(direct, 102, 9920)
    distant = band(distant, 106, 3110)
    near = direct + 0.62 * room(direct, 2.88, 1.24, 5810)
    back = 0.79 * distant + 0.97 * spread(room(distant, 4.82, 1.77, 3880), 0.76)
    return trim(near + back, 0.03, 0.48)


def render():
    return {"weather": weather(), "strings": strings()}


if __name__ == "__main__":
    DIR.mkdir(parents=True, exist_ok=True)
    for name, audio in render().items():
        np.save(DIR / f"sky-{name}.npy", audio)
