# One House to the Left

**In one sentence:** everybody on the street wakes up one house further along every day, and the person she wants is next door only when the pattern allows, once in the whole song, for about nine seconds.

## What was asked, 23 December 2026 (Josh's words, from the night's brief)

> "I wanted to try overnight. 8 different concepts. They should be completely different… I want each of them to be a fusion of something. As Pharrell Williams likes to talk about it. Reese's peanut butter cup. Something that taking 2 elements and going really deep and
> confidently into each of them… not overdoing it… I want you to try sort of crazy things, interesting things that haven't been tried before. And then instead of giving up when the 1st round originally sounds shit, which always will, going through deep rounds of
> iteration and getting to the point of pure sophistication, really well thought out in every moment. I think the most important part is the intro, and the ending… They should feel momentous, like something you kind of are just hooked immediately."

> "From the lyrics perspective… I think you're making your lyrics too, like, sappy in narrative. Instead of something sort of interesting and direct. And mystical almost."

This one: English change ringing x Midwest emo.

## Where the two touch

A permutation. Six bells ringing changes: each may only swap with a neighbour. A twinkling guitar line is six notes; it changes the same way.

- **A line of the song is one whole pull:** two rows of six and the gap ringers leave after every second row (open handstroke leads: thirteen equal intervals, one of them silent). Thirteen beats, 4 4 5. At 172 a blow is .35 s, about what six heavy bells really ring at.
- **The whole song, from the first verse to the end of the last chorus, is one plain course of Plain Bob Minor:** 60 rows, 30 lines, none twice, and it comes home to rounds by itself. `song/method.py` makes it from the place notation and checks it.
- **She is bell 3 and the other one is bell 5.** They cross in one blow at rows 3, 9, 18, 27, 33, 41 and 55. In a plain course every two working bells *dodge* with each other exactly once (checked: ten pairs, ten dodges): cross, step back, cross, side by side for four rows. 3 and 5 do it at rows 46 to 49, at the back,
  the end of the road, end of the fourth lead. That is the heart of the song, 1:55 to 2:06. The walls she counts before it (three, two, one) are the real distances in rows 43 to 46.
- **Home is not next door.** In rounds 3 and 5 have one bell between them. So when the pattern comes home: "that's all / there's one house between us".
- **The guitars ring plain hunt at twice the speed,** twelve rows, home every third line, so there is a riff that returns under a course that doesn't. Three bells to each guitar, as a handbell ringer has two: hers is on the left, the other's on the right.
- **The bells are in G and the band is in C** (they were in C and F until the song came down a fourth)**:** one place to the left on the circle of fifths. The tower and the street don't agree where home is.
- The order "Don't unpack" says stay ready, don't settle in with those people. In the one place they are side by side it is "Unpack."

## The two worlds, read tonight

