"""What he sang is lined up by where his voice is, a note he chose stays his, and the voices behind him sing where and when he did."""

import numpy as np
import pytest

from soundings import SR
from soundings.person import Line, Note
from soundings.person.himself import READER, _late, _octave, above, alone, as_sung, chords, firm, his_tune, likeness, only, steady, whole
from soundings.person.takes import pitch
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


def test_a_try_is_cut_to_its_own_line():
    """He sings on from the line before, and its words were taken for this one's."""
    t = np.arange(4 * SR) / SR + 9.0
    y = np.random.default_rng(1).normal(0, .001, len(t))
    for a, z in ((9.1, 10.55), (11, 11.4), (11.4, 12.2), (12.6, 12.95)):
        on = (t >= a) & (t < z)
        y[on] += .2 * np.sin(2 * np.pi * 150 * t[on])
    line = [Line("Verse", 0, (Note(11.0, 11.4, 50, "at"), Note(11.4, 12.2, 53, "six")))]
    got = only(Take("a", y.astype("f"), 9.0), line)
    assert 10.55 <= got.start < 11 and 12.2 < got.end < 12.6


def test_a_note_that_wanders_is_steadied_and_a_slide_between_notes_is_not():
    n = [Note(10.5, 11.5, 50, "stay"), Note(11.5, 12.5, 55, "till")]
    c = np.arange(3 * SR) / SR + 10
    m = np.interp(c, [10.5, 11.44, 11.56, 12.5], [50, 50, 55, 55]) + .5 * np.sin(2 * np.pi * 1.6 * c)
    y = sum(np.sin(2 * np.pi * k * np.cumsum(440 * 2 ** ((m - 69) / 12)) / SR) / k for k in range(1, 9)) * .1 * ((c > 10.5) & (c < 12.5))
    h = Heard(Take("a", y.astype("f"), 10.0), [Said(q, 0, q.start - READER, q.end, .9, 0.) for q in n], "")
    before, after = pitch(h.take.y), pitch(steady(h).take.y)
    held = slice(int(.75 * 200), int(1.35 * 200))
    assert np.nanstd(after[held]) < .6 * np.nanstd(before[held])
    slide = int(1.5 * 200)
    assert abs(after[slide] - before[slide]) < .35


def test_his_voice_for_the_model_is_only_him(tmp_path):
    import soundfile as sf
    y, r = sf.read(likeness([_read(), _read(), _read(), _read(), _read(), _read()], tmp_path / "himself.wav"))
    assert r == SR and 2 < len(y) / SR < 12.5


def test_sung_again_the_note_is_the_models_and_the_breath_is_his():
    t = np.arange(2 * SR) / SR
    tone = lambda a: a * sum(np.sin(2 * np.pi * 150 * k * t) / k for k in range(1, 30))
    hiss = np.random.default_rng(2).normal(0, .02, len(t))
    own, again = (tone(.1) + hiss).astype("f"), tone(.2).astype("f")
    own[: SR // 2] = hiss[: SR // 2]  # an s before it
    again[: SR // 2] = 0
    y = firm(own, again)
    s, v = slice(SR // 8, 3 * SR // 8), slice(SR, 3 * SR // 2)
    assert np.std(y[s]) == pytest.approx(np.std(own[s]), rel=.05)
    noise = lambda x: np.std(x[v] - tone(np.std(x[v]) / np.std(tone(1.)[v]))[v])
    assert .1 * noise(own) < noise(y) < .75 * noise(own)


def test_a_harmony_is_another_try_on_other_notes_at_his_times():
    some = [_read(), _read(.02)]
    got = above(11.0, some, chords(dict(at=[[0, "C"]])))
    assert [p for p, *_ in got] == ["up", "up2"]
    for _, _, h in got:
        up = [q.note.pitch - n.pitch for q, n in zip(h.said, LINE[0].notes)]
        assert all(3 <= u <= 9 for u in up)
        p = pitch(h.take.y)
        c = np.arange(len(p)) / 200 + h.take.start
        assert abs(np.nanmedian(p[(c > 11.55) & (c < 12.1)]) - h.said[1].note.pitch) < .5
    a, b = (h.take.y[SR: 3 * SR] for _, _, h in got)
    assert not np.array_equal(a, b)  # nobody is his own copy
