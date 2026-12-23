"""A move happens at its place in the whole song and in a part of it, and nowhere when its place isn't there."""
from types import SimpleNamespace

import numpy as np
import pytest

from paperband import SR, moves
from paperband.score import Score

BARS = 6
WHOLE = Score(120, [("a", 2), ("b", 2), ("c", 2)], ["C"] * BARS, {"C": (36, [60, 64, 67])}, lead=0, tail=0)
SOUND = np.random.default_rng(3).normal(0, .1, (WHOLE.N, 2)).astype("f")


def desk(skip=0, n=None):
    """What a move asks of a desk that is mixing everything, or n samples from skip on."""
    n = n or WHOLE.N
    score = SimpleNamespace(U=WHOLE.U, N=n, at=lambda bar, beat=0: WHOLE.at(bar, beat) - skip / SR)
    clock = np.arange(n // 480 + 1) / 100
    return SimpleNamespace(score=score, clock=clock, curve=lambda g: np.interp(np.arange(n) / SR, clock, g).astype("f")[:, None])


MOVES = dict(under=lambda x, d, at: moves.under(x, d, at, 4), far=lambda x, d, at: moves.far(x, d, ["p"], at, 4), open_up=lambda x, d, at: moves.open_up(x, d, ["p"], at, 4), suck=lambda x, d, at: moves.suck(x, d, at),
             back=lambda x, d, at: moves.back(x, d, "p", at), throw=lambda x, d, at: moves.throw(x, d, "p", at), ring_out=lambda x, d, at: moves.ring_out(x, d, at))


@pytest.mark.parametrize("name", MOVES)
def test_a_part_of_the_song_can_be_mixed_with_a_move_before_it_or_after_it(name):
    skip, n = round(WHOLE.at(2) * SR), round(WHOLE.at(4) * SR) - round(WHOLE.at(2) * SR)
    for bar in (0, 5):
        x = {"p": SOUND[skip:skip + n].copy()}
        MOVES[name](x, desk(skip, n), (bar, 0))
        assert np.isfinite(x["p"]).all() and x["p"].shape == (n, 2)
        if name in ("under", "far", "open_up"):
            assert np.array_equal(x["p"], SOUND[skip:skip + n])


@pytest.mark.parametrize("name", ["under", "far", "open_up"])
def test_a_move_inside_a_part_is_the_one_in_the_whole(name):
    skip, n = round(WHOLE.at(2) * SR), round(WHOLE.at(4) * SR) - round(WHOLE.at(2) * SR)
    whole, part = {"p": SOUND.copy()}, {"p": SOUND[skip:skip + n].copy()}
    MOVES[name](whole, desk(), (2, 2)), MOVES[name](part, desk(skip, n), (2, 2))
    assert not np.array_equal(whole["p"], SOUND)
    assert np.allclose(whole["p"][skip:skip + n], part["p"], atol=2e-3)
