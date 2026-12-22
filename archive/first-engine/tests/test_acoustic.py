"""Contracts for the steel-string player and its recorded gestures."""

import unittest

import numpy as np

from soundings import SR, acoustic as ac, score


def render(bars, bpm=113, capo=0, seed=123, tail=0.5, mode="natural"):
    s = score.normalize(
        {"bpm": bpm, "capo": capo, "bars": bars, "seed": seed, "tail": tail}
    )
    at = score.clock(s)
    stops = [round(SR * at(i * 4)) for i in range(len(bars) + 1)]
    return ac.render(s, at, stops[-1] + round(SR * tail), mode=mode), stops


def rms(x):
    return np.sqrt(np.mean(np.square(x), dtype=np.float64))


class AcousticTests(unittest.TestCase):
    def test_recorded_strings(self):
        self.assertEqual(len(ac._PITCH), 126)
        for s, (o, limit) in enumerate(zip(ac.OPEN, ac.FRETS)):
            for fret in range(limit + 1):
                for v in (1, 2, 3):
                    tag = f"{s}{v}_{o + fret}"
                    self.assertTrue((ac.ASSETS / f"{tag}.ogg").exists())
                    self.assertIn(tag, ac._PITCH)
                    self.assertLess(abs(ac._PITCH[tag]), 35)
        parts, palm = ac._hands()
        self.assertEqual(parts.shape, (4, round(3.75 * SR)))
        self.assertEqual(len(palm), round(6.4 * SR))

    def test_harmonic_masks_obey_voicing_for_all_chords_and_capos(self):
        for chord in score.SHAPES:
            for capo in range(8):
                shape = score.shape(chord, capo)
                pcs = {n % 12 for n in shape if n >= 0}
                shifts = ac._voice(tuple(sorted(pcs)))
                self.assertIsNotNone(shifts, f"{chord} at capo {capo}")
                result = {(m + d) % 12 for m, d in zip([53, 57, 60], shifts)}
                self.assertTrue(result <= pcs)
                self.assertEqual(len(result), min(len(pcs), 3))
                intact = ac._chord(shape, 0)
                if intact:
                    i, d = intact
                    take = ac._CHORDS[i]
                    root = take["root"] + d
                    third = 3 if take["quality"] == "min" else 4
                    self.assertTrue(
                        {root % 12, (root + third) % 12, (root + 7) % 12} <= pcs
                    )

    def test_alternating_order_and_permitted_strings(self):
        for chord in score.SHAPES:
            bars = [
                score.chord({"chord": chord, "pattern": pattern}, 0)
                for pattern in ("flow", "drive", "hush", "ring")
            ]
            for st in ac._sequence(bars):
                self.assertTrue(
                    all(bars[st.bar]["voicing"][j] >= 0 for j in st.strings)
                )
                order = tuple(
                    sorted(st.strings, reverse=st.kind in ("lift", "tip", "up"))
                )
                self.assertEqual(order, st.strings)
                self.assertEqual(len(order), len(set(order)))

    def test_two_string_custom_shape_has_distinct_pinch(self):
        self.assertEqual(ac._strings((1, 4), "pinch", 3), (1, 4))
        bars = [
            {
                "chord": "open fifth",
                "voicing": [-1, 45, 52, -1, -1, -1],
                "pattern": "hush",
            }
        ]
        x, _ = render(bars)
        self.assertGreater(rms(x), 0.005)

    def test_determinism_and_variation(self):
        bars = ["G", "D/F#", "Em7", "Cadd9"]
        a, stops = render(bars)
        b, _ = render(bars)
        self.assertTrue(np.array_equal(a, b))
        c, _ = render(bars, seed=22)
        self.assertGreater(rms(a - c), 0.015)
        self.assertEqual(a.shape, (stops[-1] + SR // 2, 2))
        self.assertEqual(a.dtype, np.float32)
        self.assertTrue(np.isfinite(a).all())
        self.assertGreater(rms(a[:, 0] - a[:, 1]), 0.018)
        self.assertGreater(rms(a.mean(1)), 0.64 * rms(a))

    def test_final_ring_persists_and_stop_chokes(self):
        bars = [
            {"chord": "G", "pattern": "stop"},
            {"chord": "Dadd9", "pattern": "ring"},
        ]
        x, stops = render(bars, tail=3.0)
        self.assertLess(rms(x[stops[0] + SR : stops[1] - SR // 4]), 1e-6)
        self.assertGreater(
            rms(x[stops[1] + 4 * SR : stops[1] + round(4.3 * SR)]), 0.001
        )
        self.assertLess(rms(x[-SR // 5 :]), 0.5 * rms(x[stops[1] : stops[1] + SR]))

    def test_rest_interrupts_a_nonfinal_ring(self):
        x, t = render(
            [{"chord": "Em", "pattern": "ring"}, {"chord": "D", "pattern": "rest"}]
        )
        self.assertLess(rms(x[t[1] + SR // 5 :]), 1e-6)

    def test_leading_silence_and_muted_phrase(self):
        bars = [{"chord": "G", "pattern": "rest"}, {"chord": "D", "energy": 0.0}]
        x, _ = render(bars)
        self.assertFalse(np.any(x))

    def test_supported_modes_tempo_and_capo_extremes(self):
        bars = [
            {"chord": chord, "pattern": pattern}
            for chord, pattern in zip(
                ["G", "D", "Am", "Asus2", "Cadd9", "G"],
                ["hush", "flow", "drive", "stop", "rest", "ring"],
            )
        ]
        for mode in ["plain", "strings", "natural"]:
            for bpm, capo in [(66, 7), (178, 0)]:
                x, t = render(bars, bpm=bpm, mode=mode, capo=capo)
                self.assertTrue(np.isfinite(x).all())
                self.assertGreater(rms(x[t[2] : t[3]]), 0.015)
                self.assertLess(rms(x[t[4] + SR // 4 : t[5] - SR // 4]), 1e-6)
                if mode == "plain":
                    self.assertTrue(np.array_equal(x[:, 0], x[:, 1]))
        with self.assertRaises(ValueError):
            render(["G"], mode="typo")


if __name__ == "__main__":
    unittest.main()
