"""The Ground Lets Go. The first time anybody flew, told by one figure: a low note, a short one thrown up from the ground, thrown up again to the same height, and then, sooner than it should, much further, where it hangs.

What it is thrown from is always the same D over middle C. On the ground it is the fifth of G. In the middle the short note runs and runs and the leap doesn't come; everything stops but that note, and when the ground comes back under it, it is B flat. The D hasn't moved. It is the third now.

The music is on one page, song.txt."""
from pathlib import Path

from paperband.sheet import Sheet

# name: (the lowest note, [what is in the chord, by pitch class from middle C]). The third is left out where the bass or the tune has it
_on = lambda *mid: (31, list(mid))
CHORDS = {
    "G5": _on(67, 62, 69), "Gend": _on(67, 62, 71), "Cmaj9/G": _on(64, 67, 71, 62), "Em9/G": _on(64, 67, 71, 62), "Dsus/G": _on(62, 67, 69, 60), "D/G": _on(62, 66, 69, 64), "Eb/G": _on(63, 67, 70), "F/G": _on(65, 69, 60),
    "Bm/F#": (42, [59, 62, 66]), "Bm": (35, [62, 66, 59, 69]), "D/C": (36, [62, 66, 69]), "D/F#": (30, [62, 69, 66, 64]),
    "Cmaj9": (36, [64, 67, 71, 62]), "G/B": (35, [67, 71, 62]), "Em9": (28, [64, 67, 71, 62]), "Dsus": (26, [62, 67, 69, 60]), "D": (26, [62, 66, 69, 64]), "only D": (31, [62]),
    "Gbmaj7": (30, [70, 61, 65]), "Ab6": (32, [63, 60, 65, 70]),
    "Bb": (34, [70, 62, 65, 60]), "Ab": (32, [60, 67, 62, 65]), "Gm9": (31, [67, 70, 62, 65]), "Bb/D": (26, [70, 62, 65, 60]), "Cm9": (24, [67, 70, 62, 65]), "Ebmaj9": (27, [67, 70, 62, 65]), "Fsus": (29, [65, 70, 60, 62]), "F": (29, [65, 69, 60, 62]),
}
UP = {"breath", "air", "sky", "loose", "top"}  # sections written in B flat, the key of the air

SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.25, tail=4.5)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
