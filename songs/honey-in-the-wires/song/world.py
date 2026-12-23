"""Everything that is not a band. A field at night, somebody walking, a telephone, and what is inside it.
All of it is recorded (bigsoundbank.com, free of rights) and leaned very slightly until it agrees with the song: the bell already rang
almost exactly E flat and G."""
import numpy as np

from soundings import SR
from soundings import instruments
from soundings.world.foley import bend, cut, events, mono
from soundings.rides import warp
from soundings.sound import band, bell, fx, put, room, shelf, trim
from soundings.voice.throat import performance, sing
from .band import pair
from .score import SCORE, TAPES, tape

at, S, N, U, chord = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.chord


def field(crickets=.3, owl=1.0, blur=1.0):
    """A field at night. An owl, twice, and a long way behind it the crickets, heard off the trees and never straight on: on their own
    they are a pure high note, and a pure high note is a beep."""
    out = np.zeros((N, 2), "f")
    x = fx(band(bend(mono("0114"), -.9)[:, None].repeat(2, 1), 300, 7500), bell(460, -14, 4))[:, 0]
    x = x / x.std() * .05
    for a, z, up, down, skip in ((0, at(S("v1", 3)), 1.2, 6, 2), (at(S("bridge")) - .5, at(S("bridge", 8)), 2.5, 6, 7), (at(S("out", 1)), N / SR, 4, .3, 4)):
        n, i0 = round((z - a) * SR), round(a * SR)
        n = min(n, N - i0)
        s = np.arange(n) / SR
        e = (np.clip(s / up, 0, 1) * np.clip((n / SR - s) / down, 0, 1)).astype("f") ** 1.3
        part = np.stack([np.resize(x[round(skip * SR):], n), np.resize(x[::1][round(13.1 * SR):], n)], 1) * e[:, None]
        far = room(band(part, 300, 4200), 1.6, 1.6, 3000)
        out[i0:i0 + n] += crickets * ((1 - blur) * part + blur * far * (part.std() / (far.std() + 1e-9)))[:n]
    owls = np.zeros((N, 2), "f")
    for sec, k, beat, a, z, v in (("intro", 0, .2, .22, .95, -13), ("intro", 5, 2.2, 5.15, 6.5, -22), ("bridge", 3, 1.5, 5.15, 6.5, -16), ("out", 3, 2, .22, .95, -15)):
        put(owls, band(cut("1763", a, z, .3, (.05, .2))[:, None].repeat(2, 1), 300, 3000), at(S(sec, k), beat), v, .55)
    return out + owl * (owls + .7 * room(band(owls, 300, 3000), 2.6, 1.4, 3000))


def steps():
    """Long grass, one foot and then the other. It is already the tempo."""
    out = np.zeros((N, 2), "f")
    rng = np.random.default_rng(6)
    feet = events("0855", .6, .13, .3, 12, .45)
    j = 0
    for name, bars in (("intro", (1, 2, 3)), ("v1", (0, 1, 2, 3))):
        for k in bars:
            for q in range(4):
                if name == "intro" and k == 3 and q > 1:
                    continue
                y = feet[j % len(feet)]
                y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * .1
                y = .45 * np.tanh(y / .45)
                put(out, y, at(S(name, k), q) - .13 + rng.normal(0, .005), (-1.5 if q % 2 else 0) + rng.uniform(-1.5, .5), .22 * (-1) ** j)
                j += 1
    return fx(band(out, 110, 8500), bell(170, 3), shelf(4500, -4))


def rung(beats, stopped):
    """A long pull on a real bell. If it is `stopped`, somebody has picked it up."""
    first, second = mono("3299")[round(.2 * SR):round(1.22 * SR)], mono("3299")[round(.5 * SR):round(5.0 * SR)]
    n = round(beats * U * SR)
    body, fade = first.copy(), round(.05 * SR)
    ramp = np.sqrt(np.linspace(0, 1, fade, dtype="f"))
    tail_at = round(.88 * SR)  # where the clapper stops inside `second`
    while len(body) + tail_at - fade < n:
        more = mono("3299")[round(.42 * SR):round(1.22 * SR)].copy()
        body[-fade:] = body[-fade:] * ramp[::-1] + more[:fade] * ramp
        body = np.r_[body, more[fade:]]
    skip = max(0, len(body) + tail_at - fade - n)
    body = body[:len(body) - skip] if skip < len(body) - fade else body
    body[-fade:] = body[-fade:] * ramp[::-1] + second[:fade] * ramp
    y = bend(np.r_[body, second[fade:]], -.55)
    if stopped:
        y = y[:n].copy()
        y[-round(.03 * SR):] *= np.linspace(1, .12, round(.03 * SR), dtype="f")
        y = np.r_[y, y[-round(.2 * SR):] * .0]
    return trim(y / np.abs(y).max(), .002, .05)