**Ringing.** One person to a rope; no tunes; rounds, then changes, then rounds. [Open handstroke leads leave a silent thirteenth place on six](https://jaharrison.me.uk/New/Articles/FittingIn.pdf); [Devon call-change ringers leave none ("cartwheeling")](https://callchanges.cccbr.org.uk/docs/040-getting-started/).
"Look to", "Treble's going", "She's gone" to start, "That's all" when it comes round, "Stand" to stop (from general knowledge: the pages read tonight did not list the calls). [Partials of English bells](https://www.hibberts.co.uk/the-upper-partials-of-bells/). [Change ringing](https://en.wikipedia.org/wiki/Change_ringing).
Outsiders think it is random, or a tune with mistakes in it, or carillon playing, and leave out the gap.

**Midwest emo.** [American Football's own notes](https://lifeoftherecord.com/american-football-notes): one guitar looping in 13 against another in 7 until they met, after Steve Reich; "I couldn't actually count while I was playing"; melodic, not mathy; a drummer who was a trumpet player first and thinks about each
part's mood. [Oral history](https://www.vice.com/da/article/never-meant-the-complete-oral-history-of-american-football/): tracked live in a one-room garage in a week, guitars doubled because there was no bass, vocals last. FACGCE. Almost no effects. Outsiders make it busy; it is pretty first.

## Sounds

- Bells: one real church clock, eight strikes (JarredGibb, CC0, FSD50K 219048, 219050, 219051), taken apart partial by partial, each partial moved to where an English tuner puts it, and made bigger for each lower bell (`soundings/players/bells.py`).
  The first bells were modelled from nothing. A listener heard "a low, resonant keyboard", "a large motor winding down"; `soundings name` gave them 6 in 100 for church bells where two recordings of bells got 60 and 96. These get 78 among them, 66 from the street.
- Tapped guitars: our own, `soundings/players/clean.py`, a plank with two pickups into a small amplifier.
- One knock of oak: USC Red Library "Big Wood Creaks" (CC0), `found/SOURCES.json`.
- Drums, bass, held guitars: the shared players (`banks/README.md`).

## Hook contest

Round 1, twelve hooks, a blind listener ranked **Don't unpack** first ("the one my mouth wants to repeat", "somebody shouting instructions across the street"), then One House, I Ran All Night, Is It You Yet. The hidden pair came out the same.
Round 2, six versions: the call-and-answer one first ("like two people calling across the street… the first gap made me want to answer"), the one ending "is it you yet" second ("the best emotional detail in any of them"). The hidden pair came out the same. The hook is those two joined.

## Listeners

**amber-446, first whole version.** Ranked it over Stay Till the Static (about 75% sure). Good: the hook "stuck very clearly"; the quiet exchange before the heart; the return of the bells with the last lonely call "especially satisfying". Bad: the creaks at the start "sounds a bit like a fart";
"Look to" hummed was a cartoon owl; the bells weren't bells; the big leaps were "yodeling"; heavy chords after the second chorus with nothing moving in them; the tail too long.
Changed: real bells; no creaks and no voice before the bells ("Look to" is for a real singer to say or not); "un" is thrown away with a hole before "pack", and the first chorus stays under the top note until its last line; a tune in octaves over the passing; six seconds off the tail, and at the end the guitar says the six
notes again with the fourth one missing: the house between them.

**willow-426, second whole version (real bells).** "0:00–0:06 grabbed me immediately. It's rather ominous and grand"; "my first association was church bells or a clock tower"; the hook "is the easier of the two hooks to sing back"; best moment the passing, "it feels like the tune has a little secret to tell me";
"I would be particularly sorry to lose the last solitary little call". Second to Stay Till the Static, 70% sure, and for one reason: the voice, "a whistling cartoon character, an owl", every leap the same. The second chorus "substantially the same" as the first; by the last one "I felt I'd heard the main idea enough".

**slate-974, five voices, one chorus alone.** An octave down and by the rules (`singer.py`) first: "the strongest impression of a person making the sound". An octave down with his borrowed gestures second. The first one, high, last: "like a flute or a synthesized whistle". The hidden pair could not be told apart.
For one version the stand-in sang an octave under the page.
Changed with it: the second chorus has two backbeats to a bar; the last begins with only her and the tower, and the band falls back in a line later; the guitars get out of the way of a word.

**yarrow-660, third whole version (voice an octave down).** The passing solo "is probably the most exciting playing in either song. I wanted more of this"; "the opening absolutely got my attention"; the pause before the second chorus "makes the return feel much bigger"; "this one was easier to sing back". Second again, 8 in 10 sure: the voice was "a muted trombone",
"a comic groan" wherever the band withdrew, and the ending with it "almost a caricature of sadness". The first blow of the bells too hard. The second verse drifted.
Measured against Stay Till the Static, whose lead every listener believed sooner: that one lives between F3 and C#5, middle note C#4, is mostly hum (2.9 parts to 1), and leaps more than a third 11 times in 100. So: the whole song a fourth lower (G3 to C5), the voice made the way that one is, no scoops or falls put on;
the iron of the bells at .6; the second verse starts without a drummer. The bells are bigger for it and the guitars less fierce.

**thistle-955, fourth whole version (a fourth lower, mostly hum).** The voice is now "very similar to the voice in" Stay Till the Static. "The opening caught me immediately. There's something genuinely ominous about it." Best, the heart into the last chorus, 2:04 to 2:13: "the moment I most wanted to hear again"; "the last big return feels earned".
The ending: "strange and rather moving. It sounds as though the person has gone away and something in the room is still singing." Leave alone: "the frightening opening, the first big lift, the interruption before the last return, and the long, lonely ringing ending". Still second, moderately sure: "the one I'm more likely to find myself humming later",
the other "the one I'd choose to put on again now". Bad: the chugging bass at 1:45, "wak-wak-wak… a cartoon quality"; the passing before its tune, 1:05 to 1:17, "I was waiting for the song to move on"; note after note entered the same way; the bright edge of the guitar answers.

## Turn two

What the coordinator asked for: 1:05 to 1:17 had to move; the side-by-side moment had to be the place somebody cries; Midwest emo in the drums and the singing; then, after a listener heard all eight openings together (ours eighth of nine: "the agreeable music that follows settles the question quite quickly"), the bells to go on being wrong against the band.

- **Firing.** The pattern now stops, once, for the two of them: between rows 48 and 49, while 3 and 5 are side by side, all six bells are struck together, four times, one to a bar. Ringers do this at weddings and call it firing. Those are the only four square bars in the song; the other
  one sings with her, the same notes, the only time; the other four people in the row (made-up voices) hold the chord. "Un-" sits in the handstroke gap, the thirteenth beat nobody rings on. The 60 rows are still the plain course, in order; it is no longer uninterrupted. ([The ringers' own journal on firing](https://bb.ringingworld.co.uk/issueno/1797): a traditional way of marking special occasions, never spontaneous, and only for a band that knows how; it is done out of rounds, so doing it in the middle of a course is the wish and not the custom. Read in a search summary, not in full.)
- **The bells' other note.** A bell says a minor third over its own note. The right-hand guitar gets those, E flat and B flat against C, until the first chorus, and then it is home. The drummer waits until she has asked whose coat it is.
- **The passing.** The two bells cross at rows 27 and 33, the first blow of its second line and the third of its fifth. So the band comes in on the one, 1:09.5 instead of 1:18, and she says "I said your name" on the other.
- **The guitars leave notes out**: 402 of the 569 the pattern asks for are played. Nothing before she speaks, the first of each three under her, everything after.
- **Walls** are knocked on: three, two, one, each nearer.
- What is new in each section after 0:40: v2 no drummer and the bass has a tune; c2 two backbeats and the neighbour answers through the wall; cross everything stops, then the octaves, then a second guitar a third under; days the tower from underneath, the knocks; dodge only the two bells; unpack everything at once; c3 her and the tower alone, then
  somebody shouting it from the back and a drummer who loses his temper; home the bells in order; last a question, and six notes with one missing.
- **Entries:** nearly every note starts where it is. Eight she means are slid up into, let fall or barely said; five are late. The list is MEANT and LATE in `song/voice.py`.
