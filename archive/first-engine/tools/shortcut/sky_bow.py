"""Bowed quartet for Shortcut. Each phrase is one continuously vibrating string."""

from functools import lru_cache

import numpy as np
from scipy import signal

from soundings import SR
from soundings.dsp import band, db, put, rms

TAU = 2 * np.pi
# Air mode, broad plate resonances, bridge hill, vibrato speed, seating.
SEATS = (
    (99, (177, 218, 275, 367, 456, 602), 1840, 4.68, 0.38),
    (218, (344, 397, 456, 586, 699, 862), 2370, 5.04, -0.26),
    (272, (408, 466, 544, 653, 816, 988), 2690, 5.56, -0.67),
    (284, (436, 485, 527, 681, 773, 952), 2820, 5.35, 0.68),
)


def smooth(a):
    z = np.clip(a, 0, 1)
    return z * z * (3 - 2 * z)


def wander(rng, t, dt):
    x = np.arange(0, t[-1] + dt, dt)
    return np.interp(t, x, rng.standard_normal(len(x)))


@lru_cache(None)
def body(seat):
    """Impulse at the bridge. Fixed modes make the colour change under vibrato."""
    air, plates, hill, _, _ = SEATS[seat]
    rng = np.random.default_rng(6785 + seat)
    resonances = [(air, 11, 1.54)]
    for f, gain in zip(plates, (1.72, 1.82, 1.23, 1.04, 1.09, 0.73)):
        resonances.append((f, rng.uniform(12, 20), gain))
    for f in np.geomspace(plates[3], 9310, 84):
        f *= rng.uniform(0.976, 1.027)
        bulge = np.exp(-(((f - hill) / (0.28 * hill)) ** 2))
        g = (0.83 + 1.09 * bulge) / (1 + (f / 5800) ** 2)
        resonances.append((f, rng.uniform(21, 52), g * rng.uniform(0.44, 1.65)))

    tap = np.zeros(round(SR * 0.245))
    tap[0] = 1
    ir = tap * 0.27
    for i, (f, q, g) in enumerate(resonances):
        b, a = signal.iirpeak(f, q, fs=SR)
        onset = 0 if i < 4 else rng.integers(2, 24)
        sign = 1 if i < 3 else rng.choice([-1, 1])
        ir[onset:] += sign * g * signal.lfilter(b, a, tap[: len(tap) - onset])
    return band(ir, 0.71 * air, 9620)


