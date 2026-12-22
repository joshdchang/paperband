"""Third batch: ours, sung by the chosen voice over the guitar.

What the loved hook taught, measured: its tune is one short motif said four times,
it moves in quick notes that land ahead of the beat and hold over it, it stays on
five notes, and it sits on the IV chord leaning toward home without resting there.
The first two batches were square (a note on every beat) and rated mostly 2. These
push words ahead of the beat and hold them, repeat one line until it turns, and
start low and spoken so the hook has somewhere to climb from.
"""

from dataclasses import replace
from .engine import Sketch
from .songs import G
from . import songs2

old = {s.slug: s for s in songs2.SKETCHES}

SKETCHES = [
    Sketch(
        "like-that", "Nobody Says My Name Like That", 138, 4, 0, G,
        [("Cadd9", "pick", 0.42), ("Cadd9", "pick", 0.42),
         ("Cadd9", "soft", 0.45), ("Cadd9", "soft", 0.45), ("G", "soft", 0.5), ("G", "soft", 0.5),
         ("Cadd9", "strum", 0.62), ("Cadd9", "strum", 0.62), ("G", "strum", 0.66), ("G", "strum", 0.66),
         ("Cadd9", "strum", 0.76), ("Cadd9", "strum", 0.78), ("Em7", "strum", 0.82), ("Dsus4", "strum", 0.84),
         ("Cadd9", "hold", 0.5), ("Cadd9", "rest", 0.3)],
        ["@0 0.5:D4:You 1:E4:left 1.5:E4:your 2:G4:coat 3:E4:on 3.5:D4:the 4:E4:chair 6:-",
         "@2 0.5:D4:like 1:E4:you 1.5:E4:were 2:G4:com- 2.5:A4:ing 3.5:G4:back 4.5:E4:for 5:D4:it. 7:-",
         "@4 -0.5:G4:No- 0:G4:bo- 0.5:E4:dy 1.5:D4:says 2:E4:my 2.5:A4:name 4:G4:like 4.5:E4:that, 6.5:-",
         "@6 -0.5:G4:no- 0:G4:bo- 0.5:E4:dy 1.5:D4:says 2:E4:my 2.5:B4:name 4:A4:like 4.5:G4:that, 6.5:-",
         "@8 -0.5:G4:like 0:G4:it's 0.5:E4:a 1.5:D4:place 2:E4:you 2.5:A4:could 3.5:G4:still 4:E4:go 4.5:G4:back. 6:-",
         "@10 0:B4:No- 0.5:A4:bo- 1:G4:dy 2:E4:says 2.5:G4:my 3:A4:name 5:G4:like 5.5:E4:that. 9:-"],
        "A coat left on a chair, then one line said until it turns. The word 'name' lands early and is held each time, higher the second time.",
        key="G",
    ),
    Sketch(
        "itll-pass", "It'll Pass", 96, 4, 0, G,
        [("Em7", "pick", 0.42), ("Em7", "pick", 0.42),
         ("Em7", "pick", 0.45), ("Cadd9", "pick", 0.45), ("G", "pick", 0.5), ("D/F#", "pick2", 0.5),
         ("Cadd9", "soft", 0.6), ("G", "soft", 0.64), ("Cadd9", "strum", 0.74), ("G", "strum", 0.78),
         ("Em7", "strum", 0.8), ("Cadd9", "hold", 0.55), ("Cadd9", "rest", 0.3)],
        ["@0 0:B3:We 0.5:D4:don't 1:E4:say 1.5:E4:leav- 2:D4:ing, 3:B3:we 3.5:D4:say 4:E4:wea- 4.5:G4:ther. 6.5:-",
         "@2 0:B3:We 0.5:D4:don't 1:E4:say 1.5:E4:o- 2:D4:ver, 3:B3:we 3.5:D4:say 4:E4:la- 4.5:D4:ter. 6.5:-",
         "@4 0:E4:You 0.5:G4:al- 1:G4:ways 1.5:A4:said 2.5:G4:it'll 3:B4:pass, 4.5:G4:it'll 5:A4:pass, 6.5:E4:it'll 7:G4:pass. 9.5:-",
         "@6 2.5:E4:It's 3:G4:been 3.5:G4:a 4:A4:year 5:G4:of 5.5:E4:it 6:D4:pass- 7:E4:ing. 10:-",
         "@9 0:D4:You 0.5:E4:al- 1:E4:ways 1.5:D4:said. 4:-"],
        "Slower and picked. Two people who rename things so they do not have to say them, then the phrase they used, three times, coming down.",
        key="G",
    ),
    Sketch(
        "two-plates", "I Still Set Two", 120, 4, 0, G,
        [("G", "soft", 0.45), ("G", "soft", 0.45),
         ("G", "soft", 0.5), ("G", "soft", 0.5), ("Cadd9", "soft", 0.52), ("Cadd9", "soft", 0.52),
         ("Em7", "strum", 0.62), ("Cadd9", "strum", 0.64), ("G", "strum", 0.7), ("D/F#", "strum", 0.7),
         ("Em7", "drive", 0.8), ("Cadd9", "drive", 0.84), ("G", "strum", 0.72), ("Dsus4", "hold", 0.55),
         ("Cadd9", "hold", 0.45), ("Cadd9", "rest", 0.3)],
        ["@0 0:D4:Six 0.5:D4:o'- 1:E4:clock 1.5:D4:and 2:B3:the 2.5:D4:ket- 3:E4:tle's 4:D4:on. 6:-",
         "@2 0:E4:I 0.5:E4:know 1:G4:how 1.5:E4:man- 2:D4:y 2.5:E4:live 3:G4:here 4:E4:now. 6:-",
         "@4 0.5:G4:I 1:B4:still 2.5:A4:set 3.5:G4:two, 6:-",
         "@6 0.5:G4:I 1:B4:still 2.5:A4:set 3.5:E4:two, 6:-",
         "@8 0:E4:plates 1:G4:out 1.5:G4:like 2:A4:you're 2.5:B4:run- 3.5:A4:ning 4:G4:late. 6:-",
         "@10 0.5:E4:I 1:G4:still 2.5:E4:set 3.5:D4:two. 7:-"],
        "Someone who knows exactly how many people live in the house now, and lays the table for one more anyway.",
        key="G",
    ),
    replace(old["stay-till-the-static-2"], slug="static-sung", title="Stay Till the Static, sung", key="C",
            idea="Your top pick from the earlier batches (3), unchanged except that the voice sings it instead of the piano."),
    replace(old["somebodys-home"], slug="home-sung", title="Like Somebody's Home, sung", key="G",
            idea="The other 3 from before, also unchanged apart from the voice."),
]

if __name__ == "__main__":
    import sys
    from pathlib import Path
    from .engine import render
    from . import page

    out = Path(__file__).resolve().parents[2] / "build/sketch3"
    for sk in SKETCHES:
        if len(sys.argv) > 1 and sk.slug not in sys.argv[1:]:
            continue
        print(sk.slug, render(sk, out)["seconds"], flush=True)
    page.write("hooks-3.html", "Ours, sung", "soundings-hooks-3", "Three new hooks and your two favourites from before, all sung by the voice you chose over one guitar. No band yet: this is to find the song worth building. The voice is back to exactly the sound you gave 5.", SKETCHES, "", "build/sketch3")
