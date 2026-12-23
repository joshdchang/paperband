"""Scoring to picture: the cuts are found where they are, and the tempo somebody cut to is the first one offered."""
import subprocess

import numpy as np
import pytest

from paperband import cuts


def test_the_tempo_a_picture_was_cut_to_comes_first():
    rng = np.random.default_rng(4)
    beats = np.sort(rng.choice(np.arange(8, 300), 60, replace=False))
    when = np.round((.33 + beats * 60 / 112) * 24) / 24            # a cut can only be where a frame is
    when = np.sort(np.concatenate([when, rng.uniform(5, 160, 15)]))  # and some were never on a beat
    bpm, hits, luck, _, lead = cuts.tempos(when)[0]
    assert bpm == pytest.approx(112, abs=.05)
    assert hits > 2 * luck
    beat = 60 / 112
    assert (lead - .33 + beat / 2) % beat - beat / 2 == pytest.approx(0, abs=.03)


def test_cuts_that_follow_nothing_are_not_far_above_luck():
    when = np.sort(np.random.default_rng(1).uniform(0, 180, 60))
    _, hits, luck, *_ = cuts.tempos(when)[0]
    assert hits < .75 * len(when)


def test_a_cut_is_found_and_a_slow_change_is_not(tmp_path):
    film = tmp_path / "three.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=2", "-f", "lavfi", "-i", "mandelbrot=s=320x180:r=24", "-f", "lavfi", "-i", "gradients=s=320x180:r=24:d=2:c0=red:c1=blue:speed=.01",
                    "-filter_complex", "[1]trim=duration=1.5,setpts=PTS-STARTPTS[m];[0][m][2]concat=n=3", "-pix_fmt", "yuv420p", str(film)], check=True, timeout=60)
    assert cuts.cuts(film) == pytest.approx([2, 3.5], abs=.05)
