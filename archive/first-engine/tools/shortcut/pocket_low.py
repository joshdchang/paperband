"""Player and instrument for a fingerstyle flatwound electric bass.

String choice is a minimum-cost path through all playable frets. Excitation
comes from the moving fingertip and a pair of pickup coils at fixed positions
on the instrument, so the spectrum changes as the player moves up the neck.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from tools.tide.model import (
    add1,
    band,
    bell,
    comp,
    controls,
    edge_env,
    filtered_noise,
    fx,
    hz,
    modes,
    room,
    timeline,
)
from .score import SR, N, at

OPEN = (28, 33, 38, 43)


@dataclass(frozen=True)
class Touch:
    q: float
    pitch: int
    end: float
    v: float
    kind: str = "normal"


def positions(events):
    """Prefer short moves and a consistent string for connected notes."""
    if not events:
        return []
    states = {(-1, 0): (0, ())}
    prev = None
    for event in events:
        options = {}
        for i, note in enumerate(OPEN):
            fret = event.pitch - note
            if not 0 <= fret <= 14:
                continue
            resting = 0.078 * abs(fret - 3.1) + 0.42 * max(0, fret - 6) + 0.042 * i
            if not fret:
                resting += -0.34 if event.kind in ("hold", "ring") else 0.31
            cand = []
            for (last, prior), (cost, path) in states.items():
                if prev is not None:
                    tight = np.clip(0.61 / max(0.1, event.q - prev.q), 0.42, 2.1)
                    shift = (
                        max(0, abs(fret - prior) - 2.3) * 0.39
                        if fret * prior
                        else 0.042
                    )
                    travel = 0.28 * abs(last - i) + 0.23 * (last != i) + shift
                    if event.kind == "legato" and last != i:
                        travel += 5
                    if abs(event.pitch - prev.pitch) >= 10 and i == last:
                        travel += 2
                    if event.q - prev.end > 1.1:
                        travel *= 0.3
                    cost += travel * tight
                cand.append((cost + resting, path + ((i, fret),)))
            options[i, fret] = min(cand)
        if not options:
            raise ValueError(f"Unplayable bass note {event.pitch}")
        states = options
        prev = event
    return list(min(states.values())[1])


def pluck(
    event, duration, index, fret, rng, previous=None, next_pitch=None, index_finger=True
):
    """Damped stiff-string modes, pickup aperture, release and finger drag."""
    t = timeline(duration)
    k = controls(len(t), step=48)
    p = event.pitch
    v = event.v
    connected = event.kind == "legato" and previous is not None
    muted = event.kind == "stop"
    held = event.kind in ("hold", "ring")
    f = hz(p)
    stretch = 2 ** (fret / 12)
    # Both contacts stay near the pickup as the stopped length changes.
    x = np.clip(
        (0.251 if index_finger else 0.237) * stretch + rng.normal(0, 0.006), 0.19, 0.46
    )
    neck = 0.193 * stretch
    bridge = 0.126 * stretch
    aperture = 0.022 * stretch
    hardness = (0.92 if index_finger else 1.08) * (0.84 + 0.26 * v)
    stiffness = (0.000114, 0.000079, 0.000067, 0.000048)[index] * stretch**2
    count = min(53, int(0.42 * SR / f))
    n = np.arange(1, count + 1)
    freq = f * n * np.sqrt((1 + stiffness * n**2) / (1 + stiffness))
    pickup = 0.72 * np.sin(np.pi * neck * n) + 0.28 * np.sin(np.pi * bridge * n)
    aperture_loss = np.sinc(aperture * n)
    position = np.sin(np.pi * n * x) * pickup * aperture_loss
    gain = position / position[0] / n**1.66
    gain *= np.exp(-0.5 * ((n - 1) * 0.05 * stretch / hardness) ** 2)
    # Fingerboard damping, winding and a more percussive palm-muted release.
    loss = (0.49 if held else 0.71) + 0.113 * n + 0.019 * n**2
    if muted:
        loss += 3.4 + 0.29 * n
    if connected:
        loss += 0.10 * n
    gain[0] *= 1.33
    gain[1] *= 1.06
    phase = -1.51 - 0.22 * (n - 1) + rng.normal(0, 0.031, count)
    curve = (
        rng.normal(0, 1.22)
        + (0.77 if index_finger else -1.02)
        + (3.86 + 6 * v**1.4) * np.exp(-k / 0.035)
        + 1.47 * np.sin(2 * np.pi * rng.uniform(2.3, 3.29) * k + rng.normal())
    )
    if connected:
        # A slide carries the old pitch through the attack without a second pluck.
        old = previous.pitch
        slide = min(0.089, duration * 0.25)
        a = np.minimum(1, k / slide)
        curve += 100 * (old - p) * (1 - a * a * (3 - 2 * a))
    elif event.kind == "scoop":
        curve -= rng.uniform(83, 138) * np.exp(-k / 0.018)
    if event.kind == "letgo" and next_pitch is not None:
        curve += (
            np.clip(next_pitch - p, -4, 4)
            * 100
            * np.clip((k - duration + 0.158) / 0.144, 0, 1) ** 1.89
        )
    pitch = 2 ** (curve / 1200.0)
    y = modes(len(t), np.stack([freq, gain, loss, phase], axis=1), pitch, 48)
    # Keep a body on the wound E at the low end and let the upper partials
    # fall into the amp naturally. A soft buzz lives on the first cycles.
    y += 0.12 * modes(
        len(t), [(f * 1.0014, 1, 0.39, -1.49), (f * 1.995, 0.25, 0.78, 0.42)], pitch, 48
    )
    if not connected:
        dust = filtered_noise(rng, len(t), 325, 2180)
        snap = filtered_noise(rng, len(t), 1430, 6120)
        y += (0.085 * dust + 0.09 * snap) * np.exp(-t * 125) * v
        contact = np.maximum(0, np.abs(y) - 1.28) ** 1.32
        y += (
            contact
            * filtered_noise(rng, len(t), 887, 3240)
            * np.exp(-t * 18.8)
            * 0.211
            * v**2
        )
    attack = 0.0095 if connected else 0.0044 if muted else 0.0034
    release = min(duration * 0.31, 0.127 if held else 0.056)
    return edge_env(y, attack, release)


def _scrape(rng, span, up):
    t = timeline(span)
    u = t / span
    ribs = (np.sin(np.pi * u) ** 1.7).astype("f")
    speed = (622 + 1021 * ribs + 312 * (u if up else 1 - u)) * (
        1 + rng.normal(0, 0.057, len(u))
    )
    phi = np.cumsum(speed * 2 * np.pi / SR)
    contact = 0.36 * np.sin(phi) + 0.16 * np.sin(2 * phi)
    wind = filtered_noise(rng, len(t), 841, 5080)
    return ribs * (contact + 0.43 * wind)


def render_line(events, kick_times, seed=7358):
    """Mono DI, overdriven amp and cabinet bleed. Only the bleed is stereo."""
    rng = np.random.default_rng(seed)
    events = sorted(events, key=lambda e: e.q)
    coords = positions(events)
    line = np.zeros(N, "f")
    dust = np.zeros(N, "f")
    starts = []
    for j, e in enumerate(events):
        # A small layback for full plucks, less for a grace note.
        t = at(e.q) + rng.normal(0.010 if e.q % 1 == 0 else 0.006, 0.0037)
        if e.kind == "legato":
            t -= 0.023
        starts.append(t)
    for j, (e, (s, f), onset) in enumerate(zip(events, coords, starts)):
        stop = at(e.end)
        last = events[j - 1] if j else None
        nxt = events[j + 1] if j + 1 < len(events) else None
        if nxt:
            if nxt.kind == "legato" and abs(e.end - nxt.q) < 0.11:
                stop = starts[j + 1] + 0.027
            else:
                stop = min(stop, starts[j + 1] - 0.009)
        if stop - onset < 0.067:
            raise ValueError(f"Short bass note {e}")
        if last and (e.kind == "legato" or s == coords[j - 1][0]):
            movement = abs(last.pitch - e.pitch)
            if 2 <= movement <= 8 and f > 0 and e.q - last.end < 1.12:
                dt = rng.uniform(0.039, 0.086)
                drag = _scrape(rng, dt, e.pitch > last.pitch)
                add1(
                    dust,
                    onset - dt * 0.82,
                    drag,
                    0.051 * e.v if e.kind == "legato" else 0.023 * e.v,
                )
        y = pluck(
            e, stop - onset, s, f, rng, last, nxt.pitch if nxt else None, j % 2 == 0
        )
        gain = (0.82 + max(0, 33 - e.pitch) * 0.017) * e.v**1.12
        add1(line, onset, y, gain)
        if e.kind not in ("legato", "ring"):
            u = timeline(0.052)
            close = filtered_noise(rng, len(u), 179, 1310)
            add1(
                dust,
                stop - 0.024,
                edge_env(close * np.exp(-73 * u), 0.006, 0.019),
                (0.015 if e.kind == "stop" else 0.007) * e.v,
            )
    # A dark cabinet at the edge of breakup in parallel with clean pickup.
    pickup = band(line, 30, 4530)
    pre = np.tanh(0.87 * pickup + 0.075) - np.tanh(0.075)
    cabinet = band(np.tanh(1.49 * pre), 46, 2310)
    amp = fx(cabinet, bell(118, 1.32), bell(285, -1.43), bell(760, 0.82))
    mono = 0.64 * pickup + 0.51 * amp + dust
    # Let the air leave the kick before the lower string reaches full level.
    # A short feed-forward gain curve avoids broadband pumping.
    duck = np.ones(len(line), "f")
    u = timeline(0.283)
    for t, v in kick_times:
        a = round(SR * (t - 0.007))
        if a < 0 or a + len(u) > len(duck):
            continue
        duck[a : a + len(u)] *= 1 - (0.223 + 0.13 * v) * np.exp(
            -np.maximum(0, u - 0.054) / 0.074
        ) * np.clip(u / 0.011, 0, 1)
    mono = mono * duck
    x = fx(
        np.column_stack((mono, mono)) * 0.19,
        bell(211, -0.98),
        comp(-19.1, 2.37, 28, 130),
    )
    bleed = room(band(x, 157, 1800), 0.58, 0.94, 3610)
    return (x + 0.068 * bleed).astype("f")
