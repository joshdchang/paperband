"""Offline checks for the percussion voices. No recordings or model data required."""

import unittest
import numpy as np
from .skin import SR, hit

KIT = ("kick", "snare", "clap", "rim", "click", "tom", "hat", "open", "crash", "swell")


def energy(y):
    return np.sqrt(np.mean(y**2, dtype=np.float64))


class SkinTests(unittest.TestCase):
    def test_shape_repeatability_and_variation(self):
        for name in KIT:
            with self.subTest(name=name):
                x = hit(name, 0.83, 71)
                self.assertEqual(x.shape[1], 2)
                self.assertEqual(x.dtype, np.float32)
                self.assertTrue(x.flags.c_contiguous)
                self.assertTrue(np.isfinite(x).all())
                self.assertLess(np.max(abs(x)), 1)
                np.testing.assert_array_equal(x[[0, -1]], 0.0)
                np.testing.assert_array_equal(x, hit(name, 0.83, 71))
                self.assertGreater(energy(x - hit(name, 0.83, 13)), 0.005 * energy(x))

    def test_dynamics(self):
        for name in KIT:
            with self.subTest(name=name):
                loud = energy(hit(name, 1.0, 111))
                quiet = energy(hit(name, 0.35, 111))
                self.assertGreater(loud, 2.0 * quiet)
                self.assertGreater(quiet, 1e-3)
                np.testing.assert_array_equal(hit(name, 0, 71), 0.0)

    def test_survives_fold_to_one_speaker(self):
        for name in KIT:
            for seed in (93, 219):
                x = hit(name, 0.85, seed)
                with self.subTest(name=name, seed=seed):
                    self.assertGreater(energy(x.mean(axis=1)), 0.83 * energy(x))
                    self.assertGreater(energy(x[:, 0] - x[:, 1]), 1e-4)

    def test_two_beat_swell_arrives_on_the_downbeat(self):
        x = hit("swell", 0.72, 970).mean(axis=1)
        self.assertEqual(len(x), round(2 * 60 / 126 * SR))
        start, mid, contact = np.split(x, [len(x) // 3, 2 * len(x) // 3])
        self.assertGreater(energy(contact), 2.2 * energy(mid))
        self.assertGreater(energy(mid), 2 * energy(start))
        self.assertGreater(energy(contact), 0.019)

    def test_kick_has_weight_and_midrange(self):
        x = hit("kick", 0.93, 197).mean(axis=1)
        self.assertGreater(energy(x[: round(0.08 * SR)]), 0.3)
        self.assertLess(energy(x[round(0.185 * SR) :]), 0.012)
        p = abs(np.fft.rfft(x, n=SR)) ** 2
        self.assertGreater(p[34:89].sum(), 0.25 * p.sum())
        self.assertGreater(p[225:1160].sum(), 0.009 * p.sum())

    def test_rejects_undefined_inputs(self):
        for a in (-1.0, 1.1, np.inf, np.nan):
            with self.assertRaises(ValueError):
                hit("kick", a, 1)
        with self.assertRaises(ValueError):
            hit("no such instrument", 0.5, 1)


if __name__ == "__main__":
    unittest.main()
