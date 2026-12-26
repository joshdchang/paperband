"""Light Under the Door, a piece with nobody singing. The tune has words all the same, on the page: they decide how the saxophone says it, and are there for whoever wants to sing it one day. Somebody has been up all night working something out, and the room is getting light without their noticing.

The music is on one page, song.txt. The figure always stops on re, the second step. The one chord held back is the major chord built on that step (II): when it arrives, the note that never settled is the ground."""
from pathlib import Path

from paperband.sheet import Sheet
from paperband.voice import mouth

mouth.SAID.update({"arm": "ah", "ket": "eh", "moth": "aw", "moves": "oo", "starts": "ah", "sun's": "uh", "tle's": "uh", "ven": "eh"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). Middle C is 60, and 1 is A flat
CHORDS = {
    "I": (32, [56, 63, 68, 70, 72]), "I/3": (36, [60, 63, 68, 70, 72]), "IV": (37, [56, 60, 65, 68, 72]), "vi": (29, [56, 60, 63, 68, 70]),
    "V": (39, [58, 63, 65, 70, 75]), "V_": (27, [58, 63, 65, 70, 75]), "II": (34, [58, 62, 65, 70, 74]),
}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=1.0, tail=7, middle=56)  # lead: the second in which the first note arrives backwards
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
