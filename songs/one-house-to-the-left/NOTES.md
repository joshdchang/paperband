# One House to the Left

**In one sentence:** everybody on the street wakes up one house further along every day, and the person she wants is next door only when the pattern allows, once in the whole song, and then the pattern stops for them.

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
  the end of the road, end of the fourth lead. That is the heart of the song, about 1:43 to 2:04, and the pattern stops for them inside it. She counts the walls down (three, two, one) as it comes; the numbers are hers, the real distance is two houses until row 46 and then none.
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

- Bells: one real church clock, eight strikes (JarredGibb, CC0, FSD50K 219048, 219050, 219051), taken apart partial by partial, each partial moved to where an English tuner puts it, and made bigger for each lower bell (`soundings/instruments/bells.py`).
  The first bells were modelled from nothing. A listener heard "a low, resonant keyboard", "a large motor winding down"; `soundings name` gave them 6 in 100 for church bells where two recordings of bells got 60 and 96. These get 78 among them, 66 from the street.
- Tapped guitars: our own, `soundings/instruments/guitar/clean.py`, a plank with two pickups into a small amplifier.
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

- **Firing.** The pattern stops, once, for the two of them: between rows 48 and 49, while 3 and 5 are side by side, all six bells are struck together, sixteen times, one to a bar. Those are the only square bars in the song. They say "Unpack", "Unpack", "That's your coat", "It's you", which is the answer to the question both choruses end on: the other
  one sings with her, the same notes, the only time; the other four people in the row (made-up voices) hold the chord. "Un-" sits in the handstroke gap, the thirteenth beat nobody rings on. The 60 rows are still the plain course, in order; it is no longer uninterrupted. ([The ringers' own journal on firing](https://bb.ringingworld.co.uk/issueno/1797): a traditional way of marking special occasions, never spontaneous; it is done out of rounds, so doing it in the middle of a course is the wish and not the custom. Read in a search summary, not in full.)
- **The bells' other note.** A bell says a minor third over its own note. The right-hand guitar gets those, E flat and B flat against C, until the first chorus, and then it is home. The drummer waits until she has asked whose coat it is.
- **The passing** is one line. The two bells cross at rows 27 and 33, and the tower rings those eight rows (27 to 34) at four times the speed, so the two houses rush past each other, outside, with no band. (It had a band and a tune in octaves until the tenth version.)
- **The guitars listen** (`soundings/instruments/guitar/accompany.py`, the guitar lane's): a breath before a line, the first of the bar under her first words, never on the note she is singing, up between her words. About 24 of the pattern's 36 notes a guitar in the first verse. One blind listen of the guitars alone put it first of three and our own earlier rule last.
- **Walls** are knocked on: three, two, one, each nearer.
- What is new in each section after 0:37: v2 the two guitars alone, then one straight line that climbs and isn't finished; c2 nobody comes in with her but the one next door, through the wall, and the band is a line late, the bells at double speed; cross the bells racing past outside; days her lowest notes, almost nothing under them; dodge three knocks, two, one, and only the two bells;
  unpack to there (the heart) everything on one downbeat, the two voices together, then "it's you" on a note nobody has sung, the shouting from the back, the drummer letting go; c3 her and the tower alone, the bells running away; home the bells in order with nobody singing; last a question, and six notes with one missing.
- **Entries:** nearly every note starts where it is. The few she means are slid up into, let fall or barely said, and a few are late. The list is MEANT and LATE in `song/voice.py`.
- **A mistake worth knowing.** From some point in turn two until 03:35 `song/band.py` held an old copy of the guitars under the new one, and Python plays the last. So the bells' other notes on the right-hand guitar, the second guitar in the passing and the tune's second line were written down here as done and were in nothing ember-169 heard. Found when a new rule changed no note count.

**ember-169, fifth whole version, the first asked without being told where to listen.** The opening: "Sad. I knew by about 0:04… ominous, then lonely." Pointed unasked to 1:59, the side-by-side moment, 7 out of 10: it "finally managed to say something difficult", but "subsides almost immediately" and competes with the last chorus. Weakest, 1:09 to 1:29, the instrumental: "cut to about six seconds". The second chorus "essentially nothing new".
The drummer sounds programmed; a cheap clack at 1:10; a rubbery bass at 0:40 and a comic bare buzz at 1:51; a growl at 2:09; scratchy percussion at 2:24. End the right length, the last phrase touching. Would not play it again (75%).
Changed: the passing, the second chorus and the heart as above; the ridden cymbal is a soft crash; no bass or drums in "One wall"; fingers instead of a pick on the bass.

**maple-813, sixth whole version.** "Sad. I knew at about 0:03. Initially quite ominous, then surprisingly tender when the voice arrives." Pointed unasked to 1:50, the side-by-side moment, 7 out of 10: "It stops doing its usual little conversational turns and really cries out. For a second the whole song seems to be singing the same hurt… I felt a catch in my chest. The trouble is that the song subsequently winds itself up for another big occasion."
Weakest, 2:09 to 2:29, the last chorus: "I can hear the effort… without feeling a corresponding increase in emotion." Waited at 0:57 to 1:09 and 1:30 to 1:40. The ending "Lovely… someone saying something quietly to themselves after the other person has left", the right length. Bothered by a sandy tick in the first verse, a hard metallic "kaang" on the guitars in the choruses, a square drum pickup at 1:08, a door-slam of a knock at 1:43, the rising sound at 0:01 a little "haunted-house".
Would not play it again (80%), but "would go back immediately to the opening and the passage from 1:40 through 2:01". One change: "cut the last full-band reprise and let the aftermath of 1:50 lead into the lonely ending."
Changed: that. The second listener in a row to say the last chorus takes away from the heart, so there isn't one. The heart is twelve square bars and answers the question both choruses end on: "Is it you yet?", "It's you." The drummer loses his temper there and the shouting is there. Then nobody plays loud again: ten rows of bells, eight of them rushing, she says it once more, it comes back through the wall from further off, and they come home with nobody singing.
The second chorus and the days are a line shorter each ("It's quiet" is gone; the tower rushes while she leaves the key in the door). The verse has toms and no hat. The guitars' edge is down 3 to 5 dB around 3 kHz.

**larch-980, seventh whole version (no last chorus).** "Sad. I knew by about 0:04… almost like something terrible has happened offscreen." The voice "sounds like somebody trying to explain something painful quite calmly". Pointed unasked to the same place, 1:49, 7 out of 10: "It goes higher than I expect and stays up there before curling down. For once the person who has been quite carefully parceling out these little phrases sounds like they've lost their composure… I felt a genuine pang."
Weakest, 2:07 to 2:27, the way to the ending: "Each time there's a gap I think we're done… The song has earned that quiet ending. It spends too much time announcing it." Waited at 0:43 to 0:52 and 0:56 to 1:04. A scratchy brushing in the first verse; the tune in the passing "a slightly comic swagger"; the crash after the heart "escaping air… the cheapest-sounding thing". The last hum "lovely". Would not play it again (75%), "I'd go back to 1:34".
Changed: one note above all the others, E, sung once, on "it's YOU"; the high C is not heard before the end of the second chorus. The second verse is two lines ("I ran all night. It was one house." / "Are they kind to you? Do they salt it enough?"; the lines that explained the rule are gone). The bells start running at the end of the second chorus. After the heart: one line, "Don't unpack, I'm one house to the left", while eight rows go by four times as fast as they are rung, then the last two rows bring it home with nobody singing: nine seconds less.
The tune in the passing has no dotted notes. The drummer grabs the cymbals after the last hit. No snare in the verses.

**grove-850, eighth whole version. The first to say they would play it again straight away ("Yes. About 75% sure. I'd want to hear how the opening tune feels now that I know where that high entrance at 1:38 is going").** "A slightly frightening sadness at first. At 0:10, when the voice comes in, it becomes much more tender. Someone remembering something." Pointed unasked to the first bell of the heart, 7 out of 10:
"There's a tremendous distance between the lonely little sound immediately before it and the size of the sound here. For the first time I felt the singer was really letting something out… Some of the earlier big entrances had already spent a bit of that surprise." The last fifteen seconds "are right… somebody trying to finish saying something, stopping, and then finding one more little phrase."
Weakest, 1:05 to 1:25: "I'd learned the trick of taking the band away and bringing it back." The opening boom "a theatrical sound effect", the rise after it "faintly comic", a papery scratch under the first verse, paired drum cracks before each entrance "same-sample", the drummer a person "only partly".
Changed: one big entrance fewer. The second chorus begins with nobody but her, the guitars and the one next door, and the band is a line late. "And the dog came" is on the end of the line before it, and everything goes at once. The days are sung lower than anything before them, with no drums. No paired snare before an entrance. The scratch was the drummer's own ghost notes on a snare nobody had written, and a finger on the bass: both gone from the verses and the days. The boom and the rise are down 4 to 5 dB.

**inlet-508, ninth whole version. The second in a row who would play it again: "Yes, about 75% sure. For the opening, the way the guitar talks back, and that brief release near the end."** "I knew it was sad by 0:03. I didn't know until 0:10 that it was going to be *sweet*. That's a good surprise… makes me feel quite protective of the singer."
Pointed unasked to 1:44, "It's you", 7 out of 10: "I felt a catch in my chest. That's the one moment I'd play somebody. I wish it had had another breath before it was over." The last hum "is lovely. It leaves me with the feeling that whatever happened is still very much with this person after everyone else has gone home."
Weakest, 0:53 to 1:13: "Loud, soft, loud, soft, in very quick succession… By 1:33 I want to have missed that big sound badly." The rise at 0:01 "almost old horror-film", a fizzing cymbal at 1:07, snare hits at 0:52 "like hitting a cardboard box", the bells over the voice at 1:59 "congested".
Changed: the passing has no band and no tune in octaves any more: it is the bells, eight rows in one line, going past the window at four times the speed they are rung, and she says "I said your name" into it. From there nothing is loud until they are next door, half a minute later. "It's you" is said twice, two more square bars (fourteen now). The rise before the first bell is gone, after five listeners called it a film effect.

**pine-798 and umber-579, tenth whole version, two at once. Both would play it again: "Yes, about 75% sure. I'd want to hear the beginning again knowing where that high note is going to come." "Yes. About 80% sure."** Four in a row now.
Both pointed unasked to 1:28, the first bell of the heart. pine, 7 out of 10: "as though somebody has finally managed to say the thing they've been unable to say. I felt a physical lift in my chest." umber, 8 out of 10: "suddenly the singer can say the thing in one breath… It's the first time the sadness feels shared."
The start: "Something quite ominous… Suddenly there is somebody very close to me"; "I particularly like how ordinary and small that first little sung phrase sounds after all that weight". The end: "like an afterthought they couldn't quite keep to themselves"; "as though they're still singing to themselves after everybody has gone home". Both: the right length.
Both, the weakest: 0:57 to 1:17 and 1:05 to 1:25, "take about eight seconds out". Both disliked a "rough rubbing, sucking" / "scratchy, breathy scraping" sound at 1:02 (the fast bells, each left to ring nine seconds, piled on each other), the rattling flourish at 0:55, papery snares at 0:33, the bells at 1:56 "quite brutal coming back over such a small voice". Both find the bells at the start close to a horror film, and like what they do. Neither quite believes the drum sounds.
Changed: "Tuesday I bake the bread" and "for whoever I am" are gone: "Wednesday I'm a widow. I leave the key in the door." and then the walls. A fast blow is let ring for one second, not nine, and in the passing it is heard from the street. No flourish at 0:55, no flams, the last bells 2 to 3 dB further off.

**The guitar lane's test, 23 December:** on a copy of this song, four bars after the first chorus with nobody singing and the two tapped guitars alone were chosen blind over the song as it was, twice: "the guitar comes through beautifully, with distinct picked notes that overlap and ring out". So the second verse begins with one whole line of it, the bells turned down 9 dB there, the guitars given their bodies back.

**osier-363 and cedar-142, twelfth whole version, two at once. "Yes, about 75% sure", both: "I want to hear that opening again knowing where the bells come back, and I want the lift at 1:38 again."** Six in a row. Both now point to "It's you", 1:38 and 1:39, 7 out of 10: "For a few seconds the sadness becomes quite beautiful and almost jubilant"; "For the first time I feel that the person has let go of their composure". The guitars alone: "Lovely little passage", "Beautiful sound here".
"The small voice sounds different to me after I've heard it with everybody behind it. That's the thing I'd protect." The end: "somebody still humming to themselves after everybody else has gone home… The length is right."
Weakest for both, 1:04 to 1:27, the bare stretch: "take about eight seconds out". Both wanted the high phrase to last longer. Snares before the stop at 1:01 "splatty and cheap", fizz on the cymbals, the bells at the start "borderline horror-film… I like the audacity of it", the voice's quick scoops a little comic.
Changed: the walls are counted down in one line, three, two, one ("It's Thursday" is gone); the high note is sung three times, over sixteen square bars; one backbeat before that stop and not three; the last bells further off.

**reed-597 and quartz-129, thirteenth whole version, two at once. "Yes. About 85% sure. I'd want to hear the approach to 1:23 again, knowing what's coming"; "Yes. About 75% sure."** Eight in a row. reed: the first bell of the heart, 8 out of 10: "It feels like somebody who has been explaining something quite calmly finally losing their composure." quartz: the next lift, "It's you", 7 out of 10: "suddenly there seems to be a whole company of people making that sound with it… There's something quite moving about their absence afterwards."
"The best thing here is how the same lonely sound at the beginning and end means something different after you've heard everybody come in." The drummer, 1:34: "they really let themselves go. There's something quite moving about that change of temper."
Weakest for both, 0:36 to 1:01, the second verse: "The tune has a habit of going up, wobbling sweetly and coming down again. This is where I became conscious of the habit… Give it one long, relatively straight, exposed melodic line that goes somewhere the first verse didn't. Let the bright instrument keep quiet." The bells at the start again "perilously close to a theatrical haunted-house piano"; fizz on the cymbals; snares alike.
Changed: exactly that. The second verse is one line that climbs a step a bar, E F G, G A B, with the guitars silent, and is left on the note under home at "enough". The cymbals are 2 dB down where everybody sings.

**yarrow-171 and willow-565, fourteenth whole version, two at once. "Yes. About 80% sure"; "Yes, about 75% sure. I want to hear the opening again knowing what the big singing at the end sounds like."** Ten in a row. Both pointed to "It's you", 1:34, 7 out of 10: "the person humming sounds like they can't keep it in anymore"; "somebody finally sounds as though they can't contain themselves". The straight second verse: "holding individual notes out in the air… exposed", "more forlorn".
Weakest for both, 0:59 to 1:19: "I lost faith in the song for a moment". Both: a repeated "shff" behind the voice where it is bare, "like a sleeve rubbing against a microphone". Fizz when everybody is in. Quick slides in the voice a little comic. The drum hits still not quite a person.
Changed: the passing is one line ("You went by in the night. I said your name, and the dog came."; "I had my hand up" is gone). The bells ring at double speed all through the second chorus, so that part has something of its own. The "shff" was the bells from the street, their clappers smeared by the echoes between the houses: 12 dB off above 1.3 kHz. The held guitar's top is 3 dB down.

**juniper-421 and kelp-806, fifteenth whole version, two at once. "Yes", about 80% and 75% sure.** Twelve in a row. Both pointed to 1:19, the first bell of the heart, 7 out of 10: "someone finally letting out something they've been containing. I felt it in my chest"; "For the first time the singer seems able to say the whole thing without drawing back." The end: "like they thought they'd finished and then remembered one more thing"; "The ending makes me sadder than the opening".
Weakest: 0:43 to 1:03 ("ponderous… I felt the construction") and 0:59 to 1:19. Bells at the start "almost comically portentous… I grew to like them", "very close to a cartoon haunted-house piano". Guitar "hard, glassy"; the high note "pinched and squealy"; drum hits "boxy and artificial"; a dry scuffing round the voice.
kelp-747 was given the scuffing by itself, 0:43 to 0:50, player by player: the voice, with high confidence, "a little puff of friction" at the ends of notes; the drum room, less sure.
Changed: the guitars' edge down 4 dB more where they play alone, and the stand-in's added breath and edge turned down.

**kelp-351, sixteenth whole version. "Yes. About 80% sure. I want to hear the opening turn into that first tune again."** Thirteen in a row. 1:19 again, 7 out of 10: "For the first time the singer sounds willing to let the feeling out in public… I didn't get to tears." The end: "What stays with me is how small that sound is compared with what was happening twenty seconds earlier. The length is right."
Weakest, 0:59 to 1:19: "keep the beat going longer at 0:56 and shorten the second exposed vocal passage". Papery drum bursts at 0:28 and 0:37; the high note at 1:30 "pinched and squealy"; the bells after the stop "a lot of teeth". It did not mention the scuffing.
Changed: no added breath in the stand-in at all; measured, nothing is left between her notes.
Left alone, on purpose: the bare stretch before the heart. Shorter each time, it has still been asked for about eight seconds less, while the arrival after it is what everybody points to. It is the weakest part of the song and the first thing to rewrite if Josh says so.

**slate-241, the delivered version, on the general brief. "I'd play it again for the contrast between those immense bells and the small, lonely tune, and for the payoff at 1:18. Moderately sure."** Fourteen in a row. Best, 1:18 to 1:30: "the ringing sound that was threatening at the beginning suddenly feels enormous and beautiful." The end "is one of its strongest ideas".
Worst, 1:05 to 1:13, then 0:43 to 0:50, both her alone: "I wouldn't have confidently identified it as a human singer… close to a cartoon character humming to itself"; notes "swell into existence". 1:29 to 1:39 "quite crowded".
Not changed. Taking the last of the added breath out moved the voice above 3 kHz by a tenth of a dB, so this is the stand-in as it has been, not that change. A person singing the two bare parts, 0:42 and 1:01, is what the song needs most.

## The man with the words, 23 December, before dawn

A made-up man sings the page's words an octave under it (`soundings/voice/worded.py`, asked for by the coordinator after three blind listens put him over the hum on this song: 7 for a person and 8 to play again in the verse and chorus, 8 and 8 in the loudest part; the hum 1 to 2 and 5). The hummed one is version 3 in `versions/` and goes beside this one, to sing over: `hum()` in `song/voice.py` is that singer.

- **He tells the verses and sings the choruses** (`told`, TALK): a little word is let go of early, a long one at the end of a line sooner still and falling.
- **From next door to the last word is one go** (44 s), so the one left at the end is the one who shouted. After the loudest part he has more chest and less hiss: measured, he had come out thinner there than anywhere.
- **The bells are 3.5 dB nearer under his first line** and 1 dB nearer under the next, still in their own key.

**pine-740, both whole songs, not told which was which. Kept the man, "about 90%".** Play again 8 (the hum 6), a person 7 (the hum 1). "This very ordinary, very close male voice says he woke up one house to the left. That's a terrific surprise." Heard nearly every word of the song.
1:15 to 1:25, 8 out of 10: "Dropping that one word, 'don't,' after drilling it into me is the best thing in either recording." "The plainness of 'That's all' is devastating." The end: "back to the original man, very distinctly".
What Josh says no to, out of ten: only talking 6, nasal 6, trying too hard 5, bored 4, musical theatre 4, old 2. The mother line "almost as if reading a list". "I ran all night": "each word has been given its own box". The second "unpack" too straight. And at 1:29 "a young woman… breaks my attachment to him at precisely the point I most want to stay with him".
**grove-720, his part alone from 1:18:** the young woman is him. At E4 he goes light, "almost excessively easy".
Changed: "It's you" is now in two parts. He is a third under the tune, where he is still himself; the tune is the one next door's, who has been a hum through a wall all song and there has a voice and words (a made-up woman, `worded.others`). The mother lines are sung, not told; inside a line in the second verse the words run on; the second "unpack" gives out sooner; 3 dB less at 1 kHz, where he is nasal.

Voices: SoulX-Singer (Apache 2.0) with made-up people from `banks/people`, whose talkers are from VCTK, CC BY 4.0. Print: Junichi Yamagishi, Christophe Veaux and Kirsten MacDonald, "CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit (version 0.92)", University of Edinburgh, The Centre for Speech Technology Research, https://doi.org/10.7488/ds/2645, CC BY 4.0; changed (played slower or faster, and sung anew by a model as other people).

**thistle-503, both whole songs again, after "It's you" was put in two parts. Kept the man, "about 90%".** Play again 8 (the hum 7). 1:14 to 1:21, 8 out of 10: "'I can hear you run the bath,' the breath, the little space, and then 'Unpack.' It took me a moment to realize the 'don't' was gone… The bath is what hurts." The end: "I had thought the reunion had happened. Now I don't know if it ever happened. I like that very much."
Only talking 6, nasal 6, bored 4, trying too hard 4, musical theatre 3, old 2. The high voice at 1:30 is still "almost androgynous", but heard now as possibly somebody with him. Weakest, 0:18 to 0:38: "Give him longer connected vowels… Borrow a little of two's ease." Nobody yet has made out "and the dog came".
Changed: the first verse is sung through, not told, 0.8 dB further back and with less at 1.2 kHz; "came" is held until Wednesday.

**yarrow-285, two passages, the version before beside this one, this one hidden twice in the first.** This one liked best in both: narrowly in the verse and chorus (play again 8 and 8 against 7; the hidden pair "the same"), and at 0:59 for the dog, who is now made out (9 against 8). A person 7, and 8 in the passing. Only talking 4, nasal 5, bored 3, trying too hard 2, musical theatre 2, old 2. "'Monday I was somebody's mother / I was good at it' gets me. The second sentence is so small after the first." "'I can hear you run the bath' is the line that gets me most out of all five clips." The verse is sung more in this version than the coordinator asked for ("more said than sung"): two whole-song listeners in a row wanted it.
Still wrong: "mother" is nearly "muller"; the second "I'm one house to the left" is the same as the first; nasal; at 1:30 he and the one next door are hard to tell apart.
This last version has been heard whole by nobody: in these two passages only.

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |
| The night's version, with all eight | 23 Dec 2026, 09:10 | "These are terrible. You took creative and did creepy and weird and raspy and minimal. They should still sound full and beautiful. Most of the voices are super creepy." | My reading: A made-up man; narrow (.18) for a song made of bells and ringing guitars | Stopped. Nothing here goes on as it is |
