import hashlib
import json
import unittest

import numpy as np

from soundings import groove, score, SR


def render(states, feel="folk", bpm=112, seed=23):
    chords = ["G", "D/F#", "Em", "A7sus4"]
    bars = [{"groove": state, "chord": chords[i % 4]} for i, state in enumerate(states)]
    song = score.normalize({"bpm": bpm, "seed": seed, "feel": feel, "bars": bars})
    at = score.clock(song)
    stops = [round(at(4 * i) * SR) for i in range(len(bars) + 1)]
    return groove.render(song, at, stops[-1] + int(SR * 0.4)), stops


class GrooveTests(unittest.TestCase):
    def test_note_holds_the_inversion(self):
        # D/F# must retain F#1 in the bass. Verify its actual spectral line.
        audio, stops = render(["none", "bass"])
        x = audio["bass"][stops[1] + SR // 9 : stops[1] + SR, 0]
        power = abs(np.fft.rfft(np.hanning(len(x)) * x, n=2 * SR))
        maximum = (np.argmax(power[75:118]) + 75) * 0.5
        self.assertAlmostEqual(maximum, 46.25, delta=0.9)
        self.assertTrue(np.array_equal(audio["bass"][:, 0], audio["bass"][:, 1]))
        self.assertFalse(np.any(audio["drums"]))

    def test_transitions_and_peak_headroom(self):
        sequence = [
            "none",
            "lift",
            "lift",
            "none",
            "bass",
            "pulse",
            "pocket",
            "break",
            "end",
            "none",
        ]
        for feel in ["folk", "pop"]:
            for bpm in [66, 178]:
                with self.subTest(feel=feel, bpm=bpm):
                    stems, stops = render(sequence, feel, bpm)
                    for name, x in stems.items():
                        self.assertEqual(x.shape, (stops[-1] + int(SR * 0.4), 2))
                        self.assertEqual(x.dtype, np.float32)
                        self.assertTrue(np.all(np.isfinite(x)))
                        self.assertLess(np.max(abs(x)), 1.0)
                        for i, mode in enumerate(sequence):
                            y = x[stops[i] : stops[i + 1]]
                            expected = mode != "none" and not (
                                name == "drums" and mode == "bass"
                            )
                            self.assertEqual(np.any(y), expected, (name, i, mode))
                            if mode == "break":
                                self.assertFalse(np.any(y[len(y) // 2 :]))

    def test_seed_reproduces_takes(self):
        seq = ["pocket", "pocket", "lift", "lift"]
        a, _ = render(seq, seed=37)
        b, _ = render(seq, seed=40)
        c, _ = render(seq, seed=37)
        for part in a:
            np.testing.assert_array_equal(a[part], c[part])
            self.assertFalse(np.array_equal(a[part], b[part]))

    def test_bank_integrity(self):
        bank = groove._BANK
        sources = json.loads((bank / "sources.json").read_text())
        for name, info in sources["files"].items():
            file = bank / (name + ".flac")
            self.assertEqual(
                info["sha256"], hashlib.sha256(file.read_bytes()).hexdigest()
            )
            for origin in info["source"]:
                self.assertIn(origin, sources["recordings"])
