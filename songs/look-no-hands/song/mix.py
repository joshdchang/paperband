"""Levels, section by section, in dB against the singer. soundings mix [final]"""
import sys

import numpy as np
from soundings.desk import Desk
from soundings import SR
from soundings.sound import band, bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, STOPS

A, S = s.at, s.S
BUS = dict(
    drums=dict(kick=0, snare=-8, toms=-7, hat=-10, cym=-15, over=-16, clap=-2, tamb=-16),
    bass=dict(bass=0), wheel=dict(card=0), guitars=dict(pick=1, pluck=1.3, ringr=-1.5, spark=-3, swell=-6), keys=dict(blocks=-3, floor=0),
    house=dict(house=0), crew=dict(twins=0, above=-1, crowd=0), chest=dict(low=0), voice=dict(lead=0),
    lawn=dict(sprinkler=-4), bike=dict(tick=-9, spin=-3), world=dict(street=-2, things=0))
PLAN = dict(
    drums=dict(verse=(-7, -2), pre=(-1, 2), chorus=5, turn=5.5, verse2=1.5, pre2=(1.5, 3), chorus2=5.5, coast=-3, roll=(-10, 3), chorus3=6, last=6.3, end=-2),
    bass=dict(chorus=-1, turn=0, verse2=-4, pre2=-3, chorus2=0, coast=0, chorus3=1, last=1, end=-2),
    wheel=dict(open=(-22, -5), verse=.5, pre=(1, 2), chorus=3.5, turn=3.5, verse2=.5, pre2=(1, 2), chorus2=3.5, coast=(1, -14), roll=(-24, 1.5), chorus3=3.5, last=3.5, end=-4),
    guitars=dict(open=(-22, -11), verse=(-6, -4), pre=(-4, -2.5), chorus=-1, turn=0, verse2=-3.5, pre2=(-3, -1.5), chorus2=-.5, coast=(-1, -10), hill=-7, roll=(-9, -.5), chorus3=.5, last=.5, end=(-3, -12)),
    keys=dict(verse=(-20, -14), pre=(-13, -10), chorus=-6.5, turn=-6, verse2=-11, pre2=-8.5, chorus2=-6, coast=(-10, -14), hill=(-22, -15), roll=(-12, -4), chorus3=-5, last=-5, end=(-12, -20)),
    house=dict(open=-10, hill=-11),
    chest=dict(verse=-3.5, pre=-4, chorus=-5, verse2=-3.5, pre2=-4, chorus2=-5, hill=-10, roll=-7, chorus3=-5, last=-5, end=-3),
    crew=dict(pre2=-13, chorus=-7, turn=-1, chorus2=-4.5, roll=-9, chorus3=-3.5, last=-2.5),
)
SING = dict(verse=0, pre=.4, chorus=1.6, verse2=.4, pre2=.6, chorus2=1.9, hill=-1.6, roll=(0, 1.4), chorus3=2.2, last=2.2, end=-3.5)
SING = {k: v if not isinstance(v, tuple) else sum(v) / 2 for k, v in SING.items()}
FADE = dict(open=-2, verse=(-2.6, -1.8), pre=(-1.6, -.8), chorus=0, turn=0, verse2=-1.2, pre2=-.6, chorus2=.3, coast=(0, -2), hill=(-3, -2), roll=(-2.5, -.4), chorus3=.8, last=.9, end=-1.5)
TONE = dict(
    bass=lambda y: fx(band(y, 32, 700), bell(75, 2, .8), bell(190, -3, .8)), card=lambda y: fx(y, bell(48, 3, .8), bell(190, -3, .8), bell(900, -3, .7)),
    clap=lambda y: fx(band(y, 250, 12000), bell(1100, -2.5, .8)),
    lead=lambda y: fx(y, bell(280, -3, .8), bell(1150, -1.5, .9), bell(3000, 2, .8), shelf(7000, 3)), twins=lambda y: fx(y, bell(320, -4), shelf(4000, 2)), above=lambda y: fx(y, bell(320, -4), shelf(4000, 1)),
    low=lambda y: fx(y, bell(170, 2, .8), bell(400, -2.5, .9)),
    crowd=lambda y: fx(y, bell(300, -3), shelf(4000, 1)), pluck=lambda y: fx(band(y, 170, 9000), bell(420, -3, .7), bell(2600, 2, .8)), ringr=lambda y: fx(band(y, 200, 10000), bell(500, -4, .7), shelf(4500, 2)),
    tick=lambda y: fx(y, bell(3500, -2, .7), shelf(5500, -5)),
    kick=lambda y: fx(y, bell(52, 5, .7), bell(320, -5), bell(3500, 3)), snare=lambda y: fx(y, bell(190, 2), bell(4500, 2)), hat=lambda y: fx(band(y, 300, 16000), shelf(8000, 2)))
