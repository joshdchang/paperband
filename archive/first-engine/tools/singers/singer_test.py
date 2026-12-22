"""python -m unittest tools.singers.singer_test"""

import unittest
import numpy as np
from tools.sketch import carry
from tools.singers.singer import SHORT, Singer

TUNE = [[(0.5, 60, 0.3, True), (0.8, 64, 0.3, True), (1.1, 64, 0.2, True), (1.3, 62, 1.4, False)], [(3.2, 67, 0.1, True), (3.3, 65, 0.9, True)]]


class Singing(unittest.TestCase):
    def test_line_is_whole(self):
        n = 5 * carry.SR
        for seed in range(20):
            line = carry.written(TUNE, n, seed)
            for x in (line.pitch, line.effort, line.closed, line.open):
                assert x.shape == (n,) and np.isfinite(x).all()
            assert line.effort.min() >= 0 and len(line.starts) == 2
            assert line.effort[: carry.SR // 5].max() < 0.05

    def test_same_seed_same_line(self):
        a, b = (carry.written(TUNE, 4 * carry.SR, 7) for _ in range(2))
        assert np.array_equal(a.pitch, b.pitch) and np.array_equal(a.effort, b.effort)

    def test_notes_keep_their_order_and_place(self):
        singer = Singer.load()
        late = []
        for seed in range(200):
            for ph, page in zip(singer.perform(TUNE, 5, np.random.default_rng(seed)).notes, TUNE):
                on = np.array([e[0] for e in ph])
                assert (np.diff(on) >= 0.5 * SHORT).all()
                late += list(on - [e[0] for e in page])
        assert 0.0 < np.mean(late) < 0.06

    def test_centre_of_a_held_note_is_the_written_one(self):
        singer = Singer.load()
        held = [singer.perform(TUNE, 5, np.random.default_rng(s)).pitch[round(2.1 / 0.005)] for s in range(300)]
        assert abs(np.median(held) - 62) < 0.25


if __name__ == "__main__":
    unittest.main()
