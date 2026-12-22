"""Checks for the secondary guitar modes and the printed song chart."""

import unittest
import numpy as np
from .steel import radiation, tails
from .guitar import plan
from .score import SR
from .print_song import chart, N
from tools.tide.model import level


class SteelStrings(unittest.TestCase):
    def test_string_response_requires_a_contact(self):
        hands, _ = plan()
        event = min(hands, key=lambda e: e.start)
        n = round(1.73 * SR)
        y = tails([event], n)
        self.assertEqual(y.shape, (n, 2))
        self.assertTrue(np.isfinite(y).all())
        np.testing.assert_array_equal(y[: round((event.start - 0.002) * SR)], 0)
        self.assertGreater(float(y[SR // 2 :].std()), 0.0)
        np.testing.assert_array_equal(y, tails([event], n))
        np.testing.assert_array_equal(tails([], n), 0.0)

    def test_mic_treatment_preserves_gain_and_silence(self):
        n = 2 * SR + 153
        x = np.zeros((n, 2), "f")
        events = plan()[0]
        np.testing.assert_array_equal(radiation(x, events), x)
        t = np.arange(n) / SR
        x[:, 0] = 0.09 * np.sin(2 * np.pi * 220 * t) * np.exp(-0.96 * t)
        x[:, 1] = 0.84 * x[:, 0]
        before = x.copy()
        y = radiation(x, events)
        np.testing.assert_array_equal(x, before)
        self.assertAlmostEqual(level(x), level(y), delta=0.05)
        self.assertGreater(float(y.mean(axis=1).std()), 0.7 * float(y.std()))

    def test_score_uses_a_single_clock(self):
        book = chart()
        self.assertEqual(len(book["tempo"]), 62)
        self.assertEqual(len(book["lines"]), 35)
        for line in book["lines"]:
            self.assertTrue(0 <= line["start"] < line["end"] <= N / SR)
            for note in line["notes"]:
                self.assertTrue(
                    line["start"] <= note["begin"] < note["end"] <= line["end"]
                )
        for i in (0, 1):
            self.assertTrue(
                all(0 <= e.start < e.stop <= N / SR for e in plan(bool(i))[0])
            )


if __name__ == "__main__":
    unittest.main()
