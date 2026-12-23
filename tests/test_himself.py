"""What he sang is lined up by where his voice is, a note he chose stays his, and the voices behind him sing where and when he did."""
import json

import numpy as np
import pytest

from soundings import SR
from soundings.person import Line, Note
from soundings.person.himself import READER, _joined, _late, _octave, alone, as_sung, chords, his_tune, likeness
from soundings.person.takes import Heard, Said, Take

LINE = [Line("Verse", 0, (Note(11.0, 11.4, 50, "at", False), Note(11.4, 12.2, 53, "six", True), Note(12.6, 13.4, 48, "o", True)))]


def _voice(late, octave=0, seconds=6):
    t = np.arange(seconds * SR) / SR + 10
    y = np.random.default_rng(1).normal(0, .001, len(t))
    for n in LINE[0].notes:
        on = (t >= n.start + late) & (t < n.end - .04 + late)
        hz = 440 * 2 ** ((n.pitch + octave - 69) / 12)
        y[on] += .1 * sum(np.sin(2 * np.pi * hz * k * t[on]) / k for k in range(1, 9))
    return Take("a-1", y.astype("f"), 10.0)


@pytest.mark.parametrize("late", [0, .16, .52, .92])
def test_how_late_a_try_is(late):
    found, fit = _late((_voice(late), LINE))
    assert abs(found - late) < .06 and fit > .7


@pytest.mark.parametrize("octave", [0, 12, -12])
def test_the_octave_he_sings_in(octave):
    assert _octave((_voice(.3, octave), LINE)) == octave


def test_a_note_he_chose_becomes_the_note_and_a_missed_one_does_not():
    said = [Said(n, 0, n.start, n.end, .9, off) for n, off in zip(LINE[0].notes, (.6, 3.8, 0.0))]
    h = his_tune(Heard(Take("a", np.zeros(9, "f"), 10.0), said, "", wrong=[(0, 11, "off its note by +0.6"), (1, 11.4, "off its note by +3.8")]), scale={0, 2, 4, 5, 7, 9, 11})
    assert [s.note.pitch for s in h.said] == [50, 57, 48]
    assert [w[0] for w in h.wrong] == [0]


def _read(late=0.):
    take = _voice(late, seconds=5)
    return Heard(take, [Said(n, 0, n.start + late - READER, n.end + late - .06, .9, 0.) for n in LINE[0].notes], "at six o")


def test_the_others_sing_when_he_sang_and_not_when_the_page_says():
    notes = as_sung(_read(.1))[0].notes
    assert [round(n.start, 3) for n in notes] == [11.1, 11.5, 12.7]
    assert all(a.end <= b.start + 1e-6 for a, b in zip(notes, notes[1:])) and all(n.end > n.start for n in notes)


def test_nothing_is_left_before_his_first_word_or_after_his_last():
    h = _read()
    h.take.y[int(4.6 * SR)] = h.take.y[int(.2 * SR)] = .9  # his finger on the button
    y = alone(h).take.y
    assert np.abs(y[: int(.5 * SR)]).max() == 0 and np.abs(y[int(4.2 * SR):]).max() == 0
    inside = slice(int(1 * SR), int(3.4 * SR))
    assert np.array_equal(y[inside], h.take.y[inside])


@pytest.mark.parametrize("name, up, want", [("Fmaj7", 0, {6, 10, 1}), ("C/E", 0, {1, 5, 8}), ("Fm/Ab", 0, {6, 9, 1}), ("Gsus4", 5, {1, 6, 8})])
def test_the_chord_behind_a_moment(name, up, want):
    at = chords(dict(capo=1, at=[[0, "C"], [2.0, name], [4.0, "C"]]), up)
    assert at(2.0) == at(3.9) == want


def test_his_voice_for_the_engine_has_every_word_he_sang(tmp_path):
    singer = likeness([_read()], tmp_path)
    e = singer.example()
    said = json.loads(e.notes.read_text())[0]
    long = sum(map(float, said["duration"].split()))
    assert [n for n in said["note_pitch"].split() if n != "0"] == ["50", "53", "48"]
    assert abs(long - said["time"][1] / 1000) < .03 and abs(len(said["f0"].split()) / 50 - long) < .1


def test_two_pieces_become_one_take_with_nothing_moved():
    a, b = _read(), _read()
    b = Heard(Take("b", b.take.y, 15.0), [Said(s.note, 1, s.start + 5, s.end + 5, s.clear, s.off) for s in b.said], "again")
    h = _joined([b, a])
    assert h.take.start == 10 and len(h.said) == 6 and np.array_equal(h.take.y[5 * SR:], b.take.y)
