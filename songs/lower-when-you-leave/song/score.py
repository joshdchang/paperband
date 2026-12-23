"""Lower When You Leave. A van with no driver goes round and round the block at night in the snow, playing one tune; as it passes, the tune falls a semitone, and so does whoever is in it.

At 34 km/h in cold air a sound drops by exactly a semitone as it goes by. Coming, the van is in E flat; leaving, it is in D, and that is the band's key. What it really plays is
halfway between, and nobody hears that until it stops.

The song is on one page, song.txt. soundings read verse shows it as it plays; soundings score checks it."""
from pathlib import Path

from soundings.sheet import Sheet
from soundings.voice import mouth

mouth.SAID.update({"low": "oh", "er": "er", "sound": "au", "leave": "ee", "bare": "eh", "foot": "uu", "owe": "oh", "left": "eh", "driv": "ai", "bod": "ah", "y's": "ee", "knows": "oh", "here": "ih", "pound": "au", "stop": "ah", "two": "oo", "since": "ih", "tues": "oo", "day": "ei", "coat": "oh", "driving": "ai", "ah": "ah", "dug": "uh", "space": "ei", "spoon": "oo", "want": "ah", "have": "ae", "glove": "uh", "door": "aw", "key": "ee", "plug": "uh", "bath": "ae", "snow": "oh", "stairs": "eh", "whose": "oo", "tune": "oo", "half": "ae", "kerb": "er", "move": "oo", "won": "oh", "says": "eh", "i've": "ai", "i'll": "ai", "had": "ae", "heard": "er", "won't": "oh", "round": "au", "gain": "eh", "an": "ah", "sat": "ae", "came": "ei"})

# name: (lowest note, as a bass plays it; [the chord, low to high]). D and A ring through nearly all of them: the guitars are tuned to that
CHORDS = {"D": (38, [57, 62, 64, 66]), "Bm7": (35, [57, 59, 62, 66]), "G": (31, [59, 62, 66, 69]), "Asus": (33, [57, 62, 64, 69]), "D/F#": (30, [57, 62, 64, 66]), "A": (33, [57, 61, 64, 69]), "Em7": (28, [55, 59, 62, 66])}
COMING = ("c3", "bet")  # the van is coming back, so everybody is a semitone up
STOPPED = ("stop",)  # and here is what it really plays, halfway


class Street(Sheet):
    """A page written in the key of leaving. Where the van is coming, everything written sounds a semitone higher; where it has stopped, half of that."""

    def up(self, bar):
        k = next(k for k in reversed(self.first) if self.first[k] <= bar)
        return 1 if k in COMING else .5 if k in STOPPED else 0

    def pitch(self, e, one):
        return super().pitch(e, one) + self.up(e.bar)

    def _sung(self, words, who="sing"):
        s = self.score
        s.chords = s.chords | {k + "^": (low + 1, [m + 1 for m in mid]) for k, (low, mid) in s.chords.items() if "^" not in k}
        s.bars = [k + "^" if self.up(b) == 1 and "^" not in k else k for b, k in enumerate(s.bars)]
        return super()._sung(words, who)


SHEET = Street(Path(__file__).with_name("song.txt"), CHORDS, lead=.4, tail=1.5)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = [(SCORE.S("wheel", 7), 1, 3)]
