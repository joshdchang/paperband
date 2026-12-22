"""Never Came Down. A kid swings so high she goes over the bar, and the song turns inside out; the shoe she kicked off in verse one lands in the last second.

First ten seconds: a real playground swing squeaks there and back, two bars each way, and the band climbs on. The shoe was somebody else's: "you never came down… and I've still got the other one." Hook: three quick notes from the
same low place, then a leap that lands somewhere new, the way a swing does. Every "down" goes up. Bridge: over the bar, and from up there the band is tiny
and far down, still playing, while she sings the hook at half its speed. The chords go once round the circle of fourths slowly, and then again
at twice the speed, and that is the fall. Last five seconds: an empty swing, "down" finally goes down, and the shoe lands.

One cell runs through everything: da-da-da DAA (three eighths, then the beat). Nothing jazzy: straight eighths, plain triads."""
from soundings.voice import mouth
from soundings.score import L as _line
from soundings.score import Score, moved  # noqa: F401

K = -5  # everything is written in D and sounds in A: low enough to be somebody talking to somebody


def L(*row):
    *notes, stop = row
    return _line(*((q, p + K, w) for q, p, w in notes), stop)


SAY = {"pen": "eh", "nies": "ee", "bod": "uh", "y's": "ee", "cous": "uh", "o": "oh", "kicked": "ih", "wait": "ei", "ed": "ih", "nev": "eh", "er": "er", "past": "ae", "porch": "aw",
       "pines": "ai", "map": "ae", "runs": "uh", "lines": "ai", "oth": "uh", "moths": "aw", "church": "er", "park": "ah", "cream": "ee", "truck": "uh", "went": "eh", "play": "ei", "that": "ae",
       "song": "aw", "moth": "uh", "singing": "ih", "n't": "ih", "yet": "eh", "kick": "ih", "street": "ee", "small": "aw", "lean": "ee", "trees": "ee", "poles": "oh", "roofs": "oo", "off": "aw",
       "stars": "ah", "loose": "oo", "chains": "ei", "slack": "ae", "barn's": "ah", "owl": "au", "pond's": "ah", "frog": "aw", "light's": "ai", "moon's": "oo", "coat": "oh", "puts": "uu", "fit": "ih",
       "sea's": "ee", "shell": "eh", "shell's": "eh", "coat's": "oh", "tree": "ee", "tree's": "ee", "seed": "ee", "seed's": "ee", "bird's": "er", "bell's": "eh", "town's": "au", "town": "au",
       "sound": "au", "un": "uh", "is": "ih", "ooh": "oo", "oh": "oh", "side": "ai", "slide": "ai", "bar": "ah", "home": "oh", "shoe": "oo", "goes": "oh", "let": "eh", "comes": "uh", "i've": "ai", "you": "oo", "yours": "aw", "out": "au", "smell": "eh"}
mouth.SAID.update(SAY)

FORM = [("open", 6), ("verse", 13), ("hook", 16), ("ohs", 4), ("two", 10), ("pre", 6), ("hook2", 16), ("push", 6), ("hang", 1), ("inside", 12), ("spiral", 6), ("hook3", 16),
        ("coda", 4), ("end", 4)]
CHORDS = {k: (low + K if low + K >= 28 else low + K + 12, [p + K for p in mid]) for k, (low, mid) in {
    "D": (38, [57, 62, 66, 69]), "G": (31, [59, 62, 67, 71]), "Bm": (35, [59, 62, 66, 71]), "A": (33, [57, 61, 64, 69]), "As": (33, [57, 62, 64, 69]), "Em": (28, [59, 64, 67, 71]), "D5": (38, [57, 62, 69, 74]),
    # up there: round the circle of fourths, each chord inside the next, once slowly and then twice as fast
    "Dm": (38, [57, 62, 65, 69]), "Am": (33, [57, 60, 64, 69]), "F": (29, [57, 60, 65, 69]), "Gm": (31, [58, 62, 67, 70]), "Bb": (34, [58, 62, 65, 70]), "C": (36, [55, 60, 64, 67])}.items()}
HOOK = "Bm Bm G G D D A A Bm Bm G G D Bm G As "  # she leaps, and it lands on the sad chord
BARS = ("D5 D5 D5 D5 G A  Bm Bm G G Bm Bm G G Em Em A A A  " + HOOK + "Bm Bm G A  Bm Bm G G Bm Bm G G Em Em  G G Bm Bm A A  " + HOOK + "Em Em G G A A  A  "
        "Bb Bb F F C C G G D D A A  Bb F C G D A  " + HOOK + "D Bm G G  D5 D5 D5 D5").split()
SCORE = Score(154, FORM, BARS, CHORDS, lead=2.4, tail=2.6, pace=dict(hang=.5))

