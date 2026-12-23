"""Levels, section by section, in dB against the singer, and what happens once."""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from soundings.desk import Desk
from soundings.players.ensemble import DESK as USUAL, KIT
from soundings.sound import bell, comp, fx, shelf
from . import SLUG, TITLE
from .score import SCORE as s, SHEET as page, STOPS

BUS = dict(drums=KIT | dict(kick=9, snare=9, hats=-6, over=-3), bass=dict(bass=0), guitars=dict(left=0, right=0), wall=dict(ring=0), tower=dict(belfry=3, street=-9, ropes=0, oak=0, walls=1), door=dict(other=0), back=dict(shout=0), row=dict(four=0), voice=dict(lead=0))
PLAN = dict(drums=dict(v1=0, c1=5, v2=0, c2=5.5, cross=0, days=(-4, 1), dodge=0, unpack=7, still=7, coat=7.5, yours=8.5, you=10, again=10, hold=10, there=9.5, part=0, c3=0, home=0), bass=dict(rounds=1, v1=-1, c1=4.5, v2=0, c2=5, cross=1, days=(0, 2), dodge=1, unpack=6, still=6, coat=6, yours=7.5, you=9, again=9, hold=9, there=8, part=0, c3=-2, home=0),
            guitars=dict(rounds=.5, v1=-1, c1=1, v2=-1, c2=1.5, cross=-1.5, days=(-3, 1), dodge=-1, unpack=4, still=4, coat=4.5, yours=5.5, you=6.5, again=6.5, hold=6.5, there=5.5, part=-1, c3=0), wall=dict(c1=-3, c2=-2.5, unpack=1, still=1, coat=2, yours=2.5, you=4, again=4, hold=4, there=3, part=-3), door=dict(c2=1, unpack=4.5, still=6, coat=5, yours=6, you=6, again=6, hold=6, there=5, c3=0), back=dict(you=6, again=6, hold=6, there=6), row=dict(unpack=-3, still=-3, coat=-2, yours=-3, you=-2, again=-2, hold=-2, there=-2))
SING = dict(v1=4.2, c1=5.5, v2=3, c2=6, cross=5.5, days=2, dodge=3, unpack=8, still=10.5, coat=9, yours=10, you=7, again=7, hold=7, there=7.5, c3=5.5, home=5.5, last=-.5)
FADE = dict(open=0, last=0)

# How near the bells are, bar by bar. The first six are the loudest thing until the first chorus; when the band stops at the end there is nothing else.
BELLS = dict(belfry=[(b, -2) for k in ("c1", "c2") for b in range(s.S(k), s.S(k) + s.form[k][1])] + [(b, 8.5) for b in range(s.S("rounds") + 3)] + [(s.S("rounds", k), 6) for k in (3, 4, 5)] + [(b, 4) for b in range(s.S("v1"), s.S("v1") + 3)] + [(b, 1.5) for b in range(s.S("v1") + 3, s.S("v1") + 6)] + [(b, -2 if b < s.S("cross", 3) else -4.5) for b in range(s.S("cross"), s.S("days"))] + [(b, 4) for b in range(s.S("unpack"), s.S("part"))] + [(b, 0) for b in range(s.S("part"), s.S("c3"))] + [(b, -5.5) for b in range(s.S("c3"), s.S("home"))] + [(b, -4 if b < s.S("home") + 3 else 5) for b in range(s.S("home"), s.S("last"))] + [(b, 11) for b in range(s.S("last"), s.total)])


