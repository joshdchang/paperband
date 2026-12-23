# The Other End

**What he asked** (23 Dec 2026, of the test in `films/the-other-side`): "Okay make the full cut. Make sure the thread is super realistic." and "and nicely stylized".

**The idea:** everybody is holding one end of something. A kite string, a fishing line, a dog's lead, a phone cord. On the front they are strangers, each on their own piece of cloth, and when one of them is pulled somebody else pulls. Turn the
quilt over and it is one red thread. One man has nothing in his hands. A cat has the loose end.

**Rules it keeps**
- Red is the thread and nothing else in the film is red.
- Every scene is a patch, each on its own linen. They are all in one quilt, and the back of it is worked out from the front, never drawn.
- Nothing is explained and there is no lettering. It is funny once.
- The last thing we see is the thread coming off the cloth towards us: we have the other end.

**Sound:** *While It Catches*, version 3, the one he likes, with instruments and no voice: one figure that begins alone, never stops and is handed down a row. 126 a minute, 92 bars.

## What happens

| in the song | on the cloth |
| --- | --- |
| Opening | Close on dark blue linen. A red thread comes in off the table, from us. It makes a loop and is pulled tight on each note, and the row of stitches runs out to a fishing line. |
| First verse | Who has it: a rod over the sea, a dog at full run with it in its teeth, a girl whose swing hangs from it, a child with a kite, a woman on the phone, a woman lying back by a lamp with it round her ankle, a violinist whose string it is. Everywhere it goes tight. |
| First chorus | One pull, and it goes through every one of them. |
| Second verse | The man in the middle. He asks, he puts his hand on his heart, he holds it out. Nothing is in it. The end of the thread hangs down by the cat. |
| Second chorus | The cat takes it and pulls. They come undone, one after the other, from the hand outwards, and what is left of each is the holes they were sewn through. The cat pulls until it has undone itself. |
| The quiet part | Him and the holes. The quilt is turned over. It was one thread all the way round. The end of it comes over the seam into his hand. |
| Last chorus | He pulls, and they are all sewn back, and then they all pull and his arm goes. |
| End | The patches go dark one at a time. The thread leaves the cloth towards us and goes tight. |

## How it is made
- Every stitch is a thread of two plies, every ply a bundle of fibres, and the light is worked out on each fibre (`silk.py`). The linen is woven the same way, each patch from two colours. Nothing is a texture or a filter.
- The people are traced from film and sewn (`people.py`). A stitch belongs to the body under it: it goes where that goes, and is only taken out when it no longer fits. Twelve drawings a second, each shown twice.
- They have only a few reels of each colour, so a face is five threads and never a blend.
- The back is worked out from the front (`turn.py`).
- `./run.sh cast.py NAME` sews somebody, `./stills.sh "SHOT k"` looks, `P=8 ./render.sh` draws everything, `./run.sh film.py join` puts it with the song.

## Who they are
Free clips from Mixkit, each page read as free for commercial use on 23 Dec 2026, traced and never shown: 2048 (rod), 1531 (dog), 8715 (swing), 40343 (kite), 239 (phone), 25586 (by the lamp), 657 (violin), 13784 (cat), 4634 (the man). Clothes, rooms, skies and colours are ours.

## Learned
- His first look was at stills (the early quilt, then his hand and the man's face) and an eight-second piece with the cat. What he says about them goes here.
- A small face needs finer thread, not more of it. Shirt, tie and jacket have to be told apart or the tie is a stain.
- Whoever is being unpicked stops moving. The holes are only true if they are where the stitches were.
- The red thread works best when it already belongs to the thing: a swing's rope, a kite's string, a violin's string.
- Whatever is true of the quilt is true in every shot of it: when it is turned over, the marks of the ones who are gone and his own back have to be there in the next shots of the back too.
- Look at the finished drawings in order (`contact.py`), and compare each with the ones either side: a pose that jumps when the unpicking starts does not show in any single still.

## Versions
- First full cut, 23 Dec 2026: 2:59, 99 shots, 2,138 drawings, to "While It Catches". He asked: "Okay make the full cut. Make sure the thread is super realistic." and "and nicely stylized". Checked in stills and by measurement only: nobody has watched it play yet.
- Josh on the first full cut, 23 Dec 2026, after asking how it was made ("how did you do this? custom renderer or in blender?"): "I frankly don't love this. What's another concept?" He did not say why. My guess, not his words: a technique came first and people from stock clips were put into it, so nobody in it was anybody.