VERSE = [
    L((.5, 62, "my"), (1, 66, "HANDS"), (2, 66, "smell"), (2.5, 64, "like"), (3, 66, "PEN"), (4, 62, "nies,"), 5.4),
    L((7, 62, "the"), (7.5, 66, "DARK"), (8.5, 66, "comes"), (9, 64, "out"), (9.5, 62, "from"), (10, 64, "UN"), (10.5, 62, "der"), (11, 59, "the"), (11.5, 62, "SLIDE."), 14.2),
    L((16, 66, "SOME"), (16.5, 66, "bod"), (17, 66, "y's"), (17.5, 71, "COUS"), (18.5, 69, "in"), (19, 66, "went"), (19.5, 69, "O"), (20, 66, "ver"), (20.5, 64, "the"), (21, 66, "BAR"), 22.3),
    L((23, 62, "and"), (23.5, 62, "came"), (24, 59, "HOME"), (25, 62, "in"), (25.5, 64, "side"), (26.5, 67, "OUT."), 29.4),
    L((31.5, 59, "you"), (32, 64, "KICKED"), (32.5, 64, "off"), (33, 66, "a"), (33.5, 71, "SHOE"), 37),
    L((39, 64, "and"), (39.5, 64, "we"), (40, 69, "WAIT"), (41, 66, "ed"), (41.5, 64, "for"), (42, 62, "the"), (42.5, 64, "SOUND."), 45.4),
]
IT = L((-2, 62, "it"), (-1.5, 62, "NEV"), (-1, 62, "er"), (-.5, 64, "came"), (0, 69, "DOWN."), (1.5, 71, "~"), (2, 69, "~"), (3, 66, "~"), 5)
ME = L((5.5, 62, "you"), (6, 62, "NEV"), (6.5, 62, "er"), (7, 64, "came"), (7.5, 71, "DOWN."), (9.5, 74, "~"), (10, 71, "~"), (11, 69, "~"), 13)
OUT = [
    L((14, 62, "OUT"), (14.5, 62, "past"), (15, 64, "the"), (15.5, 66, "PORCH"), (17, 66, "light,"), (18.5, 62, "OUT"), (19, 62, "past"), (19.5, 64, "the"), (20, 69, "PINES,"), 22),
    L((22.5, 62, "OUT"), (23, 62, "where"), (23.5, 64, "the"), (24, 69, "MAP"), (25, 69, "runs"), (25.5, 71, "OUT"), (26, 69, "of"), (26.5, 64, "LINES."), 29.3)]
HIGH = L((37.5, 62, "you"), (38, 62, "NEV"), (38.5, 62, "er"), (39, 64, "came"), (39.5, 74, "DOWN."), (42, 71, "~"), (43, 69, "~"), 45.5)
MOON = [
    L((47, 62, "there's"), (47.5, 64, "a"), (48, 66, "SHOE"), (49, 66, "go"), (49.5, 64, "ing"), (50, 69, "ROUND"), (50.5, 66, "the"), (51.5, 71, "MOON"), 54.5),
    L((55, 69, "and"), (55.5, 69, "I've"), (56, 71, "STILL"), (57.5, 69, "got"), (58, 67, "the"), (58.5, 66, "OTH"), (59, 64, "er"), (59.5, 62, "one."), 63)]
IT2 = L((-2, 62, "it"), (-1.5, 62, "NEV"), (-1, 62, "er"), (-.5, 64, "came"), (0, 69, "DOWN."), (1.5, 74, "~"), (2.5, 71, "~"), (3.5, 69, "~"), 5)
LATE = L((-2, 62, "it"), (-1.5, 62, "NEV"), (-1, 62, "er"), (-.5, 64, "came"), (.5, 69, "DOWN."), (2.5, 71, "~"), (3.5, 69, "~"), 5)  # the second time she lets the band land first
CHORUS = [IT, ME, *OUT, moved(32, LATE), HIGH, *MOON]
ME2 = L((6.5, 62, "you"), (7, 62, "NEV"), (7.5, 64, "er"), (8, 66, "came"), (9, 71, "DOWN."), (11, 69, "~"), 13)
TWICE = [IT, ME2, *OUT, moved(32, IT2), HIGH, MOON[0], L((55, 69, "and"), (55.5, 69, "I've"), (56, 71, "STILL"), (57.5, 69, "got"), (58, 67, "the"), (58.5, 69, "OTH"), (59, 71, "er"), (59.5, 74, "one."), 63)]  # the second time it goes up
LAST = [IT, ME, *OUT, moved(32, IT2), HIGH, MOON[0], (*MOON[1][:-1], 61.5)]  # the coda is already on its way in

