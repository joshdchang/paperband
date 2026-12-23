# A singer with words: the plan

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

Made by `python -m soundings.person.who`, from nothing but the free recordings; `him()` is the singer. Two of VocalSet's men, m7 on "ah" and then m6 on "oh", go up and down a chord, about four seconds each. The model is told they are
one man and sings every song straight from that. Straight tone makes `ease`, his usual manner; breath makes `quiet`. No other processing.

**He is nobody.** A take of him (`h1N`, at ease) is at most .48 like anything either man sang or said in words, by a speaker model where two different men are usually .52 and one man in two songs .72. Against the isolated artists
the most is .39. Check a take with `python -m soundings.person.who far A.wav`.

**Tried and lost.**

- *Averaging throats* (three to five men sing the same page, the shape of their mouths is averaged moment by moment). The furthest from anybody by number, and a listener put all three last: "soft and almost blurry", "slightly processed". It takes the grain away.
- *Two men in turn* keeps it. Made from m11 and m4, belting, it beat m11 alone, and the hidden pair tied (`cedar-241`: "a working folk-rock singer in his forties"). Josh had just called m4 "too nasaly and old" and "opera", so that man is gone. The listeners before that had not been asked about age or nose. Always ask, and hide `m4p`.
- *Singing him into being* (the model sings a folk page as him, and that take is the example). Stiff: "a slightly over-rounded, almost instructed way of making the vowels", "somebody demonstrating how to sing a low note"
  (`inlet-608`), behind plain m7, who was sung straight from his vowels. Each time the model copies itself it gets smoother.
- *Belting.* Never again. In raw vowels m4 and m11 have about the most energy of the men from 2 to 5 kHz, and m6 and m7 about the least.
- *People who aren't singers.* Two volunteers from vocadito (CC BY 4.0, folk songs, agreed to public release) gave clear words, but "40 to 50, weathered, more talking than singing" and "hollow and distant": the model copies a phone's microphone as well. VCTK's talkers (CC BY 4.0) were cut and lined up but never sung.
- *Quiet, by who breathes* (`quartz-765`): m7 "24 to 29, warm, low, slightly rough, convincing songwriter"; m6 "23 to 28, clean, young"; "could easily be the same man"; m4 nasal on "home" and "rain".

**What a number can't say here.** The speaker model can't tell that one man's belt and his whisper are the same man (.35, against .30 for two men). It can show that he is nobody; only a listener can say that two manners are one man.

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

**Who bends the notes.** A pitch curve that stops wherever the mouth shuts keeps the words as clear as `score` does (the smear is gone), so everything can be controlled. It should be in a chorus and shouldn't in a verse:
listeners put the curve first in the chorus and the model left alone last (it lost the first "come"), and the other way round in the verse. `perform` does that by itself. Give it `who=` and a told line is sung once by the
model alone and then follows its own pitch: 8 of 10 in the verse, against 7 and 6 without (one listener, one verse).

**A verse hangs one word**, in its last line: "He spends an awful lot of feeling on 'socks'… almost as much as on 'love.'"

**An acoustic chorus**, an octave under the page. Words are held into each other, but one that ends on two shut sounds stops .12 s before the next consonant, so "lights" can have its ts. He goes straight to a high note, with no
overshoot and no shake, and it is no louder than the line round it. A long word is let go of a little early. The first time a line comes he drops its last word; when it comes back he stays on it. This is written from what Josh said
and from the take that lost its ts. **It has not been sung or heard yet**: every listener score above is from before it, and the chorus ones are of the page's own pitch.

**Calling it.** `perform(as_written(TUNE), {"h1": Way(1, "LIGHTS"), "v1": Way(0)}, who=SINGER, spelt=SPELT)`. `Way(sung, hangs, drops, hard, manner)`: 0 is told to one person and 1 is sung; everything left out is read from the page.
Pass the same `spelt=` as the engine gets. `seed=` gives another performance.

**Still wrong.** "moths" is heard as "moss", and "before the lights" comes close to "before lights".

