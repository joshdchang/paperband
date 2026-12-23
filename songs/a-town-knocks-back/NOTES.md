# A Town Knocks Back

After a quarrel, lying an inch from somebody who is pretending to be asleep, I tap on the pillow for an answer; a whole town, nine miles off, answers instead, and starts walking.

## Josh's words (23 December 2026, for all eight songs of the night)

> "8 different concepts. They should be completely different… I want each of them to be a fusion of something… Something that taking 2 elements and going really deep and confidently into each of them… not overdoing it… I want you to try sort of crazy things, interesting things that haven't been tried before. And then instead of giving up when the 1st round originally sounds shit, which always will, going through deep rounds of iteration and getting to the point of pure sophistication, really well thought out in every moment. I think the most important part is the intro, and the ending, and everything else can come through, through that. Every one of these needs to be really ambitious… They should feel momentous, like something you kind of are just hooked immediately."

> "I think you're making your lyrics too, like, sappy in narrative. Instead of something sort of interesting and direct. And mystical almost."

## The idea

- The two worlds touch at **distance**. One phrase, played twice: a finger on a pillow, then sixty people. The only build in the song is that the town comes nearer; nobody "comes in". The town plays from the first minute.
- The words are always orders, questions or something you could see out of the window. Nobody says what they feel. The quarrel is never told.
- **Knock twice if you're awake. Once if you're asleep.** It is what people ask the dead, and it can't be answered honestly: whoever knocks once is awake. The ending is that one knock, from the other side of the bed.
- The hook's rhythm (KNOCK TWICE . if you're a WAKE) is what is tapped, whispered, drummed, blown and sung. The hole after AWAKE has room for two knocks and the town fills it. The hole after ASLEEP is empty for everybody, every time, until the end.

## World A: singing an inch from an ear