def treat(x, d):
    sec = lambda k, bar, more=0.: s.at(s.S(k, bar), 0) + more - d.skip / 48000
    over = lambda a, z, lo, down=.3, up=.05: d.curve(np.interp(d.clock, [a - .02, a + down, z - up, z], [1, lo, lo, 1]))
    # nobody brushes a snare under her while she is talking
    for k in ("v1", "v2", "days"):
        for stem in ("snare", "air"):
            x[stem] = x[stem] * over(sec(k, 0, .4), sec(k, s.form[k][1], -.03), 0)
    # He grabs the cymbals. What is left in the air after the last hit is the six bells and nothing else.
    for a, z in ((sec("there", 1, .5), sec("c3", 0)), (sec("cross", 0, .15), sec("days", 0))):
        for stem in ("hats", "over", "air"):
            x[stem] = x[stem] * over(a, z, 0)
    # After the loudest part he is the same man with his mouth at your ear: more chest, less hiss. Left as it was, he came out thinner there than anywhere, and was somebody else.
    if "lead" in x:
        near = d.curve(np.interp(d.clock, [sec("part", 1), sec("part", 2)], [0, 1]))
        x["lead"] = x["lead"] * (1 - near) + fx(x["lead"], bell(170, 4, .7), bell(2600, -1.5, .8), shelf(4500, -4.5)) * near
    # The line where nobody sings: the tower and the tail of the chorus make room, and the two guitars get their bodies back.
    a, z = sec("v2", 0), sec("v2", 3)
    for stem in ("belfry", "street", "ropes", "over", "hats", "ring"):
        x[stem] = x[stem] * over(a, z, .35, 1.2, .08)
    for stem in ("left", "right"):
        there = over(a, z, 0, .5, .3)
        x[stem] = x[stem] * there + 1.3 * fx(x[stem], bell(420, 5, .5), bell(1100, 3, .7), shelf(3000, -8)) * (1 - there)


DESK = Desk(s, BUS, PLAN, sing=SING, fade=FADE,
            tone=USUAL["tone"] | dict(lead=lambda y: fx(y, bell(230, 1.5, .7), bell(1200, -4, .8)), belfry=lambda y: fx(y, bell(1700, -3, .7)), ring=lambda y: fx(y, bell(3500, -1, .7), shelf(6500, -1)), street=lambda y: fx(y, shelf(1300, -12)), left=lambda y: fx(y, bell(2800, -3.5, .7), shelf(5000, -4), comp(-20, 2, 4, 90)), right=lambda y: fx(y, bell(3200, -5, .7), shelf(5000, -4), comp(-20, 2, 4, 90)), bass=lambda y: fx(USUAL["tone"].get("bass", lambda z: z)(y), bell(900, -5, .7), shelf(3000, -10))),
            yields=USUAL["yields"] | dict(left=7, right=7, ring=8, belfry=12, street=6, ropes=4), hall=USUAL["hall"] | dict(left=.05, right=.05), near=USUAL["near"] | dict(left=.08, right=.08), stops=STOPS, loud="you", asis=("drums",),
            crew=("door", "back", "row"), treat=treat, throw=-18, duck=dict(bass=2.5), clear=dict(bass=5, wall=5, guitars=2.5), sides=.3, wide_from=125, lifts=page.lifts() | BELLS | dict(hats=[(b, -2.5) for b in range(s.S("you"), s.S("part"))], over=[(b, -2) for b in range(s.S("you"), s.S("part"))], street=[(b, -2) for b in range(s.S("cross"), s.S("days"))], lead=[(b, -2.5) for b in range(s.S("c2"), s.S("c2") + 3)], left=[(b, -3) for b in range(s.S("days"), s.S("dodge"))], right=[(b, -4) for b in range(s.S("days"), s.S("dodge"))]), wide=dict(ring=4), goal=-9.8)

if __name__ == "__main__":
    DESK.build()
    part = "-part-" + DESK.part.split("..")[0] if DESK.part else ""
    with ThreadPoolExecutor(2) as c:
        full = c.submit(lambda: DESK.master(DESK.total()))
        bare = c.submit(lambda: DESK.master(DESK.total(DESK.voices))) if "final" in sys.argv else None
        y = full.result()
        DESK.export(SLUG + part, y, TITLE)
        if bare:
            DESK.export(SLUG + "-band-only" + part, bare.result(), TITLE + " (band only)")
    if not part:
        DESK.note_form()
    DESK.report(y)
