from paperband.mixer import simply as mix
from . import SLUG, TITLE
from .score import SCORE
mix(SCORE, SLUG, TITLE,
    dict(bass=dict(bass=0), bells=dict(chime=0), slide=dict(glide=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), floor=dict(cello=0), crowd=dict(others=0), after=dict(joiners=0)),
    dict(drums=dict(open=(-9, -6), verse=-1, hook=7.5, end=2), bass=dict(verse=-2, hook=4.5, end=0), bells=dict(open=0, verse=-11, hook=-6.5, end=-6), slide=dict(open=-4, hook=-7), runner=dict(open=-4, verse=-4, hook=-7, end=-6),
         steel=dict(verse=-7, hook=-3, end=-4), wide=dict(hook=-2, end=-3), floor=dict(open=-7, hook=-5.5, end=-5), crowd=dict(hook=-2.5), after=dict(hook=-4)),
    dict(verse=2, hook=6), dict(open=-2, verse=.3, hook=.6))
