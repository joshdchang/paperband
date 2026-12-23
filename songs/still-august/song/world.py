"""Bare feet on a dock, a dive, a pool heard from the bottom of it, and coming up. All real (found/SOURCES.json, CC0), and all of it on the beat: the boards are the first drum."""
import numpy as np

from soundings import SR
from soundings.sound import band, bell, comp, db, fx, put, room, shelf, silence, trim
from soundings.world.field import found
from soundings.world.foley import mono
from . import water
from .score import SCORE as s, SHEET as page

DIVES = [s.at(s.S(k)) for k in ("under", "c3")]  # the one who jumps, and at the end the other one
RUNS = [s.at(s.S(k)) for k in ("run", "again")]
JUMP = 3 * s.U  # the last board, both feet, and then a beat of nothing under them
STEPS = [q * s.U for q in (-2.03, -1.52, -1.01, -.5, 0, .5, 1, 1.5, 2, 2.5)]  # running, in eighths: within a twentieth of a second of how fast the person in the recording runs


def mono2(y):
    return np.stack([y, y], 1).astype("f")


DOCK = (.800, 1.374, 2.105, 2.755, 3.302)  # where each board begins to give, in the recording


RAN = (1.13, 1.45, 1.78, 2.1, 2.46, 2.79, 3.17, 3.52, 3.87, 4.2, 4.58)  # one unbroken run in bareB, step after step


def feet(at, skin=.55, wood=.28):
    """Somebody running barefoot, eleven steps of theirs in the order they ran them, each with all of what comes after it, on the boards of the dock. Steps picked from here and there, or cut short, were a drum, a carriage and a door."""
    out, rng, run = silence(s.N), np.random.default_rng(4), mono("bareB")
    for j, t in enumerate(at + q for q in (*STEPS, JUMP)):
        near, last = .4 + .6 * min(1, j / len(STEPS)), j == len(STEPS)
        k = band(mono2(run[round((RAN[j] - .07) * SR):round((RAN[j] + .36) * SR)]), 40, 14000)
        b = band(found("dock", DOCK[(j * 2) % 5] - .06, .6, semis=rng.uniform(-.5, .5)), 50, 9000)
        put(out, trim(k / np.abs(k).max(), .02, .09) * skin * near * (1.3 if last else 1), t - .07)
        put(out, trim(b / np.abs(b).max(), .01, .2) * wood * near * (1.1 if last else .3), t - .06)
    out = fx(band(out, 160, 14000), shelf(500, 11))  # the recording is nearly all boom, and boom is a drum: a foot is what is above it
    return out + .12 * room(band(out, 200, 6000), .5, .5, 6000)


def steps():
    """The first time on the dock beside us. The second time we are in the water and it comes down through the posts, until the last few boards."""
    a, b = feet(RUNS[0]), feet(RUNS[1])
    t = np.arange(s.N) / SR
    up = np.interp(t, [RUNS[1] - .2, RUNS[1] + 2.5 * s.U], [0, 1]).astype("f")[:, None]
    return a + 1.1 * (b * up + 1.8 * water.under(band(b, 40, 700), .2) * (1 - up))


def boards():
    """The dock is the drum of the whole song: the same five boards that somebody ran down, each with its thump and what rattles after it. Never the same one twice running."""
    out, rng = silence(s.N), np.random.default_rng(9)
    for i, e in enumerate(page.events("boards")):
        hard = int(e.what) / 9
        b = found("dock", DOCK[(i * 3) % 5] - .06, .46 if hard > .6 else .30, semis=rng.uniform(-.4, .4) + (0 if e.beat % 2 == 0 else 1.5))
        b = fx(band(b, 45, 3000 + 6000 * hard), bell(85, 4 if e.beat % 2 == 0 else -4, .8), shelf(900, 6), shelf(5000, -4), comp(-22, 2.5, 6, 90))
        put(out, trim(b / (np.abs(b).max() + 1e-9), .01, .18) * (.5 if s.section(e.bar)[0] == "v1" else .3) * hard ** 1.3, s.at(e.bar, e.beat) - .06 + rng.normal(0, .004), 0, .18 * (-1) ** i)
    return out + .22 * room(band(out, 200, 5000), .5, .5, 5000)


def splash():
    """Half a second of it as anybody on the dock would hear it, or nobody knows what it is (without its top it was an explosion), and then we are the one who jumped: the top goes, and what is left is the weight of it and the bubbles."""
    out = silence(s.N)
    y = fx(band(found("jumpB", .22, 2.6, peak=.8), 110, 13000), shelf(1200, 3))
    t = np.arange(len(y)) / SR
    shut = np.interp(t, [0, .55, 1.25, 2.4], [0, 0, 1, 1]).astype("f")[:, None]
    y = y * (1 - shut) * np.interp(t, [0, .55, 1.3], [1, .9, .3]).astype("f")[:, None] + 1.3 * band(y, 40, 520) * shut
    bub = found("209459", 2.05, 5.6, peak=.6)
    b = trim(fx(band(bub, 160, 3000), bell(300, 2)), .02, 1.0)
    for at in DIVES:
        put(out, trim(y, .002, 1.2), at - .08, -2)
        put(out, trim(b[: round(4.6 * SR)], .02, 1.5), at + .12, -7, -.15)
    return out


def drop():
    """The floor going out from under it: a low note that falls into B flat and stays a while."""
    n = round(3.2 * SR)
    t = np.arange(n) / SR
    f = 58.27 * (1 + .5 * np.exp(-t / .12))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 1.1) * np.minimum(1, t / .05)
    out = silence(s.N)
    for at in DIVES:
        put(out, trim(mono2(y * .5), .004, .5), at)
    return out


def drips():
    """Coming up: water running off somebody, close, and then only a drop or two."""
    out = silence(s.N)
    y = found("splashE", 5.68, .9, peak=.4)
    for up in (s.at(s.S("v1")),):
      put(out, trim(fx(band(y, 350, 7000), shelf(4000, -4)), .05, .5), up - .28, -9, .1)
      for t, d, g, p in ((up + .30, .32, -10, -.3), (up + .62, .55, -13, .3), (up + 1.6, 1.0, -16, -.1)):
        put(out, trim(fx(band(found("dripB", d, .16, peak=.4), 400, 6000), shelf(4000, -5)), .01, .08), t, g, p)
    return out + .4 * room(out, .9, .8, 4000)


def air():
    """The bubbles off the dive, in B flat."""
    y = sum(water.bubbles(s.N, [58, 65, 70, 74, 77, 82, 86], at) for at in DIVES)
    return .8 * y + .7 * room(y, 3.5, 1.3, 6000) + .5 * room(water.octave(y), 4, 1.3, 7000)


PLAYERS = dict(steps=steps, boards=boards, splash=splash, drop=drop, drips=drips, bubbles=air)
