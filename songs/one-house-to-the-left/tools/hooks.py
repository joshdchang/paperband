"""Writes song/hooks.txt from tunes with their words."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tune import rows

HEAD = """# Which line does the street shout? Written by tools/hooks.py. The first bar is the breath before; then three lines of thirteen beats, 4 4 5.
scene Everyone on a street has woken up one house to the left of where they were, and tomorrow they will move again. A singer shouts to the one person they want to be next door to.
bpm 172
key F
middle 65
beats 5 4 4
"""
A = "Bb Bb F/A Dm Bb F/A C Bb Dm C"
B = "Dm Dm Bb F Dm Bb C Bb F/A C"
C = "F F F/A Bb Dm F/A Bb Bb C C"


def write(hooks, to="song/hooks.txt"):
    out = [HEAD + "form " + ", ".join(f"{k} 10" for k in hooks)]
    for k, (ch, text) in hooks.items():
        sing, words = rows(text, [5, 4, 4])
        out.append(f"\n== {k} 1-10\nchords   {'|'.join(ch.split())}\nsing     {sing}\nwords    {words}")
    Path(to).write_text("\n".join(out) + "\n")
