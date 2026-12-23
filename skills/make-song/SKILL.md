---
name: make-song
description: Make an original song end to end for Josh - the idea, words, melody, phrasing, arrangement, recorded instruments, stand-in voice, mix, checks, a listening page and the finished files - in any style, and revise it from his feedback. Use for /make-song and whenever he asks for a song, another song, a new version, a remix, an intro, hook, melody, beat, lyrics or instrumental, says how a track sounds ("boring", "sappy", "noise", "make it bigger"), or shares a reference track to learn from, even if he never says "skill". Also use when picking up any song in ~/soundings.
---

# Make a song

How Josh's songs get made, from a sentence to a finished track. It is about
process, not style. Everything lives in `/home/t3code/soundings` (public repo
`joshdchang/paperband`): one program, `paperband`, and every song as code.

**The goal, in his words:** "my goal is to get to a world where I don't have to do
the hard work of picking, that you intuitively understand my taste and are
ambitious and self-critical enough to make something great first try". So you
write many and pick; he gets one finished thing. Never send him candidates to
rate, a sketch he didn't ask for, or a page of versions.

Read these when you reach them:

| File | When |
| --- | --- |
| [TASTE.md](../../TASTE.md) | **First, every time.** What he loves and hates, music and pictures; `taste/profile.md` is the evidence. `paperband taste` for his words song by song |
| [GUIDE.md](../../GUIDE.md) | When nobody sings, or the music goes under a video that exists: `paperband new "Title" score`, `paperband picture VIDEO` |
| [references/verdicts.md](references/verdicts.md) | **Second, every time.** What each verdict turned out to be about |
| [references/writing.md](references/writing.md) | Before writing words or a tune |
| [references/fusion.md](references/fusion.md) | When the song is two things at once, and for how an intro and an ending should be made |
| [references/arranging.md](references/arranging.md) | Before writing parts or mixing |
| [references/studio.md](references/studio.md) | Before the first render: instruments, licences, the program, what breaks |
| [references/listening.md](references/listening.md) | As soon as there is something to hear: having it heard blind, and improving it from that |

## What good means here

In Josh's words: "just the right amount of cohesion but also of surprise". He
likes detail that feels lived in, "not just recreation but how things build",
and creative risks. He dislikes pleasant, uniform, corporate, sappy, musical-
theatre, empty and noisy. He said of these songs "they're not perfect", and the
part he names as weakest is **the singing and how inspired the melody around it
is**. Spend your best effort there.

Two facts shape everything below:

- **You can't hear it, but something here can.** Measurements find faults (buried
  voice, clashing notes, late drums). A Codex listener can take the sound in and
  say what it is like: the clock reads as a clock, the voice as a saxophone.
  Whether either can tell what Josh will like is measured, not assumed:
  `paperband taste` ends with how often the listener has been right about songs he
  had already judged. Say plainly how a song was checked.
- **A weak idea can't be produced into a good song.** Every time a flat tune or
  a missing beat was polished with more layers, strings, choir or a key change,
  he still called it boring. Starting over was faster every time.

## 1. Take in the request

Read his exact words, the verdicts file, and any track he attached or named.
Write the request, word for word, in the song's `NOTES.md`. Work out:

- **The feeling** he wants, and what in the last song he liked or didn't.
- **The style.** What he is building is **alt pop**: "the sort of alt pop that
  I'm trying to build here". Unless he names something else, that is the target,
  and a new direction is a new corner of it. A slow waltz came back as "too groovy
  and moody, almost like jazz". What made it jazz: upright bass, brushes, chords
  with sevenths and ninths, vibraphone, playing behind the beat, a dark close hum.
  The bright, bouncy rebuild was worse: "It just sort of pumps… It feels like a
  clown show." So alt pop here means both halves at once, in his words
  "incredibly atmospheric and nostalgic but again, fast and with a beat". "Watch"
  and "Wildest Dreams" are the songs he measures against, and what he misses when
  it fails is "emotional resonance".
- **What a complaint is really about.** Don't fix "too slow" with fast or "too
  dark" with bright. Both versions of that song failed for the same reason: there
  was nothing in it to feel. Ask what is missing, not which dial to turn.
- **The new direction.** "Another one" means a different song, not a sibling.
  Never reuse an earlier opening, hook, scene or form. He asked for this
  directly: generalise the feeling, not the structure or technique.
- **Vague words as causes.** "Monotonous", "sappy", "empty" each had a specific,
  findable cause. The table in verdicts.md lists them.

If he gave a reference, measure how it behaves (tempo, where the drums land, who
is loud, how it grows, how the singer places notes) with `paperband split`,
`reference`, `singer` and `journey`. Copy behaviour, never notes. Reference
audio stays in `private/` and never enters a song, a page or this skill.

