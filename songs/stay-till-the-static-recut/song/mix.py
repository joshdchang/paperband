"""Levels. The first version's players keep the balance they had with each other; everybody new, and she, are set against them section by section.
soundings mix [final]"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pyloudnorm
import soundfile as sf

from soundings import SR
from soundings.sound import band, db, limit, room, trim
from soundings.desk import Desk
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .cut import TRACKS
from .score import LOST, SCORE as s, STOPS

BUS = dict(old=dict(guitars_=-1.5, strings_=-1.5, wood_=-1.5, floor_=-1.5, ends_=-1.5), kit=dict(kick=3, kit=0), push=dict(push=0), steel=dict(strum=0), answers=dict(violin=0, lamp=-3), feet=dict(walk=0, snow=-8), fills=dict(fill=0),
           voice=dict(lead=0), crowd=dict(others=0, everybody=0), after=dict(joiners=0))
# dB against her, (start, end) moves through the section, left out is silence
PLAN = dict(
    kit=dict(c3=-14, everyone=(-2.5, 1.5)),
    push=dict(everyone=(.5, 2.5)),
    steel=dict(c3=(-9.5, -7), everyone=(-6, -4), home=-10),
    answers={"v2": -11, "everyone": -13},
    feet={"v2": -9, "steps": (-12, -8)},
    fills=dict(everyone=-3, c3=-5),
    crowd={"c2": -5, "they hum": (-3, -1.5), "everyone": (-6.5, -2.2)},
    after=dict(c1=-13, c2=(-9, -8), c3=-8),
)
SING = {"v1": -7.2, "c1": -3.4, "name": -6.6, "v2": -5.6, "lamps": -4, "c2": -3.4, "they hum": -2, "bridge": -7, "steps": -7.4, "c3": -1.4, "everyone": -1.2}
FADE = {"c1": -1.2, "name": -.5, "c2": -.4, "they hum": .2, "bridge": -.6, "steps": (-1, 0), "c3": .6, "everyone": (-1.4, .8)}
TONE = dict(others=lambda y: fx(y, bell(400, -3, .7)), everybody=lambda y: fx(y, bell(450, -4, .6)), strum=lambda y: fx(y, bell(260, -2), bell(3000, -2, .7), shelf(5500, -3)))
YIELDS = dict(guitars_=3, strings_=4.5, wood_=2, strum=5, violin=2, lamp=2, everybody=3.5, others=2.5, joiners=2)
HALL = dict(lead=.17, others=.3, everybody=.26, joiners=.4, kit=.1, strum=.06, fill=.12)
NEAR = dict(lead=.13, others=.2, everybody=.18, joiners=.15, strum=.12, kit=.08, kick=.04, push=.03)
STAYS = {"lead", "fill", "walk", "snow"}


def treat(x, d):
    """Two places where almost everybody leaves. "Stay till the static takes the song, I'll hum the part that's gone": what is left is one small
    clean guitar, further off with every bar, like a car radio down the road, and she hums what is missing. And "I'd count ten steps", which is
    her and her feet until she turns round and the lights are on. No distortion in either: the first try was heard as a machine growling."""
    def leave(a, z, out, back, left=()):
        p, q = round((a - .1) * SR), round((z + .3) * SR)
        t = np.arange(q - p, dtype="f") / SR + p / SR
        gone = np.interp(t, [a, a + out, z - back, z], [0, 1, 1, 0])
        for k in x:
            if k not in STAYS:
                x[k][p:q] *= (1 - gone * (1 - db(dict(left).get(k, -60)))).astype("f")[:, None]
        return p, q, t, gone
    for name, bar in LOST:
        a, z = s.at(s.S(name, bar), -.6), s.at(s.S(name, bar + 2), -.02)
        p, q = round((a - .1) * SR), round((z + .3) * SR)
        far = x["guitars_"][p:q] + .6 * x["wood_"][p:q]
        far = band(far, 260, 3400).mean(1)
        p, q, t, gone = leave(a, z, .5, .02)
        far = (far * gone * db(np.interp(t, [a, a + .6, z], [2, 1, -11]))).astype("f")
        far = np.stack([far, .6 * far], 1)
        x["guitars_"][p:q] += far + .5 * room(far, .5, .5, 3400)
    leave(s.at(s.S("v2", 4), -.1), s.at(s.S("v2", 6), 2.95), .35, .06, dict(guitars_=-15, strings_=-8, wood_=0, floor_=-9, violin=0, lamp=0).items())


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, asis=("kit", "feet"), duck=dict(push=2.0, steel=1.5), loud="everyone", throw=-17, treat=treat, crew=("crowd", "after"))


def console(x):
    """The first version's own desk: the radio kept in the distance, the very top opened with the room."""
    y = fx(x, bell(265, -1.45, 1.32), bell(1230, 0.95), shelf(9300, 3.42))
    return (y + 0.29 * fx(band(y, 68, 14300), comp(-23, 3.35, 17, 184))) * db(-1.4)


def master(x, goal):
    """And its own last step, so the opening he loves and the rest come off the same machine."""
    x = trim(fx(band(x, 29, 18400), bell(340, -0.7), shelf(7600, 0.8), comp(-16, 1.54, 27, 172)), 0.134, 1.9)
    x *= db(goal - pyloudnorm.Meter(SR).integrated_loudness(x))
    return limit(1.27 * np.tanh(x / 1.27), -1.6, 0.006, 0.092)


def whole(leave=()):
    y = master(console(DESK.total(leave)), -13.6)
    first = sf.read(TRACKS / "whole/mix.flac", dtype="float32", always_2d=True)[0] if not leave else None
    if first is not None:  # the opening is the one he called so so pretty: the very same file, at the level of the rest
        a, z = round(17.6 * SR), round(19.4 * SR)
        g = np.sqrt((y[8 * SR: 17 * SR] ** 2).mean() / (first[8 * SR: 17 * SR] ** 2).mean())
        print(f"opening moved {20 * np.log10(g):+.1f} dB")
        m = (np.sin(np.linspace(0, np.pi / 2, z - a, dtype="f")) ** 2)[:, None]
        y[:a] = first[:a] * g
        y[a:z] = first[a:z] * g * (1 - m) + y[a:z] * m
    return y


if __name__ == "__main__":
    DESK.build()
    jobs = [((), "", "")] + ([(tuple(DESK.voices) + ("ends_",), "-band-only", " (band only)")] if "final" in sys.argv else [])
    with ThreadPoolExecutor(2) as c:
        done = list(c.map(lambda j: whole(j[0]), jobs))
    for y, (_, tail, name) in zip(done, jobs):
        DESK.export(SLUG + tail, y, TITLE + name)
    DESK.note_form()
    DESK.report(done[0])
