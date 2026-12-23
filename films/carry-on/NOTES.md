# Carry-On

A love story seen only through an airport X-ray machine. Two strangers' suitcases go through back to back, and for a second they overlap. Nobody is ever seen: only what they packed.

**The rule of it:** his things are orange and hers are amber, metal is blue, glass and plastic are green. Pink is only there where something of his and something of hers are in the same place. Years later the small shoes in the case are that pink all through.

## What Josh has said
- 23 Dec 2026, asked "What are some ideas for things we could animate using blender and some creative layering?", then chose this one of five by pasting it back: "Two strangers' suitcases slide through the scanner back to back. For a second they overlap, and his shirt
  sleeve lies around her dress. Years pass on the same belt: two cases become one, then tiny shoes appear, then a case packed on only one side. It would be glowing orange, blue and green on black, with new colours wherever things overlap. No people ever appear, so nothing can look fake. // try this"
- The same day: "you can render on mac since it has gpu"
- While the first look at the two cases was being made (flat shirt, clean glow): "please add detail and texture to these scans"
- Of the shirt, minutes later: "the arms of the shirt are not attached to the body" (they were three pieces lying on each other; now it is one garment, sewn at the armholes before it is dropped)
- While the first moving version was rendering: "there needs to be more stuff in the suitecase so it looks more real. also some of the obkects look way too simplified"
- Of the two films before it: "this is under-stylized" (Through the Wall, first pictures), "I really liked starting from a 3d blender render", "I frankly don't love this" (The Other End).

## Has it been done
Two quick searches, 23 Dec 2026: X-ray luggage has (Lucy Davidson's *Baggage*, about three suitcases who are friends; a Club Med ad with a real scanner). Not found: this story.

## How it is made
- Every object is a real solid in Blender (`things.py`, `more.py`), and the picture is how much of each material a ray goes through on its way down (`xray.py`): a 20 cm ball reads 20 cm. Nothing is painted to look like an X-ray.
- The clothes are cut from patterns, sewn, and dropped (`cloth.py`); seams, lace and knit are maps of thickness (`maps.py`).
- `pack.py` says what is in each case and where. When the child comes, her hat is gone and the bear has its place, on two bricks between them. When she has left, there is her hanger and one hairpin, and the clock stops at frame 640.
- `develop.py` turns it into the picture: one detector per row, grain, sharpening, glow. Where a lot is piled up the pile is held down and the differences in it are not, so what is in it can be read.
- `sound.py` is the room only: belt, knocks, cloth, the clock. No music, nothing recorded.
- `./render.sh` draws it all here, `./mac.sh "FROM TO" ...` draws some of it on his Mac's GPU (3.5 s a frame, the same picture), `finish.py` puts it together.

## Not made here
The shapes of the camera, cassette player, watch, glasses and some others in `fetch.py` are Poly Haven's (CC0, free for any use), geometry only; what is inside them was added here.

## Versions
- 1, 23 Dec 2026: 33 s, 1080p, room sound. https://kraken.tail922cf9.ts.net/soundings/carry-on.html and `~/Downloads/Carry-On/`. Looked at as stills and tested for jumps; nobody had watched it play or heard it when it was given to him.
