---
name: make-music-video
description: Make a music video for a song end to end for Josh - the idea, the art direction, the drawing tools, every picture timed to the words and the music, the film colour, the full render, the checks and the finished files - for any style of song, and revise it from his feedback. Use for /make-music-video and whenever he asks for a music video, a visual, a lyric video, an animated or drawn video, a visualiser, a version without text, a more stylised or more beautiful version, or says how a video looks ("moodier", "slideshow", "why is there a second door"), even if he never says "skill". Also use when picking up the film/ folder of any song in ~/soundings/songs.
---

# Make a music video

From a song file to a finished film with nothing but code: pictures drawn frame
by frame, timed to the song. It is about process, not style. The first two films
made this way share a song and a crayon box and nothing else; the next song
should share neither.

The tools are the `soundings` program in `~/soundings` (`soundings film help`). Before the
first command: `. ~/soundings/.venv/bin/activate`. A film lives in its song, `songs/<slug>/film/`.

| File | When |
| --- | --- |
| [references/verdicts.md](references/verdicts.md) | **First, every time.** What Josh said about each film, and why |
| [references/looks.md](references/looks.md) | Before choosing how it looks, and before composing pictures |
| [references/making.md](references/making.md) | Before writing code: the notation, clips and licences, what breaks |

## What good means here

He loved the first film ("absolutely freaking awesome") and then asked for "even
more stylized, stylistically excellent, and beautiful… truly interesting and
unique and incredible". What carries that is **mood, one real idea, and
composition**. More detail and more colour don't: a richer, busier look was
turned down in one line because the crayon one was "so much moodier".

Two facts shape everything below:

- **You can't watch it.** You see stills and measurements. They show whether a
  picture is beautiful and lands on its word, not whether the motion feels good.
  Look at many stills, closely, and always say playback wasn't watched.
- **He looks closely.** He spotted a car door with no doorway behind it. Every
  object has to make sense as an object: open each still full size and ask what
  a stranger would find odd.

## 1. Take in the request

Read his exact words, verdicts.md and any reference. Copy his words into the
film's `NOTES.md`. For a reference, pull stills across its whole length, and write
down what it *does* (what it withholds, how it cuts, what the medium adds), not
its subject. Take behaviour, never its pictures.

If he asks for ideas first, give a few in plain words with one recommended, and
stop there. Otherwise decide and start; don't ask.

```bash
cd ~/soundings/songs/<slug> && soundings film new                 # a song made with make-song
soundings film new "Title" song.wav [stems folder]                # any other song: makes songs/<title>/
soundings film listen [bpm beats first-downbeat]                  # again after a new mix
```

Use the newest full song: `~/Downloads/<Title>/` can hold older or shorter cuts
beside it. Stems make a far better film, since each player can move something
of its own. For songs from `make-song`, `listen` takes the bars, sections, words and players from
the score and the rendered stems, exactly. For any other song it guesses; it can be out by a
half, a third or a bar, so check it against the timed words or a clear hit.

## 2. Map the song

Look at `film/out/song.png`. In `NOTES.md` write the seconds of every line, every
entrance and exit, the quietest moment, and the biggest. Mark three things:

- **words that name something you can see**, which must land on time;
- **what the arrangement withholds**, because the picture should withhold too;
- **the turn**: the one moment the whole film is for.

An instrumental has no words, so map entrances, breaks and the turn instead.

## 3. Find the one idea

One sentence that decides the medium, the camera, the ending and the colour. For
"Stay Till the Static" (a radio losing its station, humming the part that's
gone): *static erases a pencil drawing, and what you hum back comes back in
crayon, not quite right.* The medium **was** the lyric.

A test: could this film belong to another song? If it could, keep looking. Try
several and pick the one that gives the *drawing* something to do. An idea that
only decides subjects ("a road trip") isn't one yet. Write it at the top of
`film/film.py`.

## 4. Choose the look from the song

Read [looks.md](references/looks.md). Decide medium, light, few inks, how things
move and how the film is shot, each from something in *this* song. A fast garage
song and a lullaby shouldn't come out of the same box. The kit's crayon is one
example, and it already belongs to a song; write a new `render` for a new one
unless he asks for that look.

