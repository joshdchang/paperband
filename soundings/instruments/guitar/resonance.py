"""Six continuous strings over a common bridge, for the picked guitar.

The modal voice supplies the near-mic detail. An orthogonal string motion
travels in the dispersive delay lines, through fresh attacks and missed
strokes. Each line also receives the OTHER five strings through the bridge.
One pass through the coupling keeps the instrument stable for any voicing.
No audio files or performance fragments are loaded by this renderer.
"""

from dataclasses import replace

import numpy as np
from scipy import signal

from ... import SR, engine
from ...measure import level
from ...sound import add, band, bell, comp, db, fade, filtered_noise, fx, hz, modes, put, room, shelf, trim
from . import steel
from .wire import STEP, pulse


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
    engine.call("snd_wire", drive, out, len(drive), ctl, len(ctl), STEP, dispersion, 0)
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
        add(drive, attack, e.start - 0.00046, 0.023)
    freq = hz(pitch)
    diff = 0.053 * (174 / freq) ** 0.64 * (1 - 0.045 * s)
    ctl = np.ascontiguousarray(np.column_stack([SR / freq, np.exp(-loss / freq), diff, np.zeros(rows)]), "f")
    return wire(drive, ctl, s), ctl


HIT = ((99, 35, .77), (184, 59, .68), (216, 46, .4), (378, 80, .36), (611, 122, .21))  # what a hand on the bridge does to the wood: Hz, how fast it dies, how much
WOOD = ((112, 6.0, 1.4), (295, -5.3, 1.35), (616, -1.9), (1110, 2.5, 1.65), (1940, 1.9), (6100, -3.7))  # the body's own colour: Hz, dB, how narrow
WALLS = ((.00383, -19, .57), (.0069, -20, -.81), (.0113, -22, .90), (.0197, -23, -.48), (.0289, -25, .72))  # seconds late, dB, side


def knock(air, e, hand, friction):
    """The pick hand torques the bridge before the string lets go: short modes of air and wood, and the nail coming up the winding. They answer the whole sweep, not one string."""
    t = np.arange(6000) / SR
    body = np.zeros(len(t))
    for freq, rate, weight in HIT:
        body += weight * np.cos(2 * np.pi * t * freq + hand.uniform(-2, 2)) * np.exp(-t * rate)
    add(air, body * np.minimum(t / .003, 1), e.start - .004, .055 * e.force ** .8 * (1 if e.down else .55))
    hiss = steel.brush(e, hand)
    add(air, hiss, e.start - len(hiss) / SR * .51, friction * .0028 * min(1.0, e.force / .53) ** .45)


def edge(e, seconds, angle, rake, tuning):
    """Freshly struck steel gives a little after-ring at the pick comb's upper partials. A narrow contact misses fewer modes."""
    k = np.arange(2, min(54, int(11900 / hz(e.note)) + 1))
    if not len(k):
        return 0
    f = hz(e.note) * k * np.sqrt(1 + steel.STIFF[e.string] * (k * k - 1))
    point = (.183 + .02 * angle) * 2 ** ((e.note - tuning[e.string]) / 12)
    amp = .019 * e.force * np.sin(np.pi * point * k) / k ** .94
    amp *= np.interp(f, [150, 500, 1400, 3200, 7900, 11800], [.05, .39, .67, 1, .74, .15])
    dies = 1.85 + .00071 * f + 16 * e.mute
    return fade(modes(seconds, np.c_[f * .9992, amp, dies, -np.pi * k * point + rake.uniform(-.5, .5, len(k))]), .012, e.release)


def struck(e, angle, rng, rake, tuning, round_pick):
    """One string as the near microphone hears it."""
    # The pick turns through a sweep. Its angle, shared by all the strings, changes the high modes much more than the low ones.
    tilt = angle + .29 * (e.string - 2.5) * (1 if e.down else -1) + rake.normal(0, .28)
    tone = steel.voice(e, 0, rng, tuning)
    # The movement across the top heads into the bridge fastest: the fundamental falls away before the slower, edge-on vibration, and repeated downstrokes have no fixed vowel.
    tone *= .89 + .22 * np.exp(-(np.arange(len(tone), dtype="f") / SR) / .085)
    tone += edge(e, len(tone), angle, rake, tuning) * (.57 if round_pick else 1.0)
    tone += band(tone, 1150, 12300, 1) * (db(np.clip(3.3 * tilt, -6, 4)) - 1)
    return tone


