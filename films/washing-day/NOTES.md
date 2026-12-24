# Washing Day

The wind takes a whole town's washing, and the washing gets up and walks. A giant fourteen metres tall, made of everybody's clothes, strides through a plain white town by the sea.

**Rules**
- He is all the colour in it. The town is white with a little blue; every line on every roof is empty, and the pegs are still on them.
- One figure, one thing happening, quiet round him.
- Crimson at his feet, up through orange and yellow to a cream head, as if he had been dipped. Without that he is confetti.
- No face.

## What Josh has said
- 23 Dec 2026, on The Night Train: "I don't really like this at all it's pretty scattered and hard to watch. I think we need to be more ambitious with what we animate and try a cmpletely different style". This is the answer. First picture and five moving
  seconds before anything else is built.
- 24 Dec 2026, after the five seconds were sent: "rather than starting from the style, let's start from a concept. something that maximally, beautifully explains an important idea through animation. give me some candidates before starting". Nothing
  about the giant himself. Stopped here; it began from a look, and he wants to begin from an idea.

## Has it been done
One quick search, 23 Dec 2026. Near: *Géante*, a giantess who sets out houses each day; *Storvask*, a world of laundry with children's clothes for characters. Not found: a giant made of washing.

## How it is made
- `sew.py`: fifteen kinds of garment, each cut flat from a pattern in metres and sewn front to back, with neck, cuffs and hem left open. The pegs go where pegs go.
- `giant.py`: a recorded walk (CMU motion library, `08_11`, "slow walk, stride", free for any use) slowed two and a half times. About 640 pieces, 330,000 points of cloth, are pegged to him like feathers, and three whole washing lines trail from
  his shoulders. Every piece feels gravity, gusts, the air he moves through and his body. About a second a frame.
- `town.py`: the town and the light in Blender. The sun is low over the sea behind him, so it comes through the cloth. `finish.py` is the film stock.
- `mac.sh`: draws on a Mac's graphics chip, in one folder there that can be thrown away. Five to twelve seconds a frame at 1280 wide. `join.py` finishes the frames and puts the sound on.

## What was learned
- Blender's own smoothing on the cloth took minutes a frame. The cloth is fine enough without it.
- Shutters in five colours turned the town into a toy and fought with him. White made him.
- Soft white roofs with white floors are snow. Floors the colour of clay fixed it.
- The graphics chip ran out of memory at the twentieth frame, because Blender was told to keep things between frames and his cloth is new in every one. `mac.sh more` draws what is missing, eight frames at a time in a fresh process, and waits
  when the computer is busy. Frames drawn on a chip and on a processor match, so both can work on one shot.
- Small paving stones make him big. So does a square to put his feet in.

- Work out where the top of his head goes for the whole shot before drawing it. He walks towards us, and in the first framing he grew into the edge of the picture at the end.

## Where it stands
23 Dec 2026: five seconds, one shot, with sound, given to him to judge. Measured, not watched: a third of the shimmer of The Night Train (new fine detail each frame 0.0069 against 0.0250; Stay Till the Static's video is 0.0217), cloth that
almost never reverses from one frame to the next (0.5% of points). Nothing more gets built until he has said something.
If he likes it, the film: the last sock left on a line breaks its pegs and runs after him; the wind drops and it rains clothes; one small person, for size.

## Where the sounds come from
Wind: `steadywind` (songs/everybody-waves-at-trains). Sea: Freesound 578524, SamsterBirdies (songs/never-came-down). Cloth: `rustle`, R21-42 Heavy Fabric Rustling (songs/a-town-knocks-back), and `wings2` (songs/look-no-hands). Swallows: `banks/field` 1015. All CC0,
each listed in the SOURCES file of its folder. His footsteps are made in `sound.py`. No music.
