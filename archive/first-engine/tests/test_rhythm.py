"""Musical contracts for the linked bass and kit."""

import hashlib
import json
from unittest import TestCase

import numpy as np

from soundings import ASSETS, SR, rhythm
from soundings.dsp import rms


def bar(stage, energy=0.8, accents=(0, 1.5, 3), cut=4, root=26):
    return dict(section=stage, energy=energy, root=root, accents=accents, cut=cut)


def take(*bars, bpm=117):
    # The performers share this clock, including its fractional phrase offsets.
    def at(q):
        return 0.12 + q * 60 / bpm + 0.021 * np.sin(q * 0.6)

    def frame(q):
        return round(at(q) * SR)

    return rhythm.render({"bars": bars}, at, frame(4 * len(bars)) + SR // 2), frame


class RhythmTests(TestCase):
    def test_silences_and_tails_follow_the_cut(self):
        sequence = [
            bar("shore"),
            bar("rise"),
            bar("breath", cut=1.47),
            bar("breath", 0, (), 0),
            bar("flood", 0.94, cut=2.91),
            bar("crest", 1, cut=2.9),
            bar("ebb"),
        ]
        for bpm in (66, 117, 178):
            stems, frame = take(*sequence, bpm=bpm)
            self.assertEqual(set(stems), {"bass", "drums"})
            for name, x in stems.items():
                with self.subTest(bpm=bpm, stem=name):
                    self.assertEqual(x.shape, (frame(28) + SR // 2, 2))
                    self.assertEqual(x.dtype, np.float32)
                    self.assertTrue(np.isfinite(x).all())
                    self.assertLess(np.max(abs(x)), 1.0)
                    for start, end in [(0, 4), (9.47, 16), (18.91, 20), (22.9, 28)]:
                        self.assertFalse(x[frame(start) : frame(end)].any())
                    for start in [4, 8, 16, 20]:
                        self.assertGreater(
                            rms(x[frame(start) : frame(start + 1)]), 0.01
                        )

    def test_clock_and_articulation(self):
        stages = [
            bar("verse", 0.62, (0.5, 2.5)),
            bar("flood", 0.91, (0,)),
            bar("crest", 0.98, (0,)),
        ]
        stems, frame = take(*stages)
        other, _ = take(*stages)
        for name, x in stems.items():
            np.testing.assert_array_equal(x, other[name])
            start = np.flatnonzero(x[:, 0])[0] - frame(0.5)
            self.assertAlmostEqual(
                start / SR, 0.004 if name == "bass" else 0, delta=0.001
            )
        bass = stems["bass"]
        np.testing.assert_array_equal(bass[:, 0], bass[:, 1])
        kit = stems["drums"]
        self.assertGreater(rms(kit[:, 0] - kit[:, 1]), 0.004)
        # Both big sections retain a half-time backbeat 12 ms after beat three.
        for q in (6, 10):
            snare = kit[frame(q) : frame(q + 1)]
            self.assertGreater(
                rms(snare[SR // 75 : SR // 9]), 4 * rms(snare[: SR // 100])
            )
            self.assertGreater(rms(snare), rms(kit[frame(q - 1) : frame(q)]) * 2)

    def test_bass_holds_score_pitch_between_recorded_notes(self):
        # F#1 falls between the recorded F1 and G1. Check the
        # sounding fundamental after the natural attack has settled.
        stems, frame = take(bar("flood", root=30, accents=(0,)))
        x = stems["bass"][frame(0) + SR // 8 : frame(0) + SR, 0]
        spectrum = np.abs(np.fft.rfft(x * np.hanning(len(x)), n=SR * 3))
        self.assertAlmostEqual(np.argmax(spectrum) / 3, 46.25, delta=0.5)

    def test_negative_polarity_does_not_cancel_downbeats(self):
        offset = round(SR * 0.004)
        t = np.arange(SR // 4) / SR
        wave = np.sin(2 * np.pi * 53 * t).astype("f")
        kick = np.pad(np.stack((wave, wave), 1), ((offset, 0), (0, 0)))
        for x in (wave, -wave):
            result = rhythm._lock(kick, x)
            np.testing.assert_array_equal(result, wave)

    def test_bar_bounds(self):
        for accents, cut in [((0, 2, 1), 4), ((0, 1, 1), 4), ((0, 4), 4), ((0, 1), 5)]:
            with self.assertRaises(ValueError):
                take(bar("flood", accents=accents, cut=cut))

    def test_percussion_bank(self):
        bank = ASSETS / "rhythm"
        manifest = json.loads((bank / "sources.json").read_text())
        self.assertEqual(set(manifest["files"]), {x.stem for x in bank.glob("*.flac")})
        for name, take in manifest["files"].items():
            file = bank / (name + ".flac")
            self.assertEqual(
                hashlib.sha256(file.read_bytes()).hexdigest(), take["sha256"]
            )
            self.assertGreater(len(take["takes"]), 0)
            for origin in take["takes"]:
                self.assertIn(origin, manifest["recordings"])
