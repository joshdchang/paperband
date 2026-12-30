"""An older, shorter print can leave players in the same parts directory."""
import runpy
import sys
from types import SimpleNamespace

import numpy as np
import soundfile as sf

import paperband


def test_edges_belong_to_the_current_score(tmp_path, monkeypatch):
    rate = paperband.SR
    monkeypatch.setattr(paperband, "BUILD", tmp_path)
    monkeypatch.setitem(sys.modules, "song.score", SimpleNamespace(SCORE=SimpleNamespace(N=rate)))
    monkeypatch.setattr(sys, "argv", ["paperband.check.last"])
    whose = runpy.run_module("paperband.check.last")["whose"]

    parts = tmp_path / "parts"
    parts.mkdir()
    current = np.zeros(rate)
    current[[rate // 4, 3 * rate // 4]] = .1
    sf.write(parts / "picked.wav", current, rate)
    sf.write(parts / "old.wav", 5 * current[:rate // 2], rate)
    assert whose(.25) == "picked"
    assert whose(.75) == "picked"
    assert whose(1.2) == "?"
