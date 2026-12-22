"""A pick engages a moving string. Muting, pitch and fret pressure are continuous."""

import ctypes as ct
from functools import lru_cache
import numpy as np
from soundings.dsp import kernel, band
from tools.tide.model import SR, hz, add1, filtered_noise, timeline
from tools.tide.strings import OPEN

STEP = 32


@lru_cache
def fn():
    f = kernel().snd_wire
    f.argtypes = [
        ct.c_void_p,
        ct.c_void_p,
        ct.c_size_t,
        ct.c_void_p,
        ct.c_size_t,
        ct.c_size_t,
        ct.c_float,
        ct.c_int,
    ]
    f.restype = ct.c_int
    return f


def pulse(period, point, v, rng, s, up, electric):
    # Opposite-going transverse waves from a finite-width triangular
    # displacement. The initial edge rolls while the plectrum releases.
    k = int(np.ceil(period * 1.015))
    grow = rng.uniform(0.000039, 0.000088) * SR / (0.5 + v)
    t = np.arange(k + 60) - 22
    a = np.clip(point, 0.076, 0.424)
    edges = [0, period * a, period]
    z = np.tanh((t - edges[0]) / grow) * 0.5 - 0.5 * np.tanh((t - edges[1]) / grow)
    z -= (
        a
        / (1 - a)
        * 0.5
        * (np.tanh((t - edges[1]) / grow) - np.tanh((t - edges[2]) / grow))
    )
    z += (
        0.019
        * rng.standard_normal(len(t))
        * np.maximum(0, np.sin(np.pi * np.clip(t / period, 0, 1)))
    )
    z -= z.mean()
    return (z * (-1 if up else 1) * v**1.18 * 0.42 / np.sqrt(a)).astype("f")


def pick_noise(x, rng, t, s, v, up, soft=1):
    # The leading scratch, tip release and end of contact have their own times.
    dt = rng.uniform(0.0036, 0.0118) * (1.2 if s < 3 else 0.87)
    u = timeline(dt + 0.036) - dt
    col = filtered_noise(rng, len(u), 1067, 4300)
    dust = filtered_noise(rng, len(u), 5120, 14830)
    paper = filtered_noise(rng, len(u), 368, 1670)
    env = np.where(u < 0, np.maximum(0.0, 1 + u / dt) ** 2, np.exp(-u / 0.0056))
    rip = np.cos(u * 2 * np.pi * (1480 + 1390 * (u / 0.035))) * np.exp(-abs(u) * 354)
    snd = (0.041 * col + 0.053 * dust + 0.046 * paper) * env + 0.053 * rip
    add1(x, t - dt, snd, soft * v * (1.18 - 0.065 * s))


def finger(x, t, span, rng, force):
    u = timeline(span)
    s = u / span
    fr = rng.uniform(760, 1450) + np.sin(np.pi * s) ** 1.57 * rng.uniform(630, 2050)
    phase = np.cumsum(2 * np.pi / SR * fr * (1 + rng.normal(0, 0.041, len(s))))
    ribs = np.sin(phase) + 0.52 * np.sin(2 * phase) + 0.21 * np.sin(3 * phase)
    pressure = (
        0.69
        + 0.22 * np.cos(2 * np.pi * 42 * u)
        + 0.16 * np.cos(2 * np.pi * 71 * u + 0.3)
    )
    wire = filtered_noise(rng, len(u), 1401, 7620)
    bass = filtered_noise(rng, len(u), 189, 1820)
    sound = (
        (0.014 * ribs + 0.021 * wire + 0.022 * bass)
        * np.sin(np.pi * s) ** 1.69
        * pressure
    )
    add1(x, t - span, sound, force)


