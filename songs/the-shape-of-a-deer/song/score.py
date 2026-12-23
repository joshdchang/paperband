"""The Shape of a Deer. The joints in a concrete road go da-DUM under the front and back wheels, and it is a man in a stairwell singing the name of whoever isn't in the seat.

The song is on one page, song.txt. 1 is F: F4 when he sings it. The road is one F from beginning to end. The tempo is the speed of the car, exactly: it is steady all night, and then it brakes evenly to nothing."""
from math import sqrt
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update({"doo": "oo", "loo": "oo", "shoo": "oo", "goo": "oo", "ooh": "oo", "ahh": "ah", "da": "ah", "dum": "uh", "moon's": "oo", "ma": "ei", "con": "ih", "peach": "ee", "hun": "uh", "gry": "ee", "pie": "ee", "ces": "ih", "ruth": "oo", "toll": "oh", "booth": "oo", "charged": "ah", "belt": "eh", "deer": "ih", "road": "oh", "shape": "ei", "lights": "ai",
                   "coat": "oh", "piece": "ee", "face": "ei", "wheels": "ee", "yours": "aw", "who": "oo", "left": "eh", "look": "uu", "know": "oh", "says": "eh", "name": "ei", "two": "oo", "hole": "oh", "still": "ih", "where": "eh", "did": "ih", "that": "ae", "ger": "er", "pas": "ae", "sen": "ih", "ry": "ee", "sits": "ih", "bo": "uh", "dy": "ee", "ev": "eh",
                   "moon": "oo", "lamp": "ae", "girl": "er", "seat": "ee", "map": "ae", "read": "ee", "could": "uu", "tell": "eh", "ing": "ih", "turn": "er", "off": "aw", "see": "ee", "some": "uh", "half": "ae", "hind": "ai", "be": "ee", "car": "ah", "door": "aw", "light": "ai", "me": "ee", "for": "aw", "no": "oh", "there": "eh", "of": "uh", "keep": "ee", "took": "uu", "mo": "uh", "ney": "ee", "say": "ei", "gain": "eh"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). The verses stand on D and the choruses on F, the road's own note
F, D = 29, 38
CHORDS = {"F": (F, [53, 57, 60, 65]), "F2": (F, [55, 57, 60, 65]), "Dm/F": (F, [53, 57, 62, 65]), "Bb/F": (F, [53, 58, 62, 65]), "C/F": (F, [55, 58, 60, 64]), "Bbm/F": (F, [53, 58, 61, 65]),
          "Bb": (34, [53, 58, 62, 65]), "C": (36, [55, 60, 64, 67]), "Am": (33, [57, 60, 64, 69]), "Bbm": (34, [53, 58, 61, 65]),
          "Am/F": (F, [57, 60, 64, 69]), "G/F": (F, [55, 59, 62, 67]), "G": (31, [55, 59, 62, 67]), "Dm": (D, [53, 57, 62, 65]), "Gm/D": (D, [55, 58, 62, 67]), "Am/D": (D, [57, 60, 64, 69])}

SLAB = .8  # seconds from one joint to the next. The car is already at this speed when we join it, and keeps it until the brakes


STOP = 2.94  # slabs it takes to stop: the front wheels go over the third joint and the back ones don't
BRAKE = 2 * STOP * SLAB  # seconds


def braking(d):
    """Seconds from the foot going down until the car has gone d slabs."""
    return BRAKE * (1 - sqrt(max(0, 1 - d / STOP)))


KEY = 1.75  # seconds the engine idles after the car has stopped, before the driver turns it off
LAST = 14.4  # seconds after the car has stopped, somebody finishes the name
OFF = 18.6  # seconds from stopping to the end
PACE = dict(brake=[SLAB / (braking(1) - braking(0)), SLAB / (braking(2) - braking(1)), SLAB / (BRAKE - braking(2))], off=[1.6 / OFF])
SHEET = SCORE = TUNE = None
if (PAGE := Path(__file__).with_name("song.txt")).exists() and "== off" in PAGE.read_text():
    SHEET = Sheet(PAGE, CHORDS, middle=65, lead=.55, tail=1.0, pace=PACE, meter=dict(away=2, brake=2))
    SCORE, TUNE = SHEET.score, SHEET.tune
    FOOT = SCORE.edges("brake")[0]  # the moment the foot goes down
    STILL = SCORE.edges("off")[0]  # the moment nothing moves


def fast(t):
    """How fast the car is going, 1 at full speed, at any second of the song."""
    return 1.0 if t < FOOT else max(0.0, 1 - (t - FOOT) / BRAKE)


PLATE = 4  # the fifth joint is a steel plate over a hole somebody dug
GAP = 5  # and after it there is no joint where one should be. That is where he talks


def joints():
    """Every joint the car goes over: (seconds, how fast, "front" or "back"). The last one is only gone over by the front wheels."""
    out = []
    for i in range(round((FOOT - SCORE.lead) / SLAB)):
        if i == GAP:
            continue
        t = SCORE.lead + i * SLAB
        out += [(t - .125 * SLAB, "front"), (t, "back")]
    out += [(FOOT - .125 * SLAB, "front"), (FOOT, "back"), (FOOT + braking(.875), "front"), (FOOT + braking(1), "back"), (FOOT + braking(1.875), "front"), (FOOT + braking(2), "back"), (FOOT + braking(2.875), "front")]
    return [(t, fast(t), w) for t, w in out]


STOPS = []
SPELT = {"ev": "eve"}  # sung: as the page spells it
