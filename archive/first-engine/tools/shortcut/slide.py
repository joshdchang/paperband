"""Shortcut's volume-pedal electric. Each gesture starts with one pick stroke.

Run .venv/bin/python -m tools.shortcut.slide to print the full stereo stem.
Add --audition to print a short solo reel of the main gestures as well.
"""

from dataclasses import dataclass

import numpy as np
from scipy import signal

from soundings.dsp import band, put, render_voice, room, trim
from tools.flight.wire import STEP, fn, pick_noise, pulse
from tools.tide.model import add1, bell, comp, filtered_noise, fx, hz

from .score import DIR, N, SR, at


@dataclass(frozen=True)
class Stroke:
    q: float  # pick, in quarter notes
    pitch: int  # concert MIDI
    shifts: tuple[
        tuple[float, float, int], ...
    ]  # (leave beat, arrive beat, new fret pitch), relative to q
    end: float  # beats from the pick to mute
    swell: float  # beats until the volume pedal opens
    touch: float
    gain: float  # ride after the amp, dB
    string: int = 5  # high E or B
    vibrato: float = 1.0
    brush: float = 0.0  # touch on the open B string


def _ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _hand(stroke, rng, clock=at):
    """Continuous fret position, pressure, vibrato and the little taps en route."""
    q = stroke.q
    start = clock(q)

    def sec(beats):
        return clock(q + beats) - start

    length = sec(stroke.end)
    n = round(length * SR)
    t = np.arange((n + STEP - 1) // STEP + 1) * STEP / SR
    v = stroke.touch
    p = stroke.pitch
    pitch = np.full(len(t), float(p))
    loss = 0.20 + 0.27 * np.exp(-t / 0.057)
    # Tension relaxes quickly after the pick lets go. The hand has a slower
    # motion. It stops rocking the string while it travels to the next fret.
    cents = rng.normal(-1.9, 1.1) + v**1.7 * 14 * np.exp(-t / 0.052)
    cents += 2.6 * np.sin(t * 6.7 + rng.uniform(-np.pi, np.pi))
    pressure = _ease((t - 0.11) / 0.35)
    touch = np.ones_like(t)
    taps = []
    for leave, arrive, target in stroke.shifts:
        a, b = sec(leave), sec(arrive)
        u = (t - a) / (b - a)
        u = _ease((u - 0.08) / 0.84)
        # The player gathers speed going up and checks the slide a little
        # early on the way down. A fret crown catches each semitone.
        distance = target - p
        path = distance * u ** (1.14 if distance > 0 else 0.82)
        step = np.floor(path)
        pitch += 0.24 * path + 0.76 * (step + _ease((path - step - 0.31) / 0.38))
        slip = np.sin(np.pi * u) ** 2
        loss += 0.97 * slip
        touch -= 0.30 * slip
        pressure *= 1 - _ease((t - a + 0.07) / 0.086) + _ease((t - b + 0.016) / 0.24)
        cents += np.sign(distance) * 14 * np.exp(-(((t - b) / 0.044) ** 2))
        for edge in np.arange(0.53, abs(distance), 1):
            hit = np.interp(edge, abs(path), t)
            taps.append((hit, p + np.sign(distance) * edge))
            loss += 7 * np.exp(-(((t - hit) / 0.0022) ** 2))
        p = target
    rate = rng.uniform(3.75, 4.45) + 0.62 * np.sin(t * 4.9 + rng.normal())
    angle = rng.uniform(-np.pi, np.pi) + np.cumsum(rate) * (2 * np.pi * STEP / SR)
    rock = np.sin(angle) - 0.20 * np.cos(2 * angle)
    cents += pressure * stroke.vibrato * (3 + 12.4 * rock)
    release = _ease((t - length + 0.21) / 0.22)
    cents -= rng.uniform(9, 27) * release
    loss += 53 * release**5
    # The initial release is mostly hidden behind the pedal. The amp sees
    # the whole gesture, so the picked note and its tail break up differently.
    pedal = touch * _ease(t / sec(stroke.swell)) ** 1.76
    pedal += (0.039 if stroke.pitch == 59 else 0.013) * np.exp(-t / 0.094)
    mute = min(0.32, length * 0.31)
    pedal *= 1 - _ease((t - length + mute) / mute)
    return n, hz(pitch + cents / 100), loss, pedal, taps


def _wire(excite, freq, loss, pos, dispersion):
    """Drive a single polarization through the native dispersive string."""
    # Hold the loss of the fundamental nearly constant across fret shifts.
    # The FIR attenuates higher modes progressively faster on every return.
    coeff = 0.124 / (4 * freq * np.sin(np.pi * freq / SR) ** 2)
    ctl = np.ascontiguousarray(
        np.column_stack(
            (SR / freq, np.exp(-loss / freq), np.minimum(coeff, 0.21), pos)
        ),
        dtype="f",
    )
    out = np.empty_like(excite)
    code = fn()(
        excite.ctypes.data,
        out.ctypes.data,
        len(out),
        ctl.ctypes.data,
        len(ctl),
        STEP,
        dispersion,
        1,
    )
    if code:
        raise ValueError(f"String model rejected the gesture ({code})")
    return out


def _play(stroke, rng, clock=at):
    n, freq, loss, pedal, taps = _hand(stroke, rng, clock)
    s, v = stroke.string, stroke.touch
    open_hz = hz(64 if s == 5 else 59)
    # The bridge, pick hand and pickups stay put as the speaking length
    # shortens. The two planes of vibration beat against one another.
    scale = freq / open_hz
    drive = np.zeros(n, "f")
    contact = np.zeros(n, "f")
    point = rng.uniform(0.146, 0.175) * scale[0]
    add1(drive, 0, pulse(SR / freq[0], point, v, rng, s, False, True))
    for i, (time, pitch) in enumerate(taps):
        force = v * rng.uniform(0.115, 0.193)
        tip = pulse(SR / hz(pitch), 0.087, force, rng, s, bool(i % 2), True)
        add1(drive, time, tip)
        # Only a trace of the contact comes through the coils.
        u = np.arange(round(SR * 0.032)) / SR
        rub = filtered_noise(rng, len(u), 920, 5300) * np.exp(-abs(u - 0.009) / 0.0037)
        add1(contact, time - 0.009, rub, 0.198 * force)
    pick_noise(contact, rng, 0.004, s, v, False, soft=0.92)
    x = _wire(drive, freq, loss, 0.201 * scale, -0.315 if s == 5 else -0.387)
    side = _wire(
        drive,
        freq * rng.uniform(1.00067, 1.00145),
        loss * 0.8,
        0.095 * scale,
        -0.344 if s == 5 else -0.409,
    )
    x += 0.29 * side + contact
    x *= np.interp(np.arange(n), np.arange(len(pedal)) * STEP, pedal).astype("f")
    if stroke.brush:
        # A loose upstroke barely catches open B. Let it ring unfretted
        # through the slide, into the same preamp as the treble string.
        b = Stroke(
            stroke.q,
            59,
            (),
            stroke.end * 0.95,
            stroke.swell * 0.74,
            stroke.touch * 0.74,
            0,
            string=4,
            vibrato=0.0,
        )
        add1(x, rng.uniform(0.014, 0.023), _play(b, rng, clock), stroke.brush)
    return x


def _amp(x):
    # Loaded pickup resonance, asymmetric breakup, then cone and cabinet.
    x = fx(band(x, 126, 5600), bell(2960, 4.9, 1.72), bell(690, -1.4))
    hot = signal.resample_poly(x, 2, 1) * 2.89
    hot = 0.071 * hot + 0.929 * (np.tanh(hot + 0.314) - np.tanh(0.314))
    x = signal.resample_poly(hot, 1, 2)[: len(x)].astype("f")
    cone = x.copy()
    add1(cone, 0.00031, x, -0.173)
    add1(cone, 0.00083, x, 0.095)
    return fx(
        band(cone * 0.228, 169, 4490, 4),
        bell(1140, -3.3, 1.11),
        bell(2030, -0.45, 0.81),
        bell(2710, 1.8, 1.18),
        comp(-23.4, 1.91, 19, 179),
    )


def _drift(x, rng, cents):
    # The repeats have independent capstan drift. Keep the delay moving
    # smoothly, including while the finger itself is moving.
    step = 96
    t = np.arange((len(x) + step - 1) // step + 1) * step / SR
    phase = rng.uniform(0, 2 * np.pi, 3)
    w = cents + 2.75 * np.sin(4.86 * t + phase[0])
    w += 1.54 * np.sin(8.37 * t + phase[1]) + 0.65 * np.sin(38.36 * t + phase[2])
    ctl = np.column_stack((np.exp2(w / 1200), np.ones_like(t)))
    return render_voice(x, ctl, step, len(x))


def _space(x, q, rng, clock=at):
    n = len(x) + round(SR * 4.9)
    echo = np.zeros((n, 2), "f")
    tape = band(x, 310, 3040)
    put(echo, _drift(tape, rng, -3.6), 0.0276, -10.5, -0.91)
    put(echo, _drift(tape, rng, 4.2), 0.0697, -13.2, 0.86)
    wait = clock(q + 0.75) - clock(q)
    put(echo, _drift(tape, rng, -2.8), wait - 0.009, -13.5, -0.72)
    put(echo, _drift(tape, rng, 2.3), 2 * wait + 0.014, -20.4, 0.52)
    send = echo.copy()
    put(send, x, 0.004, -1.1, 0.19)
    tail = room(band(send, 275, 4210), 5.31, 1.41, 4730)
    put(echo, x, 0, -4.6, 0.34)
    put(echo, tail, 0, -7.7)
    return trim(echo, 0.0003, 0.22)


def _part():
    # B4 rises a fourth and sighs down a step. Stretch the answer out before
    # the lyric gives it a meaning. Leave the first verse to the acoustic.
    yield Stroke(
        1.14,
        71,
        ((0.92, 1.31, 76), (2.12, 2.26, 74)),
        3.58,
        1.57,
        0.63,
        -5.8,
        brush=0.36,
    )
    yield Stroke(10.33, 69, ((0.76, 0.91, 67),), 2.65, 1.14, 0.51, -9.7, 4, 0.63)
    # On "night", set the string moving under the vowel. Let the swell open
    # into the breath and leave the pickup into "you can sleep" in the clear.
    yield Stroke(
        17 * 4 + 1.70,
        71,
        ((0.58, 0.79, 76), (1.19, 1.32, 74)),
        1.99,
        0.97,
        0.75,
        0.1,
        brush=0.23,
    )
    # The exposed turn opens with the whole phrase in a longer breath.
    yield Stroke(
        24 * 4 + 0.24,
        71,
        ((0.96, 1.21, 76), (2.37, 2.58, 74)),
        4.19,
        1.39,
        0.72,
        -2.6,
        brush=0.53,
    )
    yield Stroke(
        25 * 4 + 0.58, 69, ((0.81, 0.95, 66),), 2.29, 0.93, 0.51, -6.7, 4, 0.74
    )
    yield Stroke(
        31 * 4 + 3.60, 67, ((0.79, 1.04, 71),), 2.74, 1.27, 0.55, -8.8, 4, 0.64
    )
    yield Stroke(
        37 * 4 + 1.71,
        71,
        ((0.62, 0.89, 76), (1.25, 1.39, 74)),
        2.04,
        0.99,
        0.78,
        0.3,
        brush=0.28,
    )
    yield Stroke(41 * 4 + 3.08, 74, ((0.64, 0.78, 71),), 1.58, 0.77, 0.59, -4.1)
    yield Stroke(
        47 * 4 + 1.45, 71, ((0.77, 1.09, 76),), 2.28, 1.14, 0.58, -6.2, 5, 1.24
    )
    # The last refrain raises "night" to D4. Carry the fourth up to G5
    # this time, then let the E hang over the pickup to "you".
    yield Stroke(
        53 * 4 + 1.72,
        74,
        ((0.64, 0.90, 79), (1.28, 1.46, 76)),
        2.11,
        0.95,
        0.85,
        0.8,
        5,
        1.14,
        brush=0.43,
    )
    yield Stroke(
        63 * 4 + 1.66, 69, ((0.68, 0.93, 74), (2.17, 2.37, 71)), 4.04, 1.21, 0.75, -1.7
    )
    # Leave the E hanging above the open G6.
    yield Stroke(
        66 * 4 + 1.04,
        71,
        ((1.19, 1.53, 76),),
        4.91,
        1.84,
        0.58,
        -6.9,
        5,
        0.82,
        brush=0.32,
    )


def render():
    out = np.zeros((N, 2), "f")
    for stroke in _part():
        rng = np.random.default_rng(77810 + round(100 * stroke.q))
        x = _amp(_play(stroke, rng))
        put(out, _space(x, stroke.q, rng), at(stroke.q), stroke.gain)
    return {"slide": out}


def _audition(track):
    # Play the opening, the short and long replies and the last variation.
    # One gain for the entire reel preserves the rides between the phrases.
    import soundfile as sf

    cuts = [(0.69, 8.2), (69.28, 75.1), (95.9, 106.55), (213.23, 220), (264.62, 274)]
    reel = np.concatenate(
        [
            trim(track[round(at(a) * SR) : round(at(b) * SR)], 0.025, 0.28)
            for a, b in cuts
        ]
    )
    sf.write(
        DIR / "slide-audition.wav", reel * (0.8 / np.max(np.abs(reel))), SR, "PCM_24"
    )


if __name__ == "__main__":
    import sys

    DIR.mkdir(parents=True, exist_ok=True)
    for key, audio in render().items():
        np.save(DIR / f"slide-{key}.npy", audio)
        if "--audition" in sys.argv:
            _audition(audio)
