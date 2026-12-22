"""Blend the room and the passing car radio for Stay Till the Static."""

import subprocess
import sys
from pathlib import Path
import numpy as np
import pyloudnorm
import soundfile as sf
from soundings.dsp import SR, auto, band, db, limit, put, room, spread, trim
from tools.tide.model import fx, comp, shelf, bell, filtered_noise
from .static import OUT, N, at
from .arrange import print_bus


def load(name):
    x, s = sf.read(OUT / (name + ".wav"), dtype="float32")
    assert x.shape == (N, 2) and s == SR
    return x


def ride(x, points):
    return auto(x, [(at(t), g) for t, g in points])


def receiver(signal, acoustic):
    # First a very narrow return in one speaker. The exact same phrase
    # is heard in the clear over the last chord. No actual radio audio.
    rng = np.random.default_rng(8121)
    n = len(signal)
    grain = filtered_noise(rng, n, 720, 8000)
    edges = filtered_noise(rng, n, 145, 1800)
    flutter = np.interp(
        np.arange(n) / SR,
        np.arange(0, n / SR + 0.08, 0.08),
        rng.uniform(0.36, 1.15, int(np.ceil(n / SR / 0.08)) + 1),
    )
    noise = (0.75 * grain + 0.46 * edges) * flutter
    source = (signal + 0.16 * acoustic).mean(1)
    narrow = band(np.tanh(6 * source), 510, 2950, 3)
    whirr = band(noise, 430, 4800)
    body = np.zeros_like(signal)
    put(body, narrow, 0, -20, -0.38)
    ride(
        body,
        [
            (0, -2),
            (0.24, -3),
            (0.39, -8),
            (0.6, -4),
            (1.24, -10),
            (2, -60),
            (12, -60),
            (13.5, -16),
            (14, -60),
            (17.4, -25),
            (18, -18),
            (18.5, -60),
            (29.8, -60),
            (30, -8),
            (30.8, -12),
            (31, -60),
        ],
    )
    air = np.zeros_like(signal)
    put(air, whirr, 0, -34, -0.21)
    put(air, band(grain, 1400, 5300), 0.004, -39, 0.48)
    ride(
        air,
        [
            (0, 1),
            (0.18, -8),
            (0.31, -3),
            (0.54, -13),
            (1.1, -16),
            (2, -27),
            (8, -35),
            (9.5, -20),
            (9.77, -5),
            (9.84, -32),
            (10, -60),
            (15.6, -60),
            (16, -8),
            (16.22, -34),
            (17.55, -20),
            (18.25, -24),
            (21, -40),
            (21.73, -18),
            (21.87, -40),
            (24, -60),
            (27.4, -48),
            (28, -7),
            (28.32, -12),
            (28.8, -3),
            (28.97, -72),
            (29.96, -72),
            (30, -13),
            (31, -22),
            (32.5, -42),
        ],
    )
    return trim(0.88 * body + air, 0.24, 1.2)


