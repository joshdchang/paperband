"""Musical and physical invariants of the asset-free session."""

import unittest
import numpy as np
from .model import at, hz, SR, N
from .strings import voicing, string_note
from .lines import FIGURE, notes, vocals
from .room import data


class Piece(unittest.TestCase):
    def test_range_and_breaths(self):
        line = notes()
        self.assertEqual((min(i[1] for i in line), max(i[1] for i in line)), (48, 57))
        for (q, p, d, w), (b, *_) in zip(line, line[1:]):
            self.assertGreater(d, 0)
            self.assertLess(q + d, b)
        self.assertGreater(N / SR, at(line[-1][0] + line[-1][2]))
        self.assertAlmostEqual(at(0), 8.36)
        for sec in vocals():
            for row in sec["lines"]:
                self.assertEqual(
                    row["words"],
                    " ".join(k[-1] for k in row["notes"]).replace("- ", ""),
                )

    def test_the_missing_note(self):
        for phrase in vocals()[6]["lines"][4:6]:
            line = phrase["notes"]
            self.assertEqual(line[-1][-1], "half")
            self.assertEqual(
                [(round(q - line[0][0], 3), p) for q, p, d, w in line[:-1]], FIGURE
            )
            self.assertEqual(line[-1][1], 50)
        for i, q in [(2, 66), (5, 154), (7, 210)]:
            self.assertEqual(vocals()[i]["lines"][1]["notes"][3][:2], [q, 57])

    def test_first_chord(self):
        self.assertEqual(voicing("F"), [41, 48, 53, 57, 60, 65])
        for i, p in enumerate(voicing("F")):
            x = string_note(p, i, 1.01, 0.72, 0.16, np.random.default_rng(108))
            self.assertTrue(np.isfinite(x).all())
            seg = x[round(SR * 0.10) : round(SR * 0.95)]
            spec = abs(np.fft.rfft(seg * np.hanning(len(seg)), 4 * SR))
            f0 = hz(p)
            a = round(f0 * 3.78)
            b = round(f0 * 4.22)
            self.assertLess(abs((a + spec[a:b].argmax()) / 4 / f0 - 1), 0.007)

    def test_no_notes_lost_in_room(self):
        meta = data()
        for i, row in enumerate(meta["rows"]):
            selected = [s for s in meta["parts"] if s["a"] <= i < s["b"]]
            self.assertTrue(selected)
            for s in selected:
                self.assertLess(s["start"], row["notes"][0][0])
                self.assertGreater(s["end"], row["notes"][-1][1])
