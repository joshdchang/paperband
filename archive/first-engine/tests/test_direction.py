"""Shared musical time, transitions, recording bank and release checks."""

from pathlib import Path
import json
import tempfile
import unittest

import numpy as np
import soundfile as sf

from soundings import direction, dsp, engine, export, midi, score, solo, SR, ROOT
from tools.rising import make
from tools.turns import home, continuous


def short():
    return dict(
        title="Two bars",
        bpm=122,
        director="tide",
        lead="electric",
        tail=1.3,
        bars=[
            dict(chord="A", section="breath", cut=1.48, accents=[0]),
            dict(chord="G", section="flood", accents=[0, 1.5, 3]),
        ],
        turns=[[4, "edge", 1.43, -25]],
        rides={"edge": [[0, -3.0], [4, 1.0]]},
        melody=[[2.9, "B4", 2.5, 0.76, "slow"], [5.95, "D5", 1.98, 0.88, "cry"]],
    )


class DirectionTest(unittest.TestCase):
    def test_reference_chart_reproduces_the_print(self):
        saved = json.loads((ROOT / "examples/rising.json").read_text())
        self.assertEqual(json.loads(json.dumps(make())), saved)
        s = score.normalize(saved)
        self.assertEqual(s, score.normalize(s))
        at = score.clock(s)
        self.assertAlmostEqual(at(64), 41.2075, places=3)
        self.assertAlmostEqual(at(96), 57.60177, places=3)
        self.assertLess(at(95.38), at(96))
        self.assertEqual(s["bars"][24]["root"], 34)
        self.assertEqual([b["root"] for b in s["bars"][23:27]], [33, 34, 36, 38])
        self.assertEqual(
            [s["bars"][i]["cut"] for i in [14, 15, 23, 29]], [1.47, 0, 2.91, 2.9]
        )
        raw = midi.sketch(s)
        self.assertEqual(raw[10:12], b"\x00\x07")
        self.assertIn(b"Kick and backbeat guide", raw)
        self.assertIn(b"crest  Bbmaj7", raw)

    def test_comparison_keeps_melody_and_arrivals(self):
        guide = make()
        s = score.normalize(guide)
        for alt in [home(guide), continuous(guide)]:
            with self.subTest(bass=alt["bars"][24]["root"]):
                v = score.normalize(alt)
                self.assertEqual(s["melody"], v["melody"])
                self.assertEqual(score.clock(s), score.clock(v))
        self.assertEqual(guide["bars"][24]["chord"], "Bbmaj7")
        self.assertEqual(home(guide)["bars"][24]["root"], 38)

    def test_original_mode_stays_separate(self):
        for overrides in [
            dict(director="typo"),
            dict(lead="wood"),
            dict(swells=[4]),
            dict(mix={"nonexistent": 0}),
            dict(rides={"edge": [[4, -4], [3, -3]]}),
            dict(turns=[[4, "reverse", 1.43, -31]]),
        ]:
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                score.normalize(short() | overrides)
        legacy = short()
        del legacy["director"]
        with self.assertRaisesRegex(ValueError, "articulation"):
            score.normalize(legacy)
        for accents in [[0, 1.5], [0, 0.07], [0, 1, 0.3], [0.5]]:
            song = short()
            song["bars"][0]["accents"] = accents
            with self.assertRaises(ValueError):
                score.normalize(song)

    def test_width_against_reference(self):
        x = np.random.default_rng(99).normal(size=(10357, 2)).astype("f")[::2]
        for width in (0.0, 1.0, 1.175, 1.21, 1.25, 1.48):
            mid = x.sum(axis=1) * 0.5
            side = (x[:, 0] - x[:, 1]) * (width * 0.5)
            np.testing.assert_array_equal(
                dsp.spread(x, width), np.stack([mid + side, mid - side], axis=1)
            )
        with self.assertRaises(ValueError):
            dsp.spread(x, float("inf"))

    def test_held_gesture_reaches_the_written_note(self):
        for which in ("quick", "slow", "fall", "cry"):
            self.assertFalse(solo._gesture(which).flags.writeable)
            x = solo._tone(
                dict(pitch=71, touch=which, velocity=0.82), None, 2.12, 0.11, 1, 0.7
            )
            # Look for B4 in the held note after the initial bend.
            a = 0.84 if which == "cry" else 0.6
            t = x[round(a * SR) : round((a + 0.38) * SR)]
            p = abs(np.fft.rfft(t * np.hanning(len(t)), SR))
            target = 440 * 2 ** (2 / 12)
            peak = (
                round(target)
                - 41
                + np.argmax(p[round(target) - 41 : round(target) + 42])
            )
            self.assertLess(abs(peak - target), 12, which)

    def test_release_and_swell(self):
        a = engine.sessions(short(), workers=1)
        b = engine.sessions(short(), workers=3)
        for k in a.tracks:
            np.testing.assert_array_equal(a.tracks[k], b.tracks[k])
        rest = slice(round(a.at(1.94) * SR), round(a.at(3.78) * SR))
        for k in ("guitar", "edge", "bass", "drums"):
            self.assertLess(np.max(np.abs(a.tracks[k][rest])), 0.00005, k)
        self.assertGreater(dsp.rms(a.tracks["lead"][rest]), 0.005)
        self.assertGreater(dsp.rms(a.tracks["reverse"][rest]), 0.002)
        self.assertFalse(np.any(a.tracks["reverse"][round(a.at(4) * SR) :]))

    def test_transition_export_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            export.render(short(), dest, mp3=False)
            y, sr = sf.read(dest / "mix.wav", dtype="float32")
            self.assertEqual(sr, SR)
            self.assertIn(b"18hiltc", (dest / "mix.wav").read_bytes())
            self.assertIn("18hiltc", (dest / "stems" / "Read me.txt").read_text())
            stems = {
                p.stem: sf.read(p, dtype="float32")[0]
                for p in (dest / "stems").glob("*.flac")
            }
            self.assertEqual(set(stems), direction.CHANNELS)
            np.testing.assert_allclose(
                y, engine.print_mix(sum(stems.values())), rtol=1e-4, atol=4.0e-6
            )
