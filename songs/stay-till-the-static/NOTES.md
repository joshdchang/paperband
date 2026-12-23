# Stay Till the Static

His favourite. A song of the first engine, kept to read: `song/` holds only its name, so `soundings songs` can list it. Its films are in `film/`, with their own notes.

**The idea:** two people in a car, and a song on the radio that they stay with until the signal goes. "Stay till the static takes the song, I'll hum the part that's gone."

**The finished file:** `~/Downloads/Stay-Till-the-Static/Full/Stay-Till-the-Static.mp3`. D flat, 6/8, 56 dotted quarters a minute, 3:02.

**Its finished stems**, fifteen of them, are in `songs/stay-till-the-static-recut/stems/`. The recut is the version that plays from the shared program.

**He asked for** a production round their best hook that flows with the words and the tune: "Something inspired, like Watch or Feels Like or Wildest Dreams."

## How it was built, stage by stage

It took six stages in one day. Each kept what he had liked, identical, and changed the rest. The files are in `archive/first-engine/`, and how to run each stage is in `HANDOFF.md` there.

### 1. The hook

21 Dec. One of six half-minute hooks on guitar and piano, tried again harder in the second batch and sung by the hum in the third.

**Files:** `tools/sketch/songs.py`, `songs2.py`, `songs3.py`, played by `tools/sketch/engine.py`

**The sound:** none was delivered

| Version | When (UTC) | About | His words |
| --- | --- | --- | --- |
| Stay Till the Static | 2026-12-21 16:13 | hook | rated 3 of 5 on a page |
| Stay Till the Static (pushed) | 2026-12-21 16:30 | hook | rated 3 of 5 on a page |
| Stay Till the Static, sung | 2026-12-21 19:27 | hook | rated 3 of 5 on a page |

### 2. The first band, 71 seconds

A band of recorded instruments round the hook, and a car radio.

**Files:** `tools/sketch/static.py`, `static_band.py`, `static_mix.py`, `static_release.py`

**The sound:** `~/Downloads/Stay-Till-the-Static/Earlier-mix.mp3`

| Version | When (UTC) | About | His words |
| --- | --- | --- | --- |
| Stay Till the Static (first band mix, 71 s) | 2026-12-21 19:59 | whole song | "This is directionally a lot better but I generally like the production. Although, go back to the very beginning of my intention, the first one that I had for this that I handed you off from. A lot of it was trying to recreate a specific type of atmospheric, kind of cinematic production, a kind of nostalgic production. Right now it's close but it's still feeling just a bit scattered." |
| Stay Till the Static (first band mix, 71 s) | 2026-12-21 20:00 | sound | "It's not that we want less production or fewer things layered in. In fact maybe we want more. It just needs to feel like it works together while still managing to surprise us as well." |

### 3. First Light, 78 seconds

New guitars with six strings that share a bridge, backwards chords before the chorus, an answer one beat late, and the opening's bend back at the end.

**Files:** `tools/sketch/resonance.py`, `first_light.py`, `first_light_space.py`, `first_light_mix.py`, `first_light_finish.py`, `round_hum.py`

**The sound:** `~/Downloads/Stay-Till-the-Static/Stay-Till-the-Static.mp3`

| Version | When (UTC) | About | His words |
| --- | --- | --- | --- |
| Stay Till the Static (First Light, 78 s) | 2026-12-21 20:26 | sound | "there is still that scratchy sound" |
| Stay Till the Static (First Light, 78 s) | 2026-12-21 20:28 | opening | "i love the intro build overall" |
| Stay Till the Static (First Light, 78 s) | 2026-12-21 20:28 | one section | "after the drop the guitar sort of is just lame, it doesn't match the emotional beaty and prettieness of paper teth" |
| Stay Till the Static (First Light, 78 s) | 2026-12-21 20:31 | sound | "i think maybe partially because its just too slow, the strumming" |

### 4. Reprise, 1:31

A quicker strum, the scratchy brush and its room taken out, and a new opening made from the song's own ending.

**Files:** `tools/sketch/strum.py`, `opening.py`, `reprise.py`, `reprise_release.py`

**The sound:** `~/Music/Soundings/build/static/strum/master/mix.mp3`

| Version | When (UTC) | About | His words |
| --- | --- | --- | --- |
| Stay Till the Static (strummed entrance, 25 s) | 2026-12-21 20:42 | opening | "I feel like the opening before the drop needs to feel even more nostalgic and smooth and the last moment of it before the drop needs to really feel amazing and the way it fades in super well produced and inspired and throughful. also" |
| Stay Till the Static (new opening) | 2026-12-21 20:52 | opening | "this is a real step in the right direction, the first 6ish seconds in particular are so so pretty" |
| Stay Till the Static (Reprise, 1:31) | 2026-12-21 20:56 | whole song | "this is pretty nice." |
| Stay Till the Static (Reprise, 1:31) | 2026-12-21 20:56 | voice | "our simualted voice sounds less good in this context than it did in the feels like mix. maybe we need something closer to elias hix's voice than gracie abrams." |