YIELDS = dict(bass=3, clap=2, pick=3, pluck=3, ringr=4.5, spark=3, swell=2, floor=4, blocks=3.5, card=2, tick=4, things=3)
HALL = dict(lead=.10, low=.05, twins=.17, above=.22, crowd=.28, pick=.12, pluck=.12, ringr=.22, spark=.18, swell=.30, house=.45, floor=.15, blocks=.10, snare=.11, clap=.13, cym=.05, toms=.10, card=.03, tick=.12, sprinkler=.10)
NEAR = dict(lead=.09, twins=.2, crowd=.2, pick=.12, pluck=.10, ringr=.14, snare=.16, hat=.06, clap=.18, kick=.03, blocks=.1, sprinkler=.1, bass=.04)
PAN = dict(pick=.12, spark=-.18)


def hands(x, desk):
    """There goes the left one: the left side of the whole band stops. There goes the right one."""
    w = desk.score
    A, S = w.at, w.S
    t = np.arange(w.N) / SR
    mine = [k for k in x if k not in ("lead", "low", "twins", "above", "crowd", "things", "street", "tick", "spin", "throw")]
    for sec, bl, br, q in (("pre", 4, 5, 1.7), ("pre2", 4, 5, 1.7), ("roll", 12, 14, 1.7)):
        if sec not in w.form:
            continue
        a, b = A(S(sec, bl), q), A(S(sec, br), q)
        z = desk.score.edges(sec)[1] - .012
        l = np.interp(t, [a - .01, a + .03, z, z + .004], [1, 0, 0, 1]).astype("f")
        r = np.interp(t, [b - .01, b + .03, z, z + .004], [1, 0, 0, 1]).astype("f")
        i = slice(max(0, round((a - .1) * SR)), round((z + .1) * SR))
        for k in mine:
            if k == "card" and sec == "roll":
                continue  # the wheel is not in her hands
            x[k][i, 0] *= l[i]
            x[k][i, 1] *= r[i]
    # rolling down the hill the ticks get out of her way as they turn into a note
    if "roll" in w.form:
        i = slice(round(A(S("roll")) * SR), round(A(S("roll") + 18) * SR))
        u = np.linspace(0, 1, i.stop - i.start, dtype="f")[:, None]
        soft = band(x["tick"][i], 140, 1900)
        x["tick"][i] = (x["tick"][i] * (1 - u) + soft * u) * 10 ** (-8 * np.clip(u * 1.5, 0, 1) / 20)
        # and the note they turn into starts out muffled, so that the chorus is where it opens
        x["card"][i] = x["card"][i] * (1 - np.sqrt(u)) + band(x["card"][i], 34, 900) * np.sqrt(u)
    # no hands: whatever is played by hand lets go for those bars. Only the feet and the wheel carry on. By the last chorus nobody lets go, except once.
    held = [k for k in ("pluck", "ringr", "pick", "spark", "swell", "blocks", "tamb") if k in x]
    for sec, which in (("chorus", (0, 4, 8, 12)), ("chorus2", (0, 4, 8, 12)), ("last", (4,))):
        for bar in which if sec in w.form else ():
            a, z = A(S(sec, bar), 1.92), A(S(sec, bar + 2)) - .02
            i = slice(round((a - .05) * SR), round((z + .05) * SR))
            g = np.interp(t[i], [a - .02, a + .05, z, z + .006], [1, 0, 0, 1]).astype("f")[:, None]
            for k in held:
                x[k][i] *= g
    # the front room is across the road, and she rides past it
    y = x["house"]
    if "hill" in w.form:  # and from the hill it is a long way down
        h = slice(round(A(S("hill")) * SR), round((A(S("roll")) + 3) * SR))
        y[h] = band(y[h], 90, 4200)
    if "open" not in w.form:
        return
    a, b = A(S("open", 1)), A(S("verse"))
    pan = np.interp(t, [a, b], [.85, -.75]).astype("f")
    near = np.interp(t, [a, (a + b) / 2, b], [.35, 1, .5]).astype("f")
    i = slice(0, round((b + 3) * SR))
    m = band(y[i], 220, 3400).mean(1)
    y[i] = (m * near[i])[:, None] * np.stack([np.sqrt(1 - pan[i]), np.sqrt(1 + pan[i])], 1)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=YIELDS, hall=HALL, near=NEAR, stops=STOPS, loud="chorus3", asis=("drums", "world", "lawn", "bike"),
            crew=("crew", "chest"), duck=dict(bass=5, wheel=5, guitars=1.2, keys=1.5), treat=hands, throw=-14)

if __name__ == "__main__":
    DESK.build()
    y = DESK.master(DESK.total())
    DESK.export(SLUG + ("-part-" + DESK.part.split("..")[0] if DESK.part else ""), y, TITLE)
    if not DESK.part:
        DESK.note_form()
    DESK.report(y)
    if "final" in sys.argv or "band" in sys.argv:
        DESK.export(SLUG + "-band-only" + ("-part-" + DESK.part.split("..")[0] if DESK.part else ""), DESK.master(DESK.total(DESK.voices)), TITLE + " (band only)")
