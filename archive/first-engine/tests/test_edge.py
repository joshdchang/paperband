"""Playback and musical contracts for the driven stereo guitars."""

import re
from unittest import TestCase

import numpy as np
import soundfile as sf

from soundings import SR, edge, score
from soundings.dsp import rms


def bar(section, symbol="G", accents=(0.0, 1.5, 3.0), cut=4.0, energy=0.91):
    b = score.chord(symbol, 0)
    b.update(section=section, accents=accents, cut=cut, energy=energy)
    return b


def take(bars, seed=9728, tempo=117):
    def at(q):
        return 0.083 + q * 60.0 / tempo + 0.014 * np.sin(q * 0.803)

    def frame(q):
        return round(at(q) * SR)

    n = frame(4 * len(bars)) + 127
    return edge.render({"bars": bars, "seed": seed}, at, n), frame


class EdgeTests(TestCase):
    def test_bank(self):
        self.assertEqual(len(edge._INFO), 65)
        self.assertEqual(len(edge._PITCH), 14)
        for key, source in edge._INFO.items():
            with self.subTest(key=key):
                info = sf.info(edge._BANK / (key + ".flac"))
                self.assertEqual(
                    (info.channels, info.samplerate, info.subtype), (1, SR, "PCM_24")
                )
                self.assertTrue(re.fullmatch("[0-9a-f]{64}", source["sha256"]))
                self.assertTrue(source["source"].endswith(key + ".wav"))
                if "note" in source:
                    self.assertGreater(info.frames, SR * 2)
                    self.assertTrue(-30 < source["cents"] < 30)

    def test_voices_and_echo_keep_the_written_harmony(self):
        for name in score.SHAPES:
            for capo in (0, 1, 4):
                b = score.chord(name, capo)
                pcs = {p % 12 for p in b["voicing"] if p >= 0}
                low, high = edge._shapes(b)
                echo = edge._echo_pitch(high[-1])
                self.assertTrue(
                    {p % 12 for p in (*low, *high, echo)} <= pcs, (name, capo)
                )
                self.assertEqual(echo % 12, high[-1] % 12)
                self.assertTrue(63 <= echo <= 74)

        gm = {"chord": "Gm/Bb", "voicing": [-1, 46, 50, 55, 62, 67]}
        cascade = [score.chord(c, 0) for c in ("G", gm, "D/A")]
        self.assertEqual([edge._shapes(b)[1][-1] for b in cascade], [59, 58, 57])

    def test_all_strokes_come_from_the_shared_pulse(self):
        for name in ("rise", "breath", "flood", "crest"):
            b = bar(name, accents=(0.0, 1.5, 2.5))
            for phase in range(5):
                for side in (0, 1):
                    hits = [q for q, _ in edge._rhythm(b, phase, side)]
                    self.assertEqual(hits, sorted(set(hits)))
                    self.assertTrue(set(hits) <= set(b["accents"]))
        self.assertEqual(len(edge._rhythm(bar("flood"), 0, 0)), 1)
        self.assertEqual(len(edge._rhythm(bar("crest"), 2, 0)), 1)

    def test_cut_chokes_both_speakers_and_every_room_return(self):
        bars = [
            bar("shore"),
            bar("rise"),
            bar("breath", "Asus4", (0.0,), 1.47),
            bar("breath", accents=(), cut=0.0),
            bar("flood", "G", cut=2.91),
            bar("crest", "Bbmaj7", cut=2.9),
            bar("ebb"),
        ]
        for tempo in (83, 117, 169):
            x, frame = take(bars, tempo=tempo)
            with self.subTest(tempo=tempo):
                self.assertEqual(x.shape, (frame(28) + 127, 2))
                self.assertEqual(x.dtype, np.float32)
                self.assertTrue(np.isfinite(x).all())
                self.assertLess(np.max(np.abs(x)), 1.0)
                # A pick rake may precede a downbeat by about 16 ms.
                for start, end in [(0, 4), (9.47, 16), (18.91, 20), (22.9, 28)]:
                    self.assertFalse(
                        x[frame(start) : frame(end) - round(0.032 * SR)].any()
                    )
                for start in (8, 16, 20):
                    self.assertGreater(rms(x[frame(start) : frame(start + 1)]), 0.01)

    def test_repeatable_independent_hands(self):
        bars = [bar("crest", "D"), bar("crest", "Cadd9", accents=(0.0, 2.5))]
        x, _ = take(bars)
        y, _ = take(bars)
        z, _ = take(bars, seed=401)
        np.testing.assert_array_equal(x, y)
        self.assertGreater(rms(x - z), 0.01)
        self.assertLess(abs(np.corrcoef(x.T)[0, 1]), 0.90)
        self.assertGreater(rms(x.mean(axis=1)), 0.025)

    def test_no_unwritten_entry(self):
        bars = [
            bar("verse"),
            bar("rise", accents=()),
            bar("flood", energy=0.0),
            bar("crest", cut=0.0),
        ]
        del bars[1]["accents"]
        self.assertFalse(take(bars)[0].any())
