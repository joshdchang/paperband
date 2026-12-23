"""Paper Band: write a song as code, play it with recorded instruments, mix it, check it, film it.

Every path the program needs is decided here and nowhere else."""
import os
from pathlib import Path

SR = 48_000
ROOT = Path(__file__).resolve().parents[1]
BANKS = Path(os.environ.get("PAPERBAND_BANKS", ROOT / "banks"))      # recorded instruments and places; `paperband banks get` fetches them
MODELS = Path(os.environ.get("PAPERBAND_MODELS", ROOT / "models"))   # listening and splitting models; never committed
VOICES = Path(os.environ.get("PAPERBAND_VOICES", Path.home() / ".cache/soundings-voices"))  # the singer with words: his model, its engine, and every take he has sung; `paperband sing setup` fills it
PAGES = Path(os.environ.get("PAPERBAND_PAGES", ROOT / "site"))       # listening pages, served at LINK
LINK = os.environ.get("PAPERBAND_LINK", "https://kraken.tail922cf9.ts.net/soundings")
DOWNLOADS = Path(os.environ.get("PAPERBAND_DOWNLOADS", Path.home() / "Downloads"))


def _song():
    """The song being worked on: PAPERBAND_SONG if the command line set it, or the nearest folder above here that has a song/score.py."""
    if given := os.environ.get("PAPERBAND_SONG"):
        return Path(given)
    here = Path.cwd()
    return next((d for d in (here, *here.parents) if (d / "song" / "score.py").is_file()), here)


SONG = _song()
BUILD = SONG / "build"
