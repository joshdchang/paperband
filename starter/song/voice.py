"""Who sings. PLACEHOLDER: say here why she is close, or doubled, or joined, in each section."""
from paperband.voice import close
from paperband.voice.lead import sung_by
from .score import SCORE as s, TUNE

# section: (how bright, how open, how much hum in it, how much chest, seconds behind the beat)
HOW = dict(verse=(.26, .9, 2.3, .16, .003), lift=(.5, .97, 1.5, .24, -.002))
HARD = dict(verse=(.75, .8, .85, .7), lift=(1, .95, 1, 1.05))  # line by line: 1 is singing out, .5 is saying it to herself


WHO = "hum"  # who has the lead: hum (only vowels), said (the words near a whisper), or the words sung by tenor boy deep uncle rough him | treble girl alto high aunt gran


def lead(who=WHO):
    return sung_by(who, s, TUNE, HOW, vary=.55, reach=.032, touch={(k, j): v for k, row in HARD.items() for j, v in enumerate(row)})


def hummed():
    """The one without words, for somebody to sing over: paperband mix hum."""
    return lead("hum")


def joiners():
    """Two people already holding her note and the one above as she lets go of it. He rated this higher than anything else tried."""
    return close.joiners(s, TUNE, lambda section, line: section == "verse" and line == 3)


PLAYERS = dict(lead=lead, hummed=hummed, joiners=joiners)
