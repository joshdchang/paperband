"""Audio behavior tests for the computed voice. No recordings or weights required."""

from dataclasses import replace
import unittest
import numpy as np
from scipy.signal import correlate
from .score import SR, Note, at
from .voice import singer, phrases
from .voice_phonetics import parse, articulate
from .voice_source import pulse_table
from .song import notes


class VoiceTest(unittest.TestCase):
    def test_flow_returns_to_rest(self):
        d, g = pulse_table()
        self.assertTrue(np.allclose(d.mean(axis=1), 0, atol=2e-5))
        self.assertLess(abs(g[:, -1]).max(), 5e-5)
        self.assertLess(abs(d[:, 0]).max(), 1e-7)
        self.assertLess(abs(d[:, -1]).max(), 1e-7)

    def test_contact_order(self):
        rng = np.random.default_rng(18)
        for line in phrases(notes()):
            syl = parse(line, at(line[0].q) - 0.6, rng)
            phones = articulate(syl, rng)
            self.assertEqual(sum(p.role == "core" for p in phones), len(line))
            self.assertTrue(all(p.end > p.start for p in phones))
            self.assertTrue(
                all(
                    first.end <= after.start + 1e-7
                    for first, after in zip(phones, phones[1:])
                )
            )

    def test_melisma_moves_the_final_stop(self):
        a = Note("night", "N AY1 T", 0, 0.65, 54, 0.9, 1)
        b = replace(a, word="-", phones="~", q=0.65, end=2, pitch=57)
        rng = np.random.default_rng(4)
        syllables = parse([a, b], -0.2, rng)
        self.assertEqual(syllables[0].coda, [])
        self.assertEqual(syllables[1].coda, ["T"])
        self.assertEqual(syllables[1].core, "AY")

    def test_note_period_and_seed(self):
        n = Note("know", "N OW", 0.3, 2.6, 57, 0.91, 0)
        x = singer([n], frames=2 * SR, seed=429)
        self.assertTrue(np.array_equal(x, singer([n], frames=2 * SR, seed=429)))
        self.assertFalse(np.array_equal(x, singer([n], frames=2 * SR, seed=430)))
        self.assertTrue(np.isfinite(x).all())
        self.assertLess(abs(x).max(), 0.99)
        a = round((at(n.q) + 0.29) * SR)
        y = x[a : a + int(0.12 * SR)]
        self.assertGreater(y.std(), 0.016)
        c = correlate(y, y, method="fft")[len(y) - 1 :]
        period = SR / 220.0
        start, end = round(period * 0.83), round(period * 1.19)
        lag = start + np.argmax(c[start:end])
        self.assertLess(abs(12 * np.log2(period / lag)), 0.59)


if __name__ == "__main__":
    unittest.main()
