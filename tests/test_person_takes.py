"""Joining and finishing a voice, on a made-up one: pulses through two resonances, so what was asked for is known exactly."""
from dataclasses import replace

import numpy as np
import pytest

from soundings import SR
from soundings.person import Line, Note, takes, vocal
from soundings.person.takes import Heard, Said, Take, comp, loose, mend, pitch


def voice(notes, seconds, off=0.0, seed=0):
    """notes: (start, end, midi)."""
    rng, n = np.random.default_rng(seed), int(seconds * SR)
    y = np.zeros(n)
    for a, z, p in notes:
        t = np.arange(int((z - a) * SR)) / SR
        f = 440 * 2 ** ((p + off - 69) / 12)
        x = sum(np.sin(2 * np.pi * f * k * t) / k * (1 / (1 + ((f * k - 600) / 300) ** 2) + .4 / (1 + ((f * k - 1500) / 300) ** 2)) for k in range(1, 24))
        x *= np.minimum(1, np.minimum(t, t[::-1]) / .02)
        y[int(a * SR): int(a * SR) + len(x)] += x
    return (y / np.abs(y).max() * .5 + 1e-5 * rng.standard_normal(n)).astype("f")


ROWS = [(.2, .6, 50), (.8, 1.2, 55), (1.4, 1.8, 52)]
LINES = [Line("h1", 0, tuple(Note(a, z, p, w) for (a, z, p), w in zip(ROWS, ("one", "two", "lights"))))]


def heard(name, y, wrong=()):
    return Heard(Take(name, y, 0.), [Said(n, 0, n.start, n.end - .05, 1., 0.) for n in LINES[0].notes], "one two lights", wrong=list(wrong))


def middle(y):
    p = pitch(y)
    return [float(np.nanmedian(p[int((a + .1) * 200): int((z - .1) * 200)])) for a, z, _ in ROWS]


def test_moving_nothing_changes_nothing():
    y = voice(ROWS, 2)
    x = vocal.move(y, pitch(y))
    assert np.sqrt(((x - y)[: int(1.9 * SR)] ** 2).mean()) < .03 * y.std()


def test_tuning_puts_a_flat_note_on_the_note():
    y = voice(ROWS, 2, off=-.4)
    x = vocal.move(y, p := pitch(y), vocal.tune(y, 0, LINES, 1., p))
    assert middle(x) == pytest.approx([50, 55, 52], abs=.08)


def test_another_take_is_laid_on_the_lead():
    a, b = voice(ROWS, 2), voice([(s + .06, z + .06, p) for s, z, p in ROWS], 2)
    x = vocal.move(b, pitch(b), when=vocal.lined_up(b, a))
    first = lambda v: np.argmax(np.convolve(np.abs(v), np.ones(200), "same") > 5) / SR
    assert abs(first(x[int(.7 * SR):]) - first(a[int(.7 * SR):])) < .012


def test_a_wrong_word_comes_from_another_take_and_the_join_is_in_the_gap():
    good, other = voice(ROWS, 2), voice(ROWS, 2, seed=1)
    one, cuts = comp([heard("a", good, [(1, .8, "'two' is not there")]), heard("b", other)])
    assert [n for _, n, _ in cuts][:2] in (["a", "b"], ["b"])
    assert all(not a < t < z for _, _, t in cuts[1:] for a, z, _ in ROWS)
    assert np.abs(np.diff(one.y)).max() < 1.3 * np.abs(np.diff(good)).max()


def test_a_favourite_without_faults_stays_whole():
    a, b = (heard(n, voice(ROWS, 2, seed=i)) for i, n in enumerate("ab"))
    assert [n for _, n, _ in comp([a, b], order=("b",))[1]] == ["b"]


def test_the_same_words_again_are_another_take():
    used, order = {}, ("a", "b")
    both = [heard(n, voice(ROWS, 2, seed=i)) for i, n in enumerate("ab")]
    assert comp(both, order, used=used)[0].name != comp(both, order, used=used)[0].name


def test_a_loose_s_is_found_and_pulled_in():
    y = voice(ROWS, 2.3)
    s = takes.high(np.random.default_rng(1).standard_normal(int(.07 * SR)).astype("f"), 5000) * .1
    y[int(1.93 * SR): int(1.93 * SR) + len(s)] += s
    h = heard("a", y)
    h.said[-1].end = 1.95
    assert .1 < loose(h)[0][1] < .16
    after = heard("a", mend(h))
    after.said[-1].end = 1.9
    assert not loose(after)