Don't stop to ask questions. Decide, say what you decided, and keep moving. He
has also said to take his notes "with a grain of salt… Have an opinion".

```bash
. /home/t3code/soundings/.venv/bin/activate
paperband new "Title" && cd /home/t3code/soundings/songs/title && paperband help
```

The starter is plumbing. Its words, tune, players, levels and page are placeholders
that show the notation; write all of them fresh.

## 2. Find the one idea

Before any notes, find one concrete image or event that can decide everything
else: the hook, the opening sound, the rhythm, the lyric, the shape, the ending,
the page. In the songs that landed it was physical and slightly strange: a
phone ringing across a field whose two notes are the chorus's first two; someone
whistling for a star the way you'd call a dog. Songs without one were the ones
he called boring.

**Ask who it matters to.** A clever idea isn't enough. The song about a clock
that couldn't count to four gave the music plenty to do and was still a gag:
there was nobody in it to miss, want or lose, so it came out as "a clown show".
Say the idea in one sentence to a friend. If they'd smile at the trick, find
another; if they'd go quiet for a second, keep it.

**If he is bored by a song, drop the idea too.** Rebuilding that one in a new
style kept the thing that was wrong with it.

Come up with several and pick the one that gives the *music* something to do. A
test: can you say how it is heard in the first ten seconds, in the hook, and in
the last five? If it only lives in the lyrics, keep looking. Write it in one
sentence at the top of `song/song.txt`.

## 3. Write the words and the tune together

Read [writing.md](references/writing.md). In short:

- **Words:** plain, concrete, surreal, natural images that stand on their own.
  No story, no explaining, no cliché, nothing overwrought. "The dark is warm as
  a horse." Vary the line lengths.
- **Tune:** a hook you could hum after one listen: few notes, a clear shape, a
  rhythm of its own. Contrast between sections comes from the tune first (range,
  speed, long against short) and from the band second.
- **Phrasing:** speak the line, then keep the way you spoke it. Stress decides
  which notes are long and leaned on; many of those arrive early instead of on
  the beat; little words are quick and light. This is what most often makes the
  voice feel stiff or "a beat behind".

**If he has hummed something, start there.** `paperband take` lists what he hummed at
<https://kraken.tail922cf9.ts.net/soundings/hum>; `paperband take NAME` sings it back in the
stand-in's voice and writes its notes the way a page does. Find the few seconds that
lift, build the hook on those, and keep how he placed and bent them: that is the part our
rules have never got right. Choosing among his takes is your job, not his. The recording is
only measured. It never goes into a song, to a listener or into git.

**Hummed or not, let her move the way he does:** `sung_by(..., gestures=Gestures)`, from
`paperband/voice/gesture.py`. For every note of any tune it finds a moment in his takes most like
it and does what he did there. Two listeners told it from the rules without being asked and both
preferred it, which nothing done to the voice before had managed. His slides are the exception: over a
band a slow climb was heard as "mwah-WAAH", so steps wider than a tone and a bit land fast and only his timing
and strength are kept. `paperband gestures` measures
again when he has hummed more.

**To have him sing a song, teach it a line at a time.** `paperband -s SONG loops over BAND.wav GUIDE.wav` puts it at
<https://kraken.tail922cf9.ts.net/soundings/sing>: he hears a line, sings it back, and it takes turns until he taps Next line.
His turn begins with the line before it, sung to him: a count on the screen was no use ("I find it very hard to match the start of the line"),
because it ran ahead of what he heard. Cue a singer with sound. The picture waits by what the browser says his headphones add (`outputLatency`, .17 s, asked while
sound is playing: at the start it says 0), and never by how late he sings, or he and the picture chase each other (to 1.1 s in ten minutes: "i feel like the dot does not match the adio").
`paperband sung SONG` makes the vocal: the best try of every line, lined up, tuned lightly, over the band. It is his, and stays in `private/`. How far to touch it: references/person.md, "A real person's own recording".
The whole passage at once was "really hard to sing when I'm hearing the song for the first time". `person/follow.py` reads
what he sang (`tries`). Trying to sing a song is also the hardest test of its tune: that is when he called one "monotonous nothingness".

**With no hum, hold a contest for the hook before anything else.** Write ten or more in
`song/hooks.txt`, different in kind and not ten versions of one. `paperband hooks`
sings them all over the same small band (`his` for his gestures; the file starts with a `scene` line, who is
singing to whom, and the listener is told that and nothing else), `paperband hooks ask` has a listener say which
it can still sing with nothing playing, and the best two or three go round again with
their answers applied. Choosing between short hooks is where the listener has agreed
with Josh most often. The hook the song first had came last of twelve this way.

