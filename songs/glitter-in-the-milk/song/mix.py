"""Levels, section by section, in dB against the singer, and what happens once. soundings mix [final], then soundings records to see it beside four records."""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings import moves
from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import band, bell, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

HUM = "hum" in sys.argv  # soundings mix hum: the one without words, to sing over
BUS = dict(drums=KIT | dict(shakes=5, kick=5, clap=-2, thump=11, over=-14, hats=-90, air=-6, snare=-90), low=dict(between=0), sequence=dict(row=0, beam=0), wash=dict(pad=0), sky=dict(saws=0), glitter=dict(sparks=0), runner=dict(fingers=0), across=dict(twelve=0), strums=dict(strum=0), crying=dict(steel=0),
           after=dict(joiners=0), other=dict(hummer=0), yard=dict(morning=0), voice={"hummed" if HUM else "lead": 0}, barn=dict(door=0, stalls=0, pump=0), roll=dict(hurry=0))
# (start, end) moves through the section. A section left out is silent on that bus.
PLAN = dict(
    drums=dict(floor=6, v1=3, pre1=4, c1=7, go=7, v2=3, pre2=4, c2=7.5, rise=(-5, 4), c3=8.5, sky=8, c4=8),
    low=dict(floor=4, v1=1, pre1=2, c1=5, go=5, v2=1, pre2=2, c2=5.5, rise=(-9, 3), c3=6.5, sky=6, c4=6),
    sequence=dict(lean=(-22, -16), floor=-12, v1=-13, pre1=-10, c1=-6, go=-3, v2=-12, pre2=-8, c2=-5, rise=(-10, 2), c3=-4, sky=-3, c4=(-3, 0)),
    wash=dict(floor=-7, c1=-1, go=0, c2=0, rise=(-16, 2), c3=-5, sky=-5, c4=-4),
    sky=dict(c3=2.5, sky=3, c4=.5),
    glitter=dict(c1=-8, c2=-6, c3=-9, sky=-9, c4=-8),
    roll=dict(rise=(-17, -7)),
    runner=dict(floor=-2, v1=-3, pre1=-3, go=-4, v2=-3, pre2=-3, open=-.5, rise=(-3, -14)),
    across=dict(open=-3, rise=(-6, -24)),
    strums=dict(c1=-2.5, c2=-2.5, c3=-3, sky=-3, c4=-3),
    crying=dict(lean=(0, 1.5), floor=1.5, v1=-5, pre1=-2, c1=1, go=3, v2=-3, pre2=-2, c2=1, ask=-6, open=-.5, rise=(-3, 1), c3=2, sky=5, off=-1),
    after=dict(c1=-6, c2=-6, c3=-3, c4=-2),
    other=dict(c2=1, hum=1, rise=-2),
    yard=dict(off=-9),
    barn=dict(row=(-3, -2), lean=(-6, -11), floor=-11, v1=-10, pre1=-8, c1=-9, go=-8, v2=-9, pre2=-9, c2=-9, ask=(-13, -18), hum=-17, open=-20, rise=(-14, -11), bed=-16, c3=-7, sky=-6, c4=(-8, -3), off=(-4, -5)))
SING = dict(v1=3.2, pre1=2.6, c1=5, v2=2.4, pre2=3, c2=5.5, ask=0, hum=-3, open=2, bed=2, c3=6, sky=6, c4=6, off=-1.5)
FADE = dict(row=-1, lean=-.5, off=(-1, -2))
TONE = USUAL["tone"] | dict(row=lambda y: fx(y, bell(400, -3, .8), bell(2800, -3, .7)), pad=lambda y: fx(y, bell(350, -3, .7), shelf(6000, 1)), steel=lambda y: fx(y, bell(2300, -3.5, .9), bell(220, 1.5, .8)), strum=lambda y: fx(y, bell(220, -3), shelf(6000, 2)), fingers=lambda y: fx(y, bell(250, -3), bell(2600, 1, .7), shelf(5500, 2.5)),
                            stalls=lambda y: fx(y, bell(900, -2, .9), shelf(3500, -5)), hurry=lambda y: fx(y, shelf(3000, -4)), pump=lambda y: fx(y, shelf(500, -3)), hummed=lambda y: fx(y, bell(260, -2, .7), bell(1500, 3, .7), bell(2900, 4.5, .8), shelf(6500, 2)))
