"""Second setting of All the Birds Go White. Six continuously moving strings."""

from soundings import ROOT

OUT = ROOT / "build/flight"
DEST = OUT / "Second-take"
OUT.mkdir(exist_ok=True, parents=True)
DEST.mkdir(exist_ok=True)
