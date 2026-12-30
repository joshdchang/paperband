"""A sweep is one hand moving across the strings of one acoustic."""

import numpy as np
import pytest

from paperband import BANKS, SR, ensemble as p, ledger
from paperband.instruments.guitar import STANDARD, wrist
from paperband.score import Score

SCORE = Score(120, [("one", 2)], ["Em", "Em"], {"Em": (40, [52, 55, 59, 64])}, lead=0.1)
OPEN = (40, 47, 52, 55, 59, 64)


def test_the_hand_crosses_the_written_strings_in_order():
    shapes = p.hands({"Em": "022000", 1: [(0, "022000"), (6, "024000")]})
    rows = [[(2, 0.5, "643", -10, 63)], [(8, 0.3, "124", 20, 30)]]
    hits, _ = wrist.crossing(SCORE, shapes, rows.__getitem__, STANDARD, np.random.default_rng(4))
    assert [h.note for h in hits] == [40, 52, 55, 64, 59, 54]
    assert [h.down for h in hits] == [True] * 3 + [False] * 3
    assert hits[0].time == pytest.approx(0.34)
    assert hits[0].time < hits[1].time < hits[2].time
    assert hits[2].time - hits[0].time == pytest.approx(0.063)
    assert hits[-1].time == pytest.approx(SCORE.at(1, 2) + 0.05)


def test_a_light_return_keeps_some_of_the_first_stroke():
    strikes = [wrist.Hit(0.1, 4, 59, True, 0.8), wrist.Hit(0.43, 4, 59, False, 0.22), wrist.Hit(0.9, 4, 59, True, 0.9)]
    _, duration, damp = next(wrist.ringing(strikes, [(0, OPEN)], 2.0, 1.25))
    assert 0.8 < duration < 0.9
    assert 0.3 < damp[0][1] < 1.0
    assert damp[1] == (0.9, 0.0)


def test_fingers_roll_off_the_far_strings_in_either_direction():
    def strikes(**options):
        rows = [(0, 0.7, "6431", -10, 32), (4, 0.42, "134", 6, 18), (6, 0.3, "23", 0, 0)]
        return wrist.crossing(SCORE, p.hands({"Em": "022000"}), lambda b: rows if b == 0 else None, STANDARD, np.random.default_rng(9), **options)[0]

    picked = strikes()
    assert picked == strikes(fingers=False)
    rolled = strikes(fingers=True)
    assert [hit[:-1] for hit in rolled] == [hit[:-1] for hit in picked]
    ratio = [a.force / b.force for a, b in zip(rolled, picked)]
    assert ratio[0] > 1 > ratio[3] > 0
    assert ratio[4] > 1 > ratio[6] > 0
    assert rolled[-2:] == picked[-2:]


def test_a_grazing_fingertip_leaves_the_note_but_a_firm_stroke_takes_it_over():
    hits = [wrist.Hit(t, 4, 59, down, v) for t, down, v in [(0.1, True, 0.7), (0.3, False, 0.02), (0.5, True, 0.3), (0.7, False, 0.81)]]
    _, duration, damp = next(wrist.ringing(hits, [(0, OPEN)], 2, 1, fingers=True))
    assert 0.99 < damp[0][1] < 1
    assert 0 < damp[1][1] < damp[0][1]
    assert damp[2] == (0.7, 0.0)
    assert duration == pytest.approx(0.64)


@pytest.mark.skipif(not (BANKS / "acoustic" / "chord0.flac").is_file(), reason="needs acoustic bank")
def test_finger_contact_changes_the_attack_and_keeps_the_recorded_tail(monkeypatch):
    # Inspect the string itself. The final IIR filter has a tail of its own.
    monkeypatch.setattr(wrist, "band", lambda x, lo, hi: x)

    def note(hit, **options):
        return wrist.sound(hit, 0.65, [], 1.25, np.random.default_rng(7), **options)

    for hit in [wrist.Hit(0, 1, 45, True, 0.8), wrist.Hit(0, 5, 64, False, 0.17)]:
        old = note(hit)
        np.testing.assert_array_equal(old, note(hit, fingers=False))
        rolled = note(hit, fingers=True)
        assert np.isfinite(rolled).all()
        assert (rolled - old)[: SR // 10].std() > 0.001
        np.testing.assert_allclose(rolled[SR // 3 :], old[SR // 3 :], atol=1e-6)


def test_a_change_of_fret_leaves_the_open_string_ringing():
    strikes = [wrist.Hit(0.1, 2, 52, True, 0.8), wrist.Hit(0.12, 3, 55, True, 0.7)]
    grips = [(0, OPEN), (0.5, (40, 47, 54, 55, 59, 64))]
    a, b = list(wrist.ringing(strikes, grips, 2.0, 1.0))
    assert a[1] < 0.4
    assert b[1] == pytest.approx(1.88)


def test_empty_score_and_muted_strings():
    assert not p.sweep(SCORE, {}, lambda bar: None).any()
    with pytest.raises(ValueError, match="compression ratio"):
        p.sweep(SCORE, {}, lambda bar: None, squeeze=0.8)
    with pytest.raises(ValueError, match="muted string 6"):
        p.sweep(SCORE, {"Em": "x22000"}, lambda bar: [(0, 0.7, "643", 0, 40)])


@pytest.mark.skipif(not (BANKS / "acoustic" / "chord0.flac").is_file(), reason="needs acoustic bank")
def test_one_take_can_be_recalled_with_a_different_tuning(monkeypatch):
    notes = []
    monkeypatch.setattr(ledger, "note", lambda who, at, n, d: notes.append(n))

    def take(**options):
        return p.sweep(SCORE, {"Em": "022000"}, lambda b: [(0, 0.75, "64", 0, 32), (4, 0.32, "123", 2, 30)] if not b else None, seed=91, tuning=(38, 45, 50, 55, 59, 64), capo=2, **options)

    y = take()
    assert notes == [40, 54, 66, 61, 57]
    assert y.shape == (SCORE.N, 2) and np.isfinite(y).all()
    assert y[: SR // 20].std() < 1e-6
    assert y.std() > 0.01 and (y[:, 0] - y[:, 1]).std() > 0.01
    np.testing.assert_allclose(take(), y, atol=1e-6)
    np.testing.assert_array_equal(take(squeeze=1.61), y)
    direct = take(squeeze=1)
    assert abs(wrist.level(direct) + 20) < 0.01
    assert (direct - y).std() > 0.001
    notes.clear()
    rolled = take(fingers=True)
    assert notes == [40, 54, 66, 61, 57]
    assert np.isfinite(rolled).all() and (y - rolled).std() > 0.001
    np.testing.assert_allclose(take(fingers=True), rolled, atol=1e-6)
