# Stay Till the Static: the films

**The idea:** static erases a pencil drawing, and what you hum back comes back in crayon, not quite right.

Five films share this folder. `soundings -s stay-till-the-static film ...` works on the newest one; `film -f cut`, `-f first`, `-f wordless` and `-f fall` on the others.

| File | Film | Timed to |
| --- | --- | --- |
| `film.py` | The Cut 2: every drawn place is built in 3D, lit, and drawn in chalk from that light. Delivered 22 Dec 2026 as `Stay-Till-the-Static-The-Cut-2.mp4`. He hasn't said what he thinks of it yet | the recut song (`song.json`, `env.npz`; its sound is in `songs/stay-till-the-static-recut/build/print/`) |
| `cut.py` | The Cut, 128 hard cuts, before the lit places. Delivered 22 Dec 2026 as `Stay-Till-the-Static-The-Cut.mp4` | the recut song |
| `first.py` | Film 1: pencil, static and crayon | the first song (`first/`) |
| `wordless.py` | Film 1 without any lettering | the first song |
| `fall.py` | The Fall: one unbroken move. He liked the cuts better | the first song |

`scenes.py` holds the pictures of film 1, `worlds.py` those of The Fall, which both Cuts still use. `bar` in both `song.json` files is written
2.14286, as the films were drawn; don't run `film listen` here, or every picture moves by a hair.

The delivered films are in `~/Downloads/Stay-Till-the-Static/Video/`. What he said about each is in the `make-music-video` skill, verdicts.md.

## Lit places

`sets/places.py` builds the thirty or so places of The Cut 2 on the kit in `soundings/video/lit.py`. `film sets` draws the missing frames into
`sets/out/` (584 MB, not in git; about 20 minutes for all of them), `film sets bus:12` one still to look at. They need Blender: `film setup sets`.

**What he asked for in The Cut 2:** "how can we make some of the other designed shots way better produced...", and "the school theme is kinda weird like
the circles and the lights and such it kinda lingers on that for a while idk". So: no school buildings and no circle. What is left is an empty swing
(0:22), a buried bus (0:26), a corridor with one locker open (0:34), and both swings going together near the end (2:52).

**Keep:** the cuts on the beat, crayon on black, traced people only, the couple under the sun at 2:56, no text, the recut song. The two of them are never
in one picture before bar 45.

## Clips

Movement was traced from Mixkit clips marked "Mixkit Stock Video Free License" (label `videoFree`, read on each page 22 Dec 2026):
134 239 2729 3317 3323 4511 4521 4624 4636 4661 4756 4829 4855 4893 924 939 41338 42508 42975 43374.
Read the licence yourself before a release: https://mixkit.co/license/

`plates/` holds the tracings, 3.9 GB, not in git: `NAME_g.npy` is the picture in grey, `NAME_a.npy` who is in front. Three are closer crops and have
their own names. To make them again, fetch a clip and run `soundings -s stay-till-the-static film clip NAME FILE`, with:

- `--person` for 134 924 939 2390 4521 4624 4636 4661 4829 4855 4893 42508 42975 45110
- `--crop 0 0 .68` for 45110 (from 4511), `--crop .10 0 .86` for 2390 (from 239), `--crop .18 .10 .50` for 47560 (from 4756)
