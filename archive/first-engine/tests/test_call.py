"""The singer follows a single clock across the piano, syllables and backing."""

import unittest
from tools.call.line import chart, flat, song, KEYS, BPM
from tools.call.room import identity
from soundings import score
from tools.call.guitars import GRIPS


class CallTest(unittest.TestCase):
    def test_syllable_clock(self):
        doc = identity()
        notes = flat(song())
        self.assertEqual(len(notes), 189)
        self.assertEqual((min(n[1] for n in notes), max(n[1] for n in notes)), (55, 66))
        for row in doc["lyrics"]:
            self.assertEqual(
                row["words"], " ".join(n[2] for n in row["notes"]).replace("- ", "")
            )
        for (q, _, d, _), (b, *_) in zip(notes, notes[1:]):
            self.assertLess(q + d, b)
            self.assertGreater(d, 0.1)
        self.assertLess(doc["lyrics"][-1]["end"], doc["seconds"])

    def test_practice(self):
        doc = identity()
        self.assertEqual([s for k, s in KEYS], [-7, -4, 0, 3])
        for section in doc["sections"]:
            selected = doc["lyrics"][section["a"] : section["b"]]
            self.assertGreaterEqual(section["start"], 0)
            self.assertGreater(selected[0]["first"] - section["start"], 4 * 60 / BPM)
            self.assertLess(selected[-1]["end"], section["end"])
            self.assertLessEqual(section["end"], doc["seconds"])
        self.assertEqual(doc["sections"][0]["b"] - doc["sections"][0]["a"], 2)
        self.assertEqual(doc["sections"][-1]["start"], 0)
        self.assertEqual(doc["sections"][-1]["end"], doc["seconds"])

    def test_sung_hook(self):
        s = chart()
        at = score.clock(s)
        self.assertAlmostEqual(at(0), 8.36)
        self.assertEqual(len(s["bars"]), 64)
        self.assertTrue(all(b["chord"] in GRIPS for b in s["bars"]))
        for idx, bar in ((2, 16), (5, 38), (7, 52)):
            section = song()[idx]
            self.assertEqual(flat([section])[3][0], bar * 4)
            self.assertEqual(flat([section])[3][-1], "hear")
            self.assertEqual(flat([section])[5][-1], "call")
            self.assertEqual(
                [n[1:] for n in flat([section])], [n[1:] for n in flat([song()[2]])]
            )
        self.assertAlmostEqual(at(flat(song())[0][0]), 17.148, places=2)
