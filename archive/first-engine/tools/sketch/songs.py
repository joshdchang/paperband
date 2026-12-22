"""First batch of hooks. Each one tries a different way of getting under the skin."""

from .engine import Sketch

G = {"G": "320033", "G/F#": "2x0033", "Em7": "022033", "Cadd9": "x32033", "D": "xx0232",
     "Dsus4": "xx0233", "D/F#": "200232", "G/B": "x20033", "Am7": "x02010", "F": "xx3211", "Eb": "xx1343"}
C = {"C": "x32010", "C/E": "032010", "Am": "x02210", "Fmaj7": "xx3210", "F": "xx3211", "Fm": "xx3111",
     "G/B": "x20003", "G": "320003", "Em": "022000", "E7": "020100"}
E = {"Em": "022000", "Emadd9": "024000", "Cmaj7": "x32000", "A": "x02220", "Am7": "x02010", "B7": "x21202"}

SKETCHES = [
    Sketch(
        "changed-the-door", "Changed the Door", 84, 4, 0, C,
        [("C", "pick", 0.42), ("Fmaj7", "pick", 0.42),
         ("Am", "pick", 0.5), ("Fmaj7", "pick", 0.5), ("C", "pick", 0.52), ("G/B", "pick2", 0.52),
         ("Am", "pick", 0.6), ("Fmaj7", "pick", 0.66), ("Fm", "hold", 0.6), ("C", "sparse", 0.42), ("C", "hold", 0.36)],
        ["@0 1:E3:You 1.5:G3:still 2:A3:have 3:G3:a 4:E3:key. 7:-",
         "@2 0.5:E3:I 1:G3:did- 1.5:A3:n't 2:C4:change 3:B3:the 4:A3:locks. 7:-",
         "@4 0.5:E3:I 1:G3:did- 1.5:A3:n't 2:D4:change 3:C4:the 4:E4:locks, 7.5:-",
         "@6 1:C4:I 1.5:Ab3:changed 3:G3:the 4:E3:door. 8:-"],
        "Slow and fingerpicked. One note sits still while the chords move under it, and the last line falls through a borrowed minor chord.",
    ),
    Sketch(
        "a-thing-that-size", "A Thing That Size", 104, 4, 0, G,
        [("G", "soft", 0.45), ("Cadd9", "soft", 0.45),
         ("G", "soft", 0.52), ("Em7", "soft", 0.52), ("Cadd9", "soft", 0.55), ("Dsus4", "strum", 0.58),
         ("Cadd9", "strum", 0.72), ("G/B", "strum", 0.7), ("Am7", "strum", 0.8), ("F", "strum", 0.84),
         ("Cadd9", "soft", 0.6), ("D", "hold", 0.55), ("D", "rest", 0.3)],
        ["@0 -0.5:D3:They 0:G3:drove 0.5:G3:a 1:B3:house 2:A3:down 2.5:G3:Main 3.5:E3:Street 6.5:-",
         "@2 -0.5:D3:with 0:G3:the 0.5:G3:cur- 1:B3:tains 2:A3:still 2.5:G3:in- 3.5:A3:side. 6.5:-",
         "@4 0.5:D4:Where 1.5:B3:do 2:A3:you 2.5:G3:set 3:A3:it 3.5:G3:down? 6:-",
         "@6 0.5:E4:Where 1.5:C4:do 2:B3:you 2.5:A3:set 3:B3:it 3.5:C4:down, 7:-",
         "@8 1:G3:a 1.5:B3:thing 2.5:A3:that 4:F#3:size? 7.5:-"],
        "Mid-tempo strum. The hook jumps an octave out of a talky verse, lands on a chord from outside the key, and ends on a question the guitar has to answer.",
    ),
    Sketch(
        "stay-till-the-static", "Stay Till the Static", 168, 6, 1, C,
        [("C", "pick6", 0.42), ("G", "sway6", 0.42),
         ("C", "pick6", 0.5), ("Em", "pick6", 0.5), ("F", "pick6", 0.52), ("F", "sway6", 0.5), ("Am", "pick6", 0.52),
         ("G", "strum6", 0.6), ("F", "strum6", 0.74), ("C/E", "strum6", 0.7), ("F", "strum6", 0.82), ("E7", "strum6", 0.84),
         ("Am", "pick6", 0.58), ("Fmaj7", "hold6", 0.5), ("Fmaj7", "sway6", 0.3)],
        ["@0 -1:G3:I 0:G3:held 2:E3:your 3:G3:sta- 5:E3:tion 6:G3:past 8:E3:the 9:A3:coun- 10:G3:ty 11:C4:line. 15:-",
         "@2 3:A3:Af- 4:G3:ter 6:A3:that 8:G3:it's 9:E3:most- 10:D3:ly 12:G3:wea- 14:E3:ther. 17:-",
         "@6 0:C4:Stay 1:A3:till 2:A3:the 3:D4:sta- 4:C4:tic, 10:-",
         "@8 0:C4:stay 1:A3:till 2:A3:the 3:E4:sta- 4:D4:tic. 10.5:-",
         "@10 -1:B3:I'll 0:C4:hum 2:B3:the 3:A3:part 5:G3:that's 6:A3:gone. 11:-"],
        "A slow sway in six. The second 'static' hangs on a tense chord before it lets go, and the song stops one chord short of home.",
    ),
    Sketch(
        "leave-it-running", "Leave It Running", 120, 4, 0, G,
        [("Em7", "chug", 0.5), ("Em7", "chug", 0.5),
         ("Em7", "chug", 0.55), ("Em7", "chug2", 0.55), ("Cadd9", "chug", 0.55), ("Cadd9", "chug2", 0.62),
         ("G", "drive", 0.8), ("D/F#", "strum", 0.78), ("Em7", "drive", 0.86), ("Cadd9", "strum", 0.82),
         ("G", "drive", 0.9), ("D/F#", "strum", 0.85), ("Cadd9", "strum", 0.7), ("Cadd9", "hold", 0.6), ("Cadd9", "rest", 0.3)],
        ["@0 0.5:E3:I'm 1:G3:in 1.5:G3:the 2:B3:drive- 3:A3:way 3.5:G3:with 4:G3:the 4.5:B3:en- 5.5:A3:gine 6.5:G3:on. 8:-",
         "@2 0.5:E3:Your 1:G3:sha- 1.5:G3:dow 2:B3:keeps 3:A3:cross- 3.5:G3:ing 4:G3:the 4.5:E3:blind. 7:-",
         "@4 0:D4:Leave 1:B3:it 1.5:D4:run- 2.5:A3:ning. 7:-",
         "@6 0:E4:Leave 1:B3:it 1.5:E4:run- 2.5:D4:ning. 7.5:-",
         "@8 0.5:D4:I'm 1:D4:not 1.5:E4:com- 2.5:D4:ing 3:B3:in, 5:A3:I'm 5.5:A3:not 6.5:B3:gone. 12:-"],
        "The driving one. A muted, idling verse opens into the hook, and every line ends on a note that leans on the chord instead of resting in it.",
    ),
    Sketch(
        "forty-one", "Forty-One", 72, 4, 0, E,
        [("Em", "sparse", 0.4), ("Em", "sparse", 0.4),
         ("Em", "sparse", 0.45), ("Emadd9", "sparse", 0.45), ("Cmaj7", "sparse", 0.46), ("Cmaj7", "open", 0.46),
         ("A", "hold", 0.62), ("Am7", "hold", 0.55), ("Cmaj7", "pick", 0.5), ("B7", "open", 0.5),
         ("Emadd9", "hold", 0.45), ("Emadd9", "rest", 0.3)],
        ["@0 0.5:E3:You 1:G3:said 1.5:G3:a 2:A3:num- 2.5:G3:ber 3:E3:in 3.5:E3:your 4:F#3:sleep. 7:-",
         "@2 0.5:E3:I 1:G3:wrote 1.5:G3:it 2:A3:on 3:G3:my 4:B3:hand. 7:-",
         "@4 1:E4:For- 1.5:C#4:ty-- 2.5:B3:one. 4:-",
         "@5 1:E4:For- 1.5:C4:ty-- 2.5:A3:one. 4:-",
         "@6 0.5:G3:I've 1:G3:been 1.5:B3:count- 2.5:A3:ing 3:G3:ev- 3.5:A3:ery- 4:F#3:thing 6.5:-",
         "@8 0:G3:since. 1.5:F#3 4:-"],
        "The quiet, strange one. Almost nothing plays. The same two words are sung twice, first over a major chord and then over its minor.",
    ),
    Sketch(
        "say-it-down-here", "Say It Down Here", 96, 4, 0, G,
        [("G", "pick", 0.42), ("G", "pick", 0.42),
         ("G", "pick", 0.5), ("G/F#", "pick", 0.5), ("Em7", "pick", 0.52), ("Cadd9", "pick2", 0.5),
         ("Cadd9", "soft", 0.66), ("G/B", "soft", 0.62), ("Am7", "strum", 0.76), ("D", "strum", 0.8),
         ("Eb", "strum", 0.9), ("F", "drive", 0.96), ("G", "hold", 0.9), ("G", "rest", 0.3)],
        ["@0 0.5:D3:They 1:G3:drain 1.5:G3:the 2:B3:pool 3:G3:the 3.5:B3:first 4.5:B3:week 5:A3:of 5.5:G3:Sep- 6:B3:tem- 7:A3:ber. 8:-",
         "@2 0.5:D3:We 1:G3:climb 1.5:G3:down 2:B3:in 3:G3:and 3.5:B3:stand 4.5:B3:where 5:A3:it 5.5:G3:was 6.5:E3:deep. 8.5:-",
         "@4 1:D4:Say 2.5:B3:it 3:A3:down 4:G3:here. 7:-",
         "@6 1:E4:Say 2.5:C4:it 3:B3:down 4:A3:here. 7:-",
         "@8 0.5:G3:It 1:Bb3:on- 1.5:G3:ly 2.5:Bb3:comes 4:C4:back 6:A3:to 8:B3:us. 12:-"],
        "The one that builds. A bass line walks down under the verse, and the last line climbs through two chords borrowed from the minor key before it comes out in the light.",
    ),
]

if __name__ == "__main__":
    import sys
    from pathlib import Path

    out = Path(__file__).resolve().parents[2] / "build/sketch"
    for sk in SKETCHES:
        if len(sys.argv) > 1 and sk.slug not in sys.argv[1:]:
            continue
        m = render(sk, out) if False else __import__("tools.sketch.engine", fromlist=["render"]).render(sk, out)
        print(sk.slug, m["seconds"], flush=True)
