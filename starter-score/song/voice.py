"""Who has the lead. Nobody sings: it is an instrument, and it stands where a singer would, because every other level in mix.py is set against it.

Any instrument will do, by name: soundings instruments. A saxophone, a clarinet or a flute breathes; a cello or a pedal steel slides; a felt piano says it and lets go. Ask how many people could carry this
tune for the whole length without anybody tiring of them, and hand it over when the answer is no: two rows on the page, two players here, and the second one in the bus called after in mix.py."""
from soundings import ensemble as p
from .score import SCORE as s, SHEET as page


def lead():
    return p.on(s, "saxophone", page.notes("lead", 60, .55), who="lead")


PLAYERS = dict(lead=lead)
