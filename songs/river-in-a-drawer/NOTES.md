# River in a Drawer

**The idea:** two sisters play a clapping game that gets faster every time round, and the rule, "don't you miss me", is first a rule, then a plea, then a question; at the end one pair of hands goes on with the pattern and there is a hole where the other hand should be.

**He asked for:** "8 different concepts. They should be completely different… I want each of them to be a fusion of something… Something that taking 2 elements and going really deep and confidently into each of them… not overdoing it… I want you to try sort of crazy things, interesting things that haven't been tried before… going through deep rounds of iteration and getting to the point of pure sophistication, really well thought out in every moment. I think the most important part is the intro, and the ending… They should feel momentous, like something you kind of are just hooked immediately."
And on words: "I think you're making your lyrics too, like, sappy in narrative. Instead of something sort of interesting and direct. And mystical almost."

**Where the two worlds touch:** two hands meeting. It is the snare of a bare bass record and the whole of a clapping game. A clapping game's three-move cycle (own, right, left) laid over a line in four lands on 1, the and of 2, and 4, which is also where a modern bass puts its weight: three, three, two.

## World A: clapping games

- The moves: own hands, both hands of the other, one hand across (right to right, left to left), thighs, arms crossed on the chest, backs. [Clapping game](https://en.wikipedia.org/wiki/Clapping_game). One written-out Mary Mack: chest, thighs, own, right, own, left, own, both ([DLTK](https://www.dltk-kids.com/games/miss_mary_mack_clapping_game.htm) and others): eight moves, one bar of eighths, which is our verse.
- "A little faster each time round", and players agree beforehand what counts as a miss ([The Games Handbook](https://www.thegameshandbook.com/game/miss-mary-mack/)).
- "There is no canonical version of any game though children often fight over whose version is 'right' or 'real'." The rhymes are handed from older to younger children, siblings and cousins, with "wear and repair during transmission" (the Opies, *The Singing Game*, 1985, quoted by [Burn](https://discovery.ucl.ac.uk/id/eprint/10014342/1/Burn_Opie_chapter.pdf)).
- Three claps set against a line of words ([USC folklore archive](https://folklore.usc.edu/tag/clapping/)). The reading that a three-move cycle rubs against four is ours; the scholarly sources for it (Marsh, Gaunt) could not be opened tonight.
- A clap is a bottle: the air between the palms rings at a note set by the size of the hollow, and soft flesh kills it quickly ([Fu and others 2025](https://doi.org/10.1103/PhysRevResearch.7.013259), [Cornell](https://news.cornell.edu/stories/2025/03/dynamic-acoustics-hand-clapping-elucidated)). Ours, measured, ring at 390 to 890 Hz. So hands can be tuned, and here they are.
- What outsiders get wrong: they make it cute and even. It is a contest, it is exact, and the faces are blank.

## World B: dark, almost empty bass pop

- Kick and bass: "To me they're one instrument, they need to be together, and work in harmony." Two sub tracks carry the riff, a distorted one doubles them only in the hooks; the bass is pushed down by the kick ([Sound on Sound, Inside Track](https://www.soundonsound.com/techniques/inside-track-billie-eilish-bad-guy)).
- "The plan with the album was for most things to be super-dry." Even tape hiss is taken out because "there's so much space and silence in their music that the hiss ruins that" (the same).
- "Almost devoid of high-frequency content and reverb"; odd sounds make the joins between sections ([Sound on Sound](https://www.soundonsound.com/people/billie-eilish)).
- The sparseness is an effect, not a count: that song has 68 tracks, 21 of them voices.
- What outsiders get wrong: they think it is quiet. It is a few huge things with nothing between them.

## Decisions

- D dorian: the bright sixth (B natural) in the verses, the dark one under the chorus.
- The other sister sings nothing until halfway, and her first word is "You."

## Listeners, round by round

1. **Hook contest, twelve hooks** (`song/hooks/1-twelve.txt`, blind, a fresh listener). "Don't you miss me" over the swinging clap won, with moderate confidence; "Who's it now?" came second. The hidden repeat tied with itself. Advice: let the third "miss" miss its clap; the space after the first "me" was too long. Both taken.
2. **Hook contest, six rewrites** (`song/hooks/2-swing.txt`, blind, another listener). First, the one with the high third "miss": "a single moment I'd involuntarily sing tomorrow"; "Suddenly I heard the sister actually asking whether she'd be missed". Second, the one where the late "miss" runs into "Who's it now?": "the most complete sequence I'd remember", "the most convincing conversation". The repeat tied again. Advice: the last "miss" on the same high note, short, then a hole, then "you have to swim". The chorus is those two joined, with that advice.
3. **First whole version** (one listener, the whole song). "Immediately curious"; "The bass arriving gave the opening a wonderfully deliberate sense of timing"; best place the bare bridge into verse three, "a real feeling of anticipation and release". Bad: the claps were "hollow wooden knocks"; two huffs were comic; chorus two "sounds so much like the earlier one that the surprise has gone"; the ending's three claps were "very sparse applause"; the voice was "somewhere between a muted brass instrument, a reed instrument and an electronic imitation of somebody humming".
   Changed: claps bent less and ringing less (`hands.py`); in chorus two she leaves the word "miss" out twice and the band lands in the hole; the last roll of hands quieter; the nasal boost on the voice gone.
4. **Four endings, blind, one of them twice.** Her voice alone, asking the whole rule, ranked first both times it appeared; then half the rule ("disappears just as I expect an answering phrase"); then the three claps; then nothing but the room ("unfinished"). The voice alone stays.
5. **Two openings, blind, the old one twice.** Now called "accelerating hollow handclaps" without being told. Hardly any difference otherwise; a slight, unsure liking for two breaths, so the second is back as a ghost. Voice: "remarkably uniform... very little change in breath pressure, mouth shape or the way individual notes begin and fade".
   Changed: every line has its own way in and out (`manner.py`), and her breath is let through.
6. **The breath, blind against the version before it, one of them twice.** The breath lost: "unusually sharp and detached, almost like another percussion instrument". Turned down sixteen dB; the line shapes stay.
7. **Whole song again** (the version with the loud breath). The miss at the end "caught me completely. The last few exposed notes feel like someone continuing to hum after everyone else has stopped". Bass "lovely". The held-back chorus two "woke me back up". Bad: the "shh"; "a children's puppet-show quality to some of it"; the high lead "a pinched buzz... cartoon squeak" at 0:37, 1:13, 1:58; 0:48 to 1:05 drifts; still not taken for a person. Next: a rounder top, wobble that differs from note to note, a verse two that changes shape.
8. **The breath turned down, blind, against the version without it twice.** Still "a separate sound layered over the same instrumental-sounding voice", and last again. Taken out altogether; measured, the bursts between lines (up to 34 dB over the version before) are gone. Not heard by anybody since.

### Turn two (the coordinator: dark before playground; "puppet-show" and "cartoon squeak" would sink it)

Six semitones lower: F#3 to B4. Two throats. Verse two has no floor and is a bar shorter. The last round has a low choir, a table, a far pair and seven more pairs.

9. **Whole song** (one listener). The end "genuinely moved me. It feels like somebody left behind after all that activity". Still "comic and cute in places": "the ridiculous speed of the clattering", the huff, the bass bend "almost cartoonish", the thigh slaps "a comic sound effect demonstrating itself", the last rolls "almost motor-like", the hum "rubbery".
10. **Voice, blind against turn one's, which was there twice.** The new low hum lost, clearly: "more like a muted horn". Measured, it was about ten dB short of records from 500 Hz up. Low is not the same as dull.
   Changed: low throats swell under the first hands; the hands stop at eleven a second instead of twenty-four and are not tuned; no huff; the bass slides a half step instead of an octave; a heart instead of thighs; a brighter mouth that opens more, and steps between notes instead of slides; no rolls at the end.
11. **Voice again, four versions, blind.** The brighter, stepping one lost ("saxophone-like") to turn one's sliding one ("a lovely expressive quality").
12. **Whole song** (another listener). Verse two now "a change of feeling... rather lonely". The end "unexpectedly moving. The little voice coming back alone feels vulnerable". Bad: 0:37 "a small cartoon animal complaining through its nose"; claps "made me flinch"; from 1:52 "I started anticipating each repetition".
13. **Three finishes of turn one's voice at the new low pitch, and the dark hum of round nine, blind.** The three could not be told apart and beat the dark hum: "I hear a person behind the phrasing, but I don't quite hear a person making the sound". The clearer of the three is used.
   Changed: deep men an octave under the high "miss"; the sister takes the rule in chorus three; one bar of the last chorus belongs to the men and the hands; the hardest claps rounded off; earlier choruses held back so the last one arrives.
14. **Whole song** (another listener). "The sudden absence of the knocks and that enormous low note made me lean in"; the end "the strongest feeling in the song for me". Not "childish" any more, but "a rubbery, almost cartoon trombone quality to the lead"; the bridge wandered; the last chorus cluttered. The bridge lost a bar and got a new second line and a heart; the last bars lost table and grain.
15. **How she gets from note to note, three ways, blind.** No difference heard at all. So it is not the movement.
16. **The tone itself, three ways, blind.** A mouth of its own for every word, and breath inside the note in puffs from the throat, beat the even tone, fairly confidently, at both strengths: "suggests someone humming", "a convincing singing gesture". Measured, the voice is within 2 dB of the records' range up to 8 kHz for the first time. This is the voice now.
17. **Whole song** (another listener). "The bass arriving in that space felt unusually satisfying"; believed a person humming in the low passages. Bad: the short high "MISS!" was a "squeak... a novelty instrument being demonstrated"; the men's "la" "almost talking... quite funny at what otherwise feels like the big finish"; the hands "hollow wooden"; the lead "a kazoo" up high.
   Changed: "MISS!" in the last line is low now; the men sing "ooh"; the clap's own bottle note is notched out and a thigh is a pat with no note in it; above two kilohertz her voice is mostly air; chorus two quieter and later, the last one wide open.
18. **The opening, new hands against the old, blind, one of them twice.** The new hands first: "knocks and claps... a lovely loose, physical rhythm". The voice still has "a persistent buzzy, almost kazoo-like sound underneath the vowels".
19. **Whole song** (another listener). Would play it again "for the opening rhythm, the bass and the high refrain"; the silence before the bass "made me lean in"; best 1:48 to 1:56; the last chorus "a real lift in energy". Bad: "the lead is what pushes it towards cartoon territory"; every low note starts with "vzz"; 0:47 to 0:55 and 1:20 to 1:33 drift; double slaps too hard; the last line "a wink".
20. **Whispered vowels under the tone, two strengths, against the voice of round 19, which was there twice.** Both whispers beat it, moderately sure, and could not be told apart: "the impression of someone singing". The old one "a humming synthesizer". Wanted: softer breath, a tone that is less steady.
   Changed: the whisper, softer than either; the edge of the tone comes after the note and goes before it; no hum an octave under her any more; the cords and the breath under them uneven. The bass, high up, answers the ends of her lines in verse two and the bridge. The slaps are held lower.
21. **0:48 to 1:22, v10 against v9, which was there twice.** v9 first, moderately sure: with nothing else playing, the whisper "seems to separate" and is "scratchy and artificial". Both still "a humming instrument".
22. **Whole song, v10** (another listener). Would play it again "for the opening, the hook and the final build"; best 2:01 to 2:09, "several things finally answering one another. I wanted another few bars of that". Bad: her first entry and her last line, bare, "a little creature trying to talk through a kazoo"; 1:19 to 1:31 still the biggest drift.
23. **Her bare passages (verse one, the bridge, the end): one voice with a quieter, darker whisper, against five soft takes stacked (there twice), against the stack made rounder.** The single voice first, not sure; the stacks no better, the rounder one last. "A lovely, intimate, almost human quality"; nobody said kazoo. The single voice stays.
   Changed: the bridge is a bar shorter, the sister says "your hand" herself and the heart starts there; the low answers are clearer in the last round; the last line is quieter.
24. **Whole song, v11** (another listener). Would play it again "for the opening, the physical rhythm, the high-reaching refrain and the rather affecting ending". "The underlying music doesn't strike me as childish." The bridge: "drawn back in... a lovely sense of space". The end "is where I most believe there's somebody there". Bad: after each refrain the breaths are "someone breathing directly against my ear"; chorus two does exactly what chorus one did; the men in the last round "burbling... slightly ridiculous".
25. **All eight songs' openings and endings side by side** (the coordinator's listener). Fifth of nine at the start: "the sudden emptiness after all those hands is excellent... a big, beautifully bare bass note... turn it up". Fourth at the end: "the uncomfortable intimacy of that last exposed voice". Bad: "the frantic last few clacks and abrupt cutoff are funny"; "aspirated vowel sounds verge on comic"; "a machine imitating the effort of singing"; the second phrase at the end isn't needed.
   Changed: the hands are dead even and end at nine a second, softer, not wilder; a longer silence; the bass note louder. The whisper starts with the note and never before it, about half as loud; hardly any line is pushed, sighed or leaned into. In chorus two she says half of the rule and holds it, and leaves "miss" out of the next line too. The men hold one note where she says three.
26. **The end, only "don't you", there twice, against the whole line.** The whole line first, "fairly confident": it "makes the passage feel musically complete... a lovely downward turn". Third time a listener has said so, so the whole line stays. The high note "smooth and buzzy".
27. **Whole song, v13** (another listener). "I would play it again. The hand rhythm, the strange tenderness of the melody and the sudden changes in space stayed with me." The farewell "got to me more emotionally than most of the busy section". "I found it occasionally cute, but the whole song didn't feel childish." Bad: 1:15 to 1:21, bare, "a funny little horn being interrupted by somebody hitting a desk"; the bridge drifts; too much clatter in the last round.
   Changed: the sister has words now. She says "who was it then?", "your hand", "you", "me" and her half of the story, near a whisper, with a made voice said whole and bent on to the tune (`soundings/voice/line.py`). The slap in the bare bar is a knuckle; the last round has fewer hits and a cleaner bass.

## Sounds used

| Sound | Source | Licence |
| --- | --- | --- |
| All the hands | banks/guests/people (FSD50K clips 399666, 394768, 428892 and Body Percussion), played by `soundings/instruments/hands.py` | CC0 |
| Fetched for this song | found/SOURCES.json | CC0 |
| Deep men | `banks/people` (made-up people, see `banks/tools/people.py`), sung by `soundings/voice/people.py` | see banks/README.md |
| Room under the silences | Red Library Ambience, R10-03, `found/SOURCES.json` | CC0 |
| The sister's words | Kokoro 82M, Apache 2.0, a made voice, through `soundings/voice/line.py` | free |
| Bass and kick | ours, `soundings/instruments/trapdoor.py` | ours |
