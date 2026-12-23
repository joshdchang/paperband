"""What he sang is lined up by where his voice is, a note he chose stays his, and the voices behind him sing where and when he did."""

from dataclasses import replace

import numpy as np
import pytest

from soundings import SR
from soundings.person import Line, Note, leaning
from soundings.person.himself import READER, _late, _octave, above, alone, as_sung, chords, his_tune, let_go, likeness, only, ready, rounder, steady, turns, within
from soundings.person.takes import loud, pitch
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


def test_the_room_sinks_away_behind_him_and_what_is_not_his_goes():
    h = _read()
    h.take.y[int(4.6 * SR)] = h.take.y[int(.2 * SR)] = .9  # his finger on the button
    y = alone(h).take.y
    assert np.abs(y[: int(.35 * SR)]).max() == 0 and np.abs(y[int(4. * SR):]).max() == 0
    sung = slice(int(1.05 * SR), int(2.1 * SR))
    assert np.allclose(y[sung], h.take.y[sung], rtol=.02, atol=1e-4)
    size = lambda a, z: np.std(y[int(a * SR): int(z * SR)]) / np.std(h.take.y[int(a * SR): int(z * SR)])
    fading = [size(a, a + .05) for a in (3.4, 3.45, 3.5, 3.55, 3.6)]
    assert fading == sorted(fading, reverse=True) and fading[0] > .6 and fading[-1] < .2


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
    before = pitch(h.take.y)
    after = before + steady(h, before)
    held = slice(int(.75 * 200), int(1.35 * 200))
    assert np.nanstd(after[held]) < .6 * np.nanstd(before[held])
    slide = int(1.5 * 200)
    assert abs(after[slide] - before[slide]) < .35


def test_the_model_copies_him_at_his_firmest_and_it_is_made_once(tmp_path):
    import soundfile as sf
    quiet, firmly = _read(), _read()
    quiet = Heard(Take("quiet", quiet.take.y * .2, 10.0), quiet.said, "")
    path = likeness([quiet, firmly], tmp_path / "voice" / "himself.wav", most=3.)
    y, r = sf.read(path)
    assert r == SR and 2 < len(y) / SR < 3.2
    want = firmly.take.y[round(.87 * SR): round(.87 * SR) + len(y)]
    assert np.corrcoef(y[:SR], want[:SR])[0, 1] > .99
    assert likeness([], path) == path


