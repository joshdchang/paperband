import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf
from soundings import SR, ROOT
from soundings import dsp, engine, score, space, write, midi
from soundings.export import render
from soundings.arrange import arrange
from tools.benchmark import reference


def simple():
    return {
        "title": "Test",
        "bars": [
            {"chord": "G", "pattern": "flow", "groove": "pulse"},
            {"chord": "D", "pattern": "ring", "groove": "end"},
        ],
        "tail": 0.6,
        "lead": "wood",
        "melody": [
            [-0.48, 62, 0.31],
            [0, 62, 1.25],
            [1.5, 60, 1],
            [3, 59, 0.37],
            [4, 57, 3],
        ],
        "bends": [{"beat": 2.6, "from": 71, "to": 69, "length": 3.2}],
        "swells": [4],
    }


class Kernel(unittest.TestCase):
    def test_resampler_with_partial_last_step(self):
        r = np.random.default_rng(29)
        data = r.normal(size=4893).astype("f")
        controls = np.array([[0.75, 0.2], [1.31, 0.9], [0.89, 0.3], [1.03, 0]], "f")
        expected = reference(data, controls, 1200, 3508)
        np.testing.assert_allclose(
            dsp.render_voice(data, controls, 1200, 3508), expected, atol=1e-6, rtol=1e-5
        )

    def test_front_end(self):
        for a in [
            [[1.0, 1.0]],
            [[1.0, 1.0], [-1.0, 1.0]],
            [[1.0, 1.0], [1.0, np.nan]],
            [[1.0, 2.0], [0.0, 1.0]],
        ]:
            with self.assertRaises(ValueError):
                dsp.render_voice(np.zeros(100), a, 24, 18)
        with self.assertRaises(ValueError):
            dsp.room(np.zeros(11))
        with self.assertRaises(ValueError):
            dsp.room(np.zeros((11, 2)), size=99)

    def test_limit(self):
        rng = np.random.default_rng(191)
        x = rng.standard_normal((SR, 2), dtype="f") * 1.53
        y = dsp.limit(x)
        self.assertTrue(np.isfinite(y).all())
        self.assertLessEqual(abs(y).max(), dsp.db(-1.35) + 1.0e-6)
        self.assertGreater(abs(y).max(), 0.56)
        np.testing.assert_allclose(y[:, 0] * x[:, 1], y[:, 1] * x[:, 0], atol=1.0e-6)

    def test_bend(self):
        for p, n, d in ((69, 72, 2.8), (81, 82, 8.55), (75, 73, 1.4)):
            y = space.bend(p, n, d)
            self.assertEqual(len(y), round(d * SR))
            self.assertGreater(dsp.rms(y[-int(SR * d * 0.22) :]), 0.02)
            self.assertLess(abs(y[-1]), 1e-6)
            self.assertTrue(np.isfinite(y).all())


