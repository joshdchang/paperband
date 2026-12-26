"""Everything in paperband/instruments can be played the same way: notes in, sound out, the same seed the same sound."""
import numpy as np
import pytest

from banks.tools.measure import cents_off
from paperband import SR, instruments, ledger, sound
from paperband.instruments.guitar import STANDARD, fingering

PLAYED = [n for n in instruments.names() if not instruments.find(n).struck]


@pytest.mark.parametrize("name", PLAYED)
def test_a_note_is_that_note_and_nothing_is_silence(name):
    one = instruments.find(name)
    key = 33 if name == "sub_synth" else int(np.clip(60 if one.low < 50 else 72, one.low + 5, one.high - 5))  # a sub folds everything into its own octave
    y = instruments.play(name, [(.1, key, 1.4, .6), (1.8, key - 2, .5, .4)], 2.6, 3)
    assert y.shape == (round(2.6 * SR), 2) and np.isfinite(y).all() and .01 < np.abs(y).max() < 2
    assert name == "cymbal" or abs(cents_off(y[round(.1 * SR): round(1.5 * SR)], SR, key, start=.4, length=.9)) < 25
    assert np.array_equal(y, instruments.play(name, [(.1, key, 1.4, .6), (1.8, key - 2, .5, .4)], 2.6, 3))
    assert not instruments.play(name, [], 1.0).any()


@pytest.mark.parametrize("name", [n for n in PLAYED if instruments.find(n).ways])
def test_each_way_of_playing_is_another_sound(name):
    one = instruments.find(name)
    key = (one.low + one.high) // 2
    chord = (0, 5, 9) if name == "electric_guitar" else (0,)  # which way a pick goes is only heard on a chord
    plain, *others = (instruments.play(name, [(.1, key, .95, .6), *((1., key + 2 + up, .8, .6, how) for up in chord)], 2.2, 3) for how in ("", *one.ways))
    assert all(np.abs(y - plain).max() > .01 * np.abs(plain).max() for y in others)


def test_what_cannot_be_played_is_refused_in_words():
    with pytest.raises(KeyError, match="there is .*piano_soft"):
        instruments.play("piano", [], 1)
    with pytest.raises(ValueError, match="covers midi"):
        instruments.play("cello", [(0, 100, 1, .5)], 1)
    with pytest.raises(ValueError, match="there is palm up"):
        instruments.play("electric_guitar", [(0, 60, 1, .5, "bowed")], 1)


def test_one_written_tomorrow_is_like_the_others():
    @instruments.instrument("comb", 60, 96)
    def comb(notes, seconds, seed=0, wear=.3):
        out = sound.silence(round(seconds * SR))
        for when, key, long, hard in notes:
            sound.add(out, sound.both(np.sin(np.arange(round(long * SR)) / SR * 2 * np.pi * sound.hz(key))), when, hard)
        return out
    ledger.clear()
    assert np.abs(instruments.play("comb", [(0, 72, .5, .5)], 1, who="box")).max() > .4
    assert ledger.taken() == [("box", 0.0, 72, .5)] and instruments.find("comb").settings == dict(wear=.3)
    del instruments.KNOWN["comb"]


def test_two_notes_at_once_are_two_strings():
    chord = [(0., k, 1., .5) for k in (40, 47, 52, 55, 59, 64)]
    assert sorted(s for _, s in fingering(chord, STANDARD)) == [0, 1, 2, 3, 4, 5]
    with pytest.raises(ValueError, match="no string left"):
        fingering([*chord, (0., 45, 1., .5)], STANDARD)


def test_a_recording_that_clicks_is_left_out_once(monkeypatch):
    """The electric bass's lowest notes come from two frets up, slowed: once, also when two frets up is one of the low ones."""
    from paperband.instruments import keys
    asked, recorded = [], keys.recorded
    monkeypatch.setattr(keys, "recorded", lambda name, notes, *rest: (asked.extend(n[1] for n in notes), recorded(name, notes, *rest))[1])
    keys.play("bass_electric", [(0, 27, .3, .6), (.4, 33, .3, .6)], 1)
    assert sorted(asked) == [29, 33]
