# Good Dog

The garden is sliced open like a cake, and a dog digs straight down after his ball. Every layer is a different time. Each is furious about the paws coming through the ceiling, and he leaves with something from every one. At the very middle of the Earth he meets a dog digging the other way.

## What Josh has said
- 23 Dec 2026, asked for something to animate in Blender with creative layering: "I want something that feels completely different from what's being built in the other threads" (they were Through the Wall, The Night Train and Carry-On: dark, wistful, about people).
- The same day, choosing this one of five by pasting it back: "I like this. at every layer the animation finish should be completely different"
- The same day, watching the first layers being made (plasticine, rug, china, mosaic): "this is so cool!! please add detail and texture to each layer"
- The same day, on the first full-size picture, with a close-up of where the china part of him met the mosaic: "the seems are weird"
- The same day, of the garden: "make the paper texture way more compelling", then "also the fabric and the clay", "and the cardboard"
- The same day, after the finished picture: "is the film being made?" It was not: it was waiting for him to say something about the picture. Waiting was wrong; it was started that minute.

## Has it been done
One quick search, 23 Dec 2026: *Dig: A Journey Into Earth* (Hubley, 1972), a boy and his dog led underground by a talking rock, a geology lesson. Not found: this.

## The idea in one picture
He is a dachshund, long enough to be in every time at once. His back end is still in the garden while his nose is with the dinosaurs, and **each length of him is made the way that layer is made**.

| layer | how it is made | how it moves (for the film) |
| --- | --- | --- |
| the garden, today | painted, creased and torn paper, a coat of curled paper fringe, split pins; the soil is torn packing card | cut-out: pieces slid and turned on their pins |
| a party, 1974 | one carved rug: loops, long shag, plaits, with toy eyes sewn on | the pile leans and ripples; nothing has an outline |
| tea, 1881 | blue and white china, gold rims | the figures are stiff and clink; what is painted on them moves |
| a Roman house | mosaic | tiles turn over, a few at a time |
| a cave | ochre and charcoal on rock, by firelight | painted again on top of the last drawing, which stays as a ghost |
| dinosaurs | plasticine, two colours never quite mixed, thumbs all over it | stop motion, on twos |
| the very middle | rough pencil on animation paper: nobody has finished it yet | a pencil test |

**Rules:** what he carries off keeps its own finish wherever he goes. His ball is the only thing of its yellow. No lettering. Daylight and jokes: never wistful.

The twin at the bottom is him turned upside down, like a playing card. An upside-down kangaroo and an unfinished koala are there because that is the way to Australia.

## Where he changes from one thing to the next
He is one body, the same width all the way, and no join is a straight cut. The paper is sewn to the wool. The wool hangs over the china like a cuff. The china snaps along a gold-mended line and its chips go in among the first stones. The stones thin out over the cave painting. The painting swells up into clay, thumbed down at the edge.

## Where everything comes from
All of it is built in code in this folder and rendered in Blender: no pictures, scans, models or clips from anywhere else. `./blend.sh slice.py OUT.png WIDTH SAMPLES [layer ...] [x0,x1,z0,z1]` draws the whole slice or one layer. `FINE=.0135` for the real thing. `MAC=1` builds here and draws on a Mac's graphics chip (`mac.py`), which takes a minute instead of eleven and leaves nothing behind there. `maps.py` draws the brush paint, creases, card and fingerprints once and keeps them in `out/maps`.

