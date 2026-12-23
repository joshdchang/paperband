from soundings.mixer import simply as mix
from . import SLUG, TITLE
from .score import SCORE
mix(SCORE, SLUG, TITLE,
    dict(bass=dict(bass=0), steel=dict(strum=0), runner=dict(fingers=0), wide=dict(ring=0), keys=dict(piano=0), floor=dict(cello=0), crowd=dict(others=0), after=dict(joiners=0)),
    dict(drums=dict(bare=(-7, -1), hook=8, end=2), bass=dict(hook=4.5, end=0), steel=dict(open=0, bare=-2, hook=-2, end=-3), runner=dict(hook=-7), wide=dict(hook=-1, end=-2), keys=dict(bare=-9, hook=-4, end=-5),
         floor=dict(bare=-7, hook=-5, end=-4), crowd=dict(hook=-2.5), after=dict(bare=-8, hook=-4)),
    dict(bare=1, hook=5.8), dict(open=-.5, bare=-.5, hook=.6))