Then **make a look test before anything else**: about six very different
pictures (a face, a wide place, an object, night, the biggest moment, a hand).
Send it to him with a line on the idea and carry on. This is the cheapest place
to be wrong, and he will say so in one line. If he does, throw it away the same
minute; don't argue or blend.

## 5. Decide how it moves

**Cut, on the beat.** He turned down a whole film made as one unbroken zoom ("i
liked the cuts better"). A cut film needs an editing idea of its own (two people
kept in separate pictures until the song brings them together), hard changes of
scale and dark to light, and a pace that follows the song: two bars a shot in a
verse, one in a chorus, half a bar or less where the drums run. Unmotivated cuts
between centred subjects read as a slideshow. Use `Cuts`; keep `Fall` (pictures
inside pictures) for a single moment, and one-move films for when he asks.

Plan what is withheld: colour, faces, scale, speed, the sky. Verses near empty
make choruses bloom. Let the end change what the beginning meant.

## 6. Draw it

Write every picture as a small function of time. Read
[making.md](references/making.md) for the notation. Rules that held:

- Each picture has **one** thing to see, placed off centre or huge or tiny, with
  room around it. Change scale violently between neighbours, and dark to light.
- Trace real movement from free clips where a body moves; draw the rest. A traced
  walk or turn of the head is what makes it feel alive.
- Tie players to things: the drum shakes this, the voice draws that line.
- Named things land on their word. If the camera would have left by then, make it
  wait, then rush.
- Nothing is there because the kit had it.

Work in passes over the **whole** song: all pictures roughly, then a contact
sheet, then fix the weakest first. Never polish the opening alone.

## 7. Look, hard

`soundings film peek 4 t t t …` draws a dozen moments in under a minute. Cover every
picture, plus the moments *between* pictures, where most faults hide. For each
sheet ask: which still would I cut? What is confusing? What is physically wrong
(doors, hands, feet, wheels, reflections, mirrored edges)? Is there a word on
screen that shouldn't be? Which two look alike? Fix, look again. Then look at the
key ones full size.

## 8. Colour it like film, or don't

`grade()` in `film/film.py` is the last step over everything: faded blacks, warm
halation, grain, gate weave, light leaks on section changes. He asked for it
himself ("a film color grading on top… really nostalgic"). It suits memory. A hard
electronic song may want clean ink, or a different ruin. Change it to fit.

## 9. Render, check, deliver

```bash
soundings film finish 8   # render, check, strip, encode: run it in the background
```

A three-minute film takes from 15 minutes to an hour, depending on how busy the
machine is; `render` prints its own estimate. Give him that, not a guess. Use 8 to
10 workers at most and don't hold the turn open. Read `check`'s answers and open
both strips. `encode` refuses nothing, so **a file still being written looks
finished in a folder listing**: only its `ok` lines mean it is done.

Reply short: the film embedded so it plays, the 720p copy linked, the idea in a
sentence, what you couldn't check. Offer nothing. Never upload or post it.

## 10. When he reacts

1. Copy his words into `NOTES.md` exactly. `soundings film keep "what changed"` first.
2. **A mistake** (the door): fix it in every version that has it, redraw only
   those seconds (`soundings film redo 70.9 75.5`), re-encode, say plainly it was wrong.
3. **The look** ("moodier"): change the medium, keep the idea and camera.
4. **"Another version"**: a new idea of how to film it, not a variation.
5. **"Without text"**: a real version. Every picture that leaned on words needs a
   new picture that says the same thing, and signs and logos in traced clips go
   too. Prefer making films wordless from the start.

Old versions stay: he compares. A second film in the same folder is `film/NAME.py`, drawn with
`soundings film -f NAME render`; its frames and its file in Downloads carry the name.

## 11. Leave the skill better

Add each reaction to [verdicts.md](references/verdicts.md): the film, his words,
the cause, and whether it is general. Put a tool that was missing or wrong in
`~/soundings/soundings/video/`, not only in the film, and commit it. A new look worth keeping
goes there too, with a line in looks.md. Sharpen what's here before adding to it.
