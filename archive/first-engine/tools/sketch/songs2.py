"""Second batch. Written after the first six scored mostly 2 of 5, with the sway in six on top.

What changed: a short spoken phrase repeated until it turns, more syllables, fewer chords,
a higher place to sing from. The reference hook the owner loves is two chords and one
insistent motif, so the last sketch is that hook in this same guitar-and-piano form, as a
ruler for the form itself.
"""

from .engine import Sketch
from .songs import G, C

A = {"A": "x02220", "E": "022100"}

REFERENCE = ""  # Cut from the archive: the notes of a commercial song, measured from its singer.


def reference():
    # Note times measured from the isolated vocal of the reference, 28.28 s is a downbeat.
    beat = (41.51 - 28.28) / 32
    down = {"C#4": "B3", "D#4": "C#4", "F#4": "E4", "G#4": "F#4"}
    tune = []
    for row in REFERENCE.split("\n"):
        toks = ["@0"]
        for cell in row.split("|"):
            a, b, p = cell.split()
            toks.append(f"{(float(a) - 28.28) / beat:.3f}:{down[p]}")
            last = (float(b) - 28.28) / beat
        toks.append(f"{last:.3f}:-")
        tune.append(" ".join(toks))
    bars = [("A", "soft", 0.5)] + [("A", "strum", 0.62)] * 4 + [("E", "strum", 0.7)] * 4 + [("A", "hold", 0.5)]
    return Sketch("ruler", "A hook you already love", 60 / beat, 4, 2, A, bars, tune,
                  "No words on purpose. This is the Feels Like hook from 0:28, played the same way as the others: one guitar and a piano on the tune. If this leaves you cold too, the sketch form is hiding the feeling, not the writing.",
                  lead=1)


