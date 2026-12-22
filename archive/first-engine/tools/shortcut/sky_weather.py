"""A radio finding the key of the song, light on wet pavement, and passing air."""

import numpy as np
from scipy.fft import irfft, next_fast_len

from soundings.dsp import auto, band, put, rms, room, trim
from .score import at, SR, N
from .sky_bow import TAU, smooth, wander


def air(rng, n, low, high):
    x = band(rng.standard_normal(n, dtype="f"), low, high)
    return x / rms(x)


def mist(rng, t, pitch, flutter, grain):
    """A frayed harmonic, made from thin bands of independently phased noise."""
    f0 = 440 * np.exp2((pitch - 69) / 12)
    size = next_fast_len(len(t) + SR)
    freq_step = SR / size
    spectrum = np.zeros(size // 2 + 1, complex)
    for i, strength in enumerate((1, 0.39, 0.26, 0.16, 0.071, 0.062, 0.022, 0.03, 0.016), 1):
        # Alternating narrow winding tones and air around their edges.
        mid = f0 * i * (1 + (i * i - 1) * 0.000028)
        sigma = (0.51 + 0.0043 * mid) * grain
        k = np.arange(round((mid - 8 * sigma) / freq_step), round((mid + 8 * sigma) / freq_step))
        off = (k * freq_step - mid) / sigma
        spectral = 0.86 * np.exp(-0.6 * off**2) + 0.14 * np.exp(-0.042 * off**2)
        spectrum[k] = (
            strength * spectral * np.exp(1j * rng.uniform(-np.pi, np.pi, len(k))) / np.sqrt(sigma)
        )
    cloud = irfft(spectrum, size)
    x = np.interp((t + flutter) * SR + SR * 0.38, np.arange(size), cloud).astype("f")
    return x / rms(x)


def wire(bus, rng, q, end, pitch, volume, tilt, *, bend=0, spread=1, peak=0.58):
    # As the two sides of the detuned receiver drift in and out of tune,
    # their central carrier remains audible on a single speaker.
    d = at(end) - at(q)
    t = np.arange(round(d * SR), dtype=float) / SR
    pos = t / d
    attack = smooth(pos / peak)
    rel = smooth((1 - pos) / (1 - peak))
    contour = (attack * rel) ** 0.62
    u = np.arange(0, d + 0.005, 0.005)
    slip = bend * smooth((u / d - 0.31) / 0.28)
    trace = slip + 0.029 * wander(rng, u, 0.47)
    trace += 0.012 * np.sin(6.1 * u + pitch) + 0.004 * np.sin(32.5 * u)
    trace += 0.008 * wander(rng, u, 0.019)
    drift = np.interp(t, u, 0.005 * np.cumsum(np.exp2(trace / 12) - 1))
    phi = TAU * (t + drift) * (440 * np.exp2((pitch - 69) / 12))
    carrier = (np.sin(phi) + 0.24 * np.sin(2 * phi + 1.13) + 0.13 * np.sin(3.001 * phi)).astype("f")
    wobble = 1 + 0.13 * np.interp(t, u, wander(rng, u, 0.16))
    put(bus, carrier * contour * wobble, at(q), volume - 2.4, tilt * 0.64)
    for side in (-1, 1):
        halo = mist(rng, t, pitch, drift, spread)
        put(bus, halo * contour, at(q) + side * 0.047, volume - 5.3, 0.78 * side + tilt * 0.22)


def static(rng, n, pitch):
    t = np.arange(n, dtype=float) / SR
    shape = (t / t[-1]) ** 0.38 * np.sin(np.pi * t / t[-1]).clip(0) ** 1.57
    slip = -1.67 * np.exp(-t / 0.104) + 0.066 * wander(rng, t, 0.09)
    speed = 440 * np.exp2((pitch - 69 + slip) / 12)
    phase = TAU / SR * np.cumsum(speed) + 0.079 * np.sin(34 * t)
    out = np.zeros(n)
    for ratio, g in [(1, 0.9), (2.003, 0.46), (3.026, 0.18), (5.011, 0.06)]:
        smear = np.abs(wander(rng, t, 0.055))
        out += g * np.cos(phase * ratio) * smear
    high = air(rng, n, 970, 5500)
    out += high * 0.111
    return (out * shape).astype("f")


def long_wave(bus, q, pitch, gain, pan):
    rng = np.random.default_rng(457 + pitch)
    e = np.zeros((round(4.68 * SR), 2), "f")
    put(e, static(rng, round(1.72 * SR), pitch), 0, 0, pan)
    put(e, static(rng, round(1.51 * SR), pitch - 12), 0.26, -2.9, -pan)
    put(bus, 0.71 * e + 1.02 * room(e, 3.7, 1.41, 4640), at(q), gain)


def lights(bus, rng, q, gain, direction, d):
    """A single pass, highest frequencies audible only at closest approach."""
    n = round(d * SR)
    t = np.arange(n) / SR
    cross = (t - d * 0.48) * 7.8 / d
    distance = np.hypot(cross, 1)
    pan = 0.87 * direction * cross / distance
    phi = TAU * 154.8 * (t - 0.058 * d / 7.8 * distance)
    shimmer = 0.41 * np.sin(phi) + 0.18 * np.sin(2.014 * phi + 0.73)
    # Pressure arrives ahead of tread and the hiss of spray follows it.
    rumble = air(rng, n, 57, 217)
    wet = air(rng, n, 442, 2270)
    for ear in (-1, 1):
        x = 0.58 * rumble + 0.24 * air(rng, n, 104, 390) + shimmer
        x /= np.hypot(1.0, cross + 0.26) ** 1.35
        x += (0.42 * wet + 0.24 * air(rng, n, 1640, 7920)) / np.hypot(1, cross - 0.34) ** 2.54
        x *= np.sqrt(1 + ear * pan)
        put(bus, trim(x, 0.21 * d, 0.28 * d), at(q) - d * 0.48, gain - 3, ear)


def dial(bus, rng, q, level, pan):
    """Double contact, then the tiny unequal rings of a spring under felt."""
    t = np.arange(round(1.84 * SR)) / SR
    x = np.zeros_like(t)
    for f, a, k in [
        (183, 0.94, 48),
        (421, 0.52, 89),
        (988, 0.35, 112),
        (1721, 0.12, 86),
        (2707, 0.08, 151),
        (3535, 0.13, 243),
    ]:
        x += a * np.sin(TAU * f * t) * np.exp(-k * t)
    x += 0.36 * air(rng, len(t), 591, 7160) * np.exp(-181 * t)
    put(bus, trim(x, 0.001, 0.01), at(q), level, pan)
    put(bus, trim(x, 0.002, 0.01), at(q) + 0.042, level - 5.8, pan * 0.61)
    rasp = air(rng, len(t), 887, 4730)
    rasp *= np.exp(-abs(t - 0.063) * 17) * (1 + 0.74 * np.sin(169 * t))
    put(bus, trim(rasp, 0.023, 0.01), at(q), level - 19, pan)
    # Almost inaudible pitting in the contacts as the signal comes in.
    for _ in range(39):
        s = rng.random() ** 2 * 0.54
        click = air(rng, 349, 344, rng.uniform(2590, 8820))
        click *= np.exp(-np.arange(len(click)) / rng.uniform(10, 91))
        put(
            bus,
            trim(click, 0.00012, 0.002),
            at(q) + s,
            level + rng.uniform(-28, -11),
            pan + rng.uniform(-0.23, 0.23),
        )


def receiver(bus, rng, start, change, release, gain):
    """Em9 to Cmaj7 to G6. The bottom falls a step as the top rises a semitone."""
    s, c, r = start, change, release
    wire(bus, rng, s - 1.17, c + 1.46, 40, gain - 22.3, -0.05, spread=0.67, peak=0.48)
    wire(bus, rng, s - 0.84, r - 1.6, 59, gain - 30.6, 0.55, spread=1.43, peak=0.39)
    wire(bus, rng, s - 0.52, c + 0.37, 62, gain - 34.4, -0.57, spread=1.91)
    wire(bus, rng, c - 2.76, r - 0.55, 64, gain - 31.3, -0.36, spread=1.13, peak=0.54)
    wire(bus, rng, c - 1.34, c + 4.68, 48, gain - 24.9, -0.13, spread=0.84)
    wire(bus, rng, c + 1.6, r + 0.65, 43, gain - 24.4, 0.09, spread=0.63, peak=0.55)
    wire(bus, rng, c + 0.56, r + 2.74, 52, gain - 29.4, 0.26, bend=-2, spread=1.22, peak=0.53)


def weather():
    rng = np.random.default_rng(9613)
    field = np.zeros((N, 2), "f")
    signal = np.zeros_like(field)
    # A low, wide cabin sound. Leave most of it behind once the hand comes in.
    for f1, f2, gain, speed in [
        (45, 194, -45, 0.95),
        (264, 1210, -48, 0.48),
        (1790, 9990, -56, 0.24),
    ]:
        shared = air(rng, N, f1, f2)
        for ch in (0, 1):
            x = 0.52 * shared + 0.81 * air(rng, N, f1, f2)
            t = np.arange(0, N / SR + speed, speed)
            auto(x, list(zip(t, gain + rng.normal(0, 1.83, len(t)))))
            field[:, ch] += x
    auto(
        field,
        [
            (at(q), g)
            for q, g in [
                (0, 1),
                (3, 0),
                (9, -3),
                (14, 1),
                (16, -11),
                (27, -16),
                (34, -13),
                (44, -8),
                (61, -14),
                (77, -22),
                (94, -10),
                (99, -5),
                (107, -16),
                (121, -7),
                (134, -13),
                (146, -21),
                (173, -15),
                (176, -3),
                (181, -2),
                (189, -8),
                (199, -19),
                (204, -5),
                (210, -16),
                (218, -24),
                (251, -21),
                (256, -10),
                (263, -5),
                (269, -1),
                (273, -12),
                (276, -44),
            ]
        ],
    )
    dial(field, rng, -0.282, -24.2, -0.49)
    dial(field, rng, 175.52, -34, 0.34)
    dial(field, rng, 271.31, -37.1, 0.48)
    receiver(signal, rng, 0, 4, 12, 0)
    receiver(signal, rng, 179.65, 184, 191.8, -7.16)

    # Brief snatches of the high carrier. These sit just outside the slide.
    long_wave(field, -0.72, 76, -35.3, -0.74)
    long_wave(field, 4.56, 79, -38.7, 0.69)
    long_wave(field, 11.84, 74, -38.1, -0.53)
    long_wave(field, 96.28, 79, -40.55, -0.69)
    long_wave(field, 175.94, 76, -40.7, 0.66)
    long_wave(field, 183.81, 79, -44.5, -0.69)
    long_wave(field, 207.86, 76, -44.1, -0.68)
    long_wave(field, 269.45, 76, -40.7, 0.74)

    # Fragmentary recollections. Avoid the exposed pickup into "shortcut".
    for q, end, note, level, pan, bend in [
        (10.94, 15.52, 57, -31.5, -0.35, 0),
        (11.73, 15.31, 74, -39.1, 0.72, 0),
        (13.39, 15.49, 62, -33.8, -0.47, 0),
        (25.91, 32, 64, -45, -0.51, 0),
        (40.04, 46.73, 59, -40.2, 0.41, 0),
        (52, 59.79, 67, -40, -0.66, 0),
        (63.93, 68.53, 55, -37.4, 0.47, 0),
        (94.17, 99.92, 55, -33.5, -0.35, 0),
        (96.24, 103.51, 59, -35.3, 0.52, -2),
        (102.61, 107.66, 52, -39.2, -0.19, 0),
        (119.29, 125.12, 62, -42, -0.47, 2),
        (134.81, 140.04, 64, -38.61, 0.39, 0),
        (141.84, 144.55, 69, -42.77, -0.53, -2),
        (171.84, 178.66, 59, -35.4, -0.62, 0),
        (203.89, 210.96, 55, -37.04, 0.64, 0),
        (208.52, 211.99, 64, -37.69, -0.31, -2),
        (235.31, 240.37, 67, -37.13, 0.48, 0),
        (253.66, 259.02, 62, -36.13, -0.7, 0),
        (258.82, 265.08, 57, -39.14, 0.22, 0),
        (262.98, 269.58, 48, -30.8, -0.07, 0),
        (263.53, 272.12, 59, -35.22, -0.61, 0),
        (266.95, 273.05, 43, -29.83, 0.09, 0),
        (267.38, 273.77, 64, -31.73, 0.35, 0),
    ]:
        wire(signal, rng, q, end, note, level, pan, bend=bend, spread=1.46)

    for q, gain, side, duration in [
        (0.63, -33.4, 1, 4.8),
        (7.11, -36.3, -1, 5.9),
        (15.09, -32.8, 1, 2.92),
        (31.67, -42, -1, 3.4),
        (60.39, -37, 1, 4.1),
        (67.86, -39.2, -1, 2.8),
        (95.78, -36.4, 1, 3.2),
        (114.92, -41, -1, 5.2),
        (144, -37.7, 1, 3.2),
        (176.77, -36.3, -1, 5.74),
        (204.24, -36, 1, 4.5),
        (211.91, -35.4, -1, 3.4),
        (255.71, -36.5, 1, 4.57),
        (269.53, -39.52, -1, 6.21),
    ]:
        lights(field, rng, q, gain, side, duration)

    # A long soft diffusion above a shorter, more focused fundamental.
    wet = room(band(signal, 116, 4900), 5.74, 1.83, 3380)
    tone = 0.74 * signal + 0.61 * wet
    auto(
        tone,
        [
            (at(q), g)
            for q, g in [
                (0, 0),
                (3.15, -1.4),
                (7.89, 0.6),
                (10, -1.3),
                (12.9, -2),
                (14.57, 1.02),
                (15.24, 3.3),
                (15.42, -5),
                (16.23, -10.5),
                (20, 0),
            ]
        ],
    )
    x = band(tone + field + 0.31 * room(field, 1.89, 1.14, 4970), 42, 13000)
    return trim(x, 0.086, 1.44)
