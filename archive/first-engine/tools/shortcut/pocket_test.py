"""Exercise the score, instrument models and optionally a local print.

python -m tools.shortcut.pocket_test
python -m tools.shortcut.pocket_test --printed
"""

import sys
import unittest
import numpy as np

from tools.tide.model import hz
from .score import DIR, N, SR, at
from .pocket_low import OPEN, Touch, pluck, positions
from .pocket import GAIN, _contact, kit_score, low_events


class RhythmTests(unittest.TestCase):
    def test_drop_and_pickups(self):
        kit = kit_score()
        line = low_events()
        self.assertEqual(
            [x.q for x in kit if x.voice == "land"], [68, 144, 148, 212, 256]
        )
        for q in (68, 144, 212):
            self.assertFalse(any(q - 2 <= x.q < q for x in kit))
            self.assertFalse(any(x.end > q - 2 and x.q < q for x in line))
            self.assertTrue(any(x.q == q for x in line))
        self.assertTrue(all(x.q < y.q and x.end <= y.q for x, y in zip(line, line[1:])))
        self.assertTrue(all(at(x.q) + x.late > 0 for x in kit))
        self.assertTrue(all(0 < at(x.q) < at(x.end) < N / SR for x in line))

    def test_fingering(self):
        line = low_events()
        hand = positions(line)
        self.assertEqual(len(hand), len(line))
        for j, ((s, f), event) in enumerate(zip(hand, line)):
            self.assertEqual(OPEN[s] + f, event.pitch)
            if event.kind == "legato":
                self.assertEqual(hand[j - 1][0], s)
        with self.assertRaises(ValueError):
            positions([Touch(0, 24, 1, 0.8)])

    def test_tuning(self):
        for i, p in enumerate(OPEN):
            y = pluck(
                Touch(0, p, 3, 0.9, "ring"), 1.74, i, 0, np.random.default_rng(87)
            )
            y = y[SR // 5 :]
            mag = np.abs(np.fft.rfft(np.hanning(len(y)) * y, n=SR * 8))
            lo, hi = round(8 * hz(p) * 0.9), round(8 * hz(p) * 1.1)
            peak = lo + np.argmax(mag[lo:hi])
            self.assertGreater(mag[peak], 0.1)
            self.assertLess(abs(1200 * np.log2(peak / 8 / hz(p))), 6.3)

    def test_gestures(self):
        for key in sorted(GAIN):
            with self.subTest(key=key):

                def one(seed):
                    return _contact(np.random.default_rng(seed), key, 0.9)

                y = one(608)
                self.assertTrue(np.isfinite(y).all())
                self.assertGreater(np.max(abs(y)), 0.05)
                np.testing.assert_array_equal(y, one(608))
                self.assertFalse(np.array_equal(y, one(612)))


def check_print():
    for key in ("bass", "drums", "percussion"):
        x = np.load(DIR / f"pocket-{key}.npy", mmap_mode="r")
        assert x.shape == (N, 2) and x.dtype == np.float32
        assert np.isfinite(x).all() and 0.05 < abs(x).max() < 1
        for q in (68, 144, 212):
            before = x[round(at(q - 1.85) * SR) : round(at(q - 0.18) * SR)]
            after = x[round(at(q) * SR) : round(at(q + 1.9) * SR)]
            assert abs(before).max() < 0.0001 and abs(after).max() > 0.01
        print(key, "checked", N, "frames")


if __name__ == "__main__":
    if "--printed" in sys.argv:
        sys.argv.remove("--printed")
        check_print()
    unittest.main()
