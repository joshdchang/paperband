"""Everyone in one room, on one tape. It stops twice, and the third time it does not."""
import sys

import numpy as np
import pyloudnorm
from scipy.signal import resample_poly

from soundings import SR, screen
from soundings.measure import strongest
from soundings.sound import auto
from soundings.world import clicks
from soundings.rides import Rides, export, load, tame, total, warp
from soundings.sound import band, bell, comp, db, fx, limit, put, room, shelf, spread, trim
from . import SLUG, TITLE
from .score import SCORE

at, S, N, U, TOTAL = SCORE.at, SCORE.S, SCORE.N, SCORE.U, SCORE.total
DESK, METER = Rides(SCORE), pyloudnorm.Meter(SR)


def ride(x, *points):
    return auto(x, [(max(0, at(b)), g) for b, g in points])


def cut(x, bar, beats, lead=0.0):
    a = round((at(bar) - lead) * SR)
    return x[a:a + round(beats * U * SR)].copy()


def reverse(src, arrive, source_bar, beats, vol, pan=0.0, octave=False, out=None, seconds=4.0, beat=0.0):
    chord = trim(cut(src, source_bar, 5, .01), .004, .5)
    if octave:
        chord = resample_poly(chord, 1, 2, axis=0)
    y = np.pad(chord, ((0, round(4 * SR)), (0, 0))).astype("f")
    y = .35 * y + room(band(y, 240, 7800), seconds, 1.15, 6200)
    n = round(beats * U * SR)
    y = trim(y[:n][::-1].copy(), beats * U * .55, .012)
    y = band(y, 260, 9000)
    put(out, y * (db(vol) / max(strongest(y, .12), 1e-6)), at(arrive, beat) - n / SR - .012, 0, pan)


