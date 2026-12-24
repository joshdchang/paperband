# Carry-On

A love story seen only through an airport X-ray machine. Two strangers' suitcases go through back to back, and for a second they overlap. Nobody is ever seen: only what they packed.

**The story, 96 seconds.** Other people's luggage goes by in plain silver: a cello, a case full of rubber ducks. His case comes with a sleeve caught in the lid, hers is pushed up behind it, and the sleeve finds her waist. That pink is the first colour there has been, and it spreads until everything has its own. Everything else they packed drifts off and their clothes get up and dance. Then the years, on the same belt: the sea, the move, a baby, a child of seven, the child's own case leaving by another belt. One small shoe never unpacked. Then her side is empty, his clock stops, the sleeve lets go and the colour goes back in to her hanger. The last time, he has packed her dress. The sleeve goes round it, the clock starts, and the two of them stand up out of the case and are carried off dancing, away down the belt, until they are a speck.

**The rule of it:** his things are orange and hers are amber, metal is blue, glass and plastic are green. Pink is only there where something of his and something of hers are in the same place. Years later the small shoes in the case are that pink all through.

## What Josh has said
- 23 Dec 2026, asked "What are some ideas for things we could animate using blender and some creative layering?", then chose this one of five by pasting it back: "Two strangers' suitcases slide through the scanner back to back. For a second they overlap, and his shirt
  sleeve lies around her dress. Years pass on the same belt: two cases become one, then tiny shoes appear, then a case packed on only one side. It would be glowing orange, blue and green on black, with new colours wherever things overlap. No people ever appear, so nothing can look fake. // try this"
- The same day: "you can render on mac since it has gpu"
- While the first look at the two cases was being made (flat shirt, clean glow): "please add detail and texture to these scans"
- Of the shirt, minutes later: "the arms of the shirt are not attached to the body" (they were three pieces lying on each other; now it is one garment, sewn at the armholes before it is dropped)
- While the first moving version was rendering: "there needs to be more stuff in the suitecase so it looks more real. also some of the obkects look way too simplified"
- Of the finished 33 seconds, the same evening: "this one is nice" and "I do think it should be more ambitious." (A harsher remark a few minutes before was meant for another film; he said so.)
- Of the two films before it: "this is under-stylized" (Through the Wall, first pictures), "I really liked starting from a 3d blender render", "I frankly don't love this" (The Other End).

## Has it been done
Two quick searches, 23 Dec 2026: X-ray luggage has (Lucy Davidson's *Baggage*, about three suitcases who are friends; a Club Med ad with a real scanner). Not found: this story.

## How it is made
- Every object is a real solid in Blender (`things.py`, `more.py`), and the picture is how much of each material a ray goes through on its way down (`xray.py`): a 20 cm ball reads 20 cm. Nothing is painted to look like an X-ray.
- The clothes are cut from patterns, sewn, and dropped (`cloth.py`); seams, lace and knit are maps of thickness (`maps.py`).
- `pack.py` says what is in each case and where. When the child comes, her hat is gone and the bear has its place, on two bricks between them. When she has left, there is her hanger and one hairpin, and the clock stops.
- `develop.py` turns it into the picture: one detector per row, grain, sharpening, glow. Where a lot is piled up the pile is held down and the differences in it are not, so what is in it can be read.
- `story.py` is the whole film: what is on the belt when, where the colour has got to (`only` in `develop.py`), the dance and where we look at it from, the end. `years.py` is everybody else's luggage and what the two of them pack as they get older.
- `sound.py` is the room only: belts, knocks, cloth, ducks, a cello's open strings answering a knock, the clock. While they dance, a step is heard whenever one of the recorded dancers put a foot down. Narrow and dull while the picture is silver, open when it is in colour. No music, nothing recorded.
- `./render.sh "FROM TO" ...` draws it here, `./mac.sh` does any of it on a Mac (`send`, then `patiently "story.py 440 1104"`, then `bring FILE`; about 5 s a frame on its GPU, the same picture. One at a time: two were too much for its memory), `finish.py` puts it together.

- The dance: `worn.py` cuts a shirt, trousers and a dress to two moving bodies and lets them hang and swing; `ghost.py` draws them as the machine sees them, with nobody inside; `peek.py` is a quick flat look. The recording is slowed to about half, and the part where he goes down on one knee under her skirt is left out.

## Not made here
The dance is a real couple's, recorded at Carnegie Mellon (mocap.cs.cmu.edu, subjects 60 and 61, free for any use; the database was made with funding from NSF EIA-0196217). Only their movement is used.
The shapes of the camera, cassette player, watch, glasses and some others in `fetch.py` are Poly Haven's (CC0, free for any use), geometry only; what is inside them was added here.

## Versions
- 1, 23 Dec 2026: 33 s, 1080p, room sound. On the page under the new one, and in `~/Downloads/Carry-On/First version/`. Looked at as stills and tested for jumps; nobody had watched it play or heard it when it was given to him.
- 2, 23 Dec 2026, after "I do think it should be more ambitious": 96 s, 1080p, room sound. New: the film begins without colour and gets it from their first touch; everything floats out of the cases and their clothes dance; six more moments of the years, the child's own case among them; the clock and the colour stop when she is gone; the ending. https://kraken.tail922cf9.ts.net/soundings/carry-on.html and `~/Downloads/Carry-On/`. Checked as stills from every part, for missing pictures and for jumps between one picture and the next, and the sound by measuring it. Nobody had watched it play or heard it when it was given to him.
