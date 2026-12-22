"""Six continuous strings over a common bridge, for the sketch guitar.

The modal voice supplies the near-mic detail. An orthogonal string motion
travels in the dispersive delay lines, through fresh attacks and missed
strokes. Each line also receives the OTHER five strings through the bridge.
One pass through the coupling keeps the instrument stable for any voicing.
No audio files or performance fragments are loaded by this renderer.
"""

from dataclasses import replace

import numpy as np
from scipy import signal

from soundings.dsp import SR, band, db, put, room, trim
from tools.flight.wire import fn, pulse, STEP
from tools.ice import maple_voice as spruce
from tools.tide.model import add1, bell, comp, fx, hz, level, shelf, filtered_noise


def balance(score):
    """A glancing stroke on one wire can't put the whole hand's weight on it."""
    i = 0
    while i < len(score):
        j = i + 1
        while j < len(score) and score[j].start - score[i].start < 0.070:
            j += 1
        stroke = score[i:j]
        centre = np.exp(np.mean(np.log([e.force for e in stroke])))
        t0 = np.mean([e.start for e in stroke])
        for e in stroke:
            f = e.force**0.72 * centre**0.28
            f = 0.28 * (f / 0.26) ** (0.68 if len(stroke) < 3 else 0.83)
            # A wide sweep over four or more courses takes longer than a pinch.
            move = (e.start - t0) * (0.32 if len(stroke) >= 3 else 0.0)
            yield replace(e, start=e.start + move, force=0.84 * np.tanh(f / 0.84))
        i = j


def wire(drive, ctl, s):
    out = np.zeros_like(drive)
    dispersion = (-0.765, -0.724, -0.667, -0.576, -0.47, -0.382)[s]
    err = fn()(drive.ctypes.data, out.ctypes.data, len(drive), ctl.ctypes.data, len(ctl), STEP, dispersion, 0)
    if err:
        raise ValueError(("guitar string", s, err))
    return out


def loop(events, grips, tuning, n, s, rng):
    # The left hand acts even on courses missed by the pick. Damp before
    # moving the fret. Common tones keep vibrating through the move.
    rows = (n + STEP - 1) // STEP + 1
    time = np.arange(rows) * STEP / SR

    def pos(t):
        return max(0, min(rows, round(t * SR / STEP)))

    dev = (-1.7, 0.8, -1.15, 0.6, 1.55, -0.75)[s] + rng.normal(0, 0.48)
    pitch = np.full(rows, tuning[s] + dev * 0.01)
    loss = np.full(rows, 245.0)
    last = None
    for start, grip in grips:
        p = grip[s]
        if p == last:
            continue
        a, b = pos(start - 0.067), pos(start - 0.026)
        loss[a:b] = 205
        loss[b:] = 225 if p is None else 2.05 + 0.21 * (5 - s)
        if p is not None:
            pitch[b:] = p + (dev + 0.25 * (p - tuning[s])) * 0.01
        last = p
    drive = np.zeros(n, "f")
    for e in events:
        v = e.force
        j = pos(e.start)
        k = pos(min(e.start + 0.4, e.stop))
        tt = time[j:k] - e.start
        pitch[j:k] += 0.01 * v * (17 * np.exp(-tt / 0.034) + 4 * np.exp(-tt / 0.13))
        # The edge touches the moving string just before releasing it.
        # It absorbs a fraction of the motion, without restarting the loop.
        a = pos(e.start - 0.006)
        loss[a:j] += 74 + 78 * v
        if e.mute:
            loss[j : pos(e.stop)] += 54
        point = (0.171 if e.down else 0.151) + 0.018 * np.sin(e.start * 3.2) + rng.normal(0, 0.009)
        attack = pulse(SR / hz(e.note), point * 2 ** ((e.note - tuning[s]) / 12), v, rng, s, not e.down, False)
        add1(drive, e.start - 0.00046, attack, 0.023)
    freq = hz(pitch)
    diff = 0.053 * (174 / freq) ** 0.64 * (1 - 0.045 * s)
    ctl = np.ascontiguousarray(np.column_stack([SR / freq, np.exp(-loss / freq), diff, np.zeros(rows)]), "f")
    return wire(drive, ctl, s), ctl


