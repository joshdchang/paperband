"""Leave It On.

You are parked outside the house you grew up in. Someone else lives there now.
The porch light is on, and it is not on for you.

Every section has its own chords. The hook is one small sigh said three times while
the harmony moves underneath it, and the fourth time one note goes flat.
The bridge climbs a step with every line, like pencil marks on a wall, and the
last choruses stay up there: three semitones higher than where the song began.
Concert pitch throughout. Middle C is 60.
"""
from paperband.score import Leaning

FORM = [("intro", 4), ("land", 2), ("v1", 8), ("p1", 4), ("c1", 8), ("post", 4), ("v2", 4), ("p2", 4), ("c2", 8),
        ("bridge", 8), ("c3", 8), ("c4", 8), ("out", 5)]
CHORD = {
    "Abmaj9": (32, [51, 58, 60, 67]), "Bb/Ab": (32, [50, 53, 58, 62]), "Gm7": (31, [50, 53, 58, 62]), "Cm9": (36, [51, 55, 58, 67]),
    "Fm9": (29, [51, 56, 60, 63]), "Eb/G": (31, [51, 55, 58, 63]), "Abm": (32, [51, 56, 59, 65]), "Abm6": (32, [51, 53, 59, 63]), "Eb": (27, [51, 55, 58, 65]),
    "Gm/Bb": (34, [50, 55, 58, 62]), "Eb/Bb": (34, [51, 55, 58, 62]), "G7sus": (31, [50, 53, 55, 60]), "G7/B": (35, [50, 53, 55, 59]),
    "Cbmaj9": (35, [54, 61, 63, 70]), "Gb/Bb": (34, [54, 58, 61, 66]), "Dbsus": (37, [54, 56, 61, 66]), "Db7sus": (37, [54, 56, 59, 63]),
    "Db/Cb": (35, [53, 56, 61, 65]), "Bbm7": (34, [53, 56, 61, 65]), "Ebm9": (39, [54, 58, 61, 70]), "Abm9": (32, [51, 54, 59, 66]),
    "Cbm": (35, [54, 59, 62, 68]), "Gb": (30, [54, 58, 61, 68]),
}
# Each bar is one chord, or two with the beat the second one starts on.
_V = ["Cm9", "Gm/Bb", "Abmaj9", ("Eb/G", 2, "Fm9")]
_P = ["Fm9", "Gm7", ("Abmaj9", 2, "Bb/Ab"), ("G7sus", 1, "G7/B")]
_C = ["Abmaj9", "Bb/Ab", "Gm7", "Cm9", "Fm9", "Eb/G", "Abm", "Eb"]
_H = ["Cbmaj9", "Db/Cb", "Bbm7", "Ebm9", "Abm9", "Gb/Bb", "Cbm", "Gb"]
BARS = (["Abmaj9", "Gm7", "Fm9", "Abm6"] + ["Cm9", "Abmaj9"] + _V + _V + _P + _C + ["Cm9", "Eb/Bb", "Abmaj9", "Abm6"] + _V + _P + _C
        + ["Cbmaj9", "Gb/Bb", "Abm9", "Dbsus", "Cbmaj9", "Gb/Bb", "Abm9", "Db7sus"] + _H + _H + ["Cbmaj9", "Gb/Bb", "Abm9", "Cbm", "Gb"])
SCORE = Leaning(90, FORM, BARS, CHORD, drag=.045, lead=.9, tail=4.0)
at, S = SCORE.at, SCORE.S


# --- the tune. bar in section, [(beat, midi, weight, word)], beat it lets go, how open the mouth is
def L(bar, row, stop, mouth=.6):
    return bar, row, stop, mouth