**What he said of `m4p` in the big chorus, 22 Dec 2026:** "he sounds too nasaly and old", "also he starts belting in like astupid opera kind of way", "think accoustic folk". So nobody belts, and a belted example is never used again: full is not loud. An acoustic folk chorus is one man singing at ease in the
middle of his voice, words held, with others close round him singing softly: a third over him, a soft octave up, one beside him. Weight and roughness were the wrong things to choose by. The man is young, in his twenties, and open: warm, out of the mouth and the chest and not the nose. Ask every listener how old he is and whether
he sings through his nose, and hide `m4p` among the clips: a listener who doesn't call him nasal and old is not hearing what Josh hears.

**The young man, 22 Dec 2026** (`quartz-765`, a quiet folk line; the hidden pair tied, and it called `m4p` "quite nasal", "35 to 45", "theatrical, trained-sounding", as Josh did, so it can be believed). First `m7` breathy: "24 to 29, warm, low, slightly rough around the edges, cool, intimate, convincing songwriter". Second `m6` breathy:
"23 to 28, clean, young, direct". "Could easily be the same man", so he is made from those two.

**The young man singing at ease, 22 Dec 2026** (`ember-845`, bare voices, the chorus line held and an octave under the page; the hidden pair tied; `m4p` last, "quite nasal", "a slightly pinched, singing-lesson quality"). First `Z76`, the two young men in turn, straight tone: "warm and fairly open", "natural, understated singing, believable on a record",
"best balance of warmth, melody and ease"; `m7` alone just behind; the breathy, clipped `m6b` "almost speaking", "insufficient lift for a chorus", which is what Josh said of him. Still wrong with the best: "lights hangs there at almost the same intensity throughout. I'd like a little more breath and movement within that note, as if he's singing the words to somebody".

## Takes and finish

`takes.py` picks and joins, `desk.py` finishes. Eleven blind listens on 22 Dec 2026, the clip he called sappy (or that singer's verse) hidden in seven of them; it came last in all seven.

```python
heard = takes.hear_all([wavs], start, lines)          # or takes.hear(sung, sung.piece.lines) for what engine.takes gives
takes.ask([wavs], words="...")                        # one blind listener ranks takes of a line: about three minutes. Any other question: ask(wavs, "...")
v = desk.Vocal(SCORE.N, SCORE.U, kind="folk")         # or "pop"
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
  should be sung by two different men on `desk.harmony(...)`. The preference is slight ("I could easily be responding to a very small difference").
- **On the records** (split, so roughly): a chorus voice is 3 to 6 dB over the band from 500 Hz to 4 kHz and at or under it in all; quiet verses 8 to 12. Verses are nearly mono, big choruses very wide. `desk.over` lays a voice at that level.
- **Not settled:** folk and pop kinds could not be told apart with borrowed layers. Against one raw take of the same man, the finished chorus with two friends came first with moderate confidence, though the listener said of the raw one "the man I want to hear": the friends still move with him "too perfectly", and
  cloud his words a little. Looser timing (`loose`) and less low end were not heard as a change. Next to try: friends sung with their own phrasing, breaths and endings, before anything more is done here.

**What he said of that one, 22 Dec 2026:** "he sounds bored and like he is trying too hard", "he still sounds too singery, like music theatery instead of raw folksy". VocalSet is all trained singers, so none of them is ever raw: the example has to come from people who are not singers, talking. Both at once is what an exercise sounds like, and every example we have is one: a trained singer going up and down a chord. The nearest he has come to liking a man is the breathy `m6b` ("much better"), whose faults were the holes and the thinness, not the manner.
So: the quiet manner with the words held; strength that comes and goes inside a line, never evened out; less tuning; and the way Josh himself moves when he hums, which is the only singing we have by somebody who means it. Ask a listener "does he mean it, is he bored, is he trying?" and hide `h1N-Z76` among the clips.

## Who makes what

| Part | Files | What it has to do |
| --- | --- | --- |
| Engine | `soundings/person/engine.py`, `words.py`, the `sing` command, setup, tests | Any song's page in, that singer's stems out: every English word, split over notes as the page splits it. Takes kept and never sung twice. Also ready for a Mac's graphics chip |
| The man | `soundings/person/who.py`, the example it makes | One made-up folk singer, the same man in a whisper, talking and full voice |
| Phrasing | `soundings/person/phrasing.py` | How each word is sung: when, how long, how it bends, how hard, where he breathes, which one hangs |
| Takes | `soundings/person/takes.py`, `desk.py` | Many takes of a line, faults thrown out, the best pieces joined, and the way a close pop vocal is finished |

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
