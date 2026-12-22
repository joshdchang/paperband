"""Levels, section by section, in dB against the singer. soundings mix [final]

The one thing only this mix does: everything held (pads, bows, guitar echoes) hangs from the swing. It leans left on the bar where the swing is
there, right where it is back, is bright and quick through the bottom and dull at the top, and leans further as she goes higher."""
import json
import sys

import numpy as np
import soundfile as sf

from soundings import BUILD
from soundings.desk import GONE, Desk  # noqa: F401
from soundings.sound import band, bell, comp, db, fx, shelf
from . import SLUG, TITLE
from .score import SCORE, TUNE

s = SCORE
# Summed before the desk opens, so that a mix of the whole song stays small in memory. dB as recorded.
SUMS = dict(kit=dict(snare=-1, hat=1, clap=-8, rim=0, tambourine=-7, tom=-1, can=-9, rope=-8, ball=-11, wheel=-8, cymbals=-7, bigsnare=-3, bigtoms=-3),
            around=dict(place=-3, swing=-3, feet=0, moments=0, other=0))
BUS = dict(drums=dict(kick=0, kit=0),
           bass=dict(bass=0), guitars=dict(mutes=0, crunch=1, strum=-1), keys=dict(piano=0, bells=2, air=-3, bows=-4), far=dict(below=2, swell=-6),
           crew=dict(twins=0, pair=-3, crowd=0, fallen=1, join=-4), voice=dict(lead=0), world=dict(around=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(open=(-12, -4), verse=(-4, -1), hook=4, ohs=4, two=2, pre=(0, 3), hook2=4.5, push=(2, 5), spiral=(-8, 3), hook3=5, coda=5),
    bass=dict(hook=1.8, ohs=2, two=.5, pre=(-4, 1), hook2=2.8, push=(-1, 2), hook3=3.4, coda=3.2, end=-6),
    guitars=dict(open=(-12, -5), verse=(-7.5, -5.5), hook=.3, ohs=-1.5, two=-5, pre=(-6, -1.5), hook2=1, push=(-3, 0), inside=(-11, -10), spiral=(-9, -4), hook3=1.5, coda=1.2),
    keys=dict(open=(-5, -5), verse=(-9, -7), hook=-3, ohs=-2, two=-8, pre=(-7, -3), hook2=-2.5, push=(-4, -1), inside=(-12, -10), spiral=(-9, -4), hook3=-2, coda=-1.5, end=(-5, -9)),
    far=dict(inside=(-2, -1), spiral=(-2, 2)),
    crew=dict(verse=-9, hook=-6, ohs=0, two=GONE, pre=-5, hook2=-4, push=-5, inside=(-8, -5), spiral=(-10, -4), hook3=-2, coda=0),
)
SING = dict(verse=1.2, hook=1.6, ohs=.4, two=1.1, pre=1.8, hook2=2.3, push=3, inside=.5, spiral=1.7, hook3=3.4, coda=2.8, end=-.5)
FADE = dict(open=(-4.5, -2), verse=(-3, -2), hook=-.6, ohs=-.4, two=-1.5, pre=(-2, 0), hook2=.6, push=(-.5, 1), hang=-3, inside=(-4, -3), spiral=(-4, 0), hook3=1.5, coda=1.5, end=-3)


def wide(y, late):
    """One guitar into two: the other side a few milliseconds behind and a little darker."""
    out = y * np.array([1, .25], "f")
    n = round(late * 48000)
    out[n:, 1] += band(y[:, 0], 60, 9000)[:-n]
    out[n:, 0] -= .12 * y[:-n, 0]
    return out


TONE = dict(lead=lambda y: fx(y, bell(1150, -2.5, 1.1), bell(3200, 2.5, .8), shelf(7000, 3)), twins=lambda y: fx(y, bell(260, -4), bell(1150, -2), shelf(4000, 3)), fallen=lambda y: fx(y, bell(320, -3), bell(1500, 2)),
            crunch=lambda y: fx(band(y, 110, 9000), bell(330, -3.5, .8), bell(2000, -2.5, .9), shelf(5000, 2)), strum=lambda y: wide(fx(band(y, 220, 16000), shelf(6000, 4)), .017), air=lambda y: fx(band(y, 160, 12000), bell(350, -3)), kit=lambda y: fx(y, shelf(6500, 3.5)), kick=lambda y: fx(y, bell(48, 5.5, .8), bell(3200, 2)),
            bass=lambda y: fx(y, bell(44, 7, .7)), mutes=lambda y: fx(y, bell(1400, -2, .8), shelf(5000, 3)), pair=lambda y: fx(y, bell(320, -4)))
PAN = dict(piano=.12)
YIELDS = dict(mutes=5, crunch=7, strum=5, piano=6, bells=4, air=5, bows=4, swell=2)
HALL = dict(lead=.12, twins=.18, pair=.25, crowd=.3, fallen=.28, kit=.07, piano=.16, bells=.2, mutes=.1, bows=.25, air=.1, join=.4)
NEAR = dict(lead=.1, twins=.18, crowd=.2, piano=.12, kit=.12, strum=.1, crunch=.08)
V, P, X = s.S("verse"), s.S("pre"), s.S("spiral")
STOPS = [(V + 11, 1.5, 6.5), (P + 5, 1.45, 2.55), (X + 5, 2.2, 1.8)]  # waiting for the shoe; the top of the second climb; the last word before the last hook
LEAN = dict(open=(.2, .5), verse=(.35, .35), hook=.45, ohs=.5, two=.4, pre=(.5, .8), hook2=.55, push=(.7, 1), inside=-.8, spiral=(-.8, .6), hook3=.65, coda=.65, end=(.5, .15))


def hang(x, desk):
    """The pendulum. angle -1 is there (left), 1 is back (right); a swing is quickest at the bottom."""
    t = desk.clock
    bar = np.interp(t, s._t, np.arange(len(s._t)))
    angle, quick = -np.cos(np.pi * bar), np.abs(np.sin(np.pi * bar))
    lean = desk.by_section(LEAN, ready=.3, out=.3)
    left, right = np.sqrt(np.clip(1 - lean * angle, 0, 2)), np.sqrt(np.clip(1 + lean * angle, 0, 2))
    sides = np.concatenate([desk.curve(left), desk.curve(right)], 1)
    for k in ("air", "bows", "swell"):
        dull = band(x[k], 40, 900, 1)
        x[k] = (dull + (x[k] - dull) * desk.curve(.45 + .85 * quick)) * sides
    x["mutes"] = x["mutes"] * sides ** .6
    # low notes darker, the very top ones rounder, as a throat does it: without this the run-up to the hook buzzes
    low, top = np.zeros(len(t)), np.zeros(len(t))
    for name, row in TUNE:
        for at, p, long, *_ in row:
            here = (t >= at - .01) & (t < at + long)
            low[here] = np.clip((62 - p) / 5, 0, 1) * (6.5 if name in ("hook", "hook2", "hook3", "coda", "push") else 2.5)
            top[here] = np.clip((p - 67) / 4, 0, 1) * 4.5
    ease = np.hanning(13) / np.hanning(13).sum()
    low, top = np.convolve(low, ease, "same"), np.convolve(top, ease, "same")
    for k in ("lead", "twins"):
        x[k] = x[k] - band(x[k], 850, 3200, 1) * desk.curve(1 - db(-low)) - band(x[k], 1900, 5200, 1) * desk.curve(1 - db(-top))




def presum():
    for name, inside in SUMS.items():
        out = BUILD / f"parts/{name}.wav"
        sign = json.dumps(inside)
        note = BUILD / f"parts/{name}.json"
        parts = {k: BUILD / f"parts/{k}.wav" for k in inside}
        if out.exists() and note.exists() and note.read_text() == sign and all(p.stat().st_mtime < out.stat().st_mtime for p in parts.values()):
            continue
        y = sum(np.float32(db(g)) * sf.read(parts[k], dtype="float32", always_2d=True)[0] for k, g in inside.items())
        sf.write(out.with_suffix(".new"), y, 48000, subtype="FLOAT", format="WAV")
        out.with_suffix(".new").replace(out)
        note.write_text(sign)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="hook2", goal=-10.6, throw=-12, duck=dict(bass=3, guitars=1.5, keys=1.5), treat=hang)

if __name__ == "__main__":
    presum()
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG, y, TITLE)
    DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv:
        DESK.export(SLUG + "-band-only", DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