V1 = [
    L(0, [(-.3, 60, 46, "They"), (.03, 62, 84, "paint-"), (.72, 63, 60, "ed"), (1.0, 62, 47, "the"), (1.46, 58, 86, "door.")], 3.35, .5),
    L(1, [(1.5, 58, 40, "It's"), (1.74, 60, 38, "a"), (2.02, 62, 78, "bet-"), (2.5, 63, 52, "ter"), (2.97, 65, 84, "green"), (3.98, 65, 48, "than"),
          (4.5, 67, 92, "ours."), (5.75, 63, 60, "")], 7.1, .58),
    L(4, [(-.52, 60, 36, "There's"), (-.27, 60, 40, "a"), (.02, 63, 88, "bike"), (.76, 62, 46, "on"), (1.0, 60, 44, "its"), (1.48, 63, 84, "side"),
          (2.5, 62, 44, "in"), (2.74, 60, 40, "the"), (3.05, 58, 80, "yard")], 5.05, .5),
    L(5, [(1.72, 58, 42, "where"), (1.98, 60, 50, "we"), (2.5, 62, 78, "used"), (3.0, 63, 46, "to"), (3.46, 65, 84, "leave"), (4.22, 67, 50, "the"),
          (4.52, 70, 100, "car."), (5.72, 68, 70, ""), (6.25, 67, 66, "")], 7.55, .68),
]
P1 = [
    L(0, [(-.52, 63, 42, "And"), (-.26, 65, 48, "I"), (.02, 68, 90, "know"), (.77, 67, 56, "that"), (1.02, 65, 48, "it's"), (1.48, 67, 92, "strange,")], 3.2, .62),
    L(1, [(-.52, 63, 42, "to"), (-.26, 65, 46, "be"), (.02, 70, 95, "parked"), (.77, 68, 56, "here"), (1.02, 67, 50, "this"), (1.48, 70, 97, "late,")], 3.2, .68),
    L(2, [(-.52, 65, 44, "with"), (-.26, 67, 48, "the"), (.0, 72, 100, "en-"), (.77, 70, 62, "gine"), (1.02, 68, 56, "still"), (1.5, 70, 92, "run-"),
          (3.0, 72, 104, "ning"), (5.0, 71, 88, "")], 6.15, .76),
]


def hook(bar, tag, up=0, shape=0):
    """Three times, each one higher than the last. 0: first chorus, 1: second, 2: it starts small again and then goes."""
    second = [(-1.02, 65, 66, "leave"), (-.5, 67, 56, "it"), (.03, 74, 106, "on,"), (1.55, 70, 80, ""), (3.05, 72, 74, "")]
    third = {0: [(-1.02, 67, 70, "leave"), (-.5, 70, 62, "it"), (.03, 75, 112, "on,"), (1.55, 72, 88, ""), (3.0, 70, 74, "")],
             1: [(-1.02, 68, 72, "leave"), (-.5, 72, 66, "it"), (.03, 77, 116, "on,"), (1.55, 75, 96, ""), (2.5, 72, 78, ""), (3.25, 70, 74, "")]}
    third[2] = third[0]
    if shape == 2:
        second = [(-1.02, 63, 60, "leave"), (-.5, 65, 52, "it"), (.03, 72, 92, "on,"), (1.55, 70, 74, ""), (3.05, 67, 62, "")]
    rows = [
        L(bar, [(-1.02, 63, 66, "Leave"), (-.5, 65, 56, "it"), (.03, 70, 104, "on,"), (1.55, 67, 82, "")], 4.2, .84),
        L(bar + 2, second, 4.7, .86),
        L(bar + 4, third[shape], 5.2, .94),
        L(bar + 6, tag, 6.7 if up else 7.2, .78),
    ]
    return [(b, [(t, p + up, w, s) for t, p, w, s in r], e, m) for b, r, e, m in rows]


