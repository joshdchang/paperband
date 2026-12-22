"""Who the players are and how each of them sits. What they play is on the page, song.txt.

A step of the key is written 1 to 7; the number after each name here is the note that 1 is for that player."""
from soundings.players import ensemble as p
from .score import SCORE as s, SHEET as page

CAPO = 3
SHAPE = {"Bb": "320003", "Bb/D": "x20003", "Ebmaj7": "x32000", "Eb": "x32010", "Gm7": "022030", "Fsus": "xx0233", "F": "xx0232", "Cm7": "x02010", "Ebm6": "x31213"}
LOW = {"Bb": "6", "Gm7": "6", "Fsus": "4", "F": "4"}
# open and wide: root and fifth below, the note of the horn (F) on top wherever the chord has it, so one bright note runs through the whole chorus
WIDE = {"Bb": [46, 53, 58, 65], "Bb/D": [50, 53, 58, 65], "Ebmaj7": [51, 58, 62, 65], "Eb": [51, 58, 63, 67], "Gm7": [43, 50, 58, 65], "Fsus": [41, 48, 53, 58], "F": [41, 48, 57, 65], "Cm7": [48, 55, 58, 63], "Ebm6": [51, 58, 60, 66]}


def fingers():
    """A close steel guitar: her feet."""
    return p.pick(s, SHAPE, page.pick("fingers", LOW), CAPO, 4, "fingers")


def strum():
    """Never the hardest of the three strengths it was recorded at: that one scrapes."""
    play = page.strum("strum")
    return p.strum(s, SHAPE, lambda bar: [(q, f * .84, *r) for q, f, *r in play(bar)], CAPO)


def ring():
    """Two electric guitars, one each side, holding whole chords. Only when she shouts. Clean: with the amp turned up they frayed under everything ("kinda scratchy")."""
    return p.ring(s, WIDE, page.ring("ring"), 2, "warm", spread=.95, push=1, bite=.15, touch="soft")


def bass():
    return p.bass(s, page.bass("bass"), sub=.7, smooth=True)


def loud(v, at_six=-27):
    """How hard, 0 to 1, as the dB a bow plays at."""
    return at_six + 22 * (v - .67)


def cello():
    return p.bowed(s, [(b, q, n, d, loud(v)) for b, q, n, d, v in page.notes("cello", 46)], high=2300)


def violin():
    """Only when it is too far to shout."""
    return p.bowed(s, [(b, q, n, d, loud(v, -28)) for b, q, n, d, v in page.notes("violin", 70)], "vn", 180, 3800, .9)


def vibes():
    """What is left of a word after it has gone."""
    return p.vibes(s, [(b, q, n, v) for b, q, n, _, v in page.notes("vibes", 70, .5)], high=6000)


def piano():
    return p.piano(s, page.chords("piano", 58, .5))


def drums():
    return p.drums(s, page.drums())


PLAYERS = dict(fingers=fingers, strum=strum, ring=ring, bass=bass, cello=cello, violin=violin, vibes=vibes, piano=piano, drums=drums)
