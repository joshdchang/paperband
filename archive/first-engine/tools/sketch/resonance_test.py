"""Small, deterministic listening-session regressions. No reference music required."""

from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scipy.ndimage import gaussian_filter1d

from soundings import SR
from tools.ice.maple import Pluck
from tools.ice.maple_voice import voice
from . import carry, resonance
from .engine import STANDARD
from .first_light import SIZE, START, CHART
from .first_light_space import tape
from .static import SONG, lines


class GuitarTest(TestCase):
    def test_rest(self):
        y = resonance.render([], [(0, STANDARD)], [], STANDARD, SR, 5)
        self.assertEqual(y.shape, (SR, 2))
        self.assertFalse(np.any(y))

    def test_finger_pad(self):
        event = Pluck(0, STANDARD[0], True, 0.68, 0.115, 0.95, 0.06, 0.0)
        with (
            patch.object(resonance.spruce, "brush") as brush,
            patch.object(resonance.spruce, "contact") as contact,
        ):
            y = resonance.render([event], [(0, STANDARD)], [], STANDARD, SR, 43, finger_pad=True)
        brush.assert_not_called()
        contact.assert_not_called()
        self.assertTrue(np.isfinite(y).all())
        tail = np.std(y[SR // 2 : SR * 3 // 4])
        self.assertGreater(tail, 0.0004)
        self.assertGreater(np.std(y[SR // 8 : SR // 3]), tail)

    def test_wound_string_and_force(self):
        # The native kernel rejects rows above the maximum frequency.
        for wire in range(3):
            note = Pluck(wire, STANDARD[wire] + 17, True, 4.8, 0.09, 0.81, 0.05, 0.0)
            (event,) = resonance.balance([note])
            self.assertLess(event.force, 0.85)
            y = voice(event, 0, np.random.default_rng(5), STANDARD)
            self.assertTrue(np.isfinite(y).all())
            self.assertGreater(np.std(y), 0.001)

    def test_sympathetic_strings(self):
        # Identical pluck and identical RNG sequence. Only the *unplayed*
        # strings differ. Their response to the bridge should be audible.
        event = Pluck(0, 40, True, 0.57, 0.115, 1.07, 0.06, 0.0)

        def take(grip):
            return resonance.render([event], [(0.1, grip)], [], STANDARD, int(1.2 * SR), 43)

        ringing = take(STANDARD)
        damped = take((40, None, None, None, None, None))
        tail = slice(SR // 2, SR)
        self.assertTrue(np.isfinite(ringing).all())
        self.assertGreater(np.std(ringing[tail] - damped[tail]), 0.00005)
        self.assertGreater(np.std(ringing[tail]), 0.0004)
        self.assertGreater(np.std(ringing[SR // 8 : SR // 3]), np.std(ringing[tail]))

    def test_preserve_reflected_edges_and_silence(self):
        rng = np.random.default_rng(25)
        x = rng.random(12000)
        x[3000:9500] = 0
        y = carry.smooth(x, 0.004)
        self.assertGreaterEqual(y.min(), 0.0)
        np.testing.assert_allclose(y, gaussian_filter1d(x, SR * 0.004), atol=1e-12)


class ClockTest(TestCase):
    def test_arrangement_alignment(self):
        self.assertAlmostEqual(tape(-3), 0.35, places=4)
        self.assertEqual(lines(SONG), lines(CHART))
        for group, time in [(8, tape(10)), (17, tape(22)), (19, tape(24))]:
            self.assertAlmostEqual(lines()[group][0][0] + START, time)
        self.assertTrue(all(0 < t + START < t + START + d < SIZE / SR for line in lines() for t, p, d, _ in line))