def test_a_second_voice_keeps_to_the_chord():
    up = vocal.harmony(LINES, lambda t: {7, 11, 2})
    assert all(3 <= b.pitch - a.pitch <= 9 for a, b in zip(LINES[0].notes, up[0].notes))
    assert all(n.pitch % 12 in {7, 11, 2} for n in up[0].notes)


def test_a_section_comes_out_wide_and_whole():
    v = vocal.Vocal(4 * SR, .5, say=lambda s: None)
    v.section(LINES, [heard("a", voice(ROWS, 2.2))], dict(left=[heard("b", voice(ROWS, 2.2, .1))], right=[heard("c", voice(ROWS, 2.2, -.1))]), full=1, throws=("lights",), hold=.1)
    x = v.total()
    assert np.isfinite(x).all() and np.abs(x).max() < 1
    assert {"dry", "left", "right", "plate", "throw"} <= set(v.stems)
    assert .2 < (x[:, 0] - x[:, 1]).std() / x.sum(1).std() < .9


def test_a_bigger_man_on_the_same_note_is_darker():
    y = voice(ROWS, 2)
    p, mean = pitch(y), lambda v: (np.abs(np.fft.rfft(v)) ** 2 @ np.fft.rfftfreq(len(v), 1 / SR)) / (np.abs(np.fft.rfft(v)) ** 2).sum()
    big = vocal.move(y, p, size=1.1)
    assert middle(big) == pytest.approx(middle(y), abs=.05)
    assert mean(big) < .97 * mean(y)


def test_a_listeners_favourite_is_believed_over_the_reader():
    a, b = heard("a", voice(ROWS, 2), [(1, .8, "'two' is not there")]), heard("b", voice(ROWS, 2, seed=1))
    assert [n for _, n, _ in comp([a, b], order=("a",))[1]] == ["a"]
    assert "b" in [n for _, n, _ in comp([a, b])[1]]


def test_a_folk_chorus_is_narrower_and_drier_than_a_pop_one():
    def made(kind):
        v = vocal.Vocal(4 * SR, .5, say=lambda s: None, kind=kind)
        v.section(LINES, [heard("a", voice(ROWS, 2.2))], dict(left=[heard("b", voice(ROWS, 2.2, .1))], right=[heard("c", voice(ROWS, 2.2, -.1))]), full=1)
        x = v.total()
        return (x[:, 0] - x[:, 1]).std() / x.sum(1).std(), np.sqrt((x[int(2.4 * SR):] ** 2).mean()), v.stems
    (wide, tail, _), (narrow, dry, stems) = made("pop"), made("folk")
    assert narrow < .8 * wide and dry < .3 * tail and "slap" not in stems


@pytest.mark.parametrize("up", [-6, 0, 8])
def test_bringing_him_forward_leaves_him_his_chest(up):
    """The first harmonic of a low voice was taken for rumble once, because the records it is held against are sung higher."""
    y = voice([(a, z, p + up) for a, z, p in ROWS], 2)
    x = vocal.forward(y, 52 + up)

    def chest(v):  # his first two harmonics, against all of him
        f, e = np.fft.rfftfreq(len(v), 1 / SR), np.abs(np.fft.rfft(v)) ** 2
        return 10 * np.log10(e[f < 2.4 * 440 * 2 ** ((52 + up - 69) / 12)].sum() / e.sum())
    assert chest(x) > chest(y) - 4


def test_a_word_he_leans_on_is_louder_when_everything_is_done():
    """Words that are all told to be as hard as each other are left as he sang them: Josh's own are."""
    y, h = voice(ROWS, 2), heard("a", voice(ROWS, 2))
    assert vocal.weigh(y, 0, h.said) is y
    said = [Said(replace(s.note, hard=k), 0, s.start, s.end, 1., 0.) for s, k in zip(h.said, (1, .65, 1))]
    x, size = vocal.weigh(y, 0, said, 1.), lambda v: np.array([20 * np.log10(v[int((a + .1) * SR): int((z - .1) * SR)].std()) for a, z, _ in ROWS])
    assert (size(x)[[0, 2]].mean() - size(x)[1]) == pytest.approx(-24 * np.log10(.65), abs=1)