def stems():
    lead = load("lead")
    g = load("acoustic")
    d = load("double")
    signal = load("signal")
    radio = receiver(signal, g)
    g = fx(band(g, 87, 14300), bell(250, -1.5), bell(710, -1.7), shelf(2750, 2.5), comp(-24, 3.0, 14, 134))
    d = fx(band(d, 148, 13200), shelf(2400, 1.8), comp(-24, 3.0, 14, 144))
    ride(
        g,
        [
            (0, 3),
            (2, 3),
            (5, 2),
            (8, 1.5),
            (9, 2),
            (9.56, 0),
            (9.82, -28),
            (9.98, -25),
            (10, 1),
            (13.8, 1),
            (14, -1.2),
            (15.8, -1),
            (16, 0.5),
            (17, 3),
            (19, 2),
            (21, 0),
            (21.7, -4),
            (21.9, -27),
            (22, 1),
            (23.75, 1),
            (24, -1.2),
            (26, -1.5),
            (28, -0.5),
            (29, 3),
            (31, 4),
        ],
    )
    guitars = np.zeros_like(g)
    put(guitars, g, 0, 0, -0.36)
    put(guitars, d, 0.009, -4.8, 0.73)
    guitars += 0.83 * room(band(guitars, 201, 8100), 1.65, 0.76, 5740)
    lead = fx(
        band(lead, 150, 8600),
        bell(363, -1.2),
        bell(920, -2.1),
        bell(1950, -2.4),
        shelf(4550, -1.6),
        comp(-21, 2.1, 23, 124),
    )
    ride(
        lead,
        [
            (0, -1),
            (6, -0.2),
            (8, -0.1),
            (9.7, 0.6),
            (10, 0.9),
            (12.5, 0.9),
            (14, 0.4),
            (16, 0.1),
            (17, -0.4),
            (17.84, -2.5),
            (19, -2.5),
            (20, -3.4),
            (21.3, -2.5),
            (22, -1.4),
            (23.69, -0.8),
            (24, 0.6),
            (26, 0.7),
            (28, 1),
            (28.96, 0.9),
            (29, 1.9),
            (30, 1.4),
        ],
    )
    # One repeat catches the end of the sustained lines rather than every word.
    ret = lead.copy()
    ride(
        ret,
        [
            (0, -62),
            (5, -60),
            (5.15, -12),
            (5.7, -13),
            (5.9, -60),
            (9, -20),
            (9.45, -18),
            (9.75, -60),
            (13, -60),
            (13.44, -19),
            (13.8, -55),
            (16, -60),
            (17, -12),
            (17.8, -15),
            (18, -58),
            (20, -58),
            (21.1, -14),
            (21.4, -12),
            (21.75, -60),
            (27, -58),
            (29, -16),
            (29.96, -15),
        ],
    )
    put(lead, band(ret[:, ::-1], 295, 3200), 0.535, 0, 0.52)
    lead += 0.37 * room(band(lead, 248, 5900), 2.24, 0.8, 5140)
    # Keep the little notes distinct when everyone joins. Let the
    # single unaccompanied "gone" pull away from the microphone.
    ride(
        lead,
        [
            (0, -0.6),
            (8, -0.6),
            (9.6, -0.2),
            (10, 2.6),
            (13, 2.5),
            (14, 2),
            (16, 1.6),
            (17, 0.3),
            (18, -0.4),
            (21, -0.2),
            (22, 0),
            (23.65, 0),
            (24, 2.7),
            (28.65, 2.45),
            (28.96, 1.45),
            (29.35, -0.5),
            (30, -2),
        ],
    )
    signal = fx(band(signal, 325, 6900), bell(1050, -2.4), shelf(2900, -3.5))
    ride(
        signal,
        [
            (0, -10),
            (0.58, -8),
            (1.5, -6),
            (3, -6),
            (9, -5),
            (10, -7),
            (13, -4),
            (17.4, -6),
            (20.8, -8),
            (21.6, -5),
            (23, -8),
            (29.8, -9),
            (30, -6),
            (31, -5),
            (32.1, -5),
        ],
    )
    strings = spread(load("strings"), 1.35)
    strings = fx(band(strings, 151, 7400), bell(845, -2.1), shelf(3550, -1.4))
    strings += 0.65 * room(strings, 2.6, 1.15, 5880)
    # Reverse reflections from the actual string entrance, arrested just
    # before the word "stay", then a longer runway toward the second band.
    reverse = room(band(strings[::-1], 370, 6400), 2.8, 1.0, 6300)[::-1].copy()
    ride(reverse, [(0, -72), (8, -72), (9, 0), (9.73, 12), (9.84, -72), (22, -72), (23, 3), (23.88, 10), (24, -70)])
    ride(
        strings,
        [
            (0, -4),
            (8, -3),
            (10, -3.1),
            (13, -2.5),
            (14, -3),
            (16, -2.7),
            (17, -5.2),
            (20, -3.5),
            (21, -1),
            (21.65, -6),
            (22, -24),
            (23, -6),
            (24, -4),
            (25.7, -3.6),
            (27, -2.25),
            (28, -3.6),
            (28.72, -6),
            (28.94, -32),
            (29.95, -30),
            (30, -5),
        ],
    )
    strings += reverse * 0.88
    bass = load("bass") * db(4.7)
    bass += 0.08 * band(np.tanh(bass * 6), 138, 620)
    ride(
        bass,
        [
            (0, -1.4),
            (9, -0.3),
            (10, 0),
            (14, 1),
            (17, 0),
            (17.9, -1.5),
            (21, -2),
            (23, 0),
            (25, 0),
            (28, 1),
            (29, -3),
            (31, -1),
        ],
    )
    kick = load("kick") * db(0.4)
    snare = fx(load("back"), shelf(4100, -1.7), comp(-20, 2.5, 4, 95))
    ride(
        snare,
        [
            (0, -6.3),
            (8, -5.6),
            (10, -3.5),
            (14, -2.7),
            (16, -2.6),
            (18, -6.5),
            (21, -6.5),
            (23.3, -4.8),
            (24, -2.7),
            (28, -2.5),
        ],
    )
    high = fx(load("time"), shelf(3200, -2.4))
    ride(high, [(0, -10), (13.65, -10), (14, -7.5), (16, -8.7), (23.8, -9), (24, -8.3), (27, -7.6), (28, -10)])
    beat = kick + snare + high
    return dict(Guide=lead, Acoustic=guitars, Signal=signal, Receiver=radio, Bass=bass, Kit=beat, Strings=strings)


def master(x, goal=-15):
    x = fx(band(x, 29, 18400), bell(340, -0.7), shelf(7600, 0.8), comp(-16, 1.54, 27, 172))
    x = trim(x, 0.134, 1.9)
    meter = pyloudnorm.Meter(SR)
    x *= db(goal - meter.integrated_loudness(x))
    x = limit(1.27 * np.tanh(x / 1.27), -1.6, 0.006, 0.092)
    print(
        "LUFS",
        round(meter.integrated_loudness(x), 2),
        "peak",
        round(20 * np.log10(np.max(np.abs(x))), 2),
        flush=True,
    )
    return x


def export(path, x, title):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    assert np.isfinite(x).all()
    sf.write(path.with_suffix(".wav"), x, SR, subtype="PCM_24")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(path.with_suffix(".wav")),
            "-metadata",
            "title=" + title,
            "-metadata",
            "artist=Soundings",
            "-b:a",
            "256k",
            str(path.with_suffix(".mp3")),
        ],
        timeout=75,
        check=True,
    )


if __name__ == "__main__":
    tracks = stems()
    instrumental = sum(x for k, x in tracks.items() if k != "Guide")
    dest = OUT / "print"
    export(dest / "mix", master(instrumental + tracks["Guide"]), "Stay Till the Static")
    if "stems" in sys.argv:
        folder = dest / "Tracks"
        folder.mkdir(exist_ok=True)
        for name, x in tracks.items():
            print_bus(folder, name, x)
        export(dest / "band", master(instrumental), "Stay Till the Static · Instrumental")