class Songs(unittest.TestCase):
    def test_exact_repeat_and_shared_clock(self):
        a = engine.sessions(simple(), 1)
        b = engine.sessions(simple(), 3)
        for k, x in a.tracks.items():
            np.testing.assert_array_equal(x, b.tracks[k])
        self.assertGreater(a.at(-0.48), 0.04)
        self.assertLess(abs(a.at(4) - a.at(0) - 4 * 60 / 112), 0.045)
        x0 = a.tracks["guitar"].copy()
        y, stems = engine.produce(a)
        z, _ = engine.produce(a)
        np.testing.assert_array_equal(x0, a.tracks["guitar"])
        np.testing.assert_array_equal(y, z)
        np.testing.assert_allclose(
            engine.print_mix(sum(stems.values())), y, atol=0.00001
        )

    def test_rest(self):
        payload = {"bars": [{"chord": "G", "groove": "none", "pattern": "rest"}]}
        a = engine.sessions(payload)
        self.assertTrue(all(np.all(x == 0) for x in a.tracks.values()))
        audio, _ = engine.produce(a)
        self.assertEqual(abs(audio).max(), 0)

    def test_bad_input(self):
        for kw in [
            {"bpm": -1},
            {"bars": []},
            {"bars": ["Fxxx"]},
            {"bars": [{"chord": "A", "energy": 2}]},
            {"bars": [{"chord": "B", "voicing": [64] * 6}]},
            {"melody": [[3, 67, 1], [2, 67, 1]]},
            {"melody": [[1, 88, 2]]},
            {"timing_ms": [[0.1, 129]]},
        ]:
            with self.assertRaises(ValueError):
                score.normalize({**simple(), **kw})

    def test_score_midi(self):
        blob = midi.sketch(score.normalize(simple()))
        self.assertEqual(blob[:4], b"MThd")
        self.assertEqual(blob.count(b"MTrk"), 4)
        self.assertEqual(blob.count(b"\xff\x2f\x00"), 4)
        self.assertEqual(midi._var(128), b"\x81\x00")
        self.assertEqual(midi._var(1024), b"\x88\x00")

    def test_score_regeneration(self):
        a = arrange(["Cadd9", "G", "D", "Em7"], "G", 114, "folk", 3105)
        b = write.complete(a)
        self.assertEqual(write.complete(b), b)
        self.assertEqual(write.complete(a)["melody"], b["melody"])
        self.assertNotEqual(write.write_melody({**a, "seed": 1234}), b["melody"])
        self.assertTrue(36 <= len(b["melody"]) <= 80)
        for _, p, *other in b["melody"]:
            self.assertIn(score.note(p) % 12, [7, 9, 11, 0, 2, 4, 6])
        self.assertIn(score.note(b["melody"][-1][1]) % 12, [0, 2, 4, 7])

    def test_bundled_scores(self):
        for p in (ROOT / "examples").glob("*.json"):
            s = score.normalize(write.complete(json.loads(p.read_text())))
            self.assertGreater(len(s["melody"]), 32)
            self.assertTrue(all(b["energy"] <= 1.0 for b in s["bars"]))

    def test_exports(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            stats = render(simple(), dest, mp3=False)
            files = sorted((dest / "stems").glob("*.flac"))
            self.assertEqual(len(files), 8)
            mix, sr = sf.read(dest / "mix.wav", dtype="float32")
            self.assertEqual(sr, SR)
            self.assertEqual(len(mix), stats["frames"])
            self.assertEqual(sf.info(dest / "mix.wav").subtype, "PCM_24")
            for f in files:
                self.assertEqual(sf.info(f).frames, len(mix))
            self.assertEqual(
                json.loads((dest / "score.json").read_text())["title"], "Test"
            )
            summed = sum(sf.read(p, dtype="float32")[0] for p in files)
            np.testing.assert_allclose(
                engine.print_mix(summed), mix, atol=4.0e-6, rtol=0.0001
            )


class MultiplePlayers(unittest.TestCase):
    def test_transpose_full_arrangements(self):
        for chords, tonic, feel, capo in [
            (["Am", "F", "G", "Em"], "A", "pop", 0),
            (["G", "C", "D/F#", "Em"], "A", "folk", 2),
            (["G", "D", "Em7", "C"], "C", "folk", 5),
        ]:
            raw = arrange(
                chords,
                tonic,
                137,
                feel,
                37,
                scale="minor" if tonic == "A" and not capo else "major",
                capo=capo,
            )
            s = score.normalize(write.complete(raw))
            self.assertEqual(s["bars"][0]["voicing"], score.shape(chords[0], capo))
            self.assertEqual(
                (
                    min(i for i in s["bars"][0]["voicing"] if i >= 0)
                    - s["bars"][0]["root"]
                )
                % 12,
                0,
            )
            self.assertEqual(int(s["melody"][-1]["beat"]), 64)

    def test_electric_bows_and_keys(self):
        for mode in ("electric", "piano"):
            song = {
                **simple(),
                "lead": mode,
                "strings": {
                    "cello": [[2, "E3", 3, -28]],
                    "violins": [[4, "D5", 2, -26]],
                },
            }
            x = engine.sessions(song)
            self.assertGreater(dsp.rms(x.tracks["strings"]), 0.006)
            self.assertGreater(dsp.rms(x.tracks["lead"]), 0.008)
            self.assertEqual(x.tracks["lead"].shape, x.tracks["strings"].shape)

    def test_levels_and_meter(self):
        for bad in [[[0, 80]], [[1, 0], [0, 0]]]:
            with self.assertRaises(ValueError):
                score.normalize({**simple(), "levels": bad})
        a = engine.sessions({**simple(), "levels": [[0, 0], [7, -6]]})
        x = engine.mix(a)
        a.song.pop("levels")
        y = engine.mix(a)
        for k in ("guitar", "lead"):
            np.testing.assert_allclose(
                x[k][-20000:], y[k][-20000:] * dsp.db(-6), atol=3e-7
            )