### 5. Afterglow, 1:36

A new tune for the chorus, a softer hum without breath noise, a recorded cello and a soft vibraphone, and a wordless ending.

**Files:** `tools/sketch/afterglow.py`, `afterglow_release.py`

**The sound:** `~/Downloads/Stay-Till-the-Static/Afterglow/Stay-Till-the-Static.mp3`

| Version | When (UTC) | About | His words |
| --- | --- | --- | --- |
| Stay Till the Static (chorus, new melody and softer hum) | 2026-12-21 21:04 | one section | "so much better" |
| Stay Till the Static (chorus, new melody and softer hum) | 2026-12-21 21:04 | sound | "there is still some quiet static in the back of the track that sounds weird" |
| Stay Till the Static (chorus, hiss removed) | 2026-12-21 21:07 | sound | "Maybe there is some other texture we can add that is prettier and does not sound digital something naturalistic" |
| Stay Till the Static (Afterglow) | 2026-12-21 21:39 | whole song | "that's really great." |
| Stay Till the Static (Afterglow) | 2026-12-21 21:51 | words | "I tried singing it and I think some of the phrasing doesn't sound very good or is awkward." |

### 6. The full song, 3:02

Forty more bars between the new name and the return: a second verse, headlights, a wordless answer, the bridge and three steps. The first 20 and last 7 seconds are Afterglow's, untouched. The timing of every syllable was written again, after he sang it.

**Files:** `tools/sketch/full_song.py`, `full_phrasing.py`, `full_voice.py`, `full_guitars.py`, `full_rhythm.py`, `full_strings.py`, `full_space.py`, `full_singer.py`, `full_mix.py`, `full_release.py`

**The sound:** `~/Downloads/Stay-Till-the-Static/Full/Stay-Till-the-Static.mp3`

| Version | When (UTC) | About | His words |
| --- | --- | --- | --- |
| Stay Till the Static (full song, 3:02) | 2026-12-21 23:17 | whole song | "okay great." |
| Stay Till the Static (full song, 3:02) | 2026-12-22 04:24 | whole song | "I like "Stay till the Static" way better. It just feels more pretty, thoughtful, and creative." |
| Stay Till the Static (full song, 3:02) | 2026-12-22 17:30 | whole song | "Stay Till the Static, on the other hand, is really excellent." |

## Sounds used

Band of recorded instruments, all CC0 (`banks/README.md`, `band`), outdoor recordings by timsc (CC0), and guitars, radio and voice made in code. The guitars use GuitarSet's statistics, which need credit: `Full/Session.txt` has the line.

## His own voice on it, 22 and 23 Dec 2026

He sings it a line at a time on the singing page; `soundings sung stay-till-the-static [KEY]` makes the vocal (`private/sung`, never in git).

- "This is better however I can't really sing this low." (an octave under the hum) So the page has four keys and begins five semitones up.
- "Record this. See if you can salvage it. I guess I'm curious how well you can produce and modify/tune my voice to make it really work and sound beautiful and layer it properly into music and maybe fix the timing and whatever."
- Of the first pass (original key, tuned halfway, the folk finish): "this first pass isn't very good. I want you to smooth out some of the issues in my voice while still making it sound sort of natural and having some of the rasp. But just make it sound much prettier, much fuller like elias hix's voice."
- "My sense is that with really good production you can make almost any voice recording sound really great."
- "wow this gives me new appreciation for people who are good at singing" / "maybe I'll have you give me pointers"

**What was wrong with it, measured** beside a raw recording of Hix he sent, 40 seconds of it (numbers only; nothing of it goes into anything):

| | Hix raw | Hix's record | Josh raw |
| --- | --- | --- | --- |
| off the note, cents | 15 | 17 | 22 |
| note over breath, 1.5 to 5 kHz | 8.6 dB | 5.4 | -0.4 |
| first harmonic over the second (more: the throat hardly shuts) | -0.4 | 1.6 | 5.8 |
| 2 to 4 kHz under the whole | -17 | -16 | -28 |
| climb into a note out of silence, semitones | .08 | .08 | .48 |
| one note to the next | 4.4 dB | 3.8 | 2.3 |

The first answer to that was wrong. Every line was sung again by the voice-conversion half of SoulX-Singer with himself, made firmer, as the example, and his breath and consonants were laid over it. The numbers came out like Hix's and it was
sent half finished. He said:

- "In that example you just gave me, there are weird cutouts of the voice at weird moments and it still has this weird crinkly quality to it that I don't hear in Elias Six's recording, for instance."
- "Use the listener model." / "I mean Codex." So a listener may hear his voice.

**What a listener who wasn't told heard**, one line of his at every stage (crackle, 0 to 10; a real person, 0 to 10):

