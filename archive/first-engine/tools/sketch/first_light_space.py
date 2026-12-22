"""Build the air and rhythmic sounds of First Light out of the song itself."""

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from soundings import ROOT, SR
from soundings.dsp import auto, band, db, put, room, trim, spread
from tools.tide.model import bell, fx, shelf
from .first_light import DEST, SIZE, START, U
from .static import OUT, at


def tape(start, beat=0):
    return START + at(start, beat)


def blank():
    return np.zeros((SIZE, 2), "f")


def stem(name):
    if name[0].isupper():
        f = OUT / "print/Tracks" / (name + ".wav")
    else:
        f = DEST / (name + ".wav")
    y, s = sf.read(f, dtype="float32", always_2d=True)
    assert s == SR
    if len(y) == SIZE or name == "close":
        return y
    x = blank()
    put(x, y, START)
    return x


def gain(x, points):
    return auto(x, [(tape(t), v) for t, v in points])


def slice_at(x, bar, units, lead=0.0):
    a = round((tape(bar) - lead) * SR)
    return x[a : a + round(units * U * SR)]


def target(x, level, win=0.18):
    # Peak block RMS keeps diffuse material and short attacks comparable.
    m = min(len(x), round(SR * win))
    peak = np.max((x[: len(x) // m * m].reshape(-1, m * 2) ** 2).mean(1)) ** 0.5
    if peak < 1e-7:
        raise ValueError("empty part")
    return x * (db(level) / peak)


def unsteady(x, seed, depth=1):
    # Band-limited wow shared by both tracks. Slow excursions change both
    # arrival time and pitch, with much shorter flutter on the upper mids.
    t = np.arange(len(x)) / SR
    r = np.random.default_rng(seed)
    d = 0.0014 * np.sin(3.1 * t + seed) + 0.00013 * np.sin(2 * np.pi * 4.1 * t + 0.47 * np.cos(6 * t))
    for size, amp in [(0.38, 0.00096), (0.059, 0.00014), (0.022, 0.000025)]:
        knots = np.arange(0, t[-1] + 0.2, size)
        d += amp * np.interp(t, knots, r.normal(size=len(knots)))
    play = t + depth * d
    return np.stack([np.interp(play, t, y, left=0, right=0) for y in x.T], 1).astype("f")


def field(name):
    y, s = sf.read(ROOT / "assets/wharf" / (name + ".flac"), dtype="float32")
    assert s == SR
    return y


def weather():
    # One real piece of wind, treated as the sound of the receiver fading.
    # The same little piece of wood becomes the band's brushed backbeat.
    air = blank()
    wind = field("wind")
    wood = field("halyard")
    rng = np.random.default_rng(7281)
    slowed = band(resample_poly(wind, 5, 3, axis=0), 260, 2400)
    for b, cut, vol, side in [
        (-3.13, 0.21, -34, -0.32),
        (3.78, 1.52, -47, 0.3),
        (6.82, 0.06, -42, -0.37),
        (15.74, 2.74, -40, 0.41),
        (19.99, 2.1, -41, -0.24),
        (27.31, 0.14, -35, 0.26),
    ]:
        clip = slowed[round(SR * cut) : round(SR * (cut + 7.1))]
        put(air, target(trim(clip, 0.52, 1.43), vol), tape(b), 0, side)
    put(air, target(trim(band(wood, 620, 5100), 0.08, 2.42), -39), 0.04, 0, 0.09)
    grain = band(rng.normal(size=(SIZE, 2)), 1800, 7500)
    moving = np.interp(np.arange(SIZE) / SR, np.arange(800) / 10, rng.uniform(0.24, 1.0, 800))
    grain *= moving[:, None]
    gain(
        grain,
        [
            (-3, -2),
            (-1.85, 1),
            (-1.68, -4),
            (-0.61, 3),
            (-0.17, 5),
            (-0.057, -20),
            (6, -25),
            (8.3, -13),
            (9.74, 2),
            (9.93, -30),
            (15.53, -26),
            (16, -7),
            (16.31, -21),
            (17.8, -9),
            (18.3, -18),
            (20, -21),
            (21.7, -8),
            (21.89, -22),
            (23, -26),
            (23.85, -9),
            (24, -25),
            (27.63, -21),
            (28, -1),
            (28.2, -6),
            (28.92, 7),
            (29, -40),
            (29.92, -25),
            (30.35, -9),
            (31.55, -13),
            (32, -37),
        ],
    )
    y = air + 0.0045 * grain
    return gain(
        trim(y, 0.13, 2.0),
        [
            (-0.17, 0),
            (-0.03, -18),
            (3, -15),
            (7, 0),
            (10, 0),
            (10.18, -15),
            (15, -9),
            (17, -1),
            (19, -6),
            (21, -3),
            (22, -12),
            (27, -8),
            (28, 1),
            (28.97, -2),
            (29.01, -33),
            (29.69, -30),
            (30, 0.2),
            (31.44, 1),
            (32.8, -29),
        ],
    )


def wheel():
    snap = field("snap")
    knocks = field("halyard")
    rub = blank()
    rng = np.random.default_rng(427)
    sounds = []
    for f, t in [(snap, 0.3), (snap, 2.16), (snap, 2.78), (snap, 3.38), (snap, 4.61), (knocks, 3.75)]:
        sample = f[round((t - 0.073) * SR) : round((t + 0.181) * SR)]
        sounds.append(trim(band(sample, 180, 9800), 0.026, 0.092))
    for bar in range(-2, 31):
        if bar in [9, 16, 21, 22, 28, 29, 30]:
            continue
        v = -35 if bar < 0 else -39 if bar < 2 else -34 if bar in (2, 3, 4, 5, 17, 18, 19) else -30
        if 10 <= bar <= 15 or 23 <= bar <= 27:
            v = -24
        # Stops on beat four. A reversed piece of it draws the ear to beat one.
        s = sounds[(bar + 2) % 5]
        a = tape(bar, 3) + rng.normal(0.017, 0.005)
        put(rub, target(s, v, 0.05), a - 0.065, 0, 0.28)
        if bar % 2 or v > -32:
            put(rub, target(sounds[(bar + 1) % 5][::-1], v - 7, 0.05), tape(bar, 5.05) - 0.18, 0, -0.57)
        if v > -32:
            put(rub, target(sounds[-1], v - 6, 0.08), tape(bar) - 0.071, 0, -0.17)
    return rub + 0.83 * room(rub, 0.96, 0.83, 5500)


def pull():
    g = stem("Acoustic") + 0.33 * stem("high")
    bows = stem("Strings") + 0.62 * stem("arc")
    travel = blank()

    # Take a chord from just AFTER a downbeat. Its reflections and the
    # top strings run into that downbeat backwards. All land before the pick.
    def anticipate(arrives, source, length, level, pan, octave=0):
        chord = slice_at(g, source, 6, 0.078) + slice_at(bows, source, 6, 0.078) * 0.84
        y = trim(chord, 0.09, 1.0)
        if octave:
            y = resample_poly(y, 1, 2, axis=0)
        pad = np.pad(y, ((0, round(5 * SR)), (0, 0)))
        space = room(band(pad, 250, 7400), 4.11, 1.16, 5700)
        smear = band(0.25 * pad + space, 325, 6800)
        sample = trim(smear[: round(length * U * SR)][::-1], length * U * 0.42, 0.075)
        put(travel, target(sample, level), tape(arrives) - len(sample) / SR - 0.015, 0, pan)

    for row in [
        (0, 0, 11, -21, -0.1),
        (-0.51, 10, 3.8, -29, -0.62, 1),
        (-0.265, 11, 2.3, -26, 0.65, 1),
        (5.92, 6, 3.4, -33, 0.45),
        (9.49, 10, 3.1, -32, -0.56, 1),
        (9.745, 10, 2.6, -28, 0.52, 1),
        (9.967, 10, 7.5, -23, 0.01),
        (13.96, 14, 3.0, -28, 0.46),
        (15.97, 16, 2.05, -27, -0.44),
        (17.98, 18, 4.4, -32, 0.34),
        (21.96, 22, 5, -29, 0.26),
        (23.49, 24, 3.05, -30, -0.63, 1),
        (23.725, 24, 2.5, -27, 0.62, 1),
        (23.985, 24, 9.1, -20, 0.07),
        (25.96, 26, 2.8, -31, 0.52, 1),
        (27.92, 28, 4.2, -26, 0.34),
        (29.98, 30, 3.25, -32, -0.41),
    ]:
        anticipate(*row)
    return unsteady(travel, 91, 0.43)


def broadcast():
    # The radio is already playing the refrain. Let two lines get through
    # before the real guitar enters. In the coda the same sound is close.
    music = stem("Acoustic") + 0.85 * stem("Strings") + 0.22 * stem("high") + 0.24 * stem("Bass")
    event = trim(slice_at(music, 10, 18, 0.065), 0.31, 0.64)
    high = resample_poly(event, 1, 2, axis=0)
    signal = blank()
    put(signal, event, tape(-3), -1, -0.35)
    put(signal, high, tape(-1.53), -5, 0.36)
    put(signal, trim(slice_at(music, 10, 6), 0.25, 0.55), tape(22), -12, -0.44)
    put(signal, trim(slice_at(music, 10, 5.65), 0.11, 0.52), tape(30), -10, -0.36)
    # A little narrow-band saturation and an interrupted antenna.
    mono = signal.mean(1)
    small = band(np.tanh(band(mono, 430, 3400) * 10), 425, 2750)
    tone = blank()
    put(tone, small, 0, 0, -0.24)
    put(tone, small, 0.014, -9, 0.58)
    tone = unsteady(tone, 27, 1.71)
    gain(
        tone,
        [
            (-3, 0),
            (-2.1, 2),
            (-2, -1),
            (-1.8, 1),
            (-1.57, 1),
            (-1.5, -16),
            (-1.42, -1),
            (-0.45, 1),
            (-0.27, -1),
            (-0.21, -9),
            (-0.19, -1),
            (-0.066, -3),
            (-0.04, -36),
            (19, -47),
            (21.95, 1),
            (24, 1),
            (31, 0),
        ],
    )
    tone = target(tone, -30)
    return tone + 1.8 * room(tone, 3.12, 0.72, 3850)


def velvet():
    # The steel guitar's treble harmonics persist as a moving stereo chord.
    # Let opposite sides breathe out of time with one another. The chord
    # changes remain synchronous with the close hand.
    high = stem("high")
    g = stem("Acoustic")
    x = band(g + 0.48 * high, 300, 6300)
    blur = room(x, 3.68, 1.13, 4700)
    back = room(x[::-1], 3.55, 0.94, 4500)[::-1].copy()
    dry = band(blur + 0.47 * back, 320, 5500)
    w = blank()
    put(w, unsteady(dry, 1, 1.05), 0.066, -0.4, -0.63)
    put(w, unsteady(dry[:, ::-1], 4, 1.2), 0.119, -0.5, 0.72)
    tone = fx(band(w, 280, 6200), bell(620, -3), shelf(1650, 2.2))
    y = spread(tone, 1.22)
    gain(
        y,
        [
            (-1, 1),
            (-0.04, 3),
            (0.1, -6),
            (2, -2),
            (6, 0),
            (9.85, 0),
            (10, 0),
            (13.72, -1),
            (14, 1),
            (16, -2),
            (17, -1),
            (20, -2),
            (21.8, 1),
            (22, -7),
            (23, -2),
            (23.98, 2),
            (27, 2),
            (28, -1),
            (28.93, -6),
            (29, -16),
            (30, -5),
            (31, -2),
        ],
    )
    return target(y, -26)


if __name__ == "__main__":
    for fn in [weather, wheel, pull, broadcast, velvet]:
        y = fn()
        assert np.isfinite(y).all()
        sf.write(DEST / (fn.__name__ + ".wav"), y, SR, subtype="FLOAT")
        print(fn.__name__, float(abs(y).max()), flush=True)
