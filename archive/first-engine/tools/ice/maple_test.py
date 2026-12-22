"""Offline tests for the moving hands and the stereo guitar stem."""

import unittest
import numpy as np
import soundfile as sf
from soundings.dsp import rms
from .maple import part, pattern, returns
from .score import OPEN, N, DIR, SR, bars, at


class Playability(unittest.TestCase):
    def test_chord_changes_and_stops(self):
        chords, _ = part(0, len(bars))
        for b in bars:
            if not b.strum:
                continue
            g = at(4 * b.index + b.push)
            self.assertLess(min(abs(n.start - g) for n in chords), 0.077, b)
            if b.stop < 4:
                end = at(4 * b.index + b.stop)
                next_bar = at(4 * b.index + 4 + bars[b.index + 1].push)
                for side in (0, 1):
                    seq, _ = part(side, len(bars))
                    self.assertTrue(
                        all(
                            n.stop <= end + 0.001 or n.start >= next_bar - 0.075
                            for n in seq
                        )
                    )

    def test_fingers_and_fret_changes(self):
        for side in (0, 1):
            seq, _ = part(side, len(bars))
            self.assertGreater(len(seq), 500)
            self.assertTrue(any(n.legato for n in seq))
            for e in seq:
                self.assertGreaterEqual(e.note, OPEN[e.string])
                self.assertLessEqual(e.note, OPEN[e.string] + 8)
                self.assertGreater(e.stop - e.start, 0.025)
                self.assertGreaterEqual(e.start, 0)
                self.assertLess(e.stop, N / SR)
            for course in range(6):
                events = [e for e in seq if e.string == course]
                for a, b in zip(events, events[1:]):
                    self.assertLessEqual(a.stop - b.start, 0.0091, (a, b))

    def test_back_of_pick(self):
        for hand in (0, 1):
            up = returns(hand, len(bars))
            self.assertGreater(len(up), 20)
            self.assertTrue(all(v > 0 for _, v, _ in up))
            for b in bars:
                if b.strum == 0:
                    self.assertFalse(pattern(b, hand))

    def test_stable_mono_and_delivery(self):
        a = np.load(DIR / "maple.npy", mmap_mode="r")
        self.assertEqual(a.shape, (N, 2))
        self.assertEqual(a.dtype, np.float32)
        self.assertTrue(np.all(np.isfinite(a)))
        self.assertLess(abs(a).max(), 0.91)
        self.assertGreater(rms(a.mean(axis=1)), rms(a) * 0.75)
        info = sf.info(DIR / "maple.wav")
        self.assertEqual((info.frames, info.channels, info.samplerate), (N, 2, SR))
        for i in range(0, N, SR * 2):
            y, _ = sf.read(
                DIR / "maple.wav", start=i, stop=min(N, i + 2 * SR), dtype="float32"
            )
            self.assertLessEqual(abs(y - a[i : i + len(y)]).max(), 2**-23)


if __name__ == "__main__":
    unittest.main()
