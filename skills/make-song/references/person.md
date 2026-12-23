# A singer with words: the plan

**What made the made-up man robotic (23 Dec 2026, blind listen `vale-102`):** not the model's sound-maker (a real singer put through it alone is taken for the untouched singer, 9 and 9 out of 10) and, by measurement only, not our finish (whole desk on a real voice leaves his vowels as they were). It is what we gave the model: an example cut from two men in turn (2), our phrasing that cuts words short (2), singing high and lowering it with a longer throat (3), a new go and seed for every line (3). A real person's own timing and pitch, his own voice as the example and one long go got 7. **The finish had one fault of its own, and it was the chest:** `vocal.forward` held a low voice (middle note 49) against records sung nine semitones higher, in Hz, and took 10 dB off his first harmonic (-8 to -18 under the whole; the records' own is -5 to -13). Now the low end of the records is moved to his notes first, and it stays at -8.

Started 22 Dec 2026. He asked: "what can we do here now if you spawn a ton of subagents or had a lot of time, no external deps? like to make software
that sounds like a general folksy male singer with as high quality as elias hix".

**What he has said so far.** Of the first test (a woman, `h1-f2-score-2026`): "the voice sounds realistic so it will be good for testing i guess. but i
would love a male voice that sounds like elias hix", then "even though it is somewhat realistic, it is very sappy and the phrasing is weird. it doesn't
sound cool like a billy eilish". Of Elias Hix: he "lets exactly the right words sort of hang, hauntingly, and then flow beautifully into the guitar"; "warm".
Of phrasing generated from three songs' statistics: "creepy". Of a voice from an older model: "deep in uncanny valley".

**What we are making.** A man who does not exist: low, warm, close to the microphone, offhand, folk and indie, words half thrown away and one now and then
left hanging. As good as the records he loves. Not a copy of anybody.

## Rules that do not bend

- **Nobody's voice is copied.** No recording of Elias Hix, Billie Eilish or any other artist is ever given to the model as an example, trained on, or matched
  by ear or by number. The isolated voices in `/home/t3code/Music/Soundings/lab` (read only) are *measured* for behaviour: when a word lands, how long it is
  held, how it is let go. Never for the sound of the voice. They never leave this machine and never go to a listener.
  The one level that is matched is how such records are balanced, in a few broad bands, and only to the middle of several of them (`vocal.RECORDS`), never to one man's.
- The model's own English and Chinese examples (`SoulX-Singer/example`) are cut from famous records. Never use them as a voice.
- Josh's own takes in `private/takes` stay on this machine. They may be measured. Turning one into the new singer's voice is allowed here, never sent to a listener.
- Voices to start from: VocalSet (CC BY 4.0, credit it), or anything else free for commercial use whose singers agreed to it.
- Nothing here is judged by a number alone, and no count or threshold stands in for "good". A blind listener judges; he decides.

## What exists

Everything is in `/home/t3code/.cache/soundings-voices` (W), outside git. SoulX-Singer (Apache 2.0) through audio.cpp, on the processor.

- `W/run.sh SECTION VOICE score|melody SEED [STEPS] [key=value ...]` sings `W/SECTION.json` with the example `W/refs/VOICE.wav` + `.json` into `W/out/`. About
  75 s for a 13 s chorus. **Always sing through it**: two at a time on the whole machine, and it waits its turn. 8 steps is a quick sketch, 32 is real.
- `W/make.py SECTION..` writes the song's words and notes for it (`cool`: an octave down, late, let go early, one word hangs). `W/over.py` lays takes over the real band, all alike. `W/true.py` says how far each note is from the written one.
- `W/make.py`, `ref.py`, `refs2.py` made the examples: `f1 f2` women, `m1 m6 m7 m10` men singing plainly, `m1b m6b m7b m10b` the same men breathy. `W/vocalset/*.parquet` is the whole set, with spoken, very soft and creaky recordings too.
- `W/stems.py` puts takes into a copy of the song (`songs/before-the-lights-come-on/tries/voice`), which then mixes as usual.

**Known.** The model takes its *manner* from the example as much as its tone: a trained singer being careful with a nursery rhyme gave a careful, sappy chorus.
`score` lets it phrase by itself: clear words, believed by two listeners of two, too even. `melody` follows a pitch curve exactly (within .3 of a semitone), but
the curve we gave it was measured from a hum with no gaps for consonants, and the words smeared ("mon", "the slide"). A curve that stops where the mouth closes has not been tried.

**First listen, 22 Dec 2026.** Two listeners, seven clips, asked cool or sappy. Both put `h1c-m6b-score-5` first (9 and 8.5 of 10: "a man around 30, a practiced but fairly unshowy indie folk
singer who writes his own material", "somebody singing quietly to themselves and letting you overhear it") and the woman he called sappy last (2 and 3), so they hear what he hears. The same man singing plainly: 4 and 4. So the
example's manner and the late, short words are most of it. Still wrong with the winner: the second "lights" (11 to 12.5 s) "a soft, pretty, almost sighing sound", and the last "on" of the first line settles into a smooth hum: "I'd love him to lose
interest in that word halfway through singing it". `m1b` is as offhand but swallows "the"; `m7b` curls the last "on" and turns soulful; `m10b` sounds put on. Loud breaths before a line sound "deliberately dramatic".

**What he said of that winner, 22 Dec 2026:** "much better, but this is maybe too subtle and kinda breaks weirdly. i want it to feel more full and less amateur, like elias hix on a chorus or noah kahan or such". And a few minutes later: "this one sounds like he is just basically talking". The listeners called the same thing cool, so "cool" was the wrong question on its own: ask next time whether he is *singing*. So the quiet man is right for a verse and wrong as a chorus. A chorus opens: higher, in full chest voice, words held into each other and not chopped, the same
man stacked beside and above himself, and finished like a record. "Breaks weirdly" is to be found and fixed (the silences between cut words and where the voice cracks), not covered with reverb. The records to measure for how a chorus is sung full are the isolated voices of the songs he loves, as before; nobody's voice is copied.

**The man for a chorus, 22 Dec 2026** (`amber-341`: nine men, one folk line, full voice, no band; asked whether he is singing out, from the chest, and makes records). The hidden pair tied, so it can be believed. First `m4p`: "a strong, rounded oh...
real weight behind calling your name", "a little roughness and urgency". Second `m11p`: "full and quite direct, with a good earthy opening". `m6`, who won when he was quiet, is seventh when he is loud: "gets quite narrow when it should be filling out". `m10p` is theatre. What the best one still gets wrong: "brighter and narrower as he climbs",
and the last line "feels like he's neatly finishing an exercise when it ought to feel like the emotional payoff".

## The man

Made by `python -m soundings.person.who`, from nothing but the free recordings; `him()` is the singer. One young man who is not a singer, speaker 363 of VCTK (CC BY 4.0), 22, from Toronto, talking in the four sentences where he sounds awake
(310, 195, 398, 325), played at .94 of his speed so that his whole throat is that much bigger. He has one manner. His talking is left as dull as the booth: the record's balance goes on afterwards (`vocal.forward`).

**What each stage does to a man, 23 Dec 2026.** How sure one blind listener was of a living man, 0 to 10. A licensed singer (VocalSet) is the untouched one; the listener's hidden pair tied every time. One listener a round, so a point either way is nothing.

| | human | full | listen |
| --- | --- | --- | --- |
| the real singer, untouched | 9, 9, 8, 9, 9 | 8 | all five |
| the real singer through the model's sound-maker alone | 9 | | `vale-102` |
| his pitch and timing, his own talking as the example, one go | 7, then 5 | | `vale-102`, `slate-901` |
| his pitch and timing, **the new man** | 6 | | `slate-901` |
| the new man, from the page, one go | 4, 4, 3 | 7 | `ember-735`, `vale-303`, `heath-979` |
| bends drawn from the way Josh hums | 2, 3, 3 | 6 | `vale-102`, `vale-303`, `slate-901` |
| every line its own go and seed | 3 | | `vale-102` |
| sung three high, lowered with a throat 6% longer | 3 | | `vale-102` |
| two men in turn as the example | 2 | | `vale-102` |
| the old man, all of that together | 2, 2 | 4 | `ember-735`, `heath-979` |

So the voice was put right, and **what is left is the performance**: the same man is 6 when he follows somebody who really sang it and 3 or 4 when he has only the page. "Stay till the static should feel like one continuous expenditure of breath… I can hear the individual syllables being placed."
Nothing written down has moved that: words joined, a softer t in "static", other seeds, more weight on the words that matter (`vocal.weigh`, 1 dB between big and little words before, over 2 after) and two soft layers were not heard as more human. What would: somebody sings it once, and he follows that. Don't write more rules.

Still wrong with him: he is taken for 40 to 50, "low, restrained, plainspoken", and he is meant to be in his twenties. The same sentences played at 1.06 are "30 to 40", "slightly nasal", full 5 to 6 and too like the man who talked.

**He is nobody.** What he sings, against 363 talking: .21 to .28 (two strangers are usually .21, one pair in twenty over .41). At .98 of his speed it is .44 and at 1.06 .45, which is too like him. Against the isolated artists the most is .28.

### Before him: two men in turn

**What two blind listeners said, 22 Dec 2026, before the balance was added** (the hidden pair tied both times).

- `inlet-714`, the first chorus line bare, ten takes. 363 alone first: "sounds like he's actually asking somebody to come along", 23 to 29. 245 alone second and third, as the hidden pair: "very easy to picture him sitting down and singing this", 19 to 25. The pairs of 345 and 363 "slightly hollow"; 364 and 345 with 364 "polished";
  345 changes voice on the way. The trained man Josh turned down (`Z76`): "pushing", 30 to 40.
- `pine-862`, the whole first chorus, finished as folk. 363 and 245 in turn, in either order, moving the way Josh hums (`perform(moves=Gestures())`), clearly first: "raw", 19 to 25, "convincingly one singer", "I would listen on". The same man on the page's own notes second. `Z76` last: "trying too hard", "over-singing", "performing a character".

**The two of them were nobody, in this order.** Two takes of that chorus against all 47 men of VCTK talking (two different men: usually .21, one pair in twenty over .41; one man twice: .94):

| | like 245 | like 363 | nearest of the 47 |
| --- | --- | --- | --- |
| 363, 245, 363 | .13 to .21 | .21 to .22 | a man he isn't made of, .30 to .32 |
| 245, 363, 245 | .32 to .40 | .01 to .08 | **245** |

(Two ways of reading the sound for the same model, hence the ranges.) A man sung from his own sentences alone comes out .40 to .61 like himself talking, and nearest to himself, for every one of the likeliest talkers but 334, so the test does see a copy. The order with two sentences of 245 leans to him: use the other. Against the isolated artists the most is .33.

**Where these two speak up.** 245 never does: of 279 sentences the highest sits at midi 46. 363 does, at 50 to 54: "The figures are bad, but not that bad" (310), "Why is he not fighting for the Union?" (195), "I didn't really expect to be called up" (150), "I'm really looking forward to seeing the fight" (398). VCTK is read aloud in a booth, so nobody calls out in it.

**Tried and lost.**

- *Trained singers* (VocalSet), whatever they were doing. Straight, breathy or belting, one or two in turn: "too nasaly and old", "astupid opera kind of way", "he sounds bored and like he is trying too hard", "too singery, like music theatery instead of raw folksy". An exercise sounds like an exercise.
- *Averaging throats*, the shape of three to five mouths averaged moment by moment: "soft and almost blurry". It takes the grain away.
- *Singing him into being* (a take of him becomes the example): "a slightly over-rounded, almost instructed way of making the vowels". Each time the model copies itself it gets smoother.
- *Volunteers singing into their phones* (vocadito): "hollow and distant". The model copies the microphone as well.

**Four records he sent for this, 22 Dec 2026** (Forrest Nolan "thank you i guess", West 22nd "Time Machine", Quarters "Blue Copper", Elias Hix "Something You Keep Around"): "I don't want you to copy any individual singer, but looking deeply at the patterns and structures of the audio they produce can help you find a triangulation that will get us much closer to a sound that is incredibly compelling". Split on this machine, whole songs, beside our best take so far (`W/measure.py`, `W/balance.py`; only what all four share is used):

| | the four | ours, an octave under the page |
| --- | --- | --- |
| middle of the voice (MIDI) | 56 to 60 | 50 |
| 2 to 4 kHz, under the whole | -17 dB, all within 1 dB | -40 |
| 4 to 8 kHz | -24 to -26 | -43 |
| harmonic over noise (more is cleaner) | 12 to 16 dB | 21.5 |
| length of a note | .21 to .30 s | .54 |
| share of the voice that is held notes | .26 to .64 | .91 |
| loud against soft | 8 to 18 dB | 5.5 finished |
| one note to the next | 1.5 to 3.6 dB | .9 |
| scoop into a note after silence | .03 to .15 semitones | .35 |

So "bored" and "singery" are one thing: a man kept down where nobody opens his mouth, with a booth's dull sound, holding everything at one strength. They start straight on the note, say it, let it go, and mean one word more than the next. What was done: the song goes up three semitones; `vocal.forward` brings his vowels to the balance those records share; `tune` and `ride` nearly off; (the example got the same balance too; see below).
Six semitones up was too many: "a real tug", "makes me believe the second come on", but "androgynous", "almost girlish" (`quartz-413`; the low one "the closest to the young man I pictured… slightly resigned"; `Z76` last again, "performing the line"). **What works, `fjord-311`** (hidden pair first and second, `Z76` last, "by far the most singery"): the plain example, sung six semitones up, brought down three with a throat 6% longer (`vocal.move(size=1.06)`), then `forward` .75: "raw", "close, warm and reasonably full", "a genuine pleading quality", "early to mid-20s", "I'd believe the guitar and I'd stay for the verse". It beat the same men an octave under the page and dull, who had won `pine-862` an hour before ("sleepy", "covered and somewhat muffled"). The balanced example gave "a rough catch" and an edge, so the balance goes on afterwards and not into the example. So the song goes up three, not four. Still wrong: the second "come on" "needs to cost him a little more", the middle of "lights" goes still, and the last breath "sounds pasted on" (breaths are 7 dB lower since).
He is still softer in the throat than any of them, which no equaliser changes: that has to come from how he is sung, and Josh singing it once is the best source of that there is.

## Phrasing

`perform(lines, meant)` in `soundings/person/phrasing.py`. Every word of four records he loves was timed on this machine (the transcript, then the place of each letter, then pitch and loudness), and verses
were kept apart from choruses. Reasons, with what they were read from:

- **Telling and singing are made of silence.** Inside one breath the verses of War are voice for 55 to 70% of the time, with two holes a second. Its first chorus is 98%, with a hole every ten seconds, and
  14 semitones higher. Paper Teeth is sung from the start: 89 to 95% in most verses. So a verse leaves a hole in front of the word that matters; in a chorus only the mouth makes a gap. The holes are never inside a word.
- **Little words are thrown away by length first.** In the verse of Feels Like they fill a third of their time, in its chorus three quarters. They are 4 to 8 dB under the word they lead to.
- **Late means 10 to 50 ms, and only for the words that matter.** Little words are on time or early. Later than that is a mistake and not a manner.
- **The word that hangs is the one with a hole after it**, where the band answers. The others are not long. A word that shuts ("socks") can't hang: it loses its k and s.
- **A big word is come to from somewhere.** In half of those on Paper Teeth, and 4 in 10 in the chorus of Feels Like, the first moment of the vowel is still 1 to 4 semitones below; some start on the higher note before and come down inside the vowel.
  In the verse of Feels Like almost none do.
- **A line comes back with other lengths, at the same times.** One word of Feels Like is 1.4 s the first time and .8 the next three; where it lands moves by 20 ms.
- **The end of a line fades.** The last word is 15 dB down when it stops.

**What `perform` does with all that, since 23 Dec 2026: very little.** Holes, dropped words, a hanging word and a bend for every note were written from this list, and were heard as "words stopped early", "assembled", "slippery" (2 and 3 out of 10 for a living man; the page's own notes 4). They are deleted.
It joins lines sung on one breath, holds each word until the next one's mouth closes it, lands the words that matter 10 to 50 ms late, and says which words he leans on (`hard`), which `vocal.weigh` puts back after the finish has evened them out. The list stays true of singers, and is for judging a take by.

**Calling it.** `perform(as_written(TUNE), {"h1": Way(1), "v1": Way(0)}, spelt=SPELT)`. `Way(sung, hard, manner)`: 0 is told to one person and 1 is sung; everything left out is read from the page. Pass the same `spelt=` as the engine gets. `seed=` gives another performance.
He sings up to 40 seconds in one go (`engine.LONGEST`). Ask for several seeds and take one whole: joining them puts back what one go took away.

**Still wrong.** "moths" is heard as "moss", and "before the lights" comes close to "before lights".

**What he said of `m4p` in the big chorus, 22 Dec 2026:** "he sounds too nasaly and old", "also he starts belting in like astupid opera kind of way", "think accoustic folk". So nobody belts, and a belted example is never used again: full is not loud. An acoustic folk chorus is one man singing at ease in the
middle of his voice, words held, with others close round him singing softly: a third over him, a soft octave up, one beside him. Weight and roughness were the wrong things to choose by. The man is young, in his twenties, and open: warm, out of the mouth and the chest and not the nose. Ask every listener how old he is and whether
he sings through his nose, and hide `m4p` among the clips: a listener who doesn't call him nasal and old is not hearing what Josh hears.

**The young man, 22 Dec 2026** (`quartz-765`, a quiet folk line; the hidden pair tied, and it called `m4p` "quite nasal", "35 to 45", "theatrical, trained-sounding", as Josh did, so it can be believed). First `m7` breathy: "24 to 29, warm, low, slightly rough around the edges, cool, intimate, convincing songwriter". Second `m6` breathy:
"23 to 28, clean, young, direct". "Could easily be the same man", so he is made from those two.

**The young man singing at ease, 22 Dec 2026** (`ember-845`, bare voices, the chorus line held and an octave under the page; the hidden pair tied; `m4p` last, "quite nasal", "a slightly pinched, singing-lesson quality"). First `Z76`, the two young men in turn, straight tone: "warm and fairly open", "natural, understated singing, believable on a record",
"best balance of warmth, melody and ease"; `m7` alone just behind; the breathy, clipped `m6b` "almost speaking", "insufficient lift for a chorus", which is what Josh said of him. Still wrong with the best: "lights hangs there at almost the same intensity throughout. I'd like a little more breath and movement within that note, as if he's singing the words to somebody".

## Takes and finish

`takes.py` picks and joins, `vocal.py` finishes. Eleven blind listens on 22 Dec 2026, the clip he called sappy (or that singer's verse) hidden in six of them; it came last in all six.

```python
heard = takes.hear_all([wavs], start, lines)          # or takes.hear(sung, sung.piece.lines) for what engine.takes gives
takes.ask([wavs], words="...")                        # one blind listener ranks takes of a line: about three minutes. Any other question: ask(wavs, "...")
v = vocal.Vocal(SCORE.N, SCORE.U, kind="folk")         # or "pop"
v.section(lines, heard, dict(up=[..], up2=[..]), full=1, order=[names, best first], want={(8, 8): name})   # full=.1 and no layers is a verse
v.save("build/parts")                                 # lead.wav is the WHOLE vocal in stereo: silence for the song's doubles, throw=None, no hall and near on lead, no TONE["lead"]
```

- **Nothing measured chooses a take; a listener does.** Six takes of two lines, two listeners each, nine measurements fixed beforehand (clear words, pitch, brightness, evenness, lateness ...). The listeners agreed on the best take of one line and the
  worst of the other (.37 and .77 over all six). No measurement can be trusted for it: the one that pointed the same way both times was how little of the line is voiced, and nine tries on six takes will find one of those by chance.
- **Faults can be measured.** A reader that writes down only the letters it hears (wav2vec2, Apache 2.0) finds a swallowed "the" that Whisper fills in by itself; a word is called wrong when both miss it. It found the loose "ts" both first listeners heard (105 ms of nothing before it;
  `mend` pulls it in). It also called one word wrong in a take two listeners put first and second, so a listener's first choice is believed over it. A word wrong in every take is the line's fault: change the line, don't sing more.
- **Joins in the gaps can't be found.** Seven in one verse, and nobody could point to one. Joined and finished came first, finished second, joined third (tied with its hidden copy), one raw take last.
- **Raw takes are 20 to 30 cents off their notes on average** (three men, one chorus), mostly sharp in the takes looked at note by note. Tuning leaves 5 to 9, and his bends and shake stay.
- **The finish turned "demo" into "closest to a finished record"** on the same take. What does it: words evened by hand first (a line that steps back is brought up as a line), three gentle compressions, a little warmth, s's softened twice.
- **Air over 12 kHz doesn't matter.** None, some and 8 dB more were the same clip to a listener.
- **Copies of him are not people.** Harmonies borrowed from his own doubles: "several copies of the same mouth", "hollow". Two other men singing the harmony softly, and no doubles, came first; with two doubles and an octave added, second; the copies came behind him alone. So `up` and `up2`
  should be sung by two different men on `vocal.harmony(...)`. The preference is slight ("I could easily be responding to a very small difference").
- **On the records** (split, so roughly): a chorus voice is 3 to 6 dB over the band from 500 Hz to 4 kHz and at or under it in all; quiet verses 8 to 12. Verses are nearly mono, big choruses very wide. `vocal.over` lays a voice at that level.
- **Not settled:** folk and pop kinds could not be told apart with borrowed layers. Against one raw take of the same man, the finished chorus with two friends came first with moderate confidence, though the listener said of the raw one "the man I want to hear": the friends still move with him "too perfectly", and
  cloud his words a little. Looser timing (`loose`) and less low end were not heard as a change. Next to try: friends sung with their own phrasing, breaths and endings, before anything more is done here.

**What he said of that one, 22 Dec 2026:** "he sounds bored and like he is trying too hard", "he still sounds too singery, like music theatery instead of raw folksy". VocalSet is all trained singers, so none of them is ever raw: the example has to come from people who are not singers, talking. Both at once is what an exercise sounds like, and every example we have is one: a trained singer going up and down a chord. The nearest he has come to liking a man is the breathy `m6b` ("much better"), whose faults were the holes and the thinness, not the manner.
So: the quiet manner with the words held; strength that comes and goes inside a line, never evened out; less tuning; and the way Josh himself moves when he hums, which is the only singing we have by somebody who means it. Ask a listener "does he mean it, is he bored, is he trying?" and hide `h1N-Z76` among the clips.

## A real person's own recording

`soundings sung` (`person/himself.py`) for finding his best tries and laying them over the band; `person/leaning.py` for making him mean it. The song's file, `loops/SONG.sing.json`, says what the words need:
`"words": {"went": 3, "that": -0.5}` in dB, `"moved": {"at a": -0.07}` and `"held": {"goes": 0.12}` in seconds.

What seven listens said about Josh singing eight lines of Static at a laptop, late at night:

- **Leave him alone in the middle.** Everything done to the whole of his voice (all of its timing, all of it sung again by the model, a heavier hand on its colour) cost more than it gave. His own sound had 9 for a real person, and that is what people
  liked.
- **What he didn't give, two more of him give at the sides.** The same model that makes a poor lead makes a good double: the example is a few seconds of his most open words with the records' balance, 2.5 dB under him, only in the choruses.
- **A word moves only if it is more than a tenth of a second out,** and then the words after it have to be looked at: squeezing "the" swallowed the "of" before it.
- **Breath goes down, never out.** At -18 dB nobody mentions it. At -24 one listener missed "the feeling that he is there".
- Listeners can't hear small changes to a voice, so a win by one listener on a small change is nothing. Hide the version he has twice and ask again.

What no tool gives him is a louder take: a loud one can be made soft and a soft one can't be made loud.

## Something else in place of the hum

Tried on 23 Dec 2026 for a stand-in lead with no real words, on fifteen seconds of The Shape of a Deer, each time blind against the hum (`close.lead`) with one clip there twice. One listener a round, scores out of ten for "a person". None was better enough to use.

| Tried | It | The hum | What was said |
| --- | --- | --- | --- |
| A tune joined out of a made-up person's recorded vowels, with soft consonants | 1 (man), 2 (woman) | 1, liked best | "cartoonish"; softer vowels changed nothing |
| The hum's line sung again by the model (`engine.again_as`) as a woman and as a man | 1, 1 | 3, liked best | a bowed, nasal instrument; the two couldn't be told apart: a wordless hum leaves the model nothing to be a person with |
| The hum untouched, those two at its sides, 10 dB under: a verse | 2 | 2, liked best | "a little comic" |
| The same: a chorus | 3, liked best, barely | 2 | the listener wouldn't claim the singing itself was different |
| The hum shaping each long note, lips closed, open, closed (two strengths, then the shut layer stepping back) | 2 | 2 | nobody could tell them apart, though they had asked for it |

Every listener liked how it is phrased, and none believed the sound. Choirs of single syllables did win (`voice/people.py`): 5 against 2 and 1.

## Real words on the hum's line (`voice/worded.py`)

What worked, the same night, on Put Your Ear On It and The Shape of a Deer: the model is given the words and the hum's own pitch, timing and loudness, and nothing is moved afterwards. Twelve blind listens, one listener each, the hum there twice every time and always tied with itself. A person / would play it again, out of ten.

| Passage | The man (tenor, an octave under the page) | Others | The hum |
| --- | --- | --- | --- |
| Verse into chorus | **6.5 / 8** | a woman (treble) 4 / 6; the same, bending the notes herself 5 / 7 | 0 / 5 |
| The same, sung in one go | **7 / 8**; in two goes 6 / 7 | a line said whole and bent (`voice/line.py`) 7 / 5: "I wanted the voice to start singing" | 1 / 6.5 |
| Bridge into the last chorus | **7 / 7** | the same with a woman singing beside him 6 / 6 | 1 / 5 |
| The same again, sung in one go | **7 / 8**; in two goes 6 / 6 | | 1 / 6 |
| The Shape of a Deer, verse into chorus | **6 / 7** | a deeper man (deep) 6 / 7, no telling them apart for sure | 1 / 5 |
| The Shape of a Deer, last verse into last chorus | **6 / 7** | | 2 / 5 |
| One House to the Left, verse into chorus | **7 / 8** | a woman (alto) 4 / 6; said and bent, a whisper 3 / 3 | 1 / 5 |
| One House, the whole song: chorus into verse two; the loudest part into the end | **7 / 8**; **8 / 8** | | 2 / 5; 1 / 5 |
| Lower When You Leave, verse into chorus | 7 / 6 | **a woman (girl) 7 / 7**: the page lies high, 62 to 76; said and bent, a whisper 6 / 3 | 1 / 6 |
| Lower, the whole song: verse two into the second chorus; the last chorus into the end | **7 / 8**; 6 / 7 | the girl, whole: 5 / 7, "nasal, childlike" in the second chorus | 1 / 4; 3 / 6 |
| Glitter in the Milk, verse into chorus, two listeners | 5 / 7; 5 / 7 | a woman (girl) 4 / 6; a younger man (boy) 5 / 7; a low woman (alto, an octave down) 4 / 6; a whisper 6 / 4 | 1 / 7; 0 / 5 |

On Put Your Ear On It (page 62 to 76) every listener took him for a young woman in the choruses, and most in the verses too; on Deer (60 to 72) both heard a man of about thirty, "talking to somebody", whose choruses follow the notes more than they mean them. Still wrong: where the line is high for him he sounds younger, and more like a woman, than in the verse; two goes make two people, so a go now runs on until the song rests. A small word on a sixteenth is lost even when it turns the line round ("don't unpack" was heard as "don't pack"): give it a quarter of a second and its sounds. Glitter stopped under 6 with all four people. Both listeners lost words in the same places ("for strangers", "glitter in the milk", on notes of an eighth of a second or so); probably that, and not who sings, is what to change first.

**Another example does not cure the change of register.** Two new made-up examples that themselves go from low to high were tried on One House's verse into chorus, because a printed voice says his low lines and his high ones are less alike (.57) than with an example sung low (.66). One blind listener, today's voice there twice and tied with itself; one person all through / human / play again: today's **8 / 7 / 8**, the low one 8 / 5 / 6, the low-to-high one 9 / 6 / 7. It holds together a little better and is believed less, its words slurred. So today's stays, and the measure alone would have picked wrong. What the listener hears at the change is air: high up he goes "airier", "younger", "almost feminine".

Measured, it is not air: his noise under the notes is the same high and low. He gets thinner, 2 to 5 kHz 4 to 5 dB down at the top on One House. Giving that back by equaliser, only on high notes (+2.5 dB there, the bottom harmonic 1.5 dB less), was heard by nobody: three clips, all 8 / 6 / 7, "effectively identical". It has to be in how he sings, not in the desk. Nor is it the engine's `guidance_scale` (3): 1.8 and 4.5 beside it, 3 there twice, all four 6 / 6 / 7, "extremely subtle".

**Sung lower and slower, then played faster** (four semitones; his example slowed as well, or not) is the only thing that made him more one person, on the measure (neighbouring registers .80 to .85 and .71, from .72 and .54) and to a listener: 8 and 8 against today's 7 and 7. It still lost. Human 5 and 6 against 6 and 7, play again 6 and 7 against 7 and 8: "more nasal throughout", "more consistently feminine", "pinched"; "I prefer the warmer, more masculine texture in the verse". Read a point either way as noise: today's own two copies were a point apart.

Seven ways tried on that passage (two examples, the equaliser, two guidances, two tapes), one listener each: the three that joined his registers were believed less, the rest changed nothing or were worse. What does help is the key, below. The other thing listeners name now is sameness: "remarkably even, slightly mechanical articulation" in the verse, four LEFTs with "a very similar attack each time".

### Move the song, not the singer: he is somebody else when it lies high

She found it on The Dead Sing Bass, he was tried the same day. Same tune, same words, same person, one number changed (`down=`), sung afresh in the new key; no tricks afterwards. Voice over plain chords, a verse into its chorus in one go, every key heard twice, there and back, by a fresh listener who knew nothing. One person all through / human / play again, the middle of the two:

| Passage, and what he sings where it is now | Where it is now | 3 semitones lower | 5 lower |
| --- | --- | --- | --- |
| Put Your Ear On It, two listeners, 48 to 62 (already a tone under where it was written) | 5 / 4.5 / 5.75 | **7.5 / 6.5 / 7.5** | 8.25 / 6 / 6.5 |
| Glitter in the Milk, two listeners, 50 to 64 | 5.5 / 5 / 5 | **7.5 / 6 / 7** | 7.75 / 6 / 6.25 |
| One House to the Left, one listener, 43 to 57 | 7 / 5 / 5 | 9 / 6 / 6 | 9 / 6 / 6 |
| Lower When You Leave, the last chorus into "A pound says", one listener, 51 to 65 | **8 / 7 / 7** | 6 / 6 / 6 | 5 / 6 / 6 |
| The Dead Sing Bass (her; play again only, from its NOTES) | 4.5 | 6.75 | 8; then five against seven down 7 and 8, one person 6 and 8 |

- **It holds on three songs of his four.** Five listeners of five put today's key last there: "a young woman seems to enter" became "a man in his late twenties, perhaps early twenties in the chorus". Nobody heard him bored or growling for being low, but five down was "a little disengaged" on Put: three was liked best on Put and Glitter, and One House couldn't tell three from five.
- **It fails where he is heard as a woman from the start.** Lower's last chorus stays high the whole time. Where it is, he is one young woman; lower, the first word of each phrase is a man and the held notes still aren't. So try the key on the passage, with ears. Lower is not a law.
- **There is no height at which he breaks.** All five of his songs, his notes sorted by height, how alike they are by voiceprint: he drifts a little with every step, .60 four semitones apart, .46 at six, .25 at an octave; she .40, .33 and .17. Five men who exist (VocalSet, measured only) are .54 to .60 at six and .46 to .52 at an octave. He changes about twice as fast as people do.
- **The voiceprint does not choose the key.** Low half against high half barely moved (Put .45 .55 .52, Glitter .57 .53 .54, One House .62 .67 .68) where listeners heard 2 points and more.
- **For the next song:** before the band is built, sing the verse into its chorus over plain chords where it is written, three and five lower, and have that heard there and back. In the keys liked best his top note was 59 on Put, 61 on Glitter and 54 or 52 on One House; he talks at 44. Hers was 70; she talks at 50. So no one number is the ceiling. Whether verse and chorus should lie closer together is still nobody's finding.

**The room (`voice/people.py`), with four more people in it.** The bank went from 101 syllables by five people to 277 by nine: a high light man, a rough one, a girl, an old woman. Nobody in it is like their own talker (.22 at most). One blind listener each, today's there twice and tied with itself. The choir, recorded people / different people / play again: before 3 / 5 / 6, more syllables in the old seats 4 / 6 / 6, **the new people in seats of their own 4 / 6 / 7**, not surely apart from the last; `people.SQUARE` is that. The quartet: 2 / 5 / 4 before and after, the new bank liked a little better, so `people.CORNER` sits as it did. Neither would be taken for a recording: held chords stand still ("like an organ being switched off"), and the bass starts every syllable alike. Keep them under a band, and don't leave the quartet bare.

## Who makes what

| Part | Files | What it has to do |
| --- | --- | --- |
| Engine | `soundings/person/engine.py`, `words.py`, the `sing` command, setup, tests | Any song's page in, that singer's stems out: every English word, split over notes as the page splits it. Takes kept and never sung twice. Also ready for a Mac's graphics chip |
| The man | `soundings/person/who.py`, the example it makes | One made-up folk singer, the same man in a whisper, talking and full voice |
| Phrasing | `soundings/person/phrasing.py` | How each word is sung: when, how long, how hard, where he breathes |
| Takes | `soundings/person/takes.py`, `vocal.py` | Many takes of a line, faults thrown out, the best pieces joined, and the way a close pop vocal is finished |

## Working on it

- Four people share this checkout. Edit only the files in your row; a change you need elsewhere goes in your report. Commit small, explicit paths, straight to `main`,
  and push. Never stash, reset or check out over anything. `songs/stay-till-the-static/film`, `soundings/video` and `skills/make-music-video` belong to somebody else.
- `. .venv/bin/activate`. New packages only if they are free for commercial use and run on a Mac too; add them to `pyproject.toml`. Big files go in W, never in git or `/tmp`.
- The machine is shared: `nice`, `timeout`, six threads at most outside the queue. Tests: `T3_ALLOW_LOCAL_TESTS=1 timeout 300 /home/t3code/bin/t3-test -- .venv/bin/python -m pytest -q tests/test_x.py`, only the files you wrote or broke.
- **You can't hear.** To have something listened to: lay takes over the band alike with `W/over.py`, run `soundings audition 0 14 A.wav B.wav ...` from the song's folder (it hides one twice), replace the paragraph
  in the printed `brief.txt` that begins "The lead voice is a stand-in" with the question you are really asking, then start one fresh listener with `delegate_task`: provider `codex`, model `gpt-6.3-astra`,
  `reasoningEffort` `medium`, title and task exactly as printed and nothing added. Always hide `h1-f2-score-2026` among them: he called that one sappy, so a listener who likes it best is not hearing what he hears.
  Never send a listener a reference recording or anything of Josh's.
- Send him nothing and publish nothing. The coordinator does that.