def phone():
    """Three times it is a telephone. The rest of the time it is somebody else's guitar."""
    out = np.zeros((N, 2), "f")
    air = np.zeros((N, 2), "f")
    for sec, k, beat, beats, stop, top, v, wet, pan in (("intro", 0, 1.5, 3, False, 3200, -7, 1.3, .3), ("intro", 2, 1.5, 3.5, True, 5200, -2, .8, .12), ("p1", 1, 1.2, 2.2, False, 3800, -9, .7, .4), ("p2", 1, 1.2, 2.2, False, 3800, -9, .7, -.4),
                                                        ("out", 4, 0, 3.2, False, 3800, -4, 1.1, .2), ("out", 5, 2, .01, True, 100, -90, 0, 0)):
        if v < -60:
            continue
        y = band(rung(beats, stop)[:, None].repeat(2, 1), 380, top)
        y = fx(y, bell(483, -10, 5), bell(438, -8, 5), bell(1252, 4, 12), bell(1562, 3, 12))  # two stray partials that belong to another key; then let the bell sing over its own rattle
        y = y / np.abs(y).max()
        put(out, y, at(S(sec, k), beat), v - 6, pan)
        put(air, y, at(S(sec, k), beat), v - 6 + 20 * np.log10(wet), -pan)
    late = np.zeros_like(air)
    put(late, air[:, ::-1], .19, -9)
    put(late, air, .34, -14)  # the far trees
    lift = cut("3355", .1, .5, fade=(.003, .1))
    for sec, k, beat, v in (("intro", 3, 1, -5), ("out", 5, 0, -6), ("out", 7, 3.4, -4)):
        put(out, band(lift[:, None].repeat(2, 1), 150, 6000), at(S(sec, k), beat) - .06, v, .05)
    return out + late + .8 * room(band(air, 300, 3500), 2.8, 1.5, 3200)


MANY = [(0, 1.0, 0.0, 11, 1.0, 0.0), (0, .84, .022, 23, .8, .55), (-12, 1.12, .008, 37, .8, -.45), (0, .8, .045, 51, .6, -.75), (0, .95, -.006, 64, .7, .8)]  # octave, size, late, seed, level, where


def wire():
    """What is inside the phone: a few people a long way off, a piano in the room with them. The first time, their last
    note walks out of the receiver and into the song."""
    small, wide = np.zeros((N, 2), "f"), np.zeros((N, 2), "f")
    for turn, (part_of, k) in enumerate(TAPES):
        bar, rows = S(part_of, k), tape((part_of, k))
        if turn == 0:
            t, p, d, w, k = rows[-1][-1]
            rows[-1][-1] = (t, p, 5.4 * U, w, k)
        a = rows[0][0][0] - .4
        z = rows[-1][-1][0] + rows[-1][-1][2] + .6
        for octave, size, late, seed, v, pan in MANY:
            part = [[(t, p + octave, d * (1.12 if size < .9 and j == len(r) - 1 else 1), w, k) for j, (t, p, d, w, k) in enumerate(r)] for r in rows]
            y = sing(performance(part, a, z - a + .8, seed, late, 2.2), seed, size=size, bright=.75, open_=.95)
            y = y / (y.std() + 1e-9) * .1 * v
            put(small, y, a)
            put(wide, y, a, 0, pan)
        notes = []
        for k in range(4):
            root, mid = chord(bar + k)
            for q, f in ((0, .62), (1.5, .4), (2.5, .46)):
                if k == 3 and q:
                    continue
                notes += [(at(bar + k, q) + .012 * j, n, (3.5 if k == 3 else 1.4) * U, f) for j, n in enumerate(([root + 12] if q == 0 else []) + mid[1:])]
        y = instruments.play("piano_upright", notes, N / SR, seed=8)
        b0, b1 = round(a * SR), round(z * SR)
        y *= .055 / (y[b0:b1].std() + 1e-9)
        small += y
        wide += .7 * y
        for n_, a_, z_, k, beat, v in (("1660", .8, 1.65, 1, 2.3, .035), ("1418", 1.2, 2.6, 3, 1.8, .03)):  # somebody small is in there too
            y = cut(n_, a_, z_, 0, (.03, .3))
            y = y / (y.std() + 1e-9) * v
            put(small, y, at(bar + k, beat))
            put(wide, y, at(bar + k, beat), -2, .4)
    m = small.mean(1, keepdims=True).repeat(2, 1)
    m = np.tanh(band(m, 330, 3000, 3) * 5) / 5
    m = warp(m.astype("f"), .9, 4)
    m = fx(m, bell(900, 3, .8), bell(1900, 3, 1.0))
    t = np.arange(N) / SR
    b = S("intro", 7)
    out = np.interp(t, [at(b, .3), at(b, 3.2)], [0, 1]).astype("f")[:, None] ** 1.3
    out[t > at(S("v1", 4))] = 0
    wide = band(wide, 170, 9000)
    wide = wide + .35 * room(wide, 2.4, 1.2, 4600)
    return m * (1 - .85 * out) + 1.25 * wide * out


