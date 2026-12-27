"""The Echo Gets Here First, a score with nobody singing. Somebody calls, and there is an echo.

One low breath has a tune of three notes up and hold, and a string says the end of it back. At first half a bar late, from far away; sooner and nearer; and when the ground turns from dark to light the string has it first.
The tune hardly changes. What changes is the ground it stands on. Two chords near the end of the light belong nowhere, until it turns out that they were the way to another key, three half steps up, where it all comes again and goes home."""
from pathlib import Path

from paperband.sheet import Sheet

# name: (lowest note; [the chord, low to high, as two hands have it on a piano]). Middle C is 60. No chord has its own name under it until the light, and none is home until the last
CHORDS = {"Dm9": (38, [53, 57, 60, 64]), "Bbmaj7": (34, [50, 53, 57, 62]), "Gm9": (31, [53, 58, 62, 65]), "C6": (36, [52, 55, 57, 62]), "F/A": (33, [53, 57, 60, 67]), "Bbadd9": (34, [50, 53, 60, 62]), "Dbmaj7": (37, [53, 56, 60, 65]), "Ebadd9": (39, [53, 55, 58, 65]), 
          "Dbadd9": (37, [53, 56, 63, 65]), "Ab/C": (36, [51, 56, 60, 70]), "Bbm9": (34, [53, 56, 61, 68]), "Eb6": (39, [51, 55, 60, 65]), "Emaj7": (40, [51, 56, 59, 68]), "F#add9": (42, [54, 56, 61, 70]), "Ab": (32, [51, 56, 60, 68])}
SHEET = Sheet(Path(__file__).with_name("song.txt"), CHORDS, lead=.2, tail=2.5)
SCORE, TUNE = SHEET.score, SHEET.tune
STOPS = []