Then the whole song goes on **one page**, `song/song.txt`: her words, her tune and every
player under them in the same columns ([writing.md](references/writing.md)).
`paperband score` checks it and `paperband read SECTION` prints it. Its numbers are
symptoms to look at, not targets to hit.

## 4. Plan how it travels

Decide the form, then what is **withheld** and when each thing arrives. Songs
that were at full strength within seconds had nowhere to go, and he heard it as
no emotional depth. Two things pull against each other, and both matter:

- **A pulse people can move to, early.** It can be footsteps, a strum or a kick.
  The waltz took 15 seconds to move: "too dark and slow for too long i got
  bored". The rebuild has the voice in by 4 seconds and the first chorus by 17.
  Once the beat has arrived, don't keep taking it away.
- **Something kept back** (bass, width, a high part, a second voice, a new
  chord) so each return is more than the last.

**Never enter the big part the same way twice.** If the first chorus arrives out of a
stop, the second runs straight in a bar early, or starts with nobody but her. A
second verse needs a new job too: half the length, or half the band.

Plan at least one moment that surprises and, looking back, belongs. The best
ones reuse something already heard: the opening sound returns as the hook, the
bridge goes back outside. Restraint means less drama, never less energy.

## 5. Build the opening: one thing, done really well

In his words, a great opening is "excellent, intuitive, but also coherent… It's
selling you one thing and it's doing it really well. It runs with the concept…
audited… such that it all just perfectly lines up with just the right amount of
surprise. That you listen to it a few times and you just really sort of come to
love it and expect it." So:

1. **Name the one thing** in a sentence. Every sound before the first sung line is
   that thing, an answer to it, or what carries it. Cut the rest, however good.
2. **Pay it off at once.** The first seconds make a promise; the next thing heard
   keeps it. Don't set the scene again, and don't add a second idea.
3. **Keep one unbroken line** from the first beat to the first sung line (a
   groove, a guitar, a place that is moving) and hang events on it. Events with
   nothing between them are gaps, even when each one is right.
4. **Go into the verse with the band already playing.** Never let the bare voice
   fill a hole: it is the weakest sound here, and alone it is all he hears.
5. **Audit it.** List every event in the first 15 seconds with its time, its beat
   and what it answers. Then look at those 15 seconds beside the same stretch of
   Honey in the Wires and Stay Till the Static (`paperband look FILE.wav OUT.png 0 15`).

The first five seconds of "Honey in the Wires" are the thing he has praised
most ("like incredible"). What its place gives it:

- a real recorded place, with something near and something far;
- somebody or something moving in it;
- music leaking in *under* the real sound because it shares its notes and its
  pulse, so the band arrives inside the scene and not after it;
- the song's own tune, hinted early;
- speed: it is five seconds, not fifteen. A scene that only sets a mood is a wait.
  Quick doesn't mean loud: a hit on every beat from the first second "just sort of
  pumps". Something has to change or arrive within those five seconds.

Each found sound has to be recognisable without being told. Check with
`paperband name FILE "what it is" "what it might be mistaken for"`. Steady crickets,
hiss and tape noise read as static or beeps; keep them distant, short, or out.

## 6. Give it a band

Read [arranging.md](references/arranging.md) and [studio.md](references/studio.md).

- Use **recordings of real instruments**. Synthesised ones were heard as
  synthetic nearly every time. Note each source and licence in `NOTES.md`; only
  sounds free for commercial use go into a song.
- **Write a phrase, not a player.** Every entrance, hit and hole on the page answers a
  word: they play her rhythm with her, finish her line, or get out of the way of it. Parts
  written one player at a time came in on bar lines in the middle of her sentence, and he
  heard it: "it's not the amount of layers but how they coherently interact with each other
  and how complexity and suprise comes in and out and the rigth moments".
- Give each player a job. If two do the same job, cut one or let them do it together, in
  the same rhythm. How many there are is not the question: his records are fuller than ours.
- Write each as a person: what their hand repeats, what changes the second time,
  where they breathe. A pattern looped unchanged is the fastest way to boring.
- Hits land on the grid; feel comes from a few milliseconds and from strength.

**Instruments sing the tune.** "From now on i want all our songs to use the real instruments to substitute for the voice, in a
really refined great way such that it does not sound too orchestral and i can sub out later for my own voice recording."
(23 Dec 2026.) So the words are still written first, and the instrument plays the words: leaned on, thrown away, breathed.

