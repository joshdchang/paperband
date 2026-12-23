"""The singer made of instruments: what was played goes in and comes out, on its note, once at a time, and only while she sings."""
from types import SimpleNamespace

import numpy as np
import pytest

from soundings import SR
from soundings.voice import told as T
from soundings.voice.onethroat import RATE, STEP, along, followed, hz, sound
from soundings.voice.telling import Teller, step

LINE = [(1.0, 50, .3, "i", 0), (1.3, 54, .6, "LEFT", 2), (1.9, 50, .3, "the", 0), (2.2, 57, 1.2, "LIGHT", 2)]
AGAIN = [(t + 4, m, d, w, lean) for t, m, d, w, lean in LINE]
TUNE = [("v1", LINE), ("v1", AGAIN)]
SONG = SimpleNamespace(N=9 * SR)


def slid(n=2400):
    t = np.arange(n) / RATE
    key = 50 + 5 * step(t, 1.05, .09) + .25 * np.sin(2 * np.pi * 5 * t) * (t > 1.3)
    turn = np.cumsum(np.interp(np.arange(n * STEP) / SR, t, hz(key))) / SR * 2 * np.pi
    y = sum(np.sin(k * turn + k * k) / k for k in range(1, 20)) + np.random.default_rng(1).normal(0, .02, len(turn))
    return t, key, y * np.hanning(len(turn))


def test_a_pitch_is_found_from_only_about_where_it_is():
    t, key, y = slid()
    got = followed(y, 50 + 5 * step(t, 1.0, .03), len(t))
    assert np.percentile(np.abs(got - key)[100:-100], 95) < .03


def test_a_sound_taken_apart_and_put_together_is_the_same_sound():
    t, key, y = slid()
    again = sound(along(y, key, len(t)), key)
    assert 20 * np.log10(np.std(again - y[: len(again)]) / np.std(y)) < -25


@pytest.fixture(scope="module")
def sung():
    return T.told(SONG, TUNE, "low")


def test_every_word_is_on_its_note_and_nothing_sounds_between_the_lines(sung):
    assert sung.shape == (SONG.N, 2) and np.isfinite(sung).all()
    for at, key, long, *_ in LINE + AGAIN:
        a, n = round((at - .05) * SR), int((long + .1) * RATE)
        got = followed(sung[a: a + n * STEP].mean(1).astype(float), np.full(n, float(key)), n, 3)
        assert abs(np.median(got[int(.5 * n): int(.75 * n)]) - key) < .5, (at, key)
    assert np.abs(sung[round(4.35 * SR): round(4.65 * SR)]).max() < .02 * np.abs(sung).max()


def test_a_take_comes_out_the_same_twice_and_another_one_is_another(sung):
    assert np.array_equal(sung, T.told(SONG, TUNE, "low"))
    assert not np.allclose(sung, T.told(SONG, TUNE, "low", seed=7), atol=1e-3)


def test_a_setting_nobody_has_is_said():
    with pytest.raises(ValueError, match="no singer has"):
        T.told(SONG, TUNE, dict(v1=dict(vowl=1)))


@pytest.mark.parametrize("mark, reach", [("/LEFT", ("last", "under")), ("^LEFT", ("climb",)), ("^the", ("break",)), ("\\LEFT", ("over",))])
def test_a_mark_on_the_page_decides(mark, reach):
    line = [(t, m, d, mark if w == mark.strip("/^\\") else w, lean) for t, m, d, w, lean in LINE]
    for seed in range(4):
        assert next(q for q in Teller(seed).said([line])[0] if q.marks).reach in reach


def test_her_timing_can_be_given_to_somebody_who_teaches_it(monkeypatch):
    kept, performed = [], T.performed
    monkeypatch.setattr(T, "performed", lambda *a: kept.append(performed(*a)) or kept[-1])
    T.told(SONG, TUNE, "low", seed=3)
    timed = T.timing(TUNE, "low", seed=3)
    assert [w[1:2] + w[3:] for _, r in timed for w in r] == [w[1:2] + w[3:] for _, r in TUNE for w in r]
    assert np.allclose([w[0] - .5 for _, r in timed for w in r], [q.at for line in kept[0][1] for q in line], atol=1e-4)  # told counts from half a second before the first word


def test_only_the_word_a_line_is_for_is_reached_for_with_all_she_has():
    rows = [[(t + 4 * i, *rest) for t, *rest in LINE] for i in range(40)]
    said = Teller(1).said(rows)
    assert all(q.wide <= .5 for line in said for q in line if q.reach and not q.big)
    assert sum(bool(q.reach) and q.wide == 1 for line in said for q in line if q.big) > 20