PAN = dict(fingers=-.25, twelve=.45)


def treat(x, d):
    """Her ear, or yours, is on the flank of a cow: everything outside goes away and what is left is what she hears."""
    for bus, row in d.plan.items():  # the desk only turns a player who isn't there down to -40, and lifts two guitars' idle room noise up to it: a hiss under the last silence. Here gone is gone
        for k in d.score.form:
            if k not in row:
                a, z = d.score.edges(k)
                z = d.score.N / 48000 + 1 if k == list(d.score.form)[-1] else z
                hush = d.curve(1 - np.interp(d.clock, [a, a + .35, z - .03, z], [0, 1, 1, 0]))
                for stem in BUS[bus]:
                    if stem in x:
                        x[stem] = x[stem] * hush
    for k in ("pre1", "pre2", "c4"):  # the title, and nothing behind it but the machines: it has to be heard, and the chorus needs somewhere to come from
        if k in d.score.form:
            a, z = d.score.at(d.score.S(k) + 2, 0), d.score.at(d.score.S(k) + 4)
            gone = d.curve(1 - .92 * np.interp(d.clock, [a + .1, a + .9, z - .03, z], [0, 1, 1, 0]))
            for stem in ("row", "fingers", "strum", "between", "pad", "saws", "sparks"):
                if stem in x:
                    x[stem] = x[stem] * gone
    if "off" in d.score.form:  # the machines run down behind the last chords, not in front of them
        a = d.score.at(d.score.S("off"))
        x["stalls"] = x["stalls"] * d.curve(1 - .45 * np.interp(d.clock, [a, a + 2.5], [0, 1]))
    # the steel is told from a horn by what is between 1800 and 5000 Hz: its pick, its bar. Whoever else is there moves over while it plays
    if "steel" in x:
        here = d.follow(np.sqrt((x["steel"][: len(x["steel"]) // 480 * 480].reshape(-1, 480, 2) ** 2).mean((1, 2))), .15)
        give = d.curve(.7 * np.clip(here / (np.percentile(here[here > 1e-4], 80) + 1e-9), 0, 1))
        for k in ("pad", "saws", "row", "beam", "strum", "sparks", "over"):
            if k in x:
                x[k] = x[k] - give * band(x[k], 900, 5000)
    if "v2" in d.score.form:
        moves.under(x, d, (d.score.S("v2") + 5, 3.0), 7.0, top=300, open_=.4, keep=("lead", "hummed", "hummer"))


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE, tone=TONE, pan=PAN, yields=USUAL["yields"] | dict(strum=5, row=3, steel=4, pad=3, saws=4), hall=USUAL["hall"] | dict(hummed=USUAL["hall"]["lead"], steel=.05, row=.22, stalls=.08, beam=.18, saws=.1, sparks=.2, hurry=.1), near=USUAL["near"] | dict(hummed=USUAL["near"]["lead"], stalls=.05), stops=STOPS, lead="hummed" if HUM else "lead", loud="c1", asis=("drums",), crew=("after", "other"),
            treat=treat, throw=-17, duck=dict(low=4, sequence=3, strums=2, wash=6, sky=2), clear=dict(low=5, sky=3, wash=4, sequence=5, strums=4, runner=2, barn=2), sides=.25, wide_from=125, lifts=page.lifts() | dict(lead=[(s.S(k), -1.5) for k in ("c1", "c2")], over=[(s.S("c3") + b, -2) for b in range(3, 8)]), wide=dict(strum=6, row=5, pad=5, saws=5, sparks=4, twelve=4, joiners=4, fingers=2, stalls=3))

if __name__ == "__main__":
    SLUG += "-hummed" * HUM
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""  # soundings mix pre..chorus
    with ThreadPoolExecutor(2) as c:
        full = c.submit(lambda: DESK.master(DESK.total()))
        bare = c.submit(lambda: DESK.master(DESK.total(DESK.voices))) if "final" in sys.argv else None
        y = full.result()
        DESK.export(SLUG + part, y, TITLE)
        if bare:
            DESK.export(SLUG + "-band-only" + part, bare.result(), TITLE + " (band only)")
    if "quick" not in sys.argv:  # soundings mix quick: only the song, not the figures
        if not part:
            DESK.note_form()
        DESK.report(y)