| | crackle | person |
| --- | --- | --- |
| off the microphone, or only moved | 1 | 9.5 |
| sung again, himself as he is for the example | 2 | 9 |
| sung again, the firm example | 4, "metallic, nasal, thin" | 6.5 |
| what was sent | 6, "papery, watery" | 7 |
| off the microphone and brightened, nothing else | 2 | 9.5 |
| the same with the hiss taken down first | 3 | 8.5 |
| then moved, ridden, softened, compressed | 3.5 | 8 |

**And then the crackle was found in the recording itself.** On other lines ("gone", "new name now") the listener gave 8 straight off the microphone. Drawn out, there is a kink every 512 samples, one sound card block: about 40 samples in each
are scrambled, 94 times a second. It begins some five minutes after the singing page opens its microphone and widens from there (nothing at 0:18 past, 7 clicks a second at 0:21, 34 at 0:24), most likely because the laptop's microphone and wireless
headphones each keep their own time. His first lines were whole, which is why the verse was always the clean part. `person/clicks.py` finds the place in the block and fills it from both sides; the page joins the microphone anew for every line.
The same line again, blind: as recorded 7 and 7 (crackle, person), filled in 4 and 8, filled in and with every turn of a held note mixed with the ones beside it (`himself.rounder`) 2 and 9: "rounded, warm, close". Before the filling in,
that last step made no difference anybody could hear. The table of measurements above was made partly on scrambled recordings, so its "note over breath" says less about his throat than it seemed to.

So his own voice is the lead, off the microphone, with no hiss reduction and everything that is moved moved once (`himself.ready`). The model sings only the harmonies he never sang, from him as he is. The cutouts were ours: a word was over when the reader had read its letters, and the held end of "snow", "to", "song" and "now" was cut by up to 1.1 seconds; other holes were 10 to 14 dB deep where it
went over from the model to him and back. A word now lasts as long as there is a voice (`himself.let_go`), and one line goes out while the next comes in (`himself.within`).
Another fault of the first pass: he sings straight through from the line before, and the reader took those words for the line's own ("stay" two seconds long). Every try is cut to its own line now (`himself.only`).

**He heard the mended one, 23 Dec 2026:** "In the recording, I kind of sing the 1st note, brushed and don't have the right emphasis on things. And I don't really have like, I think we can just, Somehow through some
creative technique. It's okay if something a little processed. Make it sound super duper pretty. Um. And also, I think there's probably some computational stuff we can do to make it sound more natural. Well, also maybe
reducing some of like the breathing and hissing noises." ("brushed" is rushed, by speech to text.) So: his timing and his weight can be changed, prettiness comes before being untouched, and less breath and hiss.

A minute later: "i also sound very restrained".

**What was tried, the same night, and what listeners who weren't told heard.** The one he had is in every listen, twice, and nobody told the two copies apart.

| | beauty | lets it out | a real person | |
| --- | --- | --- | --- | --- |
| what he had | 7.5 to 8.5 | 7 to 7.5 | 8.5 to 9 | "a little guarded" |
| every word moved to the page's time, weighed like the page's hum | 8 | 7 | 7.5 to 8 | watery; "of" and the first "stay" lost |
| only the words weighed again, breath at -24 dB | 7.8 to 8.5 | 6.5 to 7.5 | 8 | two listeners split; all they heard was the breath, and one missed it: "the feeling that he is there" |
| choruses sung again by the model, his mouth open | 7 | 8 | 7 | "a narrower, harder, slightly nasal ringing" |
| verses sung again too | 6.5 | 6.5 | 6.5 | "thinner, pinched, shiny. I find myself listening to the treatment" |
| him in the middle, two of him let out at the sides | 8.5 | 7.5 to 8 | 8.5 | "a clearer, sweeter center to the voice" |
| the same, with the three words he rushed most moved, and "goes" held | 8.5 | 7.5 | 8.5 | no difference heard; this is the one he was given |

Restrained can be measured. When a man on the records leans on a word, 6 to 21 dB down is what's left at the bottom (80 to 300 Hz) and 4 to 6 down is what's at 700 to 1500; his was 3 down and 11 down. Moving it there on his own words
(up to 6 dB, on the strong ones) nobody heard as letting go, only as clearer. The model can do it for real if the few seconds it copies are his most open words, brought to where the records are: -1.9, -5.2, -15.5, -20.8 became -11.6, -4.1, -4.7, -7.7,
his pitch within .05 of a semitone and his loudness following at .95. That is somebody singing out; it is also somebody whose voice is a little less nice. At the sides it gives him the size and leaves him his voice.

And the less of his timing is moved the better: words 60 ms out, moved, lost to words left alone, three listens running. A tenth of a second is where it begins to be worth it.
All of this is `person/leaning.py`, used by `soundings sung`. Made again by that program from the raw recording, against the file he was given (which was put together by hand), a listener who wasn't told put the program's first by a hair ("55%") and the file he was given, hidden twice, 60 to 40 against itself: the same thing. The voices at his sides were not sung again for that; they were the ones already made.
 What it can't do: he sang it quietly. A loud take can be made softer.