- `sung_by("told", s, TUNE, HOW)` in `voice.py` is several instruments heard as one singer (`paperband/voice/told.py`). A new one is being made round the
  whispered saxophone; until he likes it, a song is led by `"saxophone"`, `"piano_felt"` or a guitar. An instrument says words by when it comes, how
  heavily, how it is touched and where it breathes. Never bend it like a voice: that was "a whiny voice cracking up", though listeners gave it 8.5;
  any instrument's name works too, and `{"v1": "piano_felt", "c1": "told"}` hands the tune over. Cast them as you would a singer.
- **It carries words by timing, weight, breath and touch, and never by imitating a voice.** Bends, sags and cracks measured from real singers and
  given to a bow were "a whiny voice cracking up". What he has liked is steady, warm and dark: the whispered saxophone, the hum in Static, the first blend.
- **Not orchestral:** one player, close, in a small room; little vibrato and late; notes let go like words; no hall, no swell on every
  long note, no tune in octaves. A cello with a chorus to itself was "a dramatic score".
- **It lifts out:** whoever carries the tune is on the `voice` bus and nobody else in the band plays her line, so `mix final` leaves a band
  that is whole and has room for one man. Choose key and breath for him.
- **The made-up singers are tools:** "to test out timings and phrasing with the listener and to help teach me how to sing it."
  Let one say the words over the band, ask a listener which stress is wrong and which line trips, fix the page; later the same
  render is his teacher on the singing page (`paperband loops`). Never in the song he is given: "Most of the voices are super creepy."
- Older songs have the soft hum, `sung_by("hum", ...)`, in that place. Letting an instrument join as she lets go of a line was
  rated highest of anything tried then; it still works when one instrument lets go and another answers.

**A person is not a grid with a tremor.** Small random unevenness is heard as a machine that shakes. What makes a hand a hand is that each note
depends on the last: borrow whole phrases of movement from real players, never single notes, and let one arm or one breath run through the line.

**Fullness is space, not layers.** What fills a record is at the sides and between the notes: doubles, a long wide echo, tails that run into each other.
Look there (`paperband space`) before adding a player.

**The song comes before the simulation.** "The goal is maximal song quality at the end of the day, and that can often
be through high quality human simulations but we can also do our own thing." A person's unevenness is only worth having when it
makes the song better; when players sound amateur, play it tighter, or make a sound nobody could play.

**Full and beautiful, whatever the idea is.** "You took creative and did creepy and weird and raspy and
minimal. They should still sound full and beautiful." A strange idea is wanted; a dark, bare or eerie
sound is not. If a listener says haunted, creepy or unsettling, that is a fault to mend.

## 7. Be the one who says no

He used to be sent sketches to rate. That is the work he wants to stop doing, so
do it yourself, on whole passages with the real voice and band: a bare sketch
can't be judged, and even a hook he already loved scored 2 of 5 that way.

- Write several ideas and several hooks on paper. Build the best one or two.
- When the opening and the first big section stand up, stop and ask of them what
  he would: does it ache, or is it only neat? What would he call it? If the honest
  answer is pleasant, mellow, busy or clever, go back to step 2. Don't polish it.
- Throw songs away. He respects that more than a patched one.
- If he asks to hear something now, give him what there is, from the first second.

Have the opening heard blind first ([listening.md](references/listening.md)).
It costs a few minutes and catches what measuring never does, like a sound that
isn't what you think it is or a voice that comes in far too close.

**Before you believe a score or a number, ask what it said about things he has judged.** Three times on 23 Dec 2026 a sound that listeners had given 8
or more was one he disliked at once. A measure earns its place the same way: run it over what he has loved and what he has hated, and if it doesn't tell
them apart, it doesn't count, however sensible it sounds. The same before calling a lesson general: try it on other songs and other singers.

## 8. Mix by sections, against the singer

`song/mix.py` is a table: each group of instruments, in each section, in dB
against the voice. The singer hardly moves; the band moves around her. Things
that mattered:

- She must be clear between 500 Hz and 4 kHz. Overall level hides masking; the
  report says how often she is on top there. In choruses aim near 60–70%.
- Guitars and keys give up some of that range only while she sings.
- Choruses get wider and gain parts; they don't just get louder.
- Leave the quiet parts quiet. The last fader (`FADE`) is there for that.
- **Hits need room.** `clear` makes the band step back a tenth of a second for each kick
  and snare. Without it everything smears, which he called "cluttered", then "poor production".
- **`paperband records`** puts a section beside four records he sent, octave by octave, and
  names the player each gap comes from. Run it before you believe your own mix.
