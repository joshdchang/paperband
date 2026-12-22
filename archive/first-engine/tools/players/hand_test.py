"""python -m unittest tools.players.hand_test"""

import unittest
import numpy as np
from .hand import ORDINARY, Hand, Planned, force, loudness, place


def passage(bars=8, whole=False):
    return [Planned((b * 4 + i / 2) * 0.6, i / 2, b, "up" if i % 2 else "down", tuple(range(6)), "x", whole) for b in range(bars) for i in range(8)]


class Playing(unittest.TestCase):
    def setUp(self):
        self.hand = Hand.load()

    def test_same_seed_same_take(self):
        a, b = (self.hand.perform(passage(), np.random.default_rng(4)) for _ in range(2))
        self.assertEqual(a, b)

    def test_the_pulse_holds(self):
        """The hand wanders, but a late bar never makes the next one later."""
        plan = passage(48)
        ends = []
        for seed in range(12):
            played = self.hand.perform(plan, np.random.default_rng(seed))
            late = np.array([np.mean([s.time for s in k]) - p.time for p, k in zip(plan, played)])
            self.assertLess(abs(late.mean()), 0.004)
            ends.append(late[-32:].mean() - late[:32].mean())
        self.assertLess(np.std(ends), 0.006)

    def test_direction_and_strings(self):
        plan = passage(40)
        order = {"down": [], "up": []}
        for p, struck in zip(plan, self.hand.perform(plan, np.random.default_rng(1))):
            self.assertTrue(set(s.string for s in struck) <= set(p.strings))
            self.assertGreaterEqual(len(struck), 2)
            order[p.kind].append(np.polyfit([s.string for s in struck], [s.time for s in struck], 1)[0])
        self.assertGreater(np.mean(np.array(order["down"]) > 0), 0.95)
        self.assertGreater(np.mean(np.array(order["up"]) < 0), 0.95)

    def test_whole_chord_keeps_every_string(self):
        played = self.hand.perform(passage(whole=True), np.random.default_rng(2))
        self.assertTrue(all(len(k) == 6 for k in played))

    def test_force_undoes_the_voice(self):
        for level in (-40.0, -12.0, 0.0, 9.0, 30.0):
            self.assertAlmostEqual(float(loudness(force(level, 1.0)) - loudness(ORDINARY)), level, places=6)

    def test_places(self):
        self.assertEqual([place(x) for x in (0, 1, 0.5, 1 / 3, 1.25)], ["one", "beat", "off", "off", "late"])


if __name__ == "__main__":
    unittest.main()