def old():
    """An upright in some other room that has heard the bell and knows how the rest goes."""
    a, z = S("intro", 1), S("out", 2)
    low = lambda bar, notes, f: [(at(bar) + .02 * j, n, 3.8 * U, f) for j, n in enumerate(notes)]
    tune_ = lambda bar, f: [(at(bar, q) + .006, n, d * U, f * v) for q, n, d, v in ((.5, 75, .9, .8), (1, 79, 1.4, .85), (2, 84, 2.6, 1), (4.5, 82, .9, .75), (5, 79, 3, .85))]
    rows = low(a, (44, 51, 60, 63), .42) + tune_(a, .62) + low(a + 1, (48, 55, 58, 63), .42) + [(at(a + 1, 3), 75, 1.6 * U, .4), (at(a + 1, 3.5), 79, 1.6 * U, .4)]
    rows += tune_(z, .5) + [(at(z + 2) + .02 * j, n, 4 * U, .36) for j, n in enumerate((44, 51, 60, 63))]
    y = instruments.play("piano_upright", rows, N / SR, seed=5)
    y = warp(np.asarray(y, "f"), .8, 9)
    y = fx(band(y, 90, 5200), bell(320, -2), bell(1400, 2.5, .8))
    return y + .55 * room(band(y, 200, 4200), 2.8, 1.3, 3800)


def rain():
    """It is asked for, and it comes. A tin roof, a few drops first."""
    out = np.zeros((N, 2), "f")
    rng = np.random.default_rng(7)
    a, z = at(S("bridge", 6), 3.5), at(S("bridge", 11), 2)
    x = mono("1291")[round(20 * SR):round((21 + z - a) * SR)]
    y = mono("1291")[round(60 * SR):round((61 + z - a) * SR)]
    bed = np.stack([x, y], 1)[:round((z - a) * SR)]
    bed = fx(band(bed, 260, 9000), bell(308, -5, 1.2), shelf(5000, -3))
    t = np.arange(len(bed)) / SR
    bed = bed / bed.std() * .05 * np.interp(t, [0, 1.2, 4, t[-1]], [0, .35, .8, 1])[:, None].astype("f")
    put(out, trim((.16 * np.tanh(bed / .16)).astype("f"), .01, .02), a)
    drops = events("1382", .5, .02, .3, 12, .2)
    for k, qs in ((6, (3.5,)), (7, (.5, 1.75, 3)), (8, (0, .75, 1.5, 2.5, 3.25)), (9, (0, .5, 1.25, 1.75, 2.5, 3, 3.5)), (10, (0, .5, .75, 1.25, 1.75, 2, 2.5, 2.75, 3.25, 3.5, 3.75)), (11, (0, .25, .5, .75, 1, 1.25, 1.5))):
        for j, q in enumerate(qs):
            d = drops[int(rng.integers(len(drops)))]
            put(out, bend(d, pair(S("bridge", k))[j % 2] + 5 - 81.4 if j % 3 else 82 - 81.4), at(S("bridge", k), q) - .02, rng.uniform(-9, -4) - 6, rng.uniform(-.8, .8))
    return out


def thunder():
    out = np.zeros((N, 2), "f")
    y = cut("3115", 1.15, 9.0, -1, (.05, 3.0))
    put(out, band(y[:, None].repeat(2, 1), 45, 1100), at(S("c2", 0), 3.9), -6, -.35)
    return out + .4 * room(out, 3, 1.5, 1500)


PLAYERS = dict(field=field, steps=steps, phone=phone, wire=wire, rain=rain, old=old, thunder=thunder)