SKETCHES = [
    Sketch(
        "it-is-june", "It's June", 132, 4, 0, G,
        [("Cadd9", "chug", 0.5), ("Cadd9", "chug2", 0.55),
         ("Cadd9", "drive", 0.72), ("Cadd9", "drive", 0.74), ("G", "drive", 0.8), ("Dsus4", "strum", 0.76),
         ("Cadd9", "drive", 0.8), ("Cadd9", "drive", 0.84), ("Em7", "drive", 0.9), ("Cadd9", "hold", 0.6), ("Cadd9", "rest", 0.3)],
        ["@0 -0.5:B3:I 0:D4:was 0.5:D4:gon- 1:B3:na 1.5:D4:call, 3:-",
         "@0 3.5:B3:I 4:D4:was 4.5:D4:gon- 5:B3:na 5.5:E4:call, 7:-",
         "@0 7.5:B3:I 8:D4:was 8.5:D4:gon- 9:B3:na 9.5:G4:call 10.5:E4:you 11:D4:when 11.5:B3:the 12:D4:snow 13.5:B3:let 14:A3:up. 16:-",
         "@4 -0.5:B3:I 0:D4:was 0.5:D4:gon- 1:B3:na 1.5:D4:call, 3:-",
         "@4 3.5:B3:I 4:D4:was 4.5:D4:gon- 5:B3:na 5.5:E4:call, 7:-",
         "@4 7.5:B3:I 8:D4:was 8.5:D4:gon- 9:B3:na 9.5:G4:call. 12.5:-",
         "@7 2:B3:It's 3:G3:June. 6:-"],
        "Fast and insistent. One excuse said six times over two chords, then two quiet words.",
    ),
    Sketch(
        "stay-till-the-static-2", "Stay Till the Static (pushed)", 168, 6, 1, C,
        [("F", "sway6", 0.45), ("F", "strum6", 0.55),
         ("F", "strum6", 0.7), ("F", "strum6", 0.74), ("C/E", "strum6", 0.76), ("C/E", "strum6", 0.66),
         ("F", "strum6", 0.8), ("F", "strum6", 0.88), ("E7", "strum6", 0.86), ("Am", "pick6", 0.6),
         ("Fmaj7", "hold6", 0.5), ("Fmaj7", "sway6", 0.3)],
        ["@0 0:C4:Stay 1:A3:till 2:A3:the 3:D4:sta- 4:C4:tic, 6:-",
         "@1 0:C4:stay 1:A3:till 2:A3:the 3:E4:sta- 4:D4:tic, 6:-",
         "@2 0:C4:stay 1:A3:till 2:A3:the 3:E4:sta- 4:D4:tic 6:C4:takes 8:B3:the 9:G3:song. 12:-",
         "@4 0:C4:Stay 1:A3:till 2:A3:the 3:E4:sta- 4:D4:tic, 6:-",
         "@5 0:C4:stay 1:A3:till 2:A3:the 3:G4:sta- 4:E4:tic. 5.5:-",
         "@6 -0.5:E4:I'll 0:D4:hum 2:C4:the 3:B3:part 5:G#3:that's 6:A3:gone. 11:-"],
        "The one you rated highest, with the hook said five times instead of twice and climbing each time.",
    ),
    Sketch(
        "somebodys-home", "Like Somebody's Home", 84, 4, 0, G,
        [("Em7", "pick", 0.42), ("Em7", "pick", 0.42),
         ("Em7", "pick", 0.5), ("Cadd9", "pick", 0.5), ("Em7", "pick", 0.52), ("Cadd9", "pick2", 0.52),
         ("Em7", "soft", 0.66), ("Cadd9", "soft", 0.7), ("G", "strum", 0.8), ("D/F#", "strum", 0.78),
         ("Cadd9", "hold", 0.6), ("Cadd9", "rest", 0.3)],
        ["@0 0.5:E3:The 1:G3:porch 1.5:G3:light's 2:B3:on 2.5:A3:a 3:G3:tim- 3.5:G3:er 4:E3:now. 6.5:-",
         "@2 0.5:E3:It 1:G3:comes 1.5:G3:on 2:B3:for 2.5:A3:no- 3:G3:bod- 3.5:G3:y 4.5:A3:at 5:B3:six. 7:-",
         "@4 0.5:D4:Come 1:E4:on 1.5:D4:at 2:B3:six. 3.5:-",
         "@5 0.5:D4:Come 1:E4:on 1.5:D4:at 2:G4:six. 3.8:-",
         "@6 0.5:D4:Come 1:E4:on 1.5:G4:like 2.5:E4:some- 3:D4:bod- 3.5:B3:y's 4:A3:home. 5.5:G3 8:-"],
        "Slow. Someone talking to a porch light, asking the same thing three times.",
    ),
    Sketch(
        "lie-back", "Lie Back", 150, 6, 2, G,
        [("G", "pick6", 0.42), ("Cadd9", "pick6", 0.42),
         ("G", "pick6", 0.55), ("Cadd9", "pick6", 0.55), ("Em7", "sway6", 0.6), ("Cadd9", "strum6", 0.66),
         ("G", "strum6", 0.7), ("Cadd9", "strum6", 0.72), ("Am7", "strum6", 0.8), ("G", "hold6", 0.6), ("G", "sway6", 0.3)],
        ["@0 0:D4:Lie 3:B3:back, 6:E4:lie 9:D4:back, 12:-",
         "@2 0:B3:I've 2:D4:got 3:E4:your 6:G4:head. 11:-",
         "@4 0:D4:Lie 3:B3:back, 6:E4:lie 9:D4:back, 11:-",
         "@6 -1:B3:the 0:G4:lake 2:E4:does 3:D4:the 6:B3:rest. 11:-"],
        "A second sway in six, warmer. Teaching someone to float.",
    ),
    Sketch(
        "you-can-have", "You Can Have the Good Chair", 108, 4, 0, G,
        [("Em7", "soft", 0.45), ("Em7", "soft", 0.45),
         ("Em7", "strum", 0.6), ("D/F#", "strum", 0.62), ("G", "strum", 0.7), ("Cadd9", "strum", 0.74),
         ("Em7", "soft", 0.5), ("D/F#", "sparse", 0.42), ("Cadd9", "soft", 0.5), ("Cadd9", "hold", 0.45), ("Cadd9", "rest", 0.3)],
        ["@0 0:E4:You 0.5:E4:can 1:D4:have 1.5:B3:the 2:D4:good 3:B3:chair. 4:-",
         "@1 0:E4:You 0.5:E4:can 1:D4:have 1.5:B3:the 2:D4:win- 3:E4:dow. 4:-",
         "@2 0:E4:You 0.5:E4:can 1:D4:have 1.5:B3:the 2:E4:side 2.5:G4:of 3:E4:the 3.5:D4:bed 4:B3:that 4.5:D4:gets 5:E4:the 5.5:D4:sun. 7.5:-",
         "@4 1:B3:I'll 1.5:A3:take 2:G3:the 3:E3:dog. 5:-",
         "@6 1:B3:I'll 1.5:A3:take 2:G3:the 3:A3:blame. 7:-"],
        "A list. The same four notes hand things over until there is almost nothing left to keep.",
    ),
    reference(),
]

if __name__ == "__main__":
    import sys
    from pathlib import Path
    from .engine import render

    out = Path(__file__).resolve().parents[2] / "build/sketch"
    for sk in SKETCHES:
        if len(sys.argv) > 1 and sk.slug not in sys.argv[1:]:
            continue
        print(sk.slug, render(sk, out)["seconds"], flush=True)