ME = [(-.55, 70, 58, "I"), (.0, 71, 108, "know"), (1.02, 70, 62, "it's"), (1.52, 68, 86, "not"), (2.3, 65, 58, "for"), (3.02, 67, 96, "me."), (5.0, 67, 70, "")]
MORE = [(-.55, 70, 50, "just"), (-.27, 70, 48, "a"), (.02, 71, 104, "min-"), (.76, 70, 60, "ute"), (1.5, 68, 90, "more"), (2.3, 70, 62, "for"), (3.02, 75, 108, "me."), (5.0, 74, 80, ""), (5.6, 70, 72, "")]
HOME = [(-.55, 70, 58, "some-"), (-.02, 71, 104, "bod-"), (.75, 70, 60, "y's"), (1.5, 68, 90, "com-"), (2.3, 70, 62, "ing"), (3.02, 75, 112, "home."), (5.05, 74, 84, ""), (5.6, 70, 78, "")]
# "Leave it on" again, thinner: only two notes left in it, and the last line is said plainly.
V2 = [
    L(0, [(-.28, 60, 42, "The"), (.02, 62, 82, "third"), (.5, 63, 60, "stair"), (1.0, 70, 98, "sings"), (1.75, 67, 70, "")], 2.7, .72),
    L(0, [(3.0, 58, 42, "if"), (3.24, 60, 44, "you're"), (3.5, 62, 78, "com-"), (4.0, 63, 54, "ing"), (4.5, 62, 50, "in"), (5.0, 58, 84, "late.")], 6.4, .5),
    L(1, [(3.0, 60, 48, "You'll"), (3.5, 63, 82, "learn"), (4.02, 65, 50, "to"), (4.5, 67, 90, "step"), (5.5, 68, 80, "o-"), (6.0, 67, 56, "ver"), (6.5, 63, 72, "it.")], 7.9, .6),
]
P2 = [
    L(0, [(-.52, 63, 42, "And"), (-.26, 65, 46, "the"), (.02, 68, 92, "gate"), (.77, 67, 58, "nev-"), (1.02, 65, 50, "er"), (1.48, 67, 92, "shuts")], 3.1, .62),
    L(1, [(-.52, 63, 42, "till"), (-.26, 65, 46, "you"), (.02, 70, 97, "lift"), (.77, 68, 56, "it"), (1.48, 70, 98, "up,")], 3.05, .7),
    L(2, [(-.76, 65, 42, "like"), (-.5, 67, 46, "you're"), (.0, 72, 98, "car-"), (.5, 70, 58, "ry-"), (.77, 68, 54, "ing"), (1.02, 70, 72, "some-"), (1.5, 72, 66, "thing"),
          (2.25, 74, 108, "sleep-"), (3.5, 72, 96, "ing"), (5.0, 71, 88, "")], 6.15, .8),
]
BR = [
    L(0, [(-.52, 61, 44, "Does"), (-.27, 63, 46, "the"), (.02, 66, 90, "rain"), (1.25, 65, 58, "still"), (1.76, 63, 54, "come"), (2.27, 61, 82, "in")], 4.0, .52),
    L(1, [(.5, 58, 42, "by"), (.75, 61, 44, "the"), (1.02, 66, 84, "kit-"), (1.5, 65, 56, "chen"), (2.0, 70, 92, "sink?")], 3.7, .6),
    L(2, [(-.02, 63, 58, "Are"), (.5, 66, 62, "there"), (1.02, 70, 96, "still")], 3.1, .66),
    L(3, [(-.5, 66, 54, "lit-"), (-.25, 68, 52, "tle"), (.02, 73, 102, "lines")], 2.6, .76),
    L(4, [(-.75, 68, 54, "on"), (-.5, 70, 54, "the"), (.02, 75, 106, "wall")], 2.7, .84),
    L(5, [(-.75, 70, 60, "where"), (-.27, 73, 66, "I"), (.03, 77, 116, "grew?"), (1.6, 75, 94, ""), (2.5, 73, 84, "")], 5.2, .94),
]
LAST = [
    L(0, [(-1.02, 66, 70, "Leave"), (-.5, 68, 60, "it"), (.03, 73, 108, "on,"), (1.55, 75, 92, ""), (2.5, 73, 84, "")], 4.2, .92),
    L(2, [(-1.02, 68, 70, "leave"), (-.5, 70, 60, "it"), (.03, 77, 112, "on,"), (1.55, 73, 92, ""), (3.05, 75, 88, "")], 4.7, .94),
    L(4, [(-1.02, 70, 74, "leave"), (-.5, 73, 66, "it"), (.03, 78, 118, "on."), (2.5, 77, 100, ""), (3.25, 75, 92, ""), (4.0, 73, 84, "")], 5.3, .96),
    L(6, [(-.55, 73, 50, "I"), (.05, 74, 80, "know"), (1.2, 73, 52, "it's"), (1.75, 71, 70, "not"), (2.7, 68, 50, "for"), (3.6, 70, 76, "me.")], 6.4, .5),
]


SUNG = dict(v1=V1, p1=P1, c1=hook(0, ME), v2=V2, p2=P2, c2=hook(0, MORE, 0, 1), bridge=BR, c3=hook(0, HOME, 3, 2), c4=LAST)