def bow(seat, notes, rng, touch):
    """(time in seconds, MIDI, strength) knots, with a last knot for the release."""
    air, _, _, vibrato, _ = SEATS[seat]
    times, pitches, strength = np.asarray(notes, dtype=float).T
    d = times[-1] - times[0]
    times -= times[0]
    n = round(d * SR)
    # Use a millisecond grid for the hand, sample rate for slip and bow hair.
    u = np.arange(0, d + 0.002, 0.001)
    samples = np.arange(n, dtype=float) / SR

    def audio(control):
        return np.interp(samples, u, control).astype("f")

    pitch = np.full_like(u, pitches[0])
    contact = np.ones_like(u)
    scrape = np.zeros_like(u)
    vibr = smooth((u - rng.uniform(0.07, 0.26)) / 0.39)
    changes = []
    # Finger changes keep the phase of the sounding string. Occasional shifts
    # on a single string travel further before settling on the new note.
    for at, step in zip(times[1:-1], np.diff(pitches)):
        shift = abs(step) in (2, 3, 4, 5) and rng.random() < 0.29
        dt = rng.uniform(0.083, 0.157) if shift else rng.uniform(0.014, 0.048)
        glide = u - (at + rng.uniform(-0.026, 0.023))
        pitch += step * smooth(0.52 + glide / dt)
        pitch -= (
            np.sign(step) * rng.uniform(0.038, 0.17) * np.exp(-(((glide - dt * 0.41) / 0.062) ** 2))
        )
        contact *= 1 - (0.23 if shift else 0.36) * np.exp(-((glide / (dt + 0.022)) ** 2))
        vibr *= 1 - 0.84 * np.exp(-(((glide - 0.068) / 0.145) ** 2))
        scrape += 0.54 * np.exp(-((glide / 0.08) ** 2))
        changes.append(at)

    # The bow runs out of hair even on common tones. Stagger its turns,
    # favoring a nearby left hand change when the two coincide.
    start = 0
    while d - start > 3.6:
        turn = start + rng.uniform(2.36, 3.34)
        close = [a for a in changes if abs(a - turn) < 0.49]
        if close:
            turn = close[0] + rng.uniform(-0.086, 0.067)
        here = u - turn
        contact *= 1 - rng.uniform(0.25, 0.57) * np.exp(-((here / rng.uniform(0.043, 0.1)) ** 2))
        scrape += 1.24 * np.exp(-(((here - 0.032) / 0.043) ** 2))
        pitch -= 0.061 * np.exp(-((here / 0.054) ** 2))
        start = turn

    attack = min(0.27 * d, rng.uniform(0.28, 0.51) / (0.61 + 0.68 * touch))
    release = min(0.32 * d, rng.uniform(0.38, 0.78))
    edge = smooth(u / attack) * smooth((d - u) / release)
    swell = 0.64 + 0.39 * np.sin(np.pi * np.minimum(1, u / d))
    accents = np.interp(u, times[:-1] + 0.43 * np.diff(times), strength[:-1])
    speed = swell * accents * np.clip(1 + 0.122 * wander(rng, u, 0.24), 0.73, 1.29)
    force = np.clip(touch * speed * (0.42 + edge * 0.67) + 0.056 * wander(rng, u, 0.096), 0.01, 1.36)
    rate = vibrato + rng.uniform(-0.24, 0.25) + 0.26 * wander(rng, u, 0.18)
    depth = vibr * np.clip(0.077 + 0.115 * force + 0.034 * wander(rng, u, 0.29), 0.026, 0.242)
    pitch += depth * np.sin(TAU * 0.001 * np.cumsum(rate) + rng.uniform(-np.pi, np.pi))
    pitch += rng.normal(0, 0.031) + 0.036 * wander(rng, u, 0.192)
    pitch += 0.02 * wander(rng, u, 0.009) + 0.014 * rng.standard_normal(len(u))
    pitch -= rng.uniform(0.09, 0.39) * np.exp(-u / 0.091) + 0.052 * (1 - edge)
    f = 440 * np.exp2((pitch - 69) / 12)

    # Rounded Helmholtz corner: sum r^k sin(k*phi)/k analytically. A softened
    # return from the bow moves as the contact point creeps toward the bridge.
    phase = (TAU / SR * np.cumsum(audio(f), dtype=float) % TAU).astype("f")
    # The corner misses the hair by a slightly different amount each cycle.
    hair = rng.standard_normal(n, dtype="f")
    jitter = band(hair, 28, 185)
    phase += jitter * audio(0.282 + 0.155 * scrape)
    radius = audio(np.exp(-f / (1160 + 3160 * force)))
    point = audio(0.17 - 0.112 * force + 0.022 * wander(rng, u, 0.451))

    def corner(phi, r):
        return np.arctan2(r * np.sin(phi), 1 - r * np.cos(phi))

    string = corner(phase, radius)
    string -= 0.48 * corner(phase - (2 * TAU) * point, radius**1.56)
    # Irregular rosin, with a little extra resistance at the frog and onsets.
    hair = band(hair, air * 1.64, 9370)
    scrape += 2.42 * np.exp(-(((u - 0.115) / 0.106) ** 2))
    rough = audio((0.14 + 0.204 * scrape) * (1.0 + 0.25 * wander(rng, u, 0.022)))
    string += hair * rough * (0.94 + 0.31 * np.sin(phase))
    string *= audio(contact * speed * edge)
    radiated = signal.oaconvolve(string, body(seat))
    # Compensate a little for register too. Play more lightly on notes
    # that line up exactly with a body mode, keeping the written dynamics.
    target = speed * edge
    radiated *= rms(target) / max(rms(radiated), 1e-6)
    envelope = np.ones_like(u)
    for a, b in zip(times, times[1:]):
        ref = rms(target[(u >= a) & (u < b)])
        actual = rms(radiated[round(SR * a) : round(SR * b)])
        scale = np.clip((ref / max(actual, 1e-6)) ** 0.64, 0.61, 1.77)
        envelope += (scale - 1) * (smooth((u - a) / 0.17 + 0.5) - smooth((u - b) / 0.17 + 0.5))
    radiated[:n] *= audio(envelope)
    return radiated


def play(bus, seat, notes, rng, gain, touch):
    """The direct pair and two early wall returns for one seated instrument."""
    x = bow(seat, notes, rng, touch)
    when = notes[0][0] + rng.uniform(-0.038, 0.043)
    pan = SEATS[seat][-1]
    level = gain + rng.uniform(-0.78, 0.68) + (-0.15, 0.12, -0.22, 0.07)[seat]
    for ear in (-1, 1):
        offset = round(SR * (when + 0.00027 * (abs(pan) - ear * pan)))
        i, j = max(0, -offset), min(len(x), len(bus) - offset)
        if j > i:
            bus[offset + i : offset + j, int(ear > 0)] += x[i:j] * (
                db(level) * np.sqrt(1 + ear * pan)
            )
    wall = band(x, 153, 5540)
    put(bus, wall, when + 0.0104 + pan * 0.0052, level - 13.9, -0.83)
    put(bus, wall, when + 0.0143 - pan * 0.0068, level - 14.8, 0.79)
