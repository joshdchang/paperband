from paperband.mixer import simply as mix
from . import SLUG, TITLE
from .score import SCORE
mix(SCORE, SLUG, TITLE,
    dict(bass=dict(bass=0), runner=dict(fingers=0), steel=dict(strum=0), wide=dict(ring=0), floor=dict(cello=0, violin=-2), top=dict(vibes=0), crowd=dict(others=0), after=dict(joiners=0)),
    dict(drums=dict(open=(-7, -3), verse=(0, 3), hook=8, end=2), bass=dict(verse=-2, hook=4.5, end=0), runner=dict(open=-3, verse=-2, hook=-5, end=-6), steel=dict(verse=-6, hook=-2, end=-4), wide=dict(hook=-1, end=-3),
         floor=dict(open=1, hook=-4.5, end=-5), top=dict(open=-8, hook=-9), crowd=dict(hook=-3), after=dict(hook=-4)),
    dict(verse=.5, hook=5.5), dict(open=-1.5, verse=.3, hook=.6))
