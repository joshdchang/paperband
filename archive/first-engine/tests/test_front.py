"""Functional tests for the lead guitar. Run after building the Rust kernel."""

import unittest

import numpy as np
from soundings import front, SR


def at(q):
    return 0.1 + q * 0.5


def event(pitch, beat=0.0, duration=0.65, touch="pick", velocity=0.73):
    return {
        "pitch": pitch,
        "beat": beat,
        "length": duration,
        "touch": touch,
        "velocity": velocity,
    }


def cents(x, p):
    # Compare the first four partials, including for a quiet fundamental.
    window = np.hanning(len(x))
    spectrum = abs(np.fft.rfft(x * window, n=65536))
    hz = np.arange(len(spectrum)) * SR / 65536
    candidates = 440.0 * 2.0 ** ((p - 69) / 12.0 + np.arange(-46, 47) / 1200.0)
    power = sum(np.interp(candidates * k, hz, spectrum) for k in (1, 2, 3, 4))
    return int(np.argmax(power)) - 46


class LeadTests(unittest.TestCase):
    def test_bank_has_all_takes(self):
        keys = front._bank()
        for s, p, v in keys:
            self.assertIn((s, p, 4 - v), keys)
            self.assertTrue((front.BANK / keys[s, p, v]["file"]).is_file())
        self.assertEqual(len(keys), 192)

    def test_every_semitone_has_tuned_recording(self):
        for mode in front.MODES:
            for p in range(50, 80):
                with self.subTest(mode=mode, pitch=p):
                    data = front.render(
                        {"melody": [event(p, duration=1.1)]},
                        at,
                        int(0.75 * SR),
                        mode=mode,
                    )
                    self.assertEqual(data.shape, (int(0.75 * SR), 2))
                    self.assertEqual(data.dtype, np.float32)
                    self.assertTrue(np.isfinite(data).all())
                    held = data[int(0.17 * SR) : int(0.57 * SR)].mean(axis=1)
                    self.assertGreater(np.std(held), 0.014)
                    self.assertLessEqual(abs(cents(held, p)), 12)
                    self.assertLess(np.max(np.abs(data)), 1.0)

    def test_seeded_performance_and_cache(self):
        phrase = [
            event(59, -0.14),
            event(62, 0.5, touch="slide"),
            event(64, 1.2, touch="slur"),
            event(67, 2.03, touch="accent"),
            event(74, 3.05, touch="trail"),
        ]
        test = {"melody": phrase, "seed": 222}
        first = front.render(test, at, SR * 3, mode="wood")
        front._read.cache_clear()
        second = front.render(test, at, SR * 3, mode="wood")
        np.testing.assert_array_equal(first, second)
        self.assertFalse(
            np.array_equal(
                first, front.render({**test, "seed": 223}, at, SR * 3, mode="wood")
            )
        )
        self.assertFalse(
            np.array_equal(first, front.render(test, at, SR * 3, mode="finger"))
        )

    def test_wood_preserves_tail_but_has_no_synthetic_bed(self):
        notes = [event(64, duration=0.38), event(59, 1.5, duration=0.45)]
        wood = front.render({"melody": notes}, at, SR * 3, mode="wood")
        plain = front.render({"melody": notes}, at, SR * 3, mode="plain")
        between = slice(int(0.36 * SR), int(0.59 * SR))
        self.assertGreater(np.std(wood[between]), 0.01)
        self.assertLess(np.max(np.abs(plain[between])), 1e-5)
        self.assertLess(np.max(np.abs(wood[:1200])), 1e-5)

    def test_clipped_boundaries_and_silence(self):
        for notes in (
            [],
            [event(62, velocity=0.0)],
            [event(70, -3.0)],
            [event(70, 3.0)],
        ):
            self.assertFalse(front.render({"melody": notes}, at, 126).any())
        out = front.render({"melody": [event(61, -0.25)]}, at, 421)
        self.assertEqual(out.shape, (421, 2))
        self.assertTrue(np.isfinite(out).all())
        self.assertTrue(np.max(abs(out)) > 0)
        with self.assertRaisesRegex(ValueError, "No nylon guitar recording"):
            front.render({"melody": [event(111)]}, at, 20)
        with self.assertRaisesRegex(ValueError, "Unknown front mode"):
            front.render({"melody": []}, at, 0, mode="typo")
