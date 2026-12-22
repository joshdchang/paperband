"""Regression checks for source isolation, generalization and score timing."""

import unittest
from unittest.mock import patch
import numpy as np
from soundings.plectrum import MS, SettledDecay, energy, inputs, find
from . import felt, mix, score, foot, pick, words


class TestCalibrated(unittest.TestCase):
    def test_onset_window(self):
        p = np.array([83])
        v = np.random.default_rng(123).normal(0, 0.1, (500 * MS, 2))
        before = inputs(energy(v), p)
        v[(p[0] + 64) * MS :] *= 10
        np.testing.assert_array_equal(before, inputs(energy(v), p))

    def test_small_global_model(self):
        with np.load(pick.MODEL) as weights:
            self.assertEqual(weights.files, ["tail"])
            m = SettledDecay(weights["tail"])
        self.assertEqual(m.tail.size, 6)
        empty = np.zeros((300 * MS, 2), "f")
        np.testing.assert_array_equal(m.render(empty), empty)
        with self.assertRaises(ValueError):
            m.render(empty[:, 0])
        t = np.arange(900 * MS) / score.SR
        x = (
            np.exp(-20 * np.maximum(t - 0.2, 0))
            * np.sin(t * 3000 * 2 * np.pi)
            * (t > 0.2)
        )
        z = np.column_stack([x, x]).astype("f")
        self.assertEqual(len(find(energy(z))), 1)
        np.testing.assert_array_equal(m.render(z, 0), z)
        y = m.render(z)
        np.testing.assert_array_equal(y[:, 0], y[:, 1])
        self.assertTrue(np.isfinite(y).all())
        self.assertGreater(np.linalg.norm(y - z), 0.006)

    def test_no_performance_input(self):
        felt.instrument.cache_clear()
        with patch("soundfile.read", side_effect=AssertionError("Recording access")):
            for p in (48, 53, 62, 68, 71, 78):
                key = felt.hammer(p, 0.42, 0.67, np.random.default_rng(4))
                self.assertTrue(np.all(np.isfinite(key)))
                self.assertGreater(np.std(key), 0.01)

    def test_parts(self):
        self.assertEqual(foot.pattern(score.bars[36]), [])
        self.assertEqual(foot.pattern(score.bars[58]), [])
        self.assertEqual(score.bars[71].chord, score.bars[57].chord)
        lines = words.lead()
        self.assertEqual({phrase.name for phrase in lines}, set(felt.FIGURES))
        self.assertTrue(
            all(0 < phrase.onset < phrase.end < score.N / score.SR for phrase in lines)
        )
        for q, p, d, v in felt.notes():
            self.assertGreater(d, 0)
            self.assertGreaterEqual(p, 45)
            self.assertLessEqual(v, 1)
            self.assertLess(score.at(q + d), score.N / score.SR)

    def test_kit_stops_before_coda(self):
        end = round(score.SR * score.at(72 * 4))
        for key in ("kick", "traps"):
            track = np.load(score.DIR / (key + ".npy"), mmap_mode="r")
            self.assertLess(float(np.abs(track[end:]).max()), 1.0e-5, key)

    def test_delivery(self):
        folder = score.DIR / "prints"
        names = {p.stem for p in folder.glob("*.npy")}
        self.assertEqual(
            names,
            {
                "Acoustic",
                "Wire",
                "High steel",
                "Spring",
                "Ensemble",
                "Surface",
                "Low",
                "Kick",
                "Kit",
                "Room",
                "Amp",
                "Piano",
            },
        )
        s = {k: np.load(folder / (k + ".npy"), mmap_mode="r") for k in names}
        for x in s.values():
            self.assertEqual(x.shape, (score.N, 2))
        samples = {k: v[::200] for k, v in s.items()}
        x = mix.masters(samples)
        self.assertEqual(set(x), {"Instrumental", "Melody"})
        np.testing.assert_allclose(
            x["Melody"] - x["Instrumental"], samples["Piano"], atol=1e-6
        )


if __name__ == "__main__":
    unittest.main()