OHS = [L((0, 69, "OH"), (1, 66, "oh"), (1.5, 71, "OH"), (2.5, 69, "~"), (3.5, 66, "oh"), 6.6), L((8, 71, "OH"), (9, 69, "oh"), (9.5, 74, "OH"), (10.5, 71, "~"), (11.5, 69, "oh"), 14.3)]
TWO = [
    L((-.5, 62, "the"), (0, 66, "MOTHS"), (1, 66, "go"), (1.5, 64, "to"), (2, 69, "CHURCH"), (3, 66, "in"), (3.5, 64, "the"), (4, 66, "PARK"), (5, 64, "ing"), (5.5, 62, "lot"), (6, 64, "LIGHT."), 6.8),
    L((7.5, 62, "the"), (8, 67, "ICE"), (9, 66, "cream"), (9.5, 64, "truck"), (10, 62, "went"), (10.5, 59, "DOWN"), (11.5, 59, "in"), (12, 62, "the"), (12.5, 62, "LAKE"), 14.4),
    L((24, 66, "SOME"), (24.5, 66, "bod"), (25, 66, "y's"), (25.5, 69, "MOTH"), (26.5, 66, "er"), (27, 64, "is"), (27.5, 66, "SING"), (28, 64, "ing"), (28.5, 62, "a"), (29, 64, "NAME,"), 31),
    L((31.5, 59, "it"), (32, 64, "IS"), (33, 64, "n't"), (33.5, 66, "yours"), (34, 71, "YET."), 36.6),
]
PRE = [
    L((0, 71, "KICK,"), (1.5, 66, "and"), (2, 66, "the"), (2.5, 67, "STREET"), (3.5, 66, "goes"), (4, 62, "SMALL."), 6.3),
    L((8, 74, "LEAN,"), (9.5, 66, "and"), (10, 66, "the"), (10.5, 69, "TREES"), (11.5, 66, "let"), (12, 64, "GO."), 14.4),
    L((16, 73, "KICK,"), (17.5, 69, "and"), (18, 69, "the"), (18.5, 71, "POLES"), (19.5, 69, "come"), (20, 69, "UP."), 21.5)]
PUSH = [
    L((0, 71, "KICK,"), (1.5, 67, "and"), (2, 67, "the"), (2.5, 71, "ROOFS"), (3.5, 69, "come"), (4, 67, "OFF."), 6.3),
    L((8, 74, "LEAN,"), (9.5, 69, "and"), (10, 69, "the"), (10.5, 74, "STARS"), (11.5, 71, "come"), (12, 71, "LOOSE."), 14.4),
    L((16, 76, "KICK,"), (17.5, 73, "and"), (18, 73, "the"), (18.5, 76, "CHAINS"), (19.5, 74, "go"), (20, 73, "SLACK"), 23.4)]


INSIDE = [  # the hook at half its speed, from the same three notes, while the band goes on without her a long way down
    L((12.5, 60, "the"), (13, 60, "BARN'S"), (14.5, 60, "in"), (15, 62, "the"), (15.5, 67, "OWL."), (18.5, 64, "~"), 19.4),
    L((20.5, 60, "the"), (21, 60, "POND'S"), (22.5, 60, "in"), (23, 64, "the"), (24, 71, "FROG."), (26.5, 67, "~"), 27.4),
    L((28.5, 62, "the"), (29, 62, "LIGHT'S"), (30, 62, "in"), (30.5, 64, "the"), (31.5, 69, "MOTH."), (34, 66, "~"), 35.4),
    L((36, 62, "the"), (36.5, 62, "MOON'S"), (38, 62, "in"), (39, 64, "the"), (40, 73, "SHOE."), (42.5, 71, "~"), (43.5, 69, "~"), 45.4)]
SPIRAL = [  # and round again, twice as fast: twice with time to picture it, then she can't stop
    L((-2, 57, "the"), (-1.5, 57, "SEA'S"), (-1, 57, "in"), (-.5, 60, "the"), (0, 62, "SHELL"), 2.3),
    L((3, 60, "and"), (3.5, 60, "the"), (4, 60, "SHELL'S"), (4.5, 60, "in"), (5, 62, "the"), (5.5, 65, "COAT"), 7.5),
    L((8.5, 64, "and"), (9, 64, "the"), (9.5, 64, "COAT'S"), (10, 64, "in"), (10.5, 64, "the"), (11, 67, "TREE"), (12, 67, "and"), (12.5, 67, "the"), (13, 67, "TREE'S"), (13.5, 67, "in"), (14, 69, "the"), (14.5, 71, "BIRD"), 15.2),
    L((15.5, 69, "and"), (16, 69, "the"), (16.5, 69, "BIRD'S"), (17, 69, "in"), (17.5, 71, "the"), (18, 74, "BELL"), (18.5, 69, "and"), (19, 69, "the"), (19.5, 73, "BELL'S"), (20, 73, "in"), (20.5, 74, "the"), (21, 76, "SOUND,"), 21.7)]
CODA = [
    L((-2, 62, "it"), (-1.5, 62, "NEV"), (-1, 62, "er"), (-.5, 64, "came"), (0, 69, "DOWN."), 2),
    L((2.5, 62, "NEV"), (3, 62, "er"), (3.5, 64, "came"), (4, 71, "DOWN."), 6), L((6.5, 62, "NEV"), (7, 62, "er"), (7.5, 64, "came"), (8, 74, "DOWN."), (10, 71, "~"), (11, 69, "~"), (13, 67, "~"), 15.2)]
END = [L((6, 62, "you"), (6.5, 62, "NEV"), (7, 62, "er"), (7.5, 64, "came"), (8, 62, "DOWN."), 13)]  # and there it goes

HOW = dict(verse=VERSE, hook=CHORUS, ohs=OHS, two=TWO, pre=PRE, hook2=TWICE, push=PUSH, inside=INSIDE, spiral=SPIRAL, hook3=LAST, coda=CODA, end=END)
TUNE = SCORE.tune(HOW)
STOPS = []
