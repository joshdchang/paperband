"""Regression checks for the open-D player, acoustic tails and shared stops."""

import unittest

import numpy as np

from soundings import SR, hands, score
from soundings.dsp import rms


def at(q):
    return 0.09 + q * 60 / 117


def opening():
    return [
        score.chord(dict(chord="G/D", section="shore", accents=[0, 1.5, 3]), 0),
        score.chord(
            dict(
                chord="Gm/D",
                section="shore",
                accents=[0, 2.5],
                voicing=[-1, -1, 50, 58, 62, 67],
            ),
            0,
        ),
        score.chord(dict(chord="D", section="shore", accents=[0, 1.5, 3]), 0),
    ]


def play(bars, seed=79, tail=0.2, **options):
    frames = round((at(4 * len(bars)) + tail) * SR)
    return hands.render(
        {"bars": bars, "seed": seed, "hand_options": options}, at, frames
    )


def near_peak(x, hz):
    # One Hz bins resolve the semitone descent on top of the low D.
    y = x.mean(axis=1)
    spectrum = np.abs(np.fft.rfft(y * np.hanning(len(y)), SR))
    center = round(hz)
    return spectrum[center - 4 : center + 5].max() * 4 / len(y)


class HandsTest(unittest.TestCase):
    def test_open_notes_and_fallback(self):
        grips = list(map(hands._grip, opening()))
        self.assertEqual([g[4] for g in grips], [59, 58, 57])
        self.assertTrue(all((g[0], g[2], g[5]) == (38, 50, 62) for g in grips))
        for chord in hands.SHAPES.keys() & score.SHAPES.keys():
            for capo in range(5):
                b = score.chord(chord, capo)
                self.assertEqual(
                    {n % 12 for n in hands._grip(b) if n >= 0},
                    {n % 12 for n in b["voicing"] if n >= 0},
                    (chord, capo),
                )
        alternate = score.chord(dict(chord="D", voicing=[-1, 45, 50, 57, 62, 64]), 0)
        self.assertEqual(hands._grip(alternate), tuple(alternate["voicing"]))

    def test_audible_chromatic_answer_over_a_ringing_d(self):
        audio = play(opening())
        notes = [493.88, 466.16, 440.0]
        for i, note in enumerate(notes):
            seg = audio[round(at(4 * i + 0.64) * SR) : round(at(4 * i + 1.74) * SR)]
            self.assertGreater(
                near_peak(seg, note),
                2 * max(near_peak(seg, n) for n in notes if n != note),
            )
            self.assertGreater(near_peak(seg, 146.83), 0.012)
            # No pump to silence in the gaps between pinches and brush strokes.
            inside = audio[round(at(4 * i + 0.35) * SR) : round(at(4 * i + 3.6) * SR)]
            chunks = np.array_split(inside, 28)
            self.assertGreater(min(map(rms, chunks)), 0.014)

    def test_high_capo_keeps_the_requested_pitch(self):
        # Capo seven plus fret fifteen puts the low course at D4, far
        # outside the sampled low-E range. Check the strong second partial.
        stroke = hands._Stroke(0.0, 0.5, 62, 2, 0.0)
        audio = hands._voice(0, stroke, SR // 2, 0.0)[:, None]
        self.assertGreater(near_peak(audio, 587.33), 0.01)
        self.assertLess(near_peak(audio, 407.0), 0.003)

    def test_unison_cuts_and_whole_bar_rest(self):
        bars = [
            score.chord(
                dict(chord="Asus4", section="breath", accents=[0], cut=1.47), 0
            ),
            score.chord(dict(chord="A", section="breath", accents=[], energy=0), 0),
            score.chord(dict(chord="G", section="crest", accents=[0], cut=2.9), 0),
        ]
        audio = play(bars)
        self.assertGreater(rms(audio[round(at(0) * SR) : round(at(1.2) * SR)]), 0.03)
        self.assertFalse(audio[round(at(1.47) * SR) : round((at(8) - 0.04) * SR)].any())
        self.assertGreater(rms(audio[round(at(8) * SR) : round(at(10) * SR)]), 0.03)
        self.assertFalse(audio[round(at(10.9) * SR) :].any())
        self.assertFalse(play([score.chord(dict(chord="D", pattern="rest"), 0)]).any())

    def test_short_render_and_held_final_chord(self):
        bars = [score.chord(dict(chord="Dadd9", section="ebb", accents=[0]), 0)]
        x = play(bars, tail=3.0)
        self.assertGreater(rms(x[round(2.7 * SR) : round(3.2 * SR)]), 0.003)
        self.assertLess(rms(x[-SR // 5 :]), 0.0001)
        for n in (0, 1, 2, 100):
            out = hands.render({"bars": bars, "seed": 79}, at, n)
            self.assertEqual(out.shape, (n, 2))
            self.assertTrue(np.isfinite(out).all())

    def test_pair_determinism_and_separation(self):
        bars = [score.chord(dict(chord="G", section="flood"), 0)]
        x = play(bars)
        self.assertEqual(x.dtype, np.float32)
        self.assertTrue(np.isfinite(x).all())
        self.assertLess(np.max(np.abs(x)), 1.0)
        self.assertTrue(np.array_equal(x, play(bars)))
        self.assertGreater(rms(x - play(bars, seed=80)), 0.02)
        direct, brush = play(bars, mode="direct"), play(bars, mode="brush")
        self.assertGreater(rms(direct[:, 0]), rms(direct[:, 1]))
        self.assertGreater(rms(brush[:, 1]), rms(brush[:, 0]))


if __name__ == "__main__":
    unittest.main()
