"""The hook can pass between players without moving the downbeat."""

import json
import unittest
import numpy as np
from soundings import ROOT, SR, engine, score, rhythm, pulse, midi, wharf
from tools import shoreline, rising_iii


def short():
    return dict(
        title="Pickup",
        director="tide",
        performance="live",
        lead="electric",
        bars=[
            dict(
                chord="D",
                section="flood",
                kit=dict(
                    kick=[0, 1.5],
                    snare=[2],
                    bass=[[0, 38, 1.4, 0], [2.5, 33, 1.18, -1]],
                ),
            )
        ],
        melody=[[0, "D5", 2, 0.81, "slide"]],
        piano=[[0, "D4", 1.7, -18], [1.5, "A4", 1.4, -18]],
        bowed=[[0.53, "F#4", 1.4, -22], [1.95, "A4", 1.3, -22]],
        harmony=[[1.97, "D4", 1.26, -26]],
        tail=0.88,
    )


class ThirdTake(unittest.TestCase):
    def test_rebuild_scores(self):
        for fn, chart in [
            ("rising-opening", shoreline.make),
            ("rising-iii", rising_iii.make),
        ]:
            s = chart()
            self.assertEqual(
                s, json.loads((ROOT / "examples" / (fn + ".json")).read_text())
            )
            s = score.normalize(s)
            self.assertEqual(s, score.normalize(s))

    def test_hook_and_last_entrance(self):
        s = score.normalize(rising_iii.make())
        at = score.clock(s)
        self.assertEqual(
            [round(at(q), 2) for q in [0, 16, 64, 96, 152, 184, 208, 210]],
            [8.36, 16.57, 41.21, 57.59, 86.32, 102.77, 115.10, 116.09],
        )
        for q in (64, 152, 208):
            tune = [
                score.note(p)
                for t, p, d, g in s["piano"]
                if q - 1.5 <= t <= q + 4 and g > -22
            ]
            self.assertEqual(tune, [69, 69, 71, 74, 69, 78, 76, 73])
        bars = list(rhythm._bars(s["bars"]))
        self.assertEqual(pulse.backbeats(bars[16]), (2,))
        self.assertEqual(pulse.backbeats(bars[20]), (1, 3))
        self.assertEqual(pulse.pattern(bars[52])[0], 2.0)
        self.assertTrue(all(b.silent for b in bars[46:50]))
        self.assertFalse(any(n["touch"] == "cry" for n in s["melody"]))

    def test_harbor_tail(self):
        s = score.normalize(short() | dict(intro="harbor", harbor_join="ring"))
        at = score.clock(s)
        y = np.ones((round((at(0) + 1.2) * SR), 2), "f")
        tracks = {"guitar": np.zeros_like(y), "distance": y}
        wharf.prepare(s, at, tracks)
        self.assertTrue(np.all(y == 1))
        self.assertFalse(np.any(tracks["guitar"]))
        wharf.prepare(s | dict(harbor_join="cut"), at, tracks)
        self.assertLess(y[round(SR * at(0)), 0], 0.002)
        self.assertTrue(np.any(tracks["guitar"]))

    def test_parts(self):
        a = engine.sessions(short(), workers=2)
        master, stems = engine.produce(a)
        self.assertEqual(len(stems), 14)
        self.assertLess(np.max(abs(master)), 1.0)
        for k in ("piano", "bowed", "harmony", "bass", "drums"):
            self.assertGreater(np.max(abs(stems[k])), 0.002)
        raw = midi.sketch(a.song)
        for name in (b"Piano", b"Bowed", b"Harmony"):
            self.assertIn(name, raw)
        self.assertEqual(raw.count(bytes([146, 33])), 1)
        self.assertEqual(raw.count(bytes([153, 36])), 2)
        self.assertEqual(raw.count(bytes([153, 38])), 1)

    def test_inputs(self):
        bad = [
            dict(harbor_join="ring"),
            dict(piano=[[1, "D8", 1, -21]]),
            dict(bowed=[[0, "G4", -1, -21]]),
            dict(harmony=[[1, "B4", 1, 1]]),
            dict(master_gains_db=[2, 9]),
            dict(master_gains_db=[1]),
            dict(performance="none"),
            dict(intro="harbor", harbor_join="skip"),
        ]
        for opts in bad:
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                score.normalize(short() | opts)
        for key, events in [
            ("bass", [[0, 38, 2, 0], [1, 36, 3, 0]]),
            ("kick", [0, 4]),
            ("snare", [2, 1]),
            ("bass", [[3, 39, 1.5, -2]]),
        ]:
            s = short()
            s["bars"][0]["kit"][key] = events
            with self.assertRaises(ValueError):
                score.normalize(s)


if __name__ == "__main__":
    unittest.main()
