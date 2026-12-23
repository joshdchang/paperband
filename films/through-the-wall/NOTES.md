# Through the Wall

An apartment building at night, seen from across the street. You only ever see people as shadows on their blinds. Somebody puts a record on; it leaks through the walls, and by the end the whole building is moving to it and nobody knows. The image it all comes from: one real couple's dance, taken apart, with a wall between them. Two strangers in two flats, dancing together.

## What Josh has said
- 23 Dec 2026, on The Other End: "I frankly don't love this. What's another concept?" This was the answer.
- 23 Dec 2026, while the first test picture was being made: "I really liked starting from a 3d blender render"
- 23 Dec 2026, on the first two pictures (Blender, flat inks, light grain): "this is under-stylized". So: a woodcut, everything longer and more crooked, and the song itself carved into the walls.

## How it looks, and why
- Blender decides what is true: real rooms, one lamp in each, somebody between the lamp and the blind. `carve.py` then cuts the picture out of a black block. No texture laid over a render: every gouge is its own shape, every shadow edge is a knife line.
- All the gouges follow one grain: rings spreading from her gramophone, bent round every body like wood round a knot. The rings pulse outwards on the beat, so you can see the song go through the wall.
- Gouges keep their place in the wood from drawing to drawing. Only a body or the song moves them.
- Bodies are drawn out: long necks, hands too big and always opened towards us, dresses that arrive late. Creepy is the danger (he disliked it in the songs): keep hair, keep fingers round, no light cut into heads.
- Her window is the only true red. Walls stay mostly black until the song reaches them.

## The first moving test (`dance.py`)
15 seconds, 182 drawings at 12 a second, While It Catches from bar 12. He puts his feet down on the beat. The music is muffled, as if through a wall; both hands land on the wall as the chorus starts, and it opens up.

## Where things come from
- How people move: the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), free for research and commercial use, no restrictions; BVH conversion by Bruce Hahne, no further restrictions. The project was funded by NSF EIA-0196217. Files in `ref/`, never committed.
- Everything else is built here, in Blender (its Python package, in this folder's `.venv`).
