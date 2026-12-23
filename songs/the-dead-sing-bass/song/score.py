"""The Dead Sing Bass. Three sides of a square sing and leave a hole where the fourth should answer; each time the hole comes round something else is in it: feet, a break, the sub, and at the very end, people.

Everything is on one page, song.txt. The key is written as A flat because that is how the shapes are read: 1 fa, 2 sol, 3 la, 4 fa, 5 sol, 6 la, 7 mi, and a minor tune comes home to la (6, F)."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"fa": "ah", "sol": "oh", "la": "ah", "mi": "ee", "bass": "ei", "bench": "eh", "dear": "ee", "warm": "aw", "neath": "ee", "win": "ih", "dow": "oh", "dow's": "oh", "stove": "oh", "stove's": "oh", "spoons": "oo", "tre": "eh", "ble": "uh", "al": "ae", "or": "er", "ten": "eh", "brea": "ee", "thing": "ih", "thing's": "ih", "tune": "oo", "chair": "eh", "fore": "aw", "o": "oh", "ta": "ei", "shoes": "oo", "kept": "eh", "nev": "eh", "ding": "ih", "sings": "ih", "till": "ih", "wed": "eh", "who's": "oo", "i've": "ai", "you've": "oo", "got": "ah", "hold": "oh", "holding": "oh", "ing": "ih", "give": "ih", "note": "oh", "by": "ai", "bite": "ai", "breath": "eh", "back": "ae", "ah": "ah", "ooh": "oo", "hm": "oo"})
CHORDS = {"F5": (29, [53, 60, 65, 72]), "Fm": (29, [53, 60, 65, 68]), "Eb": (27, [55, 58, 63, 70]), "Ab": (32, [56, 63, 68, 72]), "C5": (36, [55, 60, 67, 72]), "Bb5": (34, [53, 58, 65, 70]), "Db": (25, [53, 56, 61, 68])}
SHAPE = {"F5": "022000", "Fm": "022000", "Eb": "xx0232", "Ab": "320003", "C5": "x24432", "Bb5": "x02220", "Db": "x32010"}  # capo 1
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS)
SCORE, TUNE = SHEET.score, SHEET.tune
FOUND = Path(__file__).parent.parent / "found"
STOPS = []