def breath(name, bar, row, stop, mouth):
    """(section, [(seconds, midi, seconds long, word)], how hard, how open the mouth)"""
    ts = [at(S(name, bar), r[0]) for r in row] + [at(S(name, bar), stop)]
    return name, [(t, r[1], e - t, r[3]) for t, e, r in zip(ts, ts[1:], row)], [r[2] for r in row], mouth


LINES = [breath(name, *r) for name, rows in SUNG.items() for r in rows]
HOW = {name: [(*((4 * bar + q, p, w.strip("-") or "~") for q, p, _, w in row), 4 * bar + stop) for bar, row, stop, _ in rows] for name, rows in SUNG.items()}
TUNE = SCORE.tune(HOW)
WORDS = False  # nobody says them: the voice is a hum that opens and closes

# Four people behind the singer. One line each, one note a bar, for the chorus chords; then they answer.
STACK = {"Abmaj9": (56, 60, 63), "Bb/Ab": (53, 58, 62), "Gm7": (53, 58, 62), "Cm9": (55, 58, 63), "Fm9": (53, 56, 63), "Eb/G": (55, 58, 63), "Abm": (53, 59, 63), "Eb": (55, 58, 63),
         "Cbmaj9": (59, 63, 66), "Db/Cb": (56, 61, 65), "Bbm7": (56, 61, 65), "Ebm9": (58, 61, 66), "Abm9": (56, 59, 66), "Gb/Bb": (58, 61, 66), "Cbm": (59, 62, 66), "Gb": (58, 61, 66),
         "Eb/Bb": (55, 58, 63), "Abm6": (53, 59, 63), "G7sus": (55, 60, 62), "G7/B": (55, 59, 62), "Dbsus": (56, 61, 66), "Db7sus": (56, 59, 66), "Gm/Bb": (55, 58, 62)}
# The second hook. No words.
RIFF = [
    [(0, 75, .75), (.75, 74, .75), (1.5, 70, 1.0), (2.5, 67, .75), (3.25, 70, .75)],
    [(0, 74, .75), (.75, 70, .75), (1.5, 67, 1.25), (2.75, 65, .5), (3.25, 67, .75)],
    [(0, 75, .75), (.75, 74, .75), (1.5, 72, 1.0), (2.5, 70, .75), (3.25, 72, .75)],
    [(0, 71, 1.5), (1.5, 70, 1.0), (2.5, 68, .5), (3.0, 65, 1.0)],
]

# In the last chorus the crowd brings the second hook back, on top of the first one.
RIFF4 = [
    [(0, 78, .75), (.75, 77, .75), (1.5, 73, 1.0), (2.5, 70, .75), (3.25, 73, .75)],
    [(0, 77, .75), (.75, 75, .75), (1.5, 73, 1.0), (2.5, 68, .75), (3.25, 73, .75)],
    [(0, 77, .75), (.75, 73, .75), (1.5, 70, 1.0), (2.5, 68, .75), (3.25, 70, .75)],
    [(0, 78, .75), (.75, 77, .75), (1.5, 73, 1.0), (2.5, 70, .75), (3.25, 73, .75)],
    [(0, 78, .75), (.75, 75, .75), (1.5, 71, 1.0), (2.5, 70, .75), (3.25, 71, .75)],
    [(0, 78, .75), (.75, 77, .75), (1.5, 73, 1.0), (2.5, 70, .75), (3.25, 73, .75)],
]
# The violins stop holding and sing. (note, beats), first key; the last choruses are three higher.
SOAR = [[(79, 2), (77, 1), (75, 1)], [(77, 3), (74, 1)], [(74, 2), (77, 2)], [(79, 2), (75, 2)], [(80, 2), (79, 1), (77, 1)], [(79, 3), (75, 1)], [(77, 2), (75, 1), (70, 1)], [(70, 4)]]
SLAM = SCORE.S("c3", 4)  # the last chorus starts with voices only; here everybody arrives


def below(p, t, d=.2):
    """The next chord note at least a third under the tune."""
    root, mid = SCORE.under(t + .55 * d)
    have = {root % 12, *(m % 12 for m in mid)}
    return next((p - d for d in (3, 4, 5, 6, 7) if (p - d) % 12 in have), p - 5)
