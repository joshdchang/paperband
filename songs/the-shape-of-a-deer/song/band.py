"""The motorway: one drummer, one bass, and later the lights. What they play is on the page."""
from paperband import ensemble as p
from paperband.instruments.guitar import accompany, driven
from paperband import instruments
from paperband.sound import band, room
from .score import SCORE as s, SHEET as page



def bass():
    return p.bass(s, page.bass("bass"), player="fingers", kick=p.feet(s, page.drums(), loose=.35, ghosts=0), sub=.6, slides=0, ghosts=0)


def drums():
    return p.drums(s, page.drums(), kit="live", loose=.35, ghosts=0, weight=8, flams=.4)


NEAR = {"Dm": [50, 57], "Gm/D": [50, 58], "Am/D": [52, 57], "F": [53, 60], "C/F": [55, 60], "Am/F": [52, 57], "G/F": [50, 55], "C": [55, 60], "Am": [52, 57], "G": [50, 55]}  # two strings for the guitar on the left; in the verses they hardly move
PICK = {"Dm": 69, "Gm/D": 70, "Am/D": 67}
OVER = {"F": [60, 69], "C/F": [60, 67], "Am/F": [60, 69], "G/F": [59, 67], "C": [60, 67], "Am": [60, 69], "G": [59, 67]}
WIDE = {"F": [48, 57, 60, 64]}  # he sings an E over the road's F, so nobody holds the F beside it against him
FAR = {"F": (77, 81), "G": (79, 83), "C": (79, 76), "Am": (76, 81), "C/F": (79, 76), "Am/F": (76, 81), "G/F": (79, 83)}


def _in(bar, *names):
    return any(s.S(n) <= bar < s.S(n) + s.form[n][1] for n in names)


def _air(y, over):
    """The room they stand in, coming back from the other side."""
    return y + .3 * p.side(room(band(y, 250, 6000), .7, .7, 5200), over)


LISTENS = accompany.Part(s, page.tune, dict(pre1=.4, c1=.9, on1=.4, v2=.4, c2=.9))  # the guitar lane's: in the verses he listens to the singer


def left():
    """Straight eighths under the palm, from the hole in the road to the brakes. In the first verse he has only the road and the stairs. The palm lifts in the choruses; nothing else about it ever changes."""
    quiet = LISTENS.eighths(NEAR)

    def play(bar):
        if _in(bar, "away", "lock", "v1", "dark", "brake", "off"):
            return ()
        if not _in(bar, "c2", "clouds", "c3"):
            return quiet(bar)
        return [(q / 2, NEAR[s.bars[bar]], (.72, .6, .66, .6)[q % 4] * 1.15, .12, .49) for q in range(8)]  # in beats
    return _air(driven.eighths(s, play, 5, -.8, 11), .8)


def right():
    """The same eighths on the other side and higher up, only when the song is wide. Before the first chorus, notes picked one at a time."""
    listens = LISTENS.eighths(OVER)

    def play(bar):
        if _in(bar, "c1"):
            return listens(bar)
        if _in(bar, "pre1"):
            return [(q / 4, PICK[s.bars[bar]], v, .15, .7) for q, v in ((0, .7), (3, .6), (6, .72), (9, .5), (11, .6), (14, .66))]
        if not _in(bar, "c1", "c2", "clouds", "c3") or bar in range(s.S("clouds"), s.S("clouds") + 4) or bar in range(s.S("c2") + 8, s.S("c2") + 12):  # not over the map
            return ()
        return [(q / 2, OVER[s.bars[bar]], (.72, .58, .66, .58)[q % 4], .1, .49) for q in range(8)]
    return _air(driven.eighths(s, play, 9, .8, 7, "twin", "both"), -.8)


def cry():
    """One guitar alone over the middle. It asks low, asks higher, and then climbs away from everybody to the highest note in the song and stays on it until the lights go. One long note comes back at each end of the last chorus."""
    c, z = s.S("clouds"), s.S("c3")
    m = s.S("c2") + 12
    return driven.lead(s, [(m + 1, 1.5, [(0, 74), (.5, 76)], 2.4, .75), (m + 3, 2, [(0, 70), (.4, 72)], 1.9, .7), (c + 1, 2, [(0, 62), (.5, 64)], 1.9, .65), (c + 2, 0, [(0, 67), (.6, 69)], 4.8, .75), (c + 3, 1, 67, .9, .6), (c + 3, 2, 64, 1.8, .65),
                           (c + 5, 1, 67, .9, .7), (c + 5, 2, 71, 1.9, .75), (c + 6, 0, [(0, 74), (.7, 76)], 4.8, .85), (c + 7, 1, 74, .9, .75), (c + 7, 2, 71, .9, .75), (c + 7, 3, 74, .9, .8),
                           (c + 8, 0, [(0, 74), (.6, 76)], 2.9, .9), (c + 8, 3, 77, .95, .85), (c + 9, 0, 79, 2.4, .9), (c + 9, 2.5, 81, .7, .9), (c + 9, 3.25, 83, .7, .95), (c + 10, 0, [(0, 81), (.9, 84)], 7.95, 1),
                           (z + 3, 1, [(0, 65), (.5, 67)], 2.8, .8), (z + 5, 2, [(0, 74), (.5, 76)], 1.9, .85), (z + 11, 1, [(0, 65), (.5, 67)], 2.8, .85), (z + 13, 1.5, [(0, 74), (.5, 76)], 2.4, .95)], 4)


def night():
    """The size of the dark outside: one wide chord to a bar, opening as the middle goes on and all the way open in the last chorus."""
    notes = [(s.at(b), m, s.long(b, 0, 4) * 1.02, .6) for b in range(s.total) if _in(b, "clouds", "c3") for m in WIDE.get(s.bars[b]) or s.chords[s.bars[b]][1]]
    a, z, e = s.at(s.S("clouds")), s.at(s.S("dark")), s.at(s.S("c3"))
    return instruments.play("synth", notes, s.N / 48000, 6, "night", patch="warm", knob=[(a, .25), (z - .1, .7), (e, .8), (e + 24, .95)])


def lamps():
    """Street lamps going over: one high note to a slab, ringing into the next."""
    return p.chime(s, [(s.at(b, q), FAR[s.bars[b]][q // 2], 1.5, .55 - .05 * q) for b in range(s.total) if _in(b, "c1", "c2", "c3") and not s.S("c2") + 8 <= b < s.S("c2") + 12 for q in (0, 2)], 5, .5, 5)


PLAYERS = dict(bass=bass, drums=drums, left=left, right=right, cry=cry, night=night, lamps=lamps)