def render(score, grips, lifts, tuning, n, seed, *, round_pick=False, finger_pad=False):
    # The shoulder of the pick slides off a string without the point
    # raking the next winding. Keep the impulse through the bridge.
    friction = 0.05 if round_pick else 1.0
    click = 0.24 if round_pick else 1.0
    rng, pick, hand = [np.random.default_rng(k + seed) for k in (10963, 30429, 2900)]
    events = list(balance(score))
    if not events:
        return np.zeros((n, 2), "f")
    if finger_pad:
        # A fingertip damps the start of the orbit. Keep the bridge impulse
        # and the string motion, but omit the rake and pick-release layers.
        events = [replace(e, force=min(0.425, e.force)) for e in events]
    air = np.zeros(n, "f")
    top = np.zeros((6, n), "f")
    controls = []
    last = -1
    angle = 0.0
    rake = np.random.default_rng(4500 + seed)
    for e in events:
        if e.start - last > 0.08:
            # The pick hand torques the bridge before the string lets go.
            # Short air and soundboard modes respond to the whole sweep.
            angle = rake.uniform(-0.9, 1.0)
            t = np.arange(6000) / SR
            body_hit = np.zeros(len(t))
            for freq, rate, weight in [
                (99, 35, 0.77),
                (184, 59, 0.68),
                (216, 46, 0.4),
                (378, 80, 0.36),
                (611, 122, 0.21),
            ]:
                body_hit += weight * np.cos(2 * np.pi * t * freq + hand.uniform(-2, 2)) * np.exp(-t * rate)
            amp = 0.055 * e.force**0.8 * (1 if e.down else 0.55)
            add1(air, e.start - 0.004, body_hit * np.minimum(t / 0.003, 1), amp)
            if not finger_pad:
                hiss = spruce.brush(e, hand)
                add1(air, e.start - len(hiss) / SR * 0.51, hiss, friction * 0.0028 * min(1.0, e.force / 0.53) ** 0.45)
        last = e.start
        # The pick rotates through a sweep. Its angle, shared across
        # courses, changes the high modes much more than the low ones.
        tilt = angle + 0.29 * (e.string - 2.5) * (1 if e.down else -1) + rake.normal(0, 0.28)
        tone = spruce.voice(e, 0, rng, tuning)
        # The transverse component heads into the bridge fastest. Its
        # fundamental falls away before the slower, edge-on vibration.
        # Avoid a static vowel on repeated downstrokes.
        t = np.arange(len(tone), dtype="f") / SR
        tone *= 0.89 + 0.22 * np.exp(-t / 0.085)
        # Freshly struck steel gives a little after-ring at the pick
        # comb's upper partials. A narrow contact misses fewer modes.
        k = np.arange(2, min(54, int(11900 / hz(e.note)) + 1))
        if len(k) and not finger_pad:
            f = hz(e.note) * k * np.sqrt(1 + spruce.DISP[e.string] * (k * k - 1))
            point = (0.183 + 0.02 * angle) * 2 ** ((e.note - tuning[e.string]) / 12)
            pick_comb = np.sin(np.pi * point * k)
            amp = 0.019 * e.force * pick_comb / k**0.94
            amp *= np.interp(f, [150, 500, 1400, 3200, 7900, 11800], [0.05, 0.39, 0.67, 1, 0.74, 0.15])
            fade = 1.85 + 0.00071 * f + 16 * e.mute
            played = np.c_[f * 0.9992, amp, fade, -np.pi * k * point + rake.uniform(-0.5, 0.5, len(k))]
            edge = spruce.modes(len(tone), played)
            tone += spruce.edge_env(edge, 0.012, e.release) * (0.57 if round_pick else 1.0)
        bright = band(tone, 1150, 12300, 1)
        if finger_pad:
            tone += bright * (db(np.clip(1.9 * tilt - 1.8, -5, 1)) - 1)
            tone *= 1.0 - 0.71 * np.exp(-t / 0.006)
        else:
            tone += bright * (db(np.clip(3.3 * tilt, -6, 4)) - 1)
        add1(top[e.string], e.start, tone)
        if not finger_pad:
            add1(air, e.start - 0.007, spruce.contact(e, pick), click * 0.9 * min(1.0, e.force / 0.42) ** 0.26)
    shifts = np.zeros(n, "f")
    starts = np.sort([e.start for e in events])
    for change in lifts:
        # Resting hands don't make a new contact at every silent bar.
        if starts.searchsorted(change[0] - 1.0) == starts.searchsorted(change[0] + 0.4):
            continue
        spruce.shift(shifts, change, pick)
        # A released finger catches windings at a decreasing rate while
        # the hand goes to its next location. Only on a genuine shift.
        t, press, old, new = change
        movement = max([abs(a - b) for a, b in zip(old[:4], new[:4]) if a and b] or [0])
        if movement:
            span = min(0.095, 0.036 + 0.019 * movement)
            u = np.arange(round(SR * span)) / SR
            z = u / span
            sweep = np.cumsum(
                2 * np.pi / SR * (590 + 1180 * np.sin(z * np.pi) ** 0.8) * (1 + rake.normal(0, 0.091, len(z)))
            )
            wire_rub = np.sin(sweep) + 0.37 * np.sin(2 * sweep) + 0.7 * filtered_noise(rake, len(z), 700, 3950)
            add1(shifts, t - 0.016, wire_rub * np.sin(np.pi * z) ** 2, 0.0019 * min(1.6, movement) * press)
            knock = filtered_noise(rake, len(z), 83, 319) * np.sin(np.pi * z) ** 1.6
            add1(shifts, t - 0.021, knock, 0.008 * press)
    air += 0.44 * shifts
    for s in range(6):
        travelling, ctl = loop([e for e in events if e.string == s], grips, tuning, n, s, hand)
        controls.append(ctl)
        top[s] += band(travelling, 122, 6100 if finger_pad else 13000) * (0.67 + 0.1 * s)
    # The bridge has a finite mobility. Feed its velocity to the other
    # strings and scale by the round trips per second, so a high string
    # doesn't collect much more energy than a low one on a unison.
    direct = top.sum(0)
    sympathetic = np.zeros(n, "f")
    for s, ctl in enumerate(controls):
        feed = band(direct - top[s] + 0.23 * air, 95, 6100)
        feed *= 0.0061 * (190 / hz(tuning[s]))
        sympathetic += wire(feed, ctl, s) - feed
    coupling = band(sympathetic, 113, 6870)
    # A second listening position hears a different mixture of the
    # bridge and the sound hole. Both mic signals derive from one take.
    body = signal.oaconvolve(direct + 0.46 * air + coupling, spruce.plate(0))[:n]
    body = band(body + 0.54 * air, 67, 16400)
    y = np.zeros((n, 2), "f")
    put(y, body, 0, 0, -0.04)
    put(y, band(coupling, 190, 5200), 0.00019, -5, 0.84)
    y = fx(
        y,
        bell(112, 6.0, 1.4),
        bell(295, -5.3, 1.35),
        bell(616, -1.9),
        bell(1110, 2.5, 1.65),
        bell(1940, 1.9),
        bell(6100, -3.7),
        shelf(10800, -1.0),
    )
    early = np.zeros_like(y)
    for dt, vol, pan in [
        (0.00383, -19, 0.57),
        (0.0069, -20, -0.81),
        (0.0113, -22, 0.90),
        (0.0197, -23, -0.48),
        (0.0289, -25, 0.72),
    ]:
        put(early, y[:, ::-1], dt, vol, pan)
    y += band(early, 130, 9000) + 0.68 * room(y, 0.68, 0.56, 6450)
    y *= db(-19.5 - level(y))
    y = fx(y, comp(-19, 1.8, 23, 112))
    if finger_pad:
        return trim(y, 0.01, 0.1)
    # A low pressure floor and handling movement in the cavity. The
    # envelope closes on rests to keep long pauses and the outro clean.
    width = SR // 20
    meter = np.max(abs(np.pad(y.mean(1), (0, (-n) % width)).reshape(-1, width)), axis=1)
    amp = np.minimum(1, np.sqrt(meter / 0.05))
    amp = np.interp(np.arange(n) / width, np.arange(len(amp)) + 0.5, amp)
    pressure = (
        filtered_noise(rake, n, 78, 122) * db(-46)
        + filtered_noise(rake, n, 160, 292) * db(-51)
        + filtered_noise(rake, n, 400, 1900) * db(-68)
    )
    y += (pressure * amp)[:, None]
    return trim(y, 0.01, 0.1)
