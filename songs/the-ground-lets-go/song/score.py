"""The Ground Lets Go. The first time anybody flew: one note that never moves, and the ground that does.

A D over middle C is there from the first second to the last. On the ground it is the fifth of G, and everything grows out of it: first the gaps between are filled, two notes a bar and then all of them, then there is a floor, then a tune.
The tune leaves the ground once and comes back. The second time it climbs until it lands on that same D, high up; everything else stops; and when it starts again the bass is on B flat. The note hasn't moved. It is the third now, and the ground is going down: B flat, A flat, G, E flat, and the note is in every one of them.

The music is on one page, song.txt."""
from pathlib import Path

from paperband.sheet import Sheet

# name: (the lowest note, [what is in the chord, by pitch class from middle C]). The third is left out where the bass or the tune has it
_on = lambda *mid: (31, list(mid))
CHORDS = {
    "G5": _on(67, 62, 69), "Gend": _on(67, 62, 71), "Cmaj9/G": _on(64, 67, 71, 62), "Em9/G": _on(64, 67, 71, 62), "Dsus/G": _on(62, 67, 69, 60), "D/G": _on(62, 66, 69, 64), "Eb/G": _on(63, 67, 70), "F/G": _on(65, 69, 60),
    "Cmaj9": (36, [64, 67, 71, 62]), "G/B": (35, [67, 71, 62]), "Em9": (28, [64, 67, 71, 62]), "Dsus": (26, [62, 67, 69, 60]), "D": (26, [62, 66, 69, 64]), "only D": (31, [62]),
    "Bb": (34, [70, 62, 65, 60]), "Ab": (32, [60, 67, 62, 65]), "Gm9": (31, [67, 70, 62, 65]), "Bb/D": (26, [70, 62, 65, 60]), "Cm9": (24, [67, 70, 62, 65]), "Ebmaj9": (27, [67, 70, 62, 65]), "Fsus": (29, [65, 70, 60, 62]), "F": (29, [65, 69, 60, 62]),
}
UP = {"breath", "air"}  # sections written in B flat, the key of the air

SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.5, tail=4.5)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
