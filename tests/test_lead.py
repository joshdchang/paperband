"""Who has the lead is one word, and the words that are said come out of the dictionary."""
import re
from types import SimpleNamespace

import numpy as np
import pytest

from paperband import cli
from paperband.voice import close, lead, said, worded
from paperband.voice.gesture import KEPT, Gestures

ROW = [(1.0, 62, .3, "SOME", 2), (1.3, 62, .2, "bo", 0), (1.5, 64, .2, "dy", 0), (1.7, 65, 1.2, "CAME", 2), (2.9, 64, .4, "~", 0), (3.3, 62, .3, "a", 0), (3.6, 60, .6, "wake.", 2)]


@pytest.mark.skipif(not KEPT.is_file(), reason="his humming is measured only on his own machine")
def test_one_word_chooses_who_and_the_rest_of_the_line_stays(monkeypatch):
    asked = {}
    for name, module in (("hum", close), ("said", said), ("sung", worded)):
        monkeypatch.setattr(module, "lead", lambda s, tune, how, name=name, **k: asked.update({name: k}))
    for who in ("hum", "said", "am_michael", "tenor", "aunt"):
        lead.sung_by(who, None, [("v1", ROW)], dict(v1=()), vary=.5, touch={("v1", 0): .8}, gestures=Gestures, seeds=dict(v1=2))
        if who == "hum":
            assert set(asked["hum"]) == {"vary", "touch", "gestures"} and isinstance(asked["hum"]["gestures"], Gestures)
        if who == "am_michael":
            assert asked["said"]["who"] == who and "seeds" not in asked["said"]
        if who in ("tenor", "aunt"):
            assert asked["sung"]["who"] == who and asked["sung"]["seeds"] == dict(v1=2) and asked["sung"]["gestures"] is Gestures
    assert all(k["vary"] == .5 and k["touch"] == {("v1", 0): .8} for k in asked.values())
    with pytest.raises(ValueError, match="nobody called bob"):
        lead.sung_by("bob", None, [], {})


def test_notes_are_put_together_into_words_and_the_dictionary_says_them():
    assert said.words(ROW) == [(0, 3, "somebody", "sˈʌmbˌɑdi"), (3, 5, "came", "kˈAm"), (5, 7, "awake", "əwˈAk")]


def test_a_song_can_say_a_word_its_own_way_and_cut_it_where_it_likes():
    got = said.words(ROW, says=dict(a="ə", wake="wˈAk"), sounds=dict(came="K AH1 M"))
    assert got[1:] == [(3, 5, "came", "kˈʌm"), (5, 6, "a", "ə"), (6, 7, "wake", "wˈAk")]


def test_said_an_octave_under_when_that_is_where_the_speaker_talks(monkeypatch):
    seen = {}
    monkeypatch.setattr(said, "lines", lambda s, rows, who, voice, loose, **k: (seen.update({who: k["down"]}), (np.full((s.N, 2), .1, "f"), []))[1])
    for who in ("af_nicole", "am_onyx"):
        said.lead(SimpleNamespace(N=48000), [("v1", ROW)], dict(v1=()), who)
    assert seen == dict(af_nicole=-12 * round((62 - 56) / 12), am_onyx=-12)


def test_nobody_has_to_know_of_a_command_that_the_help_leaves_out():
    have = {*cli.ALONE, *cli.MACHINE, *cli.SONGS, *cli.CHECKS, *cli.FIND, *cli.LISTEN, "read", "hooks", "sing", "ears", "name", "names", "blame"}
    assert not {c for c in have if not re.search(rf"(^  |\| |: |, ){c}\b", cli.HELP, re.M)}
