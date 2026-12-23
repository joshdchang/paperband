"""What is measured from somebody humming into a phone has to be what they did."""
import numpy as np
from scipy.signal import resample_poly

from paperband.voice import mouth, singer, take

LINE = [(.5, 57, .4, "SAY", 2), (.9, 60, .3, "it", 0), (1.3, 62, .7, "a", 2), (2.4, 60, .3, "GAIN", 2), (2.7, 55, .8, "ah", 2)]


def hummed(sharp=0.0, hiss=.002):
    mouth.SAID.update(say="ei", it="ih", gain="ei", a="uh", ah="ah")
    b = singer.performance([LINE[:3], LINE[3:]], 0, 4, 3, vary=.4, reach=.03)
    b.pitch = b.pitch + sharp
    y = resample_poly(singer.sing(b, 3), 1, 3).astype("f")
    return y / np.abs(y).max() * .3 + np.random.default_rng(1).normal(size=len(y)).astype("f") * hiss


def test_it_hears_the_notes_and_when():
    _, row = take.tuned(take.hear(hummed()), 5)  # F
    for a, p, *_ in LINE:
        assert any(abs(a - t) < .1 and p == q for t, q, _ in row), (a, p, row)


def test_silence_is_not_singing():
    h = take.hear(np.random.default_rng(2).normal(size=32000).astype("f") * .002)
    assert np.isfinite(h.pitch).mean() < .1


def test_humming_flat_is_put_right_and_the_bends_are_kept():
    h = take.hear(hummed(-.35))
    line, _ = take.tuned(h, 5)
    held = (h.clock > 1.3) & (h.clock < 2.0)  # the whole of the long note: it leans up into place and sinks as it ends
    assert abs(np.nanmedian(line[held]) - 62) < .12
    assert abs(np.nanstd(line[held]) - np.nanstd(h.pitch[held])) < .06


def test_a_phone_that_is_late_is_moved_back():
    row = [(i * .25 + .06, 60, .2) for i in range(16)]
    assert abs(take.delay(row, 60) - .06) < .01


def test_notes_are_written_as_a_page_writes_them():
    row = [(0, 60, .5), (.5, 64, .25), (1, 72, .5)]
    assert take.written(row, 60, 0, one=60) == ["1-3.1'.........."]