## What the first picture taught (23 Dec 2026)
- **Light each layer by itself.** Lamps that spilled through the floors washed six materials into one. With each layer's lamps lighting only that layer, every finish stayed itself.
- **A material needs people big enough for it.** Yarn, mosaic and clay cannot hold a small face: half-length figures, huge eyes, and quieter walls behind them.
- **Texture is what the thing is made of, never a pattern laid on it:** separate stones, separate yarns, pressed-in pellets, thumbprints, crazing and gold mends, corrugated edges, blue construction lines under the pencil.
- **Look at every face close and at the whole from far away.** Each found faults the other hid (an afro over a forehead; sky that read as beige hills).
- **A join is a place to look, not a place to hide.** The first version cut each length of him square and butted them together, and he saw it at once.
- **A material is the marks of how it was handled.** Wood-grain noise on flat shapes read as clip art. Brush strokes, cracked creases, torn fibres, curl and thickness read as paper. The same for clay: rings stamped in it looked rubber-stamped; smudged half prints, dents and unmixed streaks look handled.

## The film (23 Dec 2026)
Eighty-three seconds, 24 frames a second, a drawing every second frame, a beat every 12 frames. No words, no music (a record is on at the party when he comes in, and it does not stay on).

**How it goes.** His ball always comes through first, in its own yellow. Everybody looks up. Then he comes through the ceiling made of whatever this place is made of, is pleased to see them, leaves with something, and goes on down. Garden, party (her scarf), tea (a cup, on his foot), Romans (the wreath), cave (a pat, and a handprint), dinosaurs (the ball back, off the T-rex). In the very middle the ball swings to a stop, and he meets the dog who has been digging from the other side: they copy each other until one sneezes. A whistle from a long way up, and all the way back past everybody. He comes out in the lawn wearing all of it. A hand pats him, everybody he annoyed comes up through the grass on the beat in their own finish, the hand throws the ball, it bounces off every head and down the hole. They all look at him. He looks at us.

**What moves how.** One puppet (`puppet.py`) does the acting everywhere, so he is the same dog; each act (`act_*.py`, `cave.py`, `middle.py`) makes him out of its own stuff:
- paper: cut pieces, new fringe every drawing;
- the rug: nothing moves but the pile, which changes colour and lies over;
- china: stiff beads threaded on his neck, no bending, two painted eyes to swap between;
- mosaic: every stone stays where it was laid and turns over to show another colour, a few at a time, so he arrives as a ripple;
- cave: painted over the last drawing, which stays as a ghost; on fours;
- plasticine: every piece moulded once and moved, with the thumbprints going with it;
- pencil: construction lines left in, a new line every drawing.
What he carries is drawn for real over all of them.

**Putting it together.** `stage.py` draws an act, a drawing at a time, with nothing behind it. `film.py` stacks the layers in their real places under one far-off camera and cuts between them; each act starts with the camera dropping into it. `sprites.py` cuts the crowd out of their own walls for the end. `sound.py` puts recorded sounds on the frames (`kit.py` cuts them; where they come from is in `found/SOURCES.json`, all CC0, from the USC Optical Sound Effects Library, and Paper Band's own banks). `finish.sh` makes the files. `macq.sh` hands the drawings to a Mac's graphics chip one job at a time.

**What making it taught**
- **One puppet, seven skins.** The acting was written once and trusted; only the making changed. That is what lets the finishes be so far apart without losing him.
- **Things arrive before he does.** The ball first, every time, so the joke is always half known and the difference is in how this lot take it.
- **What went through a floor has to be gone from the floor above.** The first joined-up version had him in two scarves and two teacups.
- **A ball that goes up through a ceiling has left the film.** Keep its bounces inside the room.
- **Listen to what a recording says before using it.** One "snort" was an engineer saying "that's enough for a loop, Woody".
- **Two jobs on one graphics chip run out of memory** and lose the end of the longer one.
- **Look at the joined-up film, not the drawings.** Every drawing was right and the film still had a second ball lying in the cave, eyes with no head under the rug, a mirrored soldier at the edge of a wider shot, and a black strip over the sky. `check.py` finds two of them: the camera's view against the edge of what was drawn, for every frame, and any drawing unlike its neighbours. The rest took a sheet of each act in order.
- **A cut-out needs the outline of the thing, not its colours.** Taking "yellow and white" for the ball took the white tiles round it too.
