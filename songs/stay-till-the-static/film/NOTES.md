# Stay Till the Static: the films

**The idea:** static erases a pencil drawing, and what you hum back comes back in crayon, not quite right.

Five films share this folder. `paperband -s stay-till-the-static film ...` works on the newest one; `film -f cut`, `-f first`, `-f wordless` and `-f fall` on the others.

| File | Film | Timed to |
| --- | --- | --- |
| `film.py` | The Cut 5: The Cut 4 with a longer tunnel and a shorter square of gold. Delivered 22 Dec 2026 as `Stay-Till-the-Static-The-Cut-5.mp4`. He hasn't said what he thinks of it yet | the recut song (`song.json`, `env.npz`; its sound is in `songs/stay-till-the-static-recut/build/print/`) |
| `cut.py` | The Cut, 128 hard cuts, before the lit places. Delivered 22 Dec 2026 as `Stay-Till-the-Static-The-Cut.mp4` | the recut song |
| `first.py` | Film 1: pencil, static and crayon | the first song (`first/`) |
| `wordless.py` | Film 1 without any lettering | the first song |
| `fall.py` | The Fall: one unbroken move. He liked the cuts better | the first song |

`scenes.py` holds the pictures of film 1, `worlds.py` those of The Fall, which the Cuts still use. `bar` in both `song.json` files is written
2.14286, as the films were drawn; don't run `film listen` here, or every picture moves by a hair.

The delivered films are in `~/Downloads/Stay-Till-the-Static/Video/`. What he said about each is in the `make-music-video` skill, verdicts.md.

The Cut 2 (`Stay-Till-the-Static-The-Cut-2.mp4`, delivered the same day) was `film.py` before this one. Its code is in git at 5738bb9; its code and
places are also in `versions/v1/`, on the machine it was drawn on.

## What he said about The Cut 2, and what The Cut 3 does

| He said | The Cut 3 |
| --- | --- |
| "some of the animations, like the last shot, are a little jerky", then "you might be compensating for a poor scene layout" | 12 drawings a second everywhere, counted from each cut. In the driving shots the camera stands still and the car crosses |
| The crayon should be better, and not static | `paperband/video/wax.py`: wax pressed on to the paper's high points, laid anew six times a second |
| The zoom on the light on the ground | He walks through it (2:17, the place `goldstep`) |
| The headlight scenes | The car is solid, with glass, grille and bumper, drawn from its own parts |
| "I want the outro to be more inspired and really elegant" (the video, not the song) | From 3:04: the two of them under the sun, then the place `sundown`, where they drive into it, it sets, and it snows until there is only snow |

## What he said about The Cut 3, and what The Cut 4 does

"the guy just appearing out of nowhere here is weird" (1:13, beside the open car door). A try at him climbing out, made by bending the traced walk, was stopped:
"We try to fake him, like getting out of the car. Just think of something stylistically different to do in the scene." So: no man and no 3D place. Straight down
on the red edge of the car, the door swings, its light opens on black snow like a fan, and his shadow, the traced walk, gets up in it. It cuts to his dad, a black
shape in a gold window. The Cut 3 is in `versions/v2/`, on the machine it was drawn on.

## What he said about The Cut 4, and what The Cut 5 does

Of the parked car with the square of light (2:16): "it lingers on this too long. and I wished it linger in the tunnel on the budge a bit longer" (the bridge).
The tunnel (1:54) runs two bars in one shot instead of one bar and a half-bar return. The parked car went from 6.2 seconds to 2.3, on "leaves a square of
gold" only; "now the radio's off" is the dial going out (`radio_off`), "and the light overhead" is her in the dark until it comes on (`overhead`). The Cut 4 is in
`versions/v3/`, on the machine it was drawn on.

**What he asked for in The Cut 2:** "how can we make some of the other designed shots way better produced...", and "the school theme is kinda weird like
the circles and the lights and such it kinda lingers on that for a while idk". So: no school buildings and no circle. What is left is an empty swing
(0:22), a buried bus (0:26), a corridor with one locker open (0:34), and both swings going together near the end (2:52).

**Keep:** the cuts on the beat, crayon on black, traced people only, the couple under the sun at 2:56, no text, the recut song. The two of them are never
in one picture before bar 45.

## To make it again

From this folder's song, with the clips traced (below) and `film setup sets` done once:

```bash
paperband -s stay-till-the-static film sets 6        # the lit places, about 20 minutes
paperband -s stay-till-the-static film finish 8 The-Cut-3
```

`sets/places.py` builds the 31 places on the kit in `paperband/video/lit.py`, and `lit()` in `film.py` turns them into chalk and wax. They are drawn into
`sets/out/` (725 MB, not in git), numbered as the film's 24 frames a second and drawn for the even ones. A place with a car is drawn twice: `air` is its
light, `air_id` says which parts are the car. `film sets bus:24` draws one still, one second in, to look at. Blender needs a few window libraries that a
server lacks; they are in `models/blender/x11`, taken from Ubuntu's packages libegl1 libgl1 libglvnd0 libglx0 libice6 libsm6 libx11-6 libxext6 libxfixes3
libxi6 libxkbcommon0 libxrender1 libxxf86vm1.

`out/frames/` holds the finished frames, 4.1 GB. `render` draws only what is missing, so after a change use `film redo FROM TO` first.

## Clips

Movement was traced from Mixkit clips marked "Mixkit Stock Video Free License" (label `videoFree`, read on each page 22 Dec 2026):
134 239 2729 3317 3323 4511 4521 4624 4636 4661 4756 4829 4855 4893 924 939 41338 42508 42975 43374.
Read the licence yourself before a release: https://mixkit.co/license/

`ref/hd/` holds these twenty clips, `ref/lic/` the saved clip pages (one with no label in it says nothing: treat it as not allowed), `ref/index.txt` what the searches found (none in git).
Many of the others are marked `videoRestricted`: don't use them, not even traced.

`plates/` holds the tracings, 4.7 GB, not in git: `NAME_g.npy` is the picture in grey, `NAME_a.npy` who is in front. Three are closer crops and have
their own names. To make them again, fetch a clip and run `paperband -s stay-till-the-static film clip NAME FILE`, with:

- `--person` for 134 924 939 2390 4521 4624 4636 4661 4829 4855 4893 42508 42975 45110
- `--crop 0 0 .68` for 45110 (from 4511), `--crop .10 0 .86` for 2390 (from 239), `--crop .18 .10 .50` for 47560 (from 4756)

Traced and in no film: 18308 30015 40044 40045 49698. Their saved pages say `videoFree`; read them again before using one.