def lean_on(kick):
    """How far everything soft leans out of the way of the kick."""
    b = 240
    e = np.sqrt((kick[: len(kick) // b * b].reshape(-1, b * 2) ** 2).mean(1))
    e = np.clip(e / .22, 0, 1)
    out, v = np.zeros_like(e), 0.0
    fall = np.exp(-b / SR / .13)
    for i, q in enumerate(e):
        v = max(q, v * fall)
        out[i] = v
    return np.interp(np.arange(len(kick)), (np.arange(len(e)) + .5) * b, out).astype("f")[:, None]


def t_pick():
    y = np.zeros((N, 2), "f")
    put(y, fx(band(load("pick"), 82, 14500), bell(230, -3.4), bell(3100, 1.6), comp(-23, 2.4, 16, 130)), 0, 0, -.1)
    return y


def t_wide():
    y = np.zeros((N, 2), "f")
    for name, dip, air, late, pan in [("left", 310, shelf(5200, 1.5), 0, -.84), ("right", 420, shelf(4300, 1.0), .007, .84)]:
        put(y, fx(band(load(name).mean(1, keepdims=True).repeat(2, 1), 135, 14000), bell(dip, -2), air, comp(-24, 2.6, 12, 120)), late, 0, pan)
    return y


def t_bass():
    y = load("bass")
    return fx(y, bell(105, 3.0, .7)) * db(6) + band(np.tanh(y * 7) * .1, 300, 1600) * db(-3)


def t_snare():
    return fx(load("snare") + load("clap") * db(3.5) + load("tambourine") * db(-2), bell(210, 1.5), shelf(5200, 2.5), comp(-18, 2.4, 6, 95)) * db(-1)


TONE = dict(
    pick=t_pick, wide=t_wide,
    strings=lambda: spread(fx(band(load("strings"), 120, 9500), bell(520, -1.6), shelf(3800, 1.2)), 1.25),
    drone=lambda: fx(band(load("drone"), 220, 6500), bell(520, -3)) * db(-9.5),
    piano=lambda: fx(band(load("piano"), 60, 9000), bell(330, -1)) * db(4),
    bells=lambda: band(load("bells"), 900, 13000) * db(-1),
    whale=lambda: load("whale") * db(1),
    voice=lambda: fx(band(load("voice"), 140, 10500), bell(480, -2.6), bell(1500, 1.0), comp(-22, 2.0, 18, 140)),
    bass=t_bass,
    sub=lambda: load("sub") * db(1.5),
    kick=lambda: fx(band(load("kick"), 30, 8000), bell(78, 2.5), bell(270, -3.5), bell(3300, 2), comp(-14, 2.2, 14, 90)) * db(-.8),
    snare=t_snare,
    small=lambda: tame(load("rim") * db(6), .3),
    top=lambda: tame(load("hat") * db(12), .2) + load("shaker") * db(4),
    low=lambda: fx(load("tom") + load("mallet") * db(1.5), bell(330, -2.5)) * db(1),
    water=lambda: fx(band(load("sprinkler"), 500, 8500), shelf(4200, -4)) * db(3.5),
    crowd=lambda: fx(band(load("crowd"), 150, 7000), bell(460, -2.5), bell(1700, 1.5)),
)


def build():
    x = DESK.tones(TONE)
    pick, wide, strings, drone, piano, bells, whale, voice, bass, sub, kick, snare, small, top, low, water, crowd = x.values()
    # --- how loud everyone is, bar by bar
    ride(pick, (0, 5), (S("v1") - .1, 4.5), (S("v1") + .6, 1.8), (S("p1"), 1.2), (S("p1", 5), 1), (S("h1"), -.5), (S("post"), -1.5), (S("v2") - .05, -1.5), (S("v2"), .5),
         (S("v2", 4), 2.5), (S("v2", 7.8), 2.5), (S("p2"), .5), (S("h2"), -.8), (S("bridge"), 2.5), (S("bridge", 6), 1), (S("h3"), -1.5), (S("h4", 7), -1), (S("out", 4), 5), (TOTAL, 5))
    ride(wide, (0, 1), (S("h1"), 1.5), (S("post"), 3), (S("h2"), 2.3), (S("bridge", 6), -2), (S("bridge", 9), 1), (S("h3"), 3.2), (S("h4"), 3.6), (TOTAL, 3.6))
    ride(strings, (0, 2), (S("p1"), 2.5), (S("h1"), .5), (S("post"), 1.5), (S("h2"), 1), (S("bridge"), 1), (S("bridge", 6), 1.5), (S("h3"), 2), (S("h4"), 2.8), (TOTAL, 2.8))
    ride(sub, (0, -3), (S("p1"), -2), (S("h1") - .1, -1), (S("h1"), 0), (S("v2") - .1, 0), (S("v2"), -3.5), (S("p2"), -2), (S("h2") - .1, -1), (S("h2"), 0), (TOTAL, 0))
    ride(water, (0, -3), (4, -1), (S("figure"), 0), (S("v1"), -1.5), (S("p1"), -1), (S("h1"), -4), (S("post"), -4), (S("v2"), -1), (S("h2"), -4), (S("bridge"), -4), (S("bridge", 6), -1), (S("h3"), -4), (TOTAL, -4))
    soft = dict(pick=pick, wide=wide, strings=strings, drone=drone, piano=piano, bells=bells, whale=whale)
    hard = dict(bass=bass, sub=sub, kick=kick, snare=snare, small=small, top=top, low=low, water=water)

    # --- swells drawn backwards out of the chord that is about to arrive
    source = pick + wide + strings * db(2) + piano
    back = np.zeros((N, 2), "f")
    pull = lambda *a, **k: reverse(source, *a, out=back, **k)
    pull(S("figure"), S("figure"), 6, -21)
    for sec, big in (("h1", 0), ("h2", 1.5), ("h3", 3), ("h4", 2)):
        pull(S(sec), S(sec), 8 if sec == "h3" else 4 if sec != "h4" else 2, -20.5 + big)
        pull(S(sec, 2), S(sec, 2), 1.6, -23 + big, -.5)
        pull(S(sec, 4), S(sec, 4), 1.6, -22.5 + big, .5)
    pull(S("post"), S("post"), 3.2, -15.5)
    for b in (S("post", 3), S("post", 7), S("h3", 3), S("h4", 3)):
        for j, q in enumerate((1.5, 3.0, 4.0)):
            pull(b, b + 1, 1.35, -23.5 + j, (-.7, .7, 0)[j], octave=True, seconds=2.2, beat=q)
    pull(S("v2"), S("v2"), 2, -25, .4)
    pull(S("bridge", 4), S("bridge", 4), 4, -27, -.3)
    pull(S("bridge", 6), S("bridge", 6), 4, -25, .3)
    soft["back"] = back

    # --- one tape under everything that holds a note
    for k in ("pick", "wide", "strings", "drone", "piano", "whale"):
        soft[k] = warp(soft[k], .16, 5)

    # --- the picture stops
    still = np.zeros((N, 2), "f")
    everyone = sum(soft[k] for k in ("pick", "wide", "strings", "drone", "piano")) + bass * .5
    gates = []
    for sec, beats, seed in (("h1", 4, 3), ("h2", 12, 4)):
        t0 = at(S(sec, 7))
        length = beats * U
        y = screen.freeze(everyone, t0 + .05, length + .35, seed)
        y = band(y, 150, 8200)
        # It shivers on the beat, the way a paused tape does.
        u = np.arange(len(y)) / SR
        phase = np.mod(u, U)
        y *= (1 - .42 * np.exp(-phase / .055) * (u > .2))[:, None].astype("f")
        y = warp(y, .35, seed, slow=1 / U, quick=11)
        flick = band(np.random.default_rng(seed).normal(size=(len(y), 2)).astype("f"), 2500, 9000) * (.02 * np.exp(-phase / .02) * (u > .2))[:, None].astype("f")
        goal = strongest(everyone[round((t0 + .05) * SR):round((t0 + .5) * SR)], .2)
        y = y * (goal * db(-3.0) / strongest(y, .2)) + flick
        shape = [(0, -60), (.13, 0), (length * .75, -1), (length, -3 if sec == "h1" else -9), (length + .3, -60)] if sec == "h1" else [(0, -60), (.13, 0), (4 * U, -1.5), (length, -16), (length + .3, -60)]
        y = auto(y, shape)
        put(still, y, t0 + .06)
        put(still, clicks.button(seed), t0 + .115, -19, .1)
        gates.append((t0 + .13, at(S(sec, 8)) - .01))
    soft["still"] = still
    for k, y in list(soft.items()) + list(hard.items()):
        if k in ("still", "back", "whale", "water"):
            continue
        g = np.ones(N, "f")
        for a, b in gates:
            i, j = round(a * SR), round(b * SR)
            f = round(.03 * SR)
            g[i:j] = 0
            g[i - f:i] = np.linspace(1, 0, f)
            g[j:j + 240] = np.linspace(0, 1, 240)
        y *= g[:, None]

    # --- the room breathes in: only the word "hold" and the swell are left before each chorus
    for sec in ("h1", "h2", "h3", "h4"):
        b = S(sec)
        deep = -13 if sec != "h4" else -5
        for k, y in list(soft.items()) + list(hard.items()):
            if k not in ("back", "whale", "still"):
                a, z = round(at(b, -2.0) * SR), round(at(b) * SR) + 400
                y[a:z] = auto(y[a:z], [(0, 0), (.16, deep), (2 * U - .035, deep), (2 * U - .008, 0), (2 * U + .01, 0)])

    # --- lean on the kick
    duck = lean_on(kick)
    for k, amount in dict(pick=1.2, wide=2.6, strings=3.4, drone=5, piano=1, bells=1, whale=1.2, back=2).items():
        soft[k] = soft[k] * db(-amount * duck)
    hard["sub"] = hard["sub"] * db(-3.5 * duck)
    hard["bass"] = hard["bass"] * db(-1.5 * duck)

    # --- the voice is close; the band makes room for it
    vr = strongest(cut(voice, S("h1"), 16), .4)
    br = strongest(cut(sum(soft.values()) + sum(hard.values()), S("h1"), 16), .4)
    voice *= br / vr * db(-3.4)
    ride(voice, (0, -2.6), (S("v1"), -2.6), (S("p1"), -2.4), (S("p1", 5), -1.4), (S("h1") - .4, 0), (S("post"), 0), (S("v2") - .4, -2.6), (S("v2", 4), -3.4), (S("p2"), -2.2),
         (S("h2") - .4, 0), (S("h2", 8), 0), (S("bridge"), -4), (S("bridge", 4), -3), (S("bridge", 6.5), -.6), (S("h3") - .4, .3), (S("h4"), .6), (TOTAL, .6))
    crowd *= strongest(cut(voice, S("h4"), 16), .4) / strongest(cut(crowd, S("h4"), 16), .4) * db(-4.5)
    w = 480
    e = np.sqrt((voice[: N // w * w].reshape(-1, w * 2) ** 2).mean(1))
    e = np.convolve(np.clip(e / .05, 0, 1), np.ones(14) / 14, "same")
    room_for = np.interp(np.arange(N), np.arange(len(e)) * w, e).astype("f")[:, None]
    for k, amount in dict(pick=.8, wide=1.8, strings=1.6, drone=2.2, whale=2).items():
        soft[k] = soft[k] * db(-amount * room_for)

    # --- one hall, one small room, shared by all of them
    send = (.16 * soft["pick"] + .24 * soft["wide"] + .4 * soft["strings"] + .3 * soft["drone"] + .42 * soft["piano"] + .7 * soft["bells"] + .45 * soft["whale"]
            + .22 * soft["back"] + .25 * still + .45 * crowd + .3 * snare + .55 * small + .2 * low + .1 * top + .12 * water)
    hall = room(band(send, 190, 7600), 3.6, 1.28, 5200)
    close = room(band(.5 * pick + .5 * wide + .5 * snare + .6 * small + .3 * kick + .35 * piano + .6 * top, 160, 8500), .62, .5, 6400)
    hall *= db(-2.6 * duck)
    around = room(band(.27 * voice, 190, 7600), 3.6, 1.28, 5200) * db(1.5 - 2.6 * duck) + room(band(.4 * voice, 160, 8500), .62, .5, 6400) * db(-4)
    mix = soft | hard
    mix["voice"] = voice
    mix["crowd"] = crowd
    mix["around"] = around
    mix["hall"] = hall * db(1.5)
    mix["close"] = close * db(-4)

    # --- she says "almost" and the tape stops
    stop = at(S("h4", 7)) - .02
    a = round(stop * SR)
    b = round(at(S("out", 4) + .75) * SR)
    for k, y in mix.items():
        if k == "water":
            continue
        tail = {"hall": db(-9), "around": db(-9), "whale": 1.0}.get(k, 0.0)
        y[a:b] *= tail
        y[a - 200:a] *= np.linspace(1, tail, 200)[:, None]
    full = sum(mix.values())

    # --- what the television was playing all along
    tape = np.zeros((N, 2), "f")
    chorus = sum(v for k, v in mix.items() if k not in ("water", "back"))
    seen = trim(cut(chorus, S("h4"), 22, .02), .5, 1.6)
    put(tape, screen.television(seen, 27), at(0) - .02, 0)
    haze = room(band(np.pad(cut(mix["strings"] + mix["drone"] + mix["voice"] + 1.5 * mix["crowd"], S("h4"), 24), ((0, 5 * SR), (0, 0))), 200, 3800), 7.5, 1.6, 3000)
    haze = warp(trim(haze, 2.2, 3.5), 2.4, 12)
    haze *= db(-20) / strongest(haze, .4)
    put(tape, haze, at(0), 0)
    tv2 = trim(cut(mix["voice"] + .8 * mix["pick"], S("h1", 0), 15.6, .02), .02, .03)
    tv2 = screen.television(tv2, 44, 1.8)
    n = round(15.6 * U * SR)
    tv2[n:] = 0
    put(tape, tv2 * db(-1), at(S("out")) - .02, 0)
    tape *= db(-10)
    rewind = band(resample_poly(cut(full, S("h3"), 60).mean(1)[::-1], 1, 14), 700, 7000)
    rewind = trim(rewind[: round(2.4 * U * SR)], .05, .06)
    put(tape, screen.television(np.column_stack([rewind, rewind]), 3, .4)[: len(rewind)] * db(-13), at(S("h4", 7), 1.1), 0)
    grain = np.random.default_rng(77).normal(size=(N, 2)).astype("f")
    grain = band(grain, 900, 8200) + .5 * band(grain, 90, 500)
    grain *= db(-50)
    ride(grain, (0, 5), (4.5, 5), (6, -9), (S("h4", 6.9), -11), (S("h4", 7), 4), (S("out", 3.85), 4), (S("out", 3.9), -14), (TOTAL, -16), (TOTAL + 2.4, -60))
    ride(tape, (0, 0), (4, 1), (4.9, .5), (5.1, -6), (6.5, -13), (8.5, -45), (9, -90), (S("h4"), -90), (S("h4", 6.9), 0), (TOTAL, 0))
    tape += grain
    for t, seed, vol, down in [(.13, 9, -21, True), (stop + .012, 6, -13, True), (at(S("out")) - .09, 11, -18, False), (at(S("out", 3), 3.6), 12, -15, True)]:
        put(tape, clicks.button(seed, down), t, vol, -.12)
    mix["tape"] = tape
    return mix


def master(x, goal=-13.8):
    x = fx(band(x, 27, 19000), bell(300, -.9), bell(2600, .5), shelf(8200, 1.6), comp(-17, 1.7, 28, 160))
    x = trim(x, .05, 2.0)
    for _ in range(2):
        x = x * db(goal - METER.integrated_loudness(x.astype(float)))
        x = limit(1.35 * np.tanh(x / 1.35), -1.1, .005, .085)
    return x


if __name__ == "__main__":
    mix = build()
    y = master(total(mix))
    export(SLUG, y, TITLE)
    if "final" in sys.argv:
        export(SLUG + "-band-only", master(total(mix, ("voice", "around", "crowd"))), TITLE + " (band only)")
    print("loudness", round(METER.integrated_loudness(y.astype(float)), 1))
    for name in SCORE.form:
        a, z = (round(t * SR) for t in SCORE.edges(name))
        row = {k: 20 * np.log10(np.sqrt((v[a:z] ** 2).mean()) + 1e-9) for k, v in mix.items()}
        print(f"{name:7s} " + " ".join(f"{k}:{v:.0f}" for k, v in row.items() if v > -70))