- Sung sitting on the bed; "very tight and intimate and closed and quiet"; harmonies "equal in level to the lead". [Mix on Finneas](https://www.mixonline.com/recording/finneas-on-producing-billie-eilishs-number-one-album-in-his-bedroom)
- "Almost devoid of high-frequency content and reverb"; reverb only in particular places; silence cut between words; one microphone; noises they recorded themselves. [Sound On Sound](https://www.soundonsound.com/node/4920338)
- Silence is "an instrument in its own right"; a word may be sung fifty times; deep controlled bass and no big kick. [Audiofanzine](https://en.audiofanzine.com/sound-technique/editorial/articles/instruction/the-mixing-secrets-of-billie-eilish-and-finneas.html)
- Four sets of voices, the doubles thinned in the middle, all dry. [Producer Hive](https://producerhive.com/blueprints/billie-eilish-bad-guy-vocal-sound/)
- What outsiders get wrong: they add air and reverb. Close is dull, dry and has more bottom, and it isn't shy: it is as loud as anything else.

So: no reverb on anything in the bed. The kit is the heel of a hand on the mattress, a knuckle on the wall, fingernails on the sheet. The bass is felt.

## World B: a marching band

- A drumline is one player with many hands: snares 14 by 12 inches with heads like a table, tenors (10, 12, 13, 14 inches and a small one) on one person, five bass drums of 18 to 32 inches, a person each, who share a phrase out one stroke at a time. The centre snare leads and taps off. [Marching percussion](https://en.wikipedia.org/wiki/Marching_percussion)
- They speak in rudiments: flam, diddle, paradiddle, ratamacue, buzz. [Drum rudiment](https://en.wikipedia.org/wiki/Drum_rudiment)
- How high the stick is lifted is how loud it is: 1, 3, 6, 9 inches; bass drums play all together, then split in twos, threes and fours. [Grand Valley bass packet](https://www.gvsu.edu/cms4/asset/DCF1A76F-ABC0-CB0B-BDD4BCEFBF06C88A/gv_2021_bass_packet.pdf), [James Madison battery packet](https://www.jmu.edu/mrd/join-us/2026_jmu_mrd_battery_packet.pdf)
- People at the front "listen back" and people at the back play ahead, so the sound arrives together: sound crosses a little less than a football field in an eighth note at 120. [Playing in time](https://regiment.org/playing-in-time/)
- You hear a whistle first, then drums, then music. [Drum major](https://en.wikipedia.org/wiki/Drum_major_(marching_band)), [Sousaphone](https://en.wikipedia.org/wiki/Sousaphone)
- What outsiders get wrong: a snare sample played fast. It is eight people, taps an inch off the head between accents at nine, and the space between those two is the groove. And brass held like an organ: it is tongued, short, and ends together.

## Distance, which is the instrument

- Air takes about 5 dB a kilometre at 1 kHz, 10 at 2, 30 at 4, over 100 at 8. [ISO 9613-1, worked](https://dougjam.github.io/demos/atmospheric-absorption/); wind and warmth move it by up to 20 dB. [SFU handbook](https://www.sfu.ca/sonic-studio-webdav/handbook/Sound_Propagation.html)
- Two free recordings of real marching bands, by octave from 31 Hz to 16 kHz: near -23 0 -1 -10 -8 -10 -11 -12 -12; far -28 -1 0 -12 -18 -24 -30 -35 -37. Those are the two ends our town is held to.
- Not found in any source: what the whistle signals mean, how a band is halted. So the song has no whistle.

## Decisions

- F major, C4 to F5, 78 a minute, which the band feels at 156.
- The voice is `voice.close`, dry. The whispers are made of shaped breath (`voice/whisper.py`): the one thing here with real words in it, because the joke of the first ten seconds is a sentence.
- The band is recordings, all free: see `banks/README.md`, marching, and `found/SOURCES.md`.

## Listeners, round by round

1. **Twelve tunes for the hook** (blind, one of them twice). First, twice over and indistinguishable from its twin: *late*, now the chorus. "The third climbing higher, followed by that low answer, gave me a pang." "The thing worth protecting is the distance between the bright, almost playful instructions and the smallness of the confession." Next: *vowels*, "the strongest immediately recognizable musical hook", now its second half. Against: "by the end of 'asleep' I know exactly how the phrase will resolve"; "I don't think any of these is quite unforgettable yet."
2. **Eight tunes, around the winner** (one twice; the listener placed the twins together). First: *quick*, with KNOCK and TWICE set apart, "the opening I most immediately recognize as belonging to this particular song. Those two little separated sounds carry the whole situation." Kept from the others: the leap and stretch on NINE ("caught me, especially how long she stayed there"), and *vowels* as the second half. Its idea, taken: "Give 'inch' the opening knock back… she asked for two knocks if they're awake, one if they're asleep. At the end she supplies one herself." INCH is now one short note on KNOCK's pitch, with the place of TWICE left empty.
3. **The first whole version.** Best: the ending. "The sudden absence of music, the mass of breathing, the additional whispered instruction and the single knock are wonderful storytelling." "I felt a little shiver and a smile at the same time." "The whisper sounds convincingly human." Against: "It does become comic… the brass honking in reply to the singer", "an exaggerated parade"; the lead is "somewhere between a theremin and someone humming through closed lips", "a little cartoon ghost quality"; attention went at 0:25 and 2:37; the crickets put it outside a house; the first answer was not heard as a band.
   Done about it: the brass says long low lines together and never replies in short notes; the town that sings is the made-up people; the last stretch is 12 seconds shorter; the answer comes from 600 metres with its drums in front, and goes on marching; no night under the blanket until the town brings it; the lead slides less than half as much and breathes in; and the other one's breathing is heard in verse one, until "I can hear your eyes are open", when it stops.

4. **The third version** (long brass, breaths). The ending again: "makes me smile and feel slightly uneasy at the same time", "Don't shorten that wait." The opening: "immediately curious." Against: still "comic and cute in places", "a spooky children's story", mostly the lead's gliding ("a little creature trying to sing very earnestly") and the breaths, which were heard as sniffing; the first answer was taken for "a little orchestral entrance".
   Done: no breaths for the singer; the sleeper breathes once every six seconds, far down; drums five to seven dB forward of the brass, so that what answers is a drumline; "There's a light on the hill" is now "There's a drum on the hill".

5. **Five clips of the band alone, named cold, then three again after the changes.** First the brass, tuba, snares, basses and cymbals were all named, but the rolls had "a motorized sound" and the brass "exactly the same attack and breath". After: the first answer was "a band approaching from down the street", 7 of 10 for real people, "the most convincing of all three… a lovely sense of sound bouncing back", "curiosity and a little apprehension. I want to walk towards it", and not orchestral. In the room it still had "a comic pompous edge", from horns with "a uniform swell".
   Done: a held horn note is now a real tongued attack with the middle of a held recording behind it, everybody a different stretch; more old gritty trombones, fewer round horns; long notes tongued again in the march's rhythm.
6. **The new lead against the old one**, nobody told which. New: "an adult… physically very close to my ear, almost sharing a pillow", person 8 of 10, "Neither comic nor childish", "Uneasy tenderness. Two people awake together, neither quite willing to acknowledge it", and every line written down word for word. Old: "definitely cute and slightly comic", 2 of 10. The new one was there twice and both were placed together. Done: the sleeper's breath 5 dB down ("a third presence looming over them").

7. **The new form, five passages, somebody who knew nothing.** "I wouldn't have skipped it." "The change from the first two knocks to the many more distant ones is what bought my attention." "At about 0:24 I felt genuinely uncomfortable about how close she was." After the stop: "possibly my favorite part of the whole thing… I was actually waiting for somebody to answer her." The ending: "Yes. The single knock is the payoff." Again tonight? "Yes, tonight, on headphones." Not to be touched: the first two knocks, how far off the answer is, "I can hear your eyes are open", the wait, the last knock. Against: verse two "is comic" (nightgown, drum, beans, nobody coughing) and "the vocal rhythm and backing have become predictable"; at the peak the low hum is "perilously close to cartoon music"; the last BA-DAM is "a gag"; "less big in the chest than I wanted"; the hum's own breath was "a badly aligned copy" of the whisper; the lean-in was "a loop switched on".
   Done: "with no shoes on. They've put out every light… Hats off. Nobody knock"; lines that are only said, in one breath, with no voice under them (who told them where we sleep; don't turn over; say something; you come an inch); in the last chorus she sings out, the only time, on open syllables, and sixteen made-up people sing with her; the wall asks "knock twice if you're awake" once, and where the two knocks belong there is nothing; blows with room between them; no breath in the hum; the lean-in played by people who aren't together.

8. **The version where she sings out.** Replay: "Yes", and to a friend "who likes uncanny stories and strange recorded sound". "There's something awful about how many answers there are." "Who told them where we sleep?… That's the line that got me." The stop: "the strongest physical chill of the five clips… I felt implicated in that wait." The last knock: "I felt a little drop in my stomach when I realised there wasn't going to be a second one." Against: the peak is "a macabre musical", "slightly goofy, almost elephantine", "loud and wide. It isn't especially heavy", a "bouncy beat… when I want it to feel inexorable"; "I couldn't sing you a complete chorus"; two blats in the first answer were "a burglar in an old cartoon"; voice and whisper together are "hard to untangle"; the last breath explains the knock.
   Its idea, taken: "I want to hear all those houses answering at once… give me one complete melodic phrase that the crowd owns."
   Done: no brass until the first chorus, none bright; in the last chorus every bass drum, boot and mattress is on the beat, thirty-four people knock on wood where the two knocks go, she whispers the first two lines and then the whispering stops and the tune is the town's; no second tune over hers anywhere; the wall is drums, doors and boots; "Nobody knock" and then nobody does, for a bar; the voice under the whisper has hardly a mouth; "ah ee oh" is never whispered; two seconds between the last knock and a much smaller breath.

9. **The same with boots and doors.** "I wouldn't have skipped it"; "Who told them where we sleep?" "is the scariest line so far"; the cut to night "is superb"; "the ending landed: the single knock is the payoff to the whole thing"; again tonight, "yes". Against, for the third time running: the peak is "a macabre musical", "bouncing low horns, rounded choir vowels", "a very conspicuous artificial, keyboard-like attack"; its closing flurry "practically a gag" although "the isolated blows hit me harder than the full ensemble"; "two speech recordings accidentally playing together"; the dog barks the same bark; the last breath "explains a moment that was already perfectly clear".
10. **All eight openings and endings side by side, with one of Josh's favourites among them** (run by the parent). First of nine at both ends. "Had me at 1 s, completely sold by 8… There's an actual unanswered question." "That one knock is the best ending on the record." Against: from 11 to 16 s "the overlapping whispers… nearly tip it into haunted-house acting"; the breathing is "increasingly animal and unpleasant".
   Done, after both: **horns only over the hill.** From the second chorus on, when the town is close, it is drums, boots, doors and people, because every listener who heard horns close by heard a show. Thirty rough voices, late and off, some still in the garden. The peak ends on two enormous knocks and nothing. One whisper: the voice under it is now made of the same mouth at the same moment (`whisper.voiced`), and "That wasn't me" is only said. The breathing is air with no throats in it, sixty people falling slowly into one breath. Nobody hears them let go. Twenty-five seconds of night, not five.

11. **Horns gone from the room, one whisper.** Again tonight: "Yes." "The one knock at the end, and the ordinary night carrying on afterwards. That's the part I'll still be thinking about tomorrow." "I can hear your eyes are open… made me feel caught." The silence after the peak: "one of my favourite passages… uncomfortable in exactly the right way." Against: the words were built one at a time and sounded it ("assembled from separate takes", "syllables that get abandoned"), so the first chorus was lost; the thirty voices were "a single fairly tidy instrument", "cartoon-brass"; "a lot of similarly hard attacks… make the biggest blows stand apart from the smaller footsteps".
   Done: `soundings/voice/line.py`. Every line is said whole by the speech model and only its timing is bent on to the tune, so nothing is cut; a speech recogniser reads the whole first chorus. The town is now twenty-eight people from fourteen different made-up mouths, singing the real words with their own consonants. Big blows on one and three, boots between them, snares behind.

## Turn two

- **The lead was the comic thing** (three listeners: theremin, ghost, "a little creature"). Now a grown person who hardly sings: every word whispered on its note, and under it a low plain voice, an octave down from what it was, that goes straight to each note. One scoop in the whole hook, on NINE.
- **The first answer is drums only**: snares with their wires rattling, bass drums a stroke to a person, rims, the slap off a house front 0.23 s later, and two blats of a sousaphone. Horns come in the chorus.
- **The shape**: chorus three is everybody in the room, with every horn and every throat on "ah ee oh"; then the whole band plays the first whisper back from no distance and stops dead ("wall"); "Say something." Nothing. "Or say nothing." Then they lean in: rims, one boot, lips. "They came nine miles in the dark. *You* come an inch."
- Feet from verse one to the last chorus.
- A band's rolls and its attacks: a listener who was told nothing named the brass, tuba, snares, basses and cymbals, but gave the rolls "a motorized sound" and the brass "exactly the same attack and breath". So the left hand is weaker, bounces are softer and early, and the beat is leaned on; each horn player starts under the note by his own amount, tongues in his own time and leans on his own part of it.

## The crowd that has words

The rule from the voices lane is that the made-up man who sings words is not good enough to lead. He doesn't here: she is a whisper with a little voice in it, and the words that are sung out loud belong to twenty-eight people at once. All fourteen mouths are Kokoro's (Apache 2.0), a speech model's, none of them a singer and none of them anybody.

## The whisper

Made twice. Our own shaped noise was heard by a speech recogniser as "hot spice if you're a". The one in the song is a small free speech model's mouth (Kokoro 82M, Apache 2.0) with every trace of its voice replaced by breath, and is recognised word for word.
