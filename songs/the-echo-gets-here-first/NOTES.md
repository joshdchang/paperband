# The Echo Gets Here First

**The idea:** somebody calls across a valley and walks towards their own echo. One low breath has a tune of three notes up and hold; a string says the end of it back, half a bar late and far away. It comes sooner and nearer, and when the ground turns from dark to light the string has the note first. Two chords near the end of the light belong nowhere, until it turns out they were the way to another key, where it all comes again, higher, and lands on the first ground that is home.

**He asked for:** "make a new song in the style of the song that plays at 3:24 to the end of the glasswing video and the thing here [Introducing Claude Conjectures.mp3]", and "no lyrics pls". Two pieces were made for that and dropped, *Light Under the Door* and *The Ground Lets Go*. After hearing the last draft of the second, 26 Dec 2026: "your judge is miscallibrated this sucks. can you make it sound less orchestral and more cohesive", then "start from scratch".

**References and what was measured in them** (kept in `private/`, never sampled): both are one tiny figure with a quick run up to a bright note, short notes under and long ones over, seven or eight attacks a second made of parts that interlock instead of a drum kit, something small that changes every few seconds, gestures that stay small while everything gets bigger, and a decisive end.

**What is withheld, and when it arrives:** a kick, until 0:06. The high note, until 0:16. A chord that isn't sad, and the drums at full size, until 0:21. The other key, until 0:37. A chord with its own name in the bass that is home, until the last one.

## How it is made

- `song/song.txt` is the whole piece. The string is not on it: `LATE` in `song/band.py` says how late it is and how near, and from the light on that is less than nothing.
- The tune is a saxophone near a whisper that arrives on its notes (`plain=.85`); bends into every note were heard as "somebody humming through their nose".
- Two muted hands, one near each ear, go root, fifth, ninth, fifth from the second bar to the last. The bass stays on one note a bar and never walks.
- It gets brighter as it goes, everybody together, by about 4 dB over 1400 Hz (`treat` in `song/mix.py`): *Conjectures* does that.

## What was tried and thrown away

Blind listeners were given his own words and asked what he would say, keep and throw away. How much a listener likes something is not used.

| Version | What it was | What was wrong with it, as they heard it |
| --- | --- | --- |
| 1 | Two clean electric guitars answering each other | "a sunny guitar band", corporate |
| 2 | A kalimba and bells | a toy |
| 3 | Nylon strings, and a high saxophone with a tune over them | the soloist sounded like a flute that wasn't real; too many plinks |
| 4 | The same with a low saxophone | "honking"; make the run itself the tune |
| 5 | No soloist: the run at half speed as the big tune, with a strummed guitar, drums and cymbals | the opening was liked; at 0:40 "it feels like the start of a second track", "stock inspirational video" |
| 6 | Lower, starting in the minor, the echoes as the beat, electric guitars held with the volume knob | one world (8 of 10) and not orchestral (3), but "a memorable beginning to a hook that hasn't acquired the rest of the hook" |
| 7 | The same with a stack of saxophones instead of the guitars | "video game", "advert": seven versions of a plucked run, and it is an exercise however it is dressed |

Then four short sketches, each with its own central sound and a tune that asks and answers, against both references and the best of version 6, two listeners, different orders: one voice that pours from note to note (the tune everybody could sing back; the sound a theremin, "whining"); every note arriving backwards (beautiful for a second, then a threat); one chord of breath let through in pulses ("why is it marching?"); and a low whispered saxophone over a muffled piano at half speed. The last was first for one listener ("easily the most grown-up sound here") and second for the other ("that's nearly the sax sound I meant. Why is it so sad?"), who put the plucked string first.

| Version | What it was | What was wrong with it, as they heard it |
| --- | --- | --- |
| 8 | That saxophone and the string, 79 seconds, with a solo for the string in the middle | the lift at 0:51 "I'd actually play it again"; it came half a minute too late; the high solo was "product music", the bass "jazzy", the ending a second ending |
| 9 | The lift at 0:21, a second climb in another key at 0:42, no solo, a bass that stays, one landing | against version 8, blind: one world 8 (was 6), cute 2 (was 7), corporate 5 (was 7); "K occasionally makes me want the music to get bigger". Five seconds too many before the climb, the breath like a synthesiser when it goes high, a tune that waits on its long notes, a last note "as though somebody is holding a key down" |
| 10 | This one: the climb at 0:37, a second breath an octave under the first when it is higher, four quick notes at the end of three of its bars, a last note a third as long. No listener has heard it: it went to him | |

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |

## Sounds used

No found sounds. Banks and licences are in `banks/README.md`.

| Sound | Source | Licence |
| --- | --- | --- |
| Nylon guitars | strings and bodies modelled in code, from measurements (`paperband/instruments/guitar/`) | ours |
| Saxophone, flutes | our own (`paperband/instruments/blown.py`), blown from what was measured in VCSL's tenor and other players; no recording is in them | as listed in `banks/README.md` |
| Felt piano | Osiris Piano, Versilian Studios and Karoryfer Samples | CC0 |
| Electric bass | Karoryfer Pastabass | CC0 |
| Drums | the soft live kit; how the hands and the foot move is measured from the Groove MIDI Dataset, Google Magenta | as listed; the dataset CC BY 4.0, needs its credit |
| Synthesisers | code (`synth.py`) | ours |
