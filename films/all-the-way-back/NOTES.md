# All the Way Back

**The idea.** Everything alive is one family, and there was never a first person. No mother ever had a child of another kind, and yet there is an unbroken line of mothers and daughters from a girl to her dog.

**The film.** One unbroken shot along a beach. A girl holds her mother's hand; her mother holds her mother's; we walk along the line. Nobody ever looks different from the one beside her. The sun goes down. They are smaller, and have fur. In the
middle of the night a tiny animal sits on the wet sand with a child on each side of her. We keep walking the same way; the line grows again into something else; it gets light; the last one is the girl's dog, with the girl's other hand on its head.

**Rules**
- Never a cut, and never a step you can catch. If somebody can say "that is where it changed", it is wrong.
- Back in time is into the night, towards us is into the morning.
- One body for all of them: the same bones in the same order, only their lengths change. That is not a trick to save work, it is the fact the film is about.
- They all look out to sea with the light behind them, so what is read is the shape and the burning edge. The edge is one line that goes over everybody and is never broken.
- No words, no numbers, no names of animals.

## What Josh has said
- 24 Dec 2026: "rather than starting from the style, let's start from a concept. not something "concepty" but something that subtly, beautifully explains an important idea through animation". The idea was sent to him before anything was built.

## Has it been done
One search, 24 Dec 2026. The line of mothers holding hands on a beach is Richard Dawkins's, from the essay "Gaps in the Mind" (1993), where it runs from a person back to the ancestor shared with chimpanzees. Not found: a film of it. The night, going on to the ancestor
shared with dogs, and coming back up to the girl's own dog are ours. Credit him wherever the film is shown.

## What is true in it, and what is not
- True: the line exists. Go from a girl to her mother, to her mother, and on; and the same from a dog; and the two lines meet in one animal. Counted from genes that is about 90 to 105 million years ago (94, between 88 and 101, in a 2003 study in PNAS; 107 to 90 in a 2012 one).
- True: the same bones in the same order all the way. `body.py` has one skeleton and changes only its lengths, at 19 places along the line; everybody else is in between.
- Guessed: what the animal in the middle looked like. Small, furred and out at night is the usual picture; one search found no study that settles it for this very ancestor.
- Bent: 148 of them stand for tens of millions, so each step here is many thousands of mothers. Nobody in the line was ever alive with more than a few of the others. Clothes last further back than they did, and thin out into hair, because a bare stretch would
  have been a step you could catch.
- The girl is a child and her mother is not, and the one in the middle has two small daughters. Those are the only big steps in the line, and they are ordinary ones.

## How it is made
- `body.py`: the lengths, and a body out of soft lumps (the sculpting tool is Good Dog's `sculpt.py`). `python show.py` lays the marks side by side, plain.
- `fur.py`: 42,000 to 78,000 strokes for each of them, laid the way the hair grows, or the cloth hangs. `row` spaces them so that the change from one to the next is always about as big, wherever it happens. `python fur.py 148` makes everybody.
- `draw.py`: no renderer, only strokes, the far ones first, with the light behind them; a hair burns if the sun could reach it from the other side. Ears and skirts let it through. `python draw.py .5` draws the middle.
- `sea.py`: the sky in chalk, the sea in short level strokes that each keep their place on the water (`python pace.py 1000` measures that they pass as fast as they should, however small we have become), wet sand that mirrors, and the film. The shells are always two to four centimetres, so they grow as we get smaller.
- `film.py`: where we walk and how fast. We stand three heights away from whoever is in front of us, whatever a height is just then. It opens so near that only the girl has a head, and ends on the same picture with the dog in it.
- `sound.py`: only the beach. The sea comes in when the drawn water does. The dog's tail on wet sand is there, faintly, in the first seconds. No music.
- `./whole.sh` draws everything (it can be stopped and run again), `check.py` looks for missing pictures and jumps, `finish.py` puts it together.

## Where the sounds come from
Sea: Freesound 578524, SamsterBirdies (songs/never-came-down). Wind: `steadywind` (songs/everybody-waves-at-trains). Crickets, a night insect and swallows: `banks/field` 1020, 0425 and 1015. All CC0, each listed in the SOURCES file or README of its folder. The tail is made in `sound.py`.

## Versions
- 24 Dec 2026, the first whole one, 120 s, 1920 x 1080, 24 pictures a second. Checked: every picture is there, the largest change from one to the next is 1.07 times that of its neighbours, the finished file has 2,880 pictures and its sound, and pictures read back out of it match the drawings.
  Looked at as stills from end to end. Nobody has watched it play or heard it. Mended on the way: the sea and sand passed too slowly while everybody was small; the dogs' ears stood out sideways like a bow between pricked and hanging, and now fold forward from the tip.
