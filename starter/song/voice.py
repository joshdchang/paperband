"""Who sings. PLACEHOLDER: say here why she is close, or doubled, or joined, in each section. All of them are only vowels until somebody real sings it."""
from soundings.voice import close, front
from soundings.voice.front import Way
from .score import SCORE as s, TUNE

HOW = dict(verse=Way(bright=.3, open=.92, hum=2.1, presence=.45), lift=Way(bright=.5, open=.98, hum=1.5, presence=.6, twice=-15))
HARD = dict(verse=(.75, .8, .85, .7), lift=(1, .95, 1, 1.05))  # line by line: 1 is singing out, .5 is saying it to herself


def lead():
    return front.lead(s, TUNE, HOW, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def joiners():
    """Two people already holding her note and the one above as she lets go of it. He rated this higher than anything else tried."""
    return close.joiners(s, TUNE, lambda section, line: section == "verse" and line == 3)


PLAYERS = dict(lead=lead, joiners=joiners)