def moved(n, lifts, starts, pick, rake):
    """What is heard of the left hand going from one shape to the next."""
    out = np.zeros(n, "f")
    for change in lifts:
        t, press, old, new = change
        if starts.searchsorted(t - 1.0) == starts.searchsorted(t + .4):
            continue  # a resting hand makes no new contact at every silent bar
        steel.shift(out, change, pick)
        far = max([abs(a - b) for a, b in zip(old[:4], new[:4]) if a and b] or [0])
        if not far:
            continue
        # a finger let go catches the windings, slower and slower, on its way to the next place
        span = min(.095, .036 + .019 * far)
        z = np.arange(round(SR * span)) / SR / span
        sweep = np.cumsum(2 * np.pi / SR * (590 + 1180 * np.sin(z * np.pi) ** .8) * (1 + rake.normal(0, .091, len(z))))
        rub = np.sin(sweep) + .37 * np.sin(2 * sweep) + .7 * filtered_noise(rake, len(z), 700, 3950)
        add(out, rub * np.sin(np.pi * z) ** 2, t - .016, .0019 * min(1.6, far) * press)
        add(out, filtered_noise(rake, len(z), 83, 319) * np.sin(np.pi * z) ** 1.6, t - .021, .008 * press)
    return out


def answered(top, controls, air, tuning):
    """The bridge gives a little, and every string is moved by the other five. By the round trips a second, so that a high string doesn't collect much more than a low one."""
    direct = top.sum(0)
    out = np.zeros(len(direct), "f")
    for s, ctl in enumerate(controls):
        feed = band(direct - top[s] + .23 * air, 95, 6100)
        feed *= .0061 * (190 / hz(tuning[s]))
        out += wire(feed, ctl, s) - feed
    return direct, band(out, 113, 6870)


def cavity(y, rake):
    """A floor of low pressure, and the instrument being handled. It closes on rests, so that long pauses and the end are clean."""
    n, width = len(y), SR // 20
    meter = np.max(abs(np.pad(y.mean(1), (0, (-n) % width)).reshape(-1, width)), axis=1)
    amp = np.minimum(1, np.sqrt(meter / .05))
    amp = np.interp(np.arange(n) / width, np.arange(len(amp)) + .5, amp)
    return ((filtered_noise(rake, n, 78, 122) * db(-46) + filtered_noise(rake, n, 160, 292) * db(-51) + filtered_noise(rake, n, 400, 1900) * db(-68)) * amp)[:, None]


def render(score, grips, lifts, tuning, n, seed, *, round_pick=False):
    """score: Plucks in order. grips: [(seconds, the midi note each string is held at, or None)]. lifts: [(seconds, how hard, old grip, new grip)], the changes of hand that are heard.
    round_pick: the shoulder of a pick, which slides off a string without its point raking the next winding."""
    friction, click = (.05, .24) if round_pick else (1.0, 1.0)
    rng, pick, hand, rake = [np.random.default_rng(k + seed) for k in (10963, 30429, 2900, 4500)]
    events = list(balance(score))
    if not events:
        return np.zeros((n, 2), "f")
    air, top, last, angle = np.zeros(n, "f"), np.zeros((6, n), "f"), -1, 0.0
    for e in events:
        if e.start - last > .08:
            angle = rake.uniform(-.9, 1.0)
            knock(air, e, hand, friction)
        last = e.start
        add(top[e.string], struck(e, angle, rng, rake, tuning, round_pick), e.start)
        add(air, steel.contact(e, pick), e.start - .007, click * .9 * min(1.0, e.force / .42) ** .26)
    air += .44 * moved(n, lifts, np.sort([e.start for e in events]), pick, rake)
    controls = []
    for s in range(6):
        travelling, ctl = loop([e for e in events if e.string == s], grips, tuning, n, s, hand)
        controls.append(ctl)
        top[s] += band(travelling, 122, 13000) * (.67 + .1 * s)
    direct, coupling = answered(top, controls, air, tuning)
    body = signal.oaconvolve(direct + .46 * air + coupling, steel.plate(0))[:n]
    body = band(body + .54 * air, 67, 16400)
    # A second place to listen from hears the bridge and the sound hole in other shares. Both microphones have the one take.
    y = np.zeros((n, 2), "f")
    put(y, body, 0, 0, -.04)
    put(y, band(coupling, 190, 5200), .00019, -5, .84)
    y = fx(y, *(bell(*w) for w in WOOD), shelf(10800, -1.0))
    early = np.zeros_like(y)
    for late, loud, side in WALLS:
        put(early, y[:, ::-1], late, loud, side)
    y += band(early, 130, 9000) + .68 * room(y, .68, .56, 6450)
    y *= db(-19.5 - level(y))
    y = fx(y, comp(-19, 1.8, 23, 112))
    y += cavity(y, rake)
    return trim(y, .01, .1)
