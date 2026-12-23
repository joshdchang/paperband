"""Leave It On, played by people in a room.

The hall light is on a timer. You know, because you set it. You drive past sometimes.
The tune is close to talking, and the band answers it: whenever the singer stops, somebody else has the next thought.
One key, but the chords are always on their way somewhere. The verse walks down and climbs back; so does the hook.
Concert pitch throughout. Middle C is 60.
"""
from paperband.score import Leaning
from paperband.voice.wordless import breaths

FORM = [("intro", 4), ("v1", 8), ("p1", 4), ("c1", 8), ("v2", 8), ("p2", 4), ("c2", 8), ("bridge", 8), ("c3", 8), ("c4", 8), ("out", 4)]
CHORD = {"Cm7": (36, [51, 55, 58, 60]), "Cm/Bb": (34, [51, 55, 58, 60]), "Abmaj7": (32, [51, 56, 60, 67]), "Bb": (34, [50, 53, 58, 62]), "Fm9": (29, [51, 56, 60, 63]),
         "Eb/G": (31, [51, 55, 58, 63]), "Gm7": (31, [50, 53, 58, 62]), "Bbsus": (34, [53, 58, 63, 65]), "Eb": (27, [51, 55, 58, 63])}
_V = ["Cm7", "Cm/Bb", "Abmaj7", ("Abmaj7", 2, "Bb"), "Fm9", "Eb/G", "Abmaj7", ("Bbsus", 3, "Bb")]
_P = ["Fm9", "Abmaj7", "Gm7", "Cm7"]
_C = ["Abmaj7", "Eb/G", "Cm7", "Bb", "Fm9", "Eb/G", "Abmaj7", ("Bbsus", 3, "Bb")]
BARS = (["Abmaj7", "Eb/G", "Cm7", ("Bbsus", 3, "Bb")] + _V + _P + _C + _V + _P + _C + ["Abmaj7", "Eb/G", "Fm9", "Cm7", "Abmaj7", "Eb/G", "Fm9", ("Bbsus", 3, "Bb")]
        + _C * 2 + ["Cm7", "Eb/G", "Abmaj7", "Eb"])
SCORE = Leaning(86, FORM, BARS, CHORD, drag=.03, lead=.6, tail=3.5)


# --- the tune: beats from the top of the section, (beat, midi, word), and the beat the line lets go
def L(stop, *row, w=70, mouth=.5):
    return row, stop, w, mouth


V1 = [
    L(2.8, (.5, 60, "Your"), (.75, 60, "light's"), (1, 63, "on"), (1.25, 62, "a"), (1.5, 60, "ti-"), (2, 60, "mer.")),
    L(7.9, (4.5, 60, "I"), (5, 63, "know,"), (6.5, 60, "I"), (6.75, 60, "set"), (7, 62, "it"), (7.25, 60, "up.")),
    L(10.8, (8.5, 60, "E-"), (8.75, 60, "lev-"), (9, 63, "en"), (9.25, 62, "to"), (9.5, 60, "sev-"), (10, 60, "en,")),
    L(14.9, (11.5, 58, "so"), (11.75, 58, "it"), (12, 60, "looks"), (12.5, 60, "like"), (13, 63, "some-"), (13.25, 62, "bod-"), (13.5, 60, "y's"), (14, 58, "home.")),
    L(18.8, (16.5, 60, "I"), (16.75, 60, "was"), (17, 63, "in"), (17.25, 63, "the"), (17.5, 65, "ar-"), (17.75, 63, "e-"), (18, 60, "a.")),
    L(23.3, (20.5, 60, "I'm"), (20.75, 60, "in"), (21, 63, "the"), (21.25, 62, "ar-"), (21.5, 60, "e-"), (21.75, 60, "a"), (22, 60, "a"), (22.5, 58, "lot.")),
    L(27, (24.5, 60, "You"), (24.75, 60, "don't"), (25, 63, "have"), (25.25, 63, "to"), (25.5, 65, "come"), (26, 63, "down.")),
]
V2 = [
    L(2.9, (.5, 60, "Some-"), (.75, 60, "bod-"), (1, 63, "y"), (1.25, 62, "moved"), (1.5, 60, "the"), (2, 63, "plant.")),
    L(6.9, (4.5, 60, "Some-"), (4.75, 60, "bod-"), (5, 63, "y"), (5.25, 62, "fixed"), (5.5, 60, "the"), (6, 65, "bell.")),
    L(11, (8.5, 60, "I"), (8.75, 60, "drive"), (9, 63, "so"), (9.5, 60, "slow")),
    L(14.4, (11.5, 58, "my"), (11.75, 58, "phone"), (12, 60, "thinks"), (12.5, 60, "I'm"), (13, 63, "walk-"), (13.5, 60, "ing.")),
    L(18.5, (16.5, 60, "It"), (16.75, 60, "says"), (17, 63, "I'll"), (17.25, 62, "be"), (17.5, 60, "home")),
    L(22.9, (20.5, 60, "in"), (20.75, 60, "an"), (21, 63, "ho-"), (21.5, 62, "ur"), (21.75, 60, "and"), (22, 63, "ten.")),
    L(27, (24.5, 60, "It's"), (24.75, 60, "a"), (25, 65, "ten"), (25.25, 63, "min-"), (25.5, 62, "ute"), (26, 63, "drive.")),
]
PRE = [
    L(3.4, (.5, 65, "It's"), (.75, 65, "fine,"), (2.25, 65, "it's"), (2.5, 63, "late,"), w=74, mouth=.55),
    L(6.9, (4.5, 65, "I'm"), (4.75, 65, "on-"), (5, 68, "ly"), (5.25, 67, "driv-"), (5.5, 65, "ing"), (6, 63, "past"), w=76, mouth=.55),
    L(10.4, (8.5, 65, "with"), (8.75, 65, "my"), (9, 70, "win-"), (9.25, 67, "dows"), (9.5, 65, "down"), w=80, mouth=.6),
    L(13.8, (11.5, 65, "so"), (11.75, 65, "I"), (12, 67, "can"), (12.25, 67, "hear"), (12.5, 65, "it"), (13, 67, "click."), w=80, mouth=.6),
]


