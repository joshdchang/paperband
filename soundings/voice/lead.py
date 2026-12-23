"""Who has the lead, in one word. The tune, the way it moves and how hard each line is sung stay the same whoever it is.

    sung_by("hum", s, TUNE, HOW, ..)       no words: a hum with a little mouth for the vowels, for somebody real to sing over (close.py)
    sung_by("said", s, TUNE, HOW, ..)      the words, near a whisper, on the tune: a verse that is nearly talk (said.py). "am_michael", or any name in whisper.VOICES, is somebody else saying them
    sung_by("tenor", s, TUNE, HOW, ..)     the words, sung by somebody who doesn't exist (worded.py). Men: tenor boy deep uncle rough him; women: treble girl alto high aunt gran

A song's voice.py has two players for it, and one line to change:

    WHO = "tenor"

    def lead(who=WHO):
        return sung_by(who, s, TUNE, HOW, vary=.55, touch=TOUCH)

    def hummed():
        return lead("hum")

soundings mix puts lead in front of the band, and soundings mix hum puts hummed there instead."""
from .. import BANKS
from . import close, said, worded
from .whisper import VOICES


def singers():
    return (*sorted(p.stem for p in (BANKS / "people/examples").glob("*.json")), "him")


def sung_by(who, s, tune, how, *, gestures=None, down=None, says=None, sounds=None, loose=1.1, seeds=None, begins=(), longest=worded.LONG, **moves):
    """moves: seed, vary, reach and touch, as close.lead has them. gestures: a Gestures or its class.
    Only for words, and nothing to a hum: down (semitones under the page; left out, the octave that person lives in) and sounds ({"unpack": "AH1 N P AE1 K"}). Only for words that are said: says and loose (said.py).
    Only for words that are sung: seeds ({"v2": 2} sings that go another time), begins (sections that start a new go) and longest (seconds in one go)."""
    if who in singers():
        return worded.lead(s, tune, how, gestures=gestures, who=who, down=down, sounds=sounds, seeds=seeds, begins=begins, longest=longest, **moves)
    one = gestures() if isinstance(gestures, type) else gestures
    if who == "hum":
        return close.lead(s, tune, how, gestures=one, **moves)
    if who == "said" or who in VOICES:
        return said.lead(s, tune, how, **({} if who == "said" else dict(who=who)), down=down, says=says, sounds=sounds, loose=loose, gestures=one, **moves)
    raise ValueError(f"nobody called {who}: there is hum, said, {' '.join(singers())}, and to say it {' '.join(VOICES)}")