def render_string(events, s, n, seed, mag=False):
    rng = np.random.default_rng(seed)
    drive = np.zeros(n, "f")
    noise = np.zeros(n, "f")
    rows = (n + STEP - 1) // STEP + 1
    ts = np.arange(rows) * STEP / SR
    pitch = np.full(rows, OPEN[s], float)
    friction = np.full(rows, 128.0)
    tune = (-1.88, 0.49, 1.57, -2.09, 0.66, -0.52)[s] + rng.normal(0, 1.84)
    last = -1

    def idx(sec):
        return min(max(0, round(sec * SR / STEP)), rows)

    for j, e in enumerate(events):
        t, p, v, pt = e[:4]
        if t >= n / SR:
            break
        u = e[4]
        next_t = events[j + 1][0] if j + 1 < len(events) else n / SR + 1
        end = min(next_t, e[5], n / SR)
        if end - t < 0.008:
            continue
        opens = last == p
        a = idx(t)
        b = idx(end)
        q = ts[a:b] - t
        if b <= a:
            continue
        # If a string is still moving the fingers dissipate part of its
        # momentum before they pull it off centre in the new direction.
        left = idx(t - (0.009 if opens else 0.024))
        friction[left:a] = np.maximum(friction[left:a], (63.0 if opens else 115.0))
        detune = tune + rng.normal(0, 1.08) + (1.25 if u else -0.42)
        curve = (
            detune
            + (6.7 + 7.62 * v) * v**1.43 * np.exp(-q / 0.043)
            + 1.91 * v * np.exp(-q / 0.21)
        )
        curve += rng.uniform(0.66, 2.64) * np.sin(
            2 * np.pi * rng.uniform(2.15, 3.51) * q + rng.normal()
        )
        if e[6]:
            path = e[6]
            sx, sp = zip(*path)
            bend = np.interp(q, sx, sp)
            if mag and np.ptp(sp) > 0.73:
                # Slow glissandi on a fretted instrument pass over metal crowns.
                # Contact lifts slightly and the fret takes over some tension.
                for (ta, pa), (tb, pb) in zip(path, path[1:]):
                    if abs(pb - pa) < 0.67:
                        continue
                    f = np.clip((q - ta) / max(0.001, tb - ta), 0.0, 1.0)
                    hit = (f > 0) & (f < 1)
                    f = np.clip(1.24 * f - 0.15, 0, 1)
                    pitch_step = pa + (pb - pa) * f * f * (3 - 2 * f)
                    bend[hit] = (pitch_step - 0.105 * np.sin(2 * np.pi * pitch_step))[
                        hit
                    ]
                    for edge in np.arange(0.6, abs(pb - pa), 1.0):
                        onset = t + ta + (tb - ta) * (0.23 + 0.57 * edge / abs(pb - pa))
                        pick_noise(noise, rng, onset, s, v, False, 0.89)
                        add1(
                            drive,
                            onset,
                            pulse(
                                period=SR / hz(p + pa + np.sign(pb - pa) * edge),
                                point=0.164,
                                v=0.091 * v,
                                rng=rng,
                                s=s,
                                up=False,
                                electric=True,
                            ),
                        )
            curve += bend * 100.0
            curve += (
                np.minimum(1.0, q * 1.59)
                * np.sin(q * 33.0 + 0.8 * np.cos(q * 5))
                * (16.7 if mag else 3.6)
            )
        pitch[a:b] = p + curve * 0.01
        pitch[b : idx(next_t)] = pitch[b - 1]
        tog = 1 if len(e) < 8 else e[7]
        loss = (
            (0.58 if mag else 0.89)
            * (0.986 + rng.uniform(-0.17, 0.24))
            * (1 + 0.09 * (3 - s))
            * tog
        )
        friction[a:b] = loss + 0.28 * np.exp(-q / 0.057)
        if end < next_t:
            stop = idx(end - 0.025)
            k = max(a, stop)
            friction[k:b] += np.linspace(0, 92.0, b - k) ** 2 / 85
            if mag:
                k = max(a, idx(end - 0.166))
                friction[k:b] += np.linspace(0, 6.6, b - k) ** 1.62
        # Keep the delay-line length constant during the initial contact.
        period = SR / hz(p + curve[0] * 0.01)
        point = pt * 2 ** ((p - OPEN[s]) / 12)
        add1(drive, t, pulse(period, point, v, rng, s, u, mag))
        pick_noise(noise, rng, t, s, v, u, soft=0.61 if mag else 1.0)
        if (
            not opens
            and last >= 0
            and abs(last - p) >= 2
            and rng.random() < 0.22
            and s < 4
        ):
            finger(
                noise,
                t - 0.019,
                rng.uniform(0.057, 0.132),
                rng,
                0.92 if not mag else 0.77,
            )
        last = p
    # Attenuation per period, with higher modes lost fastest in the wound strings.
    freq = hz(pitch)
    coeff = (0.041 if mag else 0.084) * (1.03 - s * 0.065) * (176 / freq) ** 0.39
    gain = np.exp(-friction / freq)
    pos = (
        (0.18 + 0.022 * np.sin(np.arange(rows) * 0.00082) + 0.011 * s)
        if mag
        else np.zeros(rows)
    )
    control = np.ascontiguousarray(
        np.column_stack((SR / freq, gain, coeff, pos)), dtype="f"
    )
    y = np.zeros(n, "f")
    dispersion = [-0.754, -0.728, -0.66, -0.59, -0.515, -0.411][s]
    if mag:
        dispersion *= 0.88
    code = fn()(
        drive.ctypes.data,
        y.ctypes.data,
        n,
        control.ctypes.data,
        len(control),
        STEP,
        dispersion,
        int(mag),
    )
    if code:
        raise ValueError((code, s, control.min(0), control.max(0)))
    return band(y, 55, 16800), noise