- **One thing happens once.** `paperband.moves` has what a producer does at one moment: a
  word thrown down the pier, a sound running backwards into a downbeat, the band under water,
  what hangs in the air in a stop.

Change one thing at a time and re-run `paperband round`. A round of a full song
takes about a minute, so many small rounds beat one large rewrite.

## 9. Check what can be checked

`paperband round` runs these together. What each is good for:

| Check | Catches | Doesn't tell you |
| --- | --- | --- |
| mix report | buried voice, a flat song, wrong colour | whether it's moving |
| `tune` | off-pitch voice, late or early players | whether the feel is good |
| `rub` | semitone clashes nobody meant | whether a clash is beautiful |
| `look` | the whole song as a picture: gaps, walls, clicks. Open it | anything about taste |
| `last` | overs, holes, clicks in the exact files he plays | |
| `ears` | what a stranger might call it: "beeps", "heavy metal" | quality. It rated a song he disliked as high as one he loved |

Then `paperband blind` with one or two songs he has judged, and work the loop in
[listening.md](references/listening.md): a stranger's full listen, the one worst
problem, an audition of several answers to it, and a new listener on old against
new. Trust it on what is wrong and be careful with it on what is good. It leans
safer than Josh does, so never let it talk you out of the song's strangest idea.

When a section comes across wrong, don't guess: `paperband blame SECTION` removes one
sound at a time and shows which one is responsible. That is how a harsh cricket
and an accidental heavy-metal ending were found. When he has a **word** for it ("scratchy"),
`paperband point "scratchy" FROM LONG FOLDER` gives a listener his word, the passage and
every player in it alone, unnamed, and asks which one he meant.

Then ask yourself, honestly: is the hook memorable? Is there a moment someone
would replay? Would he call it pleasant? If the answer is weak, go back to step
2 or 3 and leave the mix alone.

## 10. Deliver

- **Page:** `paperband page` publishes one self-contained file at
  `https://kraken.tail922cf9.ts.net/soundings/`: words that light
  up as they are sung, click a line to jump, Moments, "Love this / Not this" marks
  with times, and band-only. Draw a scene for this song in `song/scene.js` and
  give it its own colours. Look at it with `paperband shots` at several moments, at
  desktop and phone width, and test it with `paperband press`.
- **Files:** `paperband deliver` puts the MP3, WAV, band-only MP3 and lyrics in
  `~/Downloads/Title/`. It moves nothing he already has: older files are kept
  under `earlier/`, and the version is saved in `versions/`.
- **A video**, if he wants one, has its own skill: `/make-music-video`.
- **Reply:** short. Embed the MP3 so it plays inline, link the page and files,
  say what the song is in a sentence or two, what changed, and that it was heard
  by a listening model and not a person, with what that model disliked. No
  technical tour.

## 11. When he reacts

1. Copy his words into the song's `NOTES.md`, exactly.
2. Find the cause in the audio or the score before changing anything. Compare
   with a song he loves using `paperband journey`.
3. Decide **fix or restart.** Sound, balance, one part or one section: fix it.
   The melody, the beat or the idea ("boring", "not catchy", "sappy"): restart
   those, keeping only what he praised.
4. Overcorrection is the usual failure. "Too melodramatic" was answered by
   taking things away and came back as "empty". Change what caused the
   complaint, and protect what he liked: keep it identical, not similar.
5. **Take small steps from the version he liked, and make that the one to beat.** Not the last one, and not the record it was learned from: a
   change that brought us nearer a record on paper lost "the fullness, the atmospheric feeling". "A tiny bit (don't overdo it)" means it. Three
   wishes turned up together to where they could be measured made a caricature. One at a time, and stop when what he liked begins to go.
6. A few words from him about one short sound teach more than a round of listeners. When a new kind of sound is ready, let him hear 30 to 50
   seconds of it before a song is built on it. One thing, never a choice.
7. `paperband keep "what changed"` before every version he will hear.

## 12. Practise on a record he loves

Between songs, or when something sounds thin and nobody can say why, remake a record with only our own players, never its sound. It names what is
missing in an hour: a picking hand, a room round the singer, a low string. Measure it to understand it; judge the remake by the feeling he names. Keep it
private, and take home what holds on other songs too.

## 13. Leave the skill better

After each reaction, add it to [references/verdicts.md](references/verdicts.md):
the song, his words, the cause, and whether the lesson is general or only about
that style. His words also go in the ledger the same day: `paperband taste add SLUG "his words"`.
If a tool was missing or wrong, fix it in `paperband/`, not only in the song. Add new
recorded sounds, with their licences, to `banks/`. Prefer sharpening a lesson that is already there over adding
another; this file should stay short enough to read every time.