def hook(at_beat, first, last, up):
    """Eight beats of it: twice quickly, then something offhand."""
    a, z = (67, 67, 70), (65, 65, 67) if not up else (67, 70, 72)
    if at_beat == 16:  # over the F minor
        z = (65, 65, 68)
    rows = [L(at_beat + 1.3, *[(at_beat + q, p, s) for q, p, s in zip((-.5, -.25, 0, .75), (*a, 68 if at_beat == 16 else 67), ("Leave", "it", "on,", ""))], w=88, mouth=.7),
            L(at_beat + 3.7, *[(at_beat + q, p, s) for q, p, s in zip((1.5, 1.75, 2, 3), (*z, (65 if at_beat == 16 else 63) if not up else 70), ("leave", "it", "on,", ""))], w=88, mouth=.72)]
    said = [(4.5, 67), (4.75, 67), (5, 65), (5.5, 63)] if not up else [(4, 70), (4.25, 70), (4.5, 68), (4.75, 67), (5, 65), (5.5, 65)]
    return rows + [L(at_beat + 6.5, *[(at_beat + q, p, s) for (q, p), s in zip(said, first if not up else last)], w=78, mouth=.56)]


UP, LOOKS, DOWN, HOME = "I won't come up.".split(), "I just like how it looks.".split(), "Don't you look down.".split(), "I'm on- ly driv- ing home.".split()
CHORUS = hook(0, UP, None, 0) + hook(8, None, LOOKS, 1) + hook(16, DOWN, None, 0) + hook(24, None, HOME, 1)
LASTLY = hook(0, UP, None, 0) + hook(8, None, LOOKS, 1) + hook(16, UP, None, 0) + hook(24, None, HOME, 1)
# The very end keeps the three words and leaves the rest out.
BARE = [r for k in range(4) for r in hook(8 * k, UP, LOOKS, k % 2)[:2]] + hook(24, None, HOME, 1)[2:]
BR = [
    L(2.9, (.5, 60, "E-"), (.75, 60, "lev-"), (1, 63, "en"), (1.25, 62, "to"), (1.5, 60, "sev-"), (2, 60, "en."), w=60, mouth=.42),
    L(6.9, (4.5, 60, "E-"), (4.75, 60, "lev-"), (5, 63, "en"), (5.25, 62, "to"), (5.5, 60, "sev-"), (6, 58, "en."), w=60, mouth=.42),
    L(10.9, (8.5, 60, "You"), (8.75, 63, "nev-"), (9, 63, "er"), (9.5, 62, "changed"), (10, 60, "it."), w=66, mouth=.46),
    L(15, (12.5, 60, "I"), (12.75, 63, "nev-"), (13, 65, "er"), (13.5, 63, "changed"), (14, 62, "mine."), w=70, mouth=.48),
    L(18.9, (16.5, 60, "E-"), (16.75, 60, "lev-"), (17, 63, "en"), (17.25, 62, "to"), (17.5, 60, "sev-"), (18, 60, "en."), w=64, mouth=.44),
    L(22.9, (20.5, 60, "E-"), (20.75, 60, "lev-"), (21, 63, "en"), (21.25, 62, "to"), (21.5, 60, "sev-"), (22, 58, "en."), w=66, mouth=.46),
]
OUT = [L(9.2, (7.5, 67, "Leave"), (7.75, 67, "it"), (8, 63, "on."), w=58, mouth=.42)]


SUNG = dict(v1=V1, p1=PRE, c1=CHORUS, v2=V2, p2=PRE, c2=CHORUS, bridge=BR, c3=LASTLY, c4=BARE, out=OUT)
LINES = breaths(SCORE, SUNG)
HOW = {name: [(*((q, p, w.strip("-") or "~") for q, p, w in row), stop) for row, stop, *_ in rows] for name, rows in SUNG.items()}
TUNE = SCORE.tune(HOW)
WORDS = False  # nobody says them: the voice is a hum that opens and closes

ZOOP = [6.5, 7.0, 14.5, 15.0]  # where the backwards chords arrive, every four bars
