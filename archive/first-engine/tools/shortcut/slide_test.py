"""Run with .venv/bin/python -m tools.shortcut.slide_test."""

import unittest
import numpy as np

from soundings.dsp import rms
from tools.tide.model import hz
from .score import N, SR, at
from .slide import _part, _play, render


class SlideTests(unittest.TestCase):
    def test_gaps_and_stereo(self):
        x = render()["slide"]
        self.assertEqual((N, 2), x.shape)
        self.assertEqual(np.float32, x.dtype)
        self.assertTrue(np.isfinite(x).all())
        self.assertLess(abs(x).max(), 1)
        self.assertGreater(rms(x[:, 0] - x[:, 1]), 0)
        self.assertGreater(rms(x.mean(axis=1)), 0.7 * rms(x))
        for bar in (17, 37, 53):
            q = bar * 4
            # Include the reverb in the check from the lift through "all".
            rest = x[round(at(q - 6) * SR) : round(at(q) * SR)]
            self.assertFalse(rest.any())
            answer = x[round(at(q + 2) * SR) : round(at(q + 3.35) * SR)]
            self.assertGreater(rms(answer), 0.01)

    def test_frets(self):
        # Measure the actual wire at the middle of each held pitch. Leave
        # room for finger vibrato, but not a fret error or an octave jump.
        for stroke in _part():
            seed = 77810 + round(100 * stroke.q)
            wire = _play(stroke, np.random.default_rng(seed))
            np.testing.assert_array_equal(
                wire, _play(stroke, np.random.default_rng(seed))
            )
            left, pitch = 0, stroke.pitch
            for right, arrive, target in (*stroke.shifts, (stroke.end, None, None)):
                with self.subTest(q=stroke.q, pitch=pitch):
                    center = at(stroke.q + (left + right) / 2) - at(stroke.q)
                    a = round(SR * (center - 0.062))
                    b = round(SR * (center + 0.062))
                    frame = wire[a:b]
                    spectrum = abs(np.fft.rfft(frame * np.hanning(len(frame)), n=SR))
                    lo, hi = round(hz(pitch - 2)), round(hz(pitch + 2))
                    peak = lo + spectrum[lo:hi].argmax()
                    self.assertGreater(spectrum[peak], 0.1 * spectrum.max())
                    self.assertLess(abs(1200 * np.log2(peak / hz(pitch))), 22)
                left, pitch = arrive, target


if __name__ == "__main__":
    unittest.main()
