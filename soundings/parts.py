"""soundings render name name ... : each named player in song/band.py, song/voice.py or song/world.py renders its stems."""
import importlib.util
import sys
import time

import numpy as np
import soundfile as sf

from . import BUILD, SR, ledger


def players():
    out = {}
    for m in ("band", "voice", "world"):
        if importlib.util.find_spec(f"song.{m}"):  # a song may have no world, or nobody singing
            out |= getattr(importlib.import_module(f"song.{m}"), "PLAYERS", {})
    return out


if __name__ == "__main__":
    from song.score import SCORE
    who = players()
    if len(sys.argv) < 2:
        print(" ".join(who))
    (BUILD / "parts").mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:]:
        assert name in who, f"nobody called {name}; there is {' '.join(who)}"
        t = time.time()
        unfinished = BUILD / f"parts/{name}.unfinished"
        unfinished.touch()  # stays if this player fails, and the mix says so instead of using the last stem it made
        ledger.clear()
        got = who[name]()
        ledger.save(name)
        for part, y in (got.items() if isinstance(got, dict) else [(name, got)]):
            y = np.asarray(y, "f")
            y = np.repeat(y[:, None], 2, 1) if y.ndim == 1 else y
            y = np.pad(y, ((0, max(0, SCORE.N - len(y))), (0, 0)))[: SCORE.N]
            assert np.isfinite(y).all(), f"{part} has holes in it"
            new = BUILD / f"parts/{part}.new"
            sf.write(new, y, SR, subtype="FLOAT", format="WAV")
            new.replace(BUILD / f"parts/{part}.wav")  # in one step: never half a stem, and never through a link into another copy of the song
            print(f"{part:10s} peak {abs(y).max():6.3f}  average {20 * np.log10(y.std() + 1e-9):6.1f} dB  {time.time() - t:4.0f} s", flush=True)
        unfinished.unlink()
