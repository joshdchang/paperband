from soundings.mixer import simply as mix
from . import SLUG, TITLE
from .score import SCORE
mix(SCORE, SLUG, TITLE,
    dict(bass=dict(bass=0), palm=dict(mutes=0), wide=dict(ring=0, chime=-2.5), keys=dict(piano=0, vibes=-5), floor=dict(cello=0), crowd=dict(others=0), after=dict(joiners=0)),
    dict(drums=dict(open=(-6, -3), verse=0, hook=7.5, end=2), bass=dict(open=-3, verse=0, hook=4.5, end=0), palm=dict(open=-4, verse=-8, hook=-7), wide=dict(verse=-8, hook=-.5, end=-3),
         keys=dict(open=0, verse=-9, hook=-4.5), floor=dict(open=(-7, -2), hook=-4.5, end=-5), crowd=dict(hook=-3.5), after=dict(hook=-4)),
    dict(verse=2.5, hook=6), dict(open=-2.5, verse=.3, hook=.6))
