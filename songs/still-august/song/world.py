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
STEPS = [q * s.U for q in (-1.01, -.5, 0, .5, 1, 1.5, 2, 2.5)]  # running, in eighths: within a twentieth of a second of how fast the person in the recording runs


def mono2(y):
    return np.stack([y, y], 1).astype("f")


DOCK = (.800, 1.374, 2.105, 2.755, 3.302)  # where each board begins to give, in the recording


RAN = (1.13, 1.45, 1.78, 2.1, 2.46, 2.79, 3.17, 3.52, 3.87, 4.2, 4.58)  # one unbroken run in bareB, step after step


def feet(at, skin=.55, wood=.28):
    """Somebody running barefoot, eleven steps of theirs in the order they ran them, each with all of what comes after it, on the boards of the dock. Steps picked from here and there, or cut short, were a drum, a carriage and a door."""
    out, rng, run = silence(s.N), np.random.default_rng(4), mono("bareB")
    for j, t in enumerate(at + q for q in (*STEPS, JUMP)):
        near, last = .4 + .6 * min(1, j / len(STEPS)), j == len(STEPS)
        k = band(mono2(run[round((RAN[j] - .07) * SR):round((RAN[j] + .35) * SR)]), 40, 14000)
        b = band(found("dock", DOCK[(j * 2) % 5] - .06, .6, semis=rng.uniform(-.5, .5)), 50, 9000)
        put(out, trim(k / np.abs(k).max(), .02, .12) * skin * near * (1.3 if last else 1), t - .07)
        put(out, trim(b / np.abs(b).max(), .01, .2) * wood * near * (1.1 if last else .3), t - .06)
    out = fx(band(out, 160, 14000), shelf(500, 11), shelf(6500, -2))  # the recording is nearly all boom, and boom is a drum: a foot is what is above it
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
        b = fx(band(b, 45, 3000 + 6000 * hard), bell(85, 4 if e.beat % 2 == 0 else -4, .8), shelf(900, 6 if hard > .85 else -6), shelf(5000, -4), comp(-22, 2.5, 6, 90))
        put(out, trim(b / (np.abs(b).max() + 1e-9), .01, .18) * .3 * hard ** 1.3, s.at(e.bar, e.beat) - .06 + rng.normal(0, .004), 0, .18 * (-1) ** i)
    return out + .22 * room(band(out, 200, 5000), .5, .5, 5000)


BLUBS = (2.60, 5.10, 6.55, 9.18)  # where single big bubbles go up, in the recording made at the bottom of a pool


def splash():
    """Somebody's whole body goes in. In the order it happens: the slap; the deep gulp a third of a second later, when the water shuts over the hole they made; spray up and falling back for as long as we are still on the dock.
    Then we are the one who jumped: the top closes over us, and big bubbles go up past our ears, one, another, a handful."""
    n = round(2.6 * SR)
    t = np.arange(n) / SR
    line = lambda x, y: np.interp(t, x, y).astype("f")[:, None]
    body = band(found("637823", .45, 2.6), 70, 14000)  # one recording, hardly touched: two at once, squeezed, with more bottom, were an explosion
    body /= np.abs(body).max()
    deep = band(found("637823", .50, 1.2, semis=-17), 35, 260)[:n]  # the gulp: the same water, slower, and only the bottom of it
    deep = np.pad(deep / np.abs(deep).max(), ((round(.16 * SR), n - len(deep)), (0, 0)))[:n]
    soft = fx(body, comp(-20, 4, .5, 60), shelf(3000, -3))  # the slap itself is a crack; the spray after it is what says water
    body = soft / np.abs(soft).max()
    y = body * line([0, .9, 1.6], [1, .85, 0]) + 1.5 * band(body, 40, 420) * line([0, 1.1, 1.8, 2.6], [0, 0, 1, 0]) + .35 * deep * line([0, .16, .3, 1.5, 2.2], [0, 0, 1, .5, 0])
    blubs = silence(round(5 * SR))
    for k, (at, when, g, side) in enumerate(zip(BLUBS, (1.25, 1.95, 2.75, 3.7), (0, -2, -5, -9), (-.25, .3, -.1, .35))):
        b = found("209459", at, .62, peak=.8, semis=(0, 3, -2, 5)[k])
        put(blubs, trim(fx(band(b, 110, 3500), bell(450, 3, .8)), .02, .15), when, g, side)
    out = silence(s.N)
    for at in DIVES:
        put(out, trim(y.astype("f"), .001, .5), at - .06, -1 if at == DIVES[0] else -1)
        put(out, blubs, at, -7)
    return out


def drop():
    """The floor going out from under it: a low note that falls into C and stays a while."""
    n = round(3.2 * SR)
    t = np.arange(n) / SR
    f = 65.41 * (1 + .5 * np.exp(-t / .12))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 1.3) * np.minimum(1, t / .45) ** 1.5
    out = silence(s.N)
    for at in DIVES:
        put(out, trim(mono2(y * .4), .004, .5), at + .2)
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
    """The bubbles off the dive, in C."""
    y = sum(water.bubbles(s.N, [60, 67, 72, 76, 79, 84, 88], at) for at in DIVES)
    return .8 * y + .7 * room(y, 3.5, 1.3, 6000) + .5 * room(water.octave(y), 4, 1.3, 7000)


PLAYERS = dict(steps=steps, boards=boards, splash=splash, drop=drop, drips=drips, bubbles=air)
