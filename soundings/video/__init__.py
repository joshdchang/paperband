"""Music videos drawn in code, frame by frame, timed to the song. `soundings film help` lists the commands.

A film lives in its song's folder, in film/. The paper, wax, grain and fonts every film shares are in banks/video."""

from .. import BANKS, MODELS, SONG

HERE = SONG / "film"  # this film: film.py, song.json, env.npz, plates/, out/
BANK = BANKS / "video"
MATTE = MODELS / "rvm.onnx"  # finds the people in a clip