def test_the_creak_goes_out_of_a_held_note_and_the_note_and_the_s_stay():
    t, rng = np.arange(2 * SR) / SR, np.random.default_rng(3)
    hz = 150 * 2 ** (.3 * np.sin(2 * np.pi * 1.1 * t) / 12)  # nobody holds it perfectly still
    turn = np.cumsum(hz) / SR
    note = .1 * sum(np.sin(2 * np.pi * k * turn) / k for k in range(1, 27))
    air = rng.normal(0, .012, len(t))
    note[: SR // 2] = 0
    y = rounder((note + air).astype("f"), much=1.)
    s, held = slice(SR // 10, 4 * SR // 10), slice(SR, 7 * SR // 4)
    assert np.array_equal(y[s], (note + air).astype("f")[s])
    assert np.std((y - note)[held]) < .62 * np.std(air[held])
    assert np.dot(y[held], note[held]) / np.dot(note[held], note[held]) == pytest.approx(1, abs=.06)


def test_a_short_word_that_jumps_is_a_crack_and_not_his_choice():
    n = Note(11.0, 11.2, 50, "the")
    h = his_tune(Heard(Take("a", np.zeros(9, "f"), 10.0), [Said(n, 0, 11.0, 11.2, .9, -3.2)], ""), scale=set(range(12)))
    assert h.said[0].note.pitch == 50 and h.wrong[0][0] == 0


def test_one_turn_goes_out_as_the_next_comes_in_and_leaves_no_hole():
    a, b = _read(), _read()
    b = Heard(Take("b", b.take.y, 12.6), [Said(s.note, 0, s.start + 2.6, s.end + 2.6, s.clear, s.off) for s in b.said], "")
    span = turns({11.0: a, 13.6: b})
    assert span[11.0][1] == span[13.6][0] and a.said[-1].end < span[11.0][1] < b.said[0].start
    flat = lambda h: Heard(Take("f", np.ones(len(h.take.y), "f"), h.take.start), h.said, "")
    x, y = within(flat(a), *span[11.0]).take, within(flat(b), *span[13.6]).take
    both = lambda s: x.y[round((s - x.start) * SR)] ** 2 + y.y[round((s - y.start) * SR)] ** 2
    at = span[11.0][1]
    assert all(both(at + d) == pytest.approx(1, abs=.01) for d in (-.2, -.03, 0, .02, .2))
    assert x.y[round((at + .1 - x.start) * SR):].max() == pytest.approx(0, abs=1e-6) and y.y[: round((at - .1 - y.start) * SR)].max() == 0


def test_a_last_word_lasts_as_long_as_he_holds_it():
    """The reader said "snow" was over a third of a second before he stopped, and everything after that was cut off."""
    h = _read()
    early = Heard(h.take, [*h.said[:2], Said(h.said[2].note, 0, h.said[2].start, 12.8, .9, 0.)], "")
    p, e = pitch(h.take.y), loud(h.take.y, 5)
    n = min(len(p), len(e))
    got = let_go(early, p[:n], e[:n])
    assert got.said[-1].end == pytest.approx(13.36, abs=.05)
    assert got.said[0].end <= got.said[1].start + 1e-6 and got.said[1].end < 12.4


def test_a_try_is_put_right_in_one_go_and_the_sound_of_it_is_left_alone(monkeypatch):
    from soundings.person import vocal
    h, moves, real = _read(), [], vocal.move
    h.said[1] = Said(h.said[1].note, 0, h.said[1].start, h.said[1].end, .9, 0.)
    monkeypatch.setattr(vocal, "move", lambda *a, **k: moves.append(1) or real(*a, **k))
    got = ready(h, {0, 2, 4, 5, 7, 9, 11})
    assert len(moves) == 1
    p = pitch(got.take.y)
    c = np.arange(len(p)) / 200 + got.take.start
    for s in got.said:
        assert abs(np.nanmedian(p[(c > s.start + .1) & (c < s.end - .05)]) - s.note.pitch) < .15
    assert np.abs(got.take.y[: int(.4 * SR)]).max() == 0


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


def _hum(seconds=20):
    e = np.full(seconds * leaning.GRID, -60.)
    for n, db_ in zip(LINE[0].notes, (-30., -20., -26.)):
        e[int(n.start * leaning.GRID): int(n.end * leaning.GRID)] = db_
    return e, -24.


def test_what_a_word_weighs_is_the_hum_and_then_what_the_words_say():
    hard = lambda **w: [s.note.hard for s in leaning.weights(_read(), _hum(), w).said]
    at, six, o = hard()
    assert six > o > at
    assert hard(at=12)[0] > at and hard(at=12)[1:] == [six, o]


def test_only_a_word_he_rushed_is_moved():
    h = _read()
    h.said[2] = replace(h.said[2], start=h.said[2].start - .12, end=h.said[2].end)  # the last word comes 120 ms early
    new = leaning.nudged(h)
    assert [round(s.start, 3) for s in new.said[:2]] == [round(s.start, 3) for s in h.said[:2]]
    assert .04 < new.said[2].start - h.said[2].start < .1
    own = slice(int(.5 * SR), int(2.05 * SR))  # up to where "six" is let go: the silence after it is what gives
    assert np.array_equal(new.take.y[own], h.take.y[own])


def test_a_held_word_is_longer_and_the_ones_before_it_are_not():
    h = _read()
    new = leaning.nudged(h, held={"o": .1})
    assert new.said[2].end - h.said[2].end == pytest.approx(.1, abs=.02)
    assert new.said[1].end == pytest.approx(h.said[1].end, abs=.01)


def test_a_big_word_goes_to_the_open_mouth_and_a_little_one_stays():
    h = _read()
    h.said = [replace(s, note=replace(s.note, hard=x)) for s, x in zip(h.said, (.5, 1.5, .5))]
    new, at = leaning.opened(h), lambda y, s: leaning.colour(y[int((s.start + .1 - 10) * SR): int((s.end - .1 - 10) * SR)])
    small, big = h.said[0], h.said[1]
    assert (at(new.take.y, big) - at(h.take.y, big))[2] > 2
    assert np.abs(at(new.take.y, small) - at(h.take.y, small))[2] < 1


def test_an_s_goes_down_and_a_vowel_does_not():
    h = _read()
    i = slice(int(2.3 * SR), int(2.45 * SR))
    h.take.y[i] += np.random.default_rng(2).normal(0, .08, i.stop - i.start).astype("f")
    y, size = leaning.softened(h).take.y, lambda z: np.sqrt((z ** 2).mean())
    assert size(y[i]) < .8 * size(h.take.y[i])
    v = slice(int(1.6 * SR), int(2.0 * SR))
    assert size(y[v]) == pytest.approx(size(h.take.y[v]), rel=.03)


def test_the_words_have_the_last_say():
    v = leaning.Fader(16 * SR, 1., words={"at": -6, "o$": -3})
    v.said = _read().said
    v.put("dry", np.ones(6 * SR, "f"), 10.)
    level = lambda t: v.stems["dry"][int(t * SR), 0]
    assert level(11.2) == pytest.approx(10 ** (-6 / 20), rel=.05) and level(11.8) == pytest.approx(1, rel=.05) and level(13.) == pytest.approx(10 ** (-3 / 20), rel=.05)
