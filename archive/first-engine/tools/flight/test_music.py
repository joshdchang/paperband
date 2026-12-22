"""Score and tuning checks for the second take."""

import unittest
import numpy as np

from tools.tide.model import SR, hz
from tools.tide.strings import OPEN
from .score import notes, cues
from .wire import render_string


class Performance(unittest.TestCase):
    def test_lyric(self):
        ns = notes()
        self.assertEqual(len(ns), 233)
        self.assertEqual((min(n[1] for n in ns), max(n[1] for n in ns)), (48, 67))
        self.assertEqual([n[-1] for n in ns if n[1] == 67], ["o-"])
        self.assertTrue(all(n[2] > 0 for n in ns))
        self.assertTrue(all(a[0] + a[2] < b[0] for a, b in zip(ns, ns[1:])))

    def test_refrain(self):
        rows = cues()

        def hook(j):
            return [p for row in rows[j : j + 3] for _, _, _, p in row["notes"]]

        first, last = hook(7), hook(38)
        self.assertEqual(first[:5], [53, 60, 57, 55, 53])
        self.assertEqual(first[:5], last[:5])
        self.assertEqual((first[5] - first[4], last[5] - last[4]), (9, 12))
        self.assertEqual((min(first) - 5, max(first) - 5), (48, 59))
        self.assertGreater(rows[8]["notes"][-1][1] - rows[8]["notes"][-1][0], 1.2)

    def test_open_strings(self):
        for mag in (False, True):
            for i, p in enumerate(OPEN):
                with self.subTest(string=i, mag=mag):
                    y, _ = render_string(
                        [(0.03, p, 0.8, 0.16, False, 1.86, [])], i, 2 * SR, i, mag=mag
                    )
                    self.assertTrue(np.isfinite(y).all())
                    y = y[SR // 6 : 3 * SR // 2]
                    spectrum = np.abs(np.fft.rfft(y * np.hanning(len(y)), n=8 * SR))
                    lo = int(8 * hz(p) * 0.91)
                    hi = int(8 * hz(p) * 1.09)
                    peak = lo + np.argmax(spectrum[lo:hi])
                    self.assertGreater(spectrum[peak], 0.01)
                    self.assertAlmostEqual(peak / 8 / hz(p), 1, delta=0.007)


if __name__ == "__main__":
    unittest.main()
