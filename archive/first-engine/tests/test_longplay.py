"""The live performance shares its form, clock and cues with the exported score."""

import json
import unittest

import numpy as np
from soundings import engine, export, midi, pulse, rhythm, score, ROOT, SR
from tools import longplay


def passage():
    return dict(
        lead="electric",
        director="tide",
        performance="live",
        tail=1.0,
        bars=[
            dict(chord="D", section="verse", cut=2.32),
            dict(chord="G", section="flood"),
        ],
        melody=[
            [0.03, "D4", 0.68, 0.7, "lean"],
            [0.69, "E4", 0.78, 0.68, "slur"],
            [4, "B4", 2.81, 0.88, "bend"],
        ],
        markers=[[0, "Intro"], [4, "Take flight"]],
        field=[[0, "mast", 4, -30, 0.2]],
        pedals=[[1, "D3", 4, -32]],
        memories=[[0, 5, -34, 3]],
        glass=[[4, "D5", 3, -31]],
        echoes=[[1, "F#4", "A4", 3, -28]],
        trails=[[4, 2, -32]],
        answers=[[4.32, -31]],
        resonances=[[4, -31]],
    )


class LivePerformance(unittest.TestCase):
    def test_score_retains_the_refrain(self):
        saved = json.loads((ROOT / "examples/rising-ii.json").read_text())
        self.assertEqual(json.loads(json.dumps(longplay.make())), saved)
        s = score.normalize(saved)
        self.assertEqual(s, score.normalize(s))
        at = score.clock(s)
        self.assertEqual(
            [round(at(i), 2) for i in [0, 16, 64, 144, 176, 208, 240]],
            [8.36, 16.57, 41.21, 82.22, 98.64, 115.04, 131.45],
        )

        def hook(q):
            return [
                (round(n["beat"] - q, 2), n["pitch"])
                for n in s["melody"]
                if q <= n["beat"] < q + 12
            ]

        self.assertEqual(len(hook(64)), 7)
        self.assertEqual(hook(64), hook(144))
        self.assertEqual(hook(64), hook(208))
        self.assertNotIn("cry", {n["touch"] for n in s["melody"]})
        self.assertNotIn("18hiltc", export.attribution(s))
        self.assertIn("timsc", export.attribution(s))
        self.assertIn(b"Last refrain", midi.sketch(s))

    def test_invalid_cues(self):
        for bad in [
            dict(performance="wrong"),
            dict(markers=[[2, "A"], [2, "B"]]),
            dict(field=[[0, "wind", 2, -27, 2]]),
            dict(field=[[0, "none", 4, -32, 0]]),
            dict(answers=[[8, -20]]),
            dict(trails=[[1, -1, -32]]),
            dict(resonances=[[0, -30]] * 129),
            dict(memories=[[1, 2, -33, -15]]),
            dict(pedals=[[4, "C7", 2, -30]]),
            dict(echoes=[[1, "C4", "D4", float("nan"), -25]]),
            dict(glass=[[1, "A3", 1, -3]]),
        ]:
            with self.subTest(cues=tuple(bad)), self.assertRaises(ValueError):
                score.normalize(passage() | bad)

    def test_live_grid_matches_midi(self):
        s = score.normalize(passage())
        verse, chorus = rhythm._bars(s["bars"])
        self.assertEqual(pulse.pattern(verse), (0.0, 1.0, 2.0))
        self.assertEqual(pulse.backbeats(verse), (1.0,))
        self.assertEqual(pulse.pattern(chorus), (0.0, 1.5, 2.0, 3.0))
        self.assertEqual(pulse.backbeats(chorus), (1.0, 3.0))
        guide = midi.sketch(s)
        self.assertIn(b"Take flight", guide)
        self.assertEqual(guide.count(bytes([153, 36])), 7)
        self.assertEqual(guide.count(bytes([146, verse.root])), 2)
        self.assertEqual(guide.count(bytes([153, 38])), 2)

    def test_ensemble_render(self):
        first = engine.sessions(passage(), workers=1)
        cut = slice(round(SR * first.at(2.33)), round(SR * first.at(3.8)))
        for k in ["drums", "bass"]:
            self.assertFalse(np.any(first.tracks[k][cut]), k)
        self.assertGreater(np.max(abs(first.tracks["horizon"][cut])), 0.0001)
        master, parts = engine.produce(first)
        self.assertEqual(len(parts), 11)
        for name in ["horizon", "lead", "shore", "bass", "drums", "guitar"]:
            self.assertGreater(np.max(abs(parts[name])), 0.0001, name)
        self.assertTrue(np.isfinite(master).all())
        self.assertLess(np.max(abs(master)), 1.0)
        repeat, _ = engine.produce(engine.sessions(passage(), workers=3))
        np.testing.assert_array_equal(master, repeat)
