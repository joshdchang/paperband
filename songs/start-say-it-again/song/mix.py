from soundings.mixer import simply as mix
from . import SLUG, TITLE
from .score import SCORE
mix(SCORE, SLUG, TITLE,
    dict(bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0, chime=-3), floor=dict(cello=0), far=dict(boat=0), crowd=dict(others=0), after=dict(joiners=0)),
    dict(drums=dict(open=(-14, -8), verse=(-1, 1), hook=7.5, end=2), bass=dict(verse=-2, hook=4.5, end=0), runner=dict(open=(-1, 1), verse=-2, hook=-4, end=-6), steel=dict(verse=-7, hook=-2.5, end=-4), wide=dict(open=-7, hook=-1.5, end=-3),
         floor=dict(open=-3, hook=-5.5, end=-5), far=dict(open=-4, hook=-6, end=-6), crowd=dict(hook=-2), after=dict(hook=-5)),
    dict(verse=.5, hook=5.5), dict(open=-1.5, verse=.3, hook=.6))
