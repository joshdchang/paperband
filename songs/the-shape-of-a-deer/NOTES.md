# The Shape of a Deer

Street-corner doo-wop and the German motorway beat. 23 December 2026, one of eight made in one night.

**The idea in one sentence.** The joints in a concrete road go da-DUM under the front and back wheels, and it is a man's voice saying, over and over, the name of whoever isn't in the passenger seat.

## What he asked for

> "I want each of them to be a fusion of something… taking 2 elements and going really deep and confidently into each of them… not overdoing it… I think the most important part is the intro, and the ending, and everything else can come through, through that… They should feel momentous,
> like something you kind of are just hooked immediately."

> "I think you're making your lyrics too, like, sappy in narrative. Instead of something sort of interesting and direct. And mystical almost."

## Where the two worlds touch

**The arithmetic is true.** A car's wheels are about 2.75 m apart. At 62 mph that is a tenth of a second: a sixteenth note at 150 beats a minute. Slabs of 22 m then come every two beats, 75 times a minute, which is a resting heart and the tempo of a slow doo-wop
ballad. So one road is both songs at once: the motorway beat at 150 and the stairwell ballad at 75. Slow the car and both gaps shrink together, so it says da-DUM at any speed. The song's clock is the car's speed, steady all night and then even braking out (`song/score.py`).

**The harmony touches too.** Doo-wop's four chords (I vi IV V) go by over a bass that hardly leaves one note, which is what the German bands did with a bass. The street groups' chords become weather over a road.

**And the tyres.** The one steady recording of driving we have rings, bent up three and a third semitones, on F, F and A (measured). So the road is in the key.

## The two worlds

**Doo-wop, before the record companies.**
- Groups rehearsed "in locations that provided echoes": hallways, school bathrooms, under bridges, stairwells, subway platforms between trains. The echo was free and stood in for the band ([Britannica, quoted here](https://www.dailykos.com/stories/2020/6/28/1954859/-Remembering-the-doo-wop-sounds-that-rang-from-every-urban-street-corner), [NPR](https://www.npr.org/2012/09/06/160670863/harmony-teenagers-and-the-complete-story-of-doo-wop)).
- "In the Still of the Night" was cut in a church basement in New Haven with four of the five singers ([Wikipedia](https://en.wikipedia.org/wiki/In_the_Still_of_the_Night_(The_Five_Satins_song))).
- The Flamingos' "I Only Have Eyes for You": Terry Johnson had the chords in a dream and woke the others at four in the morning. **Each singer sang a different consonant (goo, boo, loo, shoo) so that nobody could pick out a word.** Backing singers on one microphone, the bass on a pile of
  phone books to reach it, a great deal of reverb on them and little on the lead; brushes; the piano kept to the fifth of the chord ([Sound on Sound](https://www.soundonsound.com/techniques/classic-tracks-flamingos-only-have-eyes-you)). Used here: `SYL` in `song/voice.py`, and wet voices behind a dry lead.
- Gerald Gregory's bass line in the Spaniels "actually sounded like an instrument", and was there "to keep everyone on pitch" ([Unca Marvy](https://www.uncamarvy.com/Spaniels/spaniels.html)).
- What outsiders get wrong: jolly. The best ones are eerie, slow and full of air.

**Motorik.**
- Klaus Dinger never called it that. He said "lange Gerade" or "endlose Gerade", long straight, endless straight, and "that sounds more like a machine, and it was very much a human beat"; "it's essentially about life, how you have to keep moving" ([Wikipedia](https://en.wikipedia.org/wiki/Motorik), [Far Out](https://faroutmagazine.co.uk/from-neu-to-king-gizzard-what-is-motorik-beat/)).
- No fills, no showing off, the same bar all the way. So here: **no fill and no stop anywhere between pulling away and braking.** Whatever lifts has to be done by somebody else.
- "Hallogallo" is "a strong forward movement, and then adding what we called clouds, colours on top"; Conny Plank turned the tape round while Rother was overdubbing, and he played to it backwards ([Electronic Sound](https://www.electronicsound.co.uk/features/landmarks/hallogallo), [The Stranger](https://www.thestranger.com/music/german-guitar-god-michael-rother-goes-deep-on-neu-bandmate-klaus-dinger-producer-conny-plank-hallogallo-and-more-39131187/)).
- Kraftwerk on "Autobahn": "adjusting the suspension and tyre pressure, rolling on the asphalt… when the wheels go onto those painted stripes" ([Far Out](https://faroutmagazine.co.uk/autobahn-words-of-kraftwerk/)). We start from the joints instead, and with no car door: theirs opens with one.
- What outsiders get wrong: robots. It is a person who has decided not to stop.

The joint sound itself is real engineering: a tyre slaps the far side of the gap, and drivers notice it over about 40 mph ([FHWA and ACPA papers](https://pure.psu.edu/en/publications/effects-of-contraction-joint-width-fill-condition-faulting-and-be/)).

## Decisions

- **The name is never said.** "The road says your name in two pieces" is the only clue, and the bass man has been saying it since the first second.
- **The ending.** The car takes 2.94 slabs to stop, so the front wheels go over the last joint and the back ones don't. The road stops in the middle of the name: "da". Nothing. The engine ticks as it cools, each wait longer than the last. When you are waiting for a tick that doesn't come, somebody says the other half,
  very quietly, not in the stairwell and not under the floor: from the passenger seat. Before that the brakes cut the chorus one word short, "who left the lights on in", so the word everybody is waiting for is the one that comes from the seat.
- Planted for it: the belt light "says there's somebody there", the girl at the toll takes money for two.
- **What is in the seat is a lamp.** It was a coat until the parent agent, reading all eight songs, found five with a coat in. A table lamp with the belt on sits up better than a person did, trips the belt light, and makes the hook plain: somebody left the lights on in it.
- **Something interrupts the question every time, on the highest note there is:** the moon in the seat, the lamp in the car, the peach in the door, and in the end a real deer in the road, to the same four notes.
- The shape of a deer is cut off twice: in the dark, "the shape of a", and the lights come back on.
- The bass stands still, on D in the verses and F in the choruses, and moves for the first time when nobody is singing (`clouds`), and again in the last chorus.
- Nobody dies. The hole in the road is only a shape.

## The hook

Round one, twelve hooks (`song/hooks/1-twelve.txt`), listener `grove-149`. The hidden pair tied and it said they were identical. First: "Who left the lights on in you", "an irresistible little dip and rebound… I think I'd still be singing it in the morning". Second, both times, the coat: "the most convincing human speech here… I find this the most moving
of the thirteen". Last: "the road says your name in two pieces", so that is a verse line. My own favourite, "Deer in the road, don't look at me like you know me", came in the middle twice. Its advice: leave out the line after the third question and let the last "you" go up and stay.

Round two, eleven versions of that question (`song/hooks/2-eleven.txt`), listener `nettle-816`. It called the hidden pair (`b` and `j`) identical and put them level. First: the one where somebody breaks in with "deer in the road" and then asks again. "The high interruption startled me. When the tune returned, she seemed to be
addressing somebody else… the return means something different because of what happened in between." Its one change was taken: the very last "you" leaps to the note that began "deer", with nothing after it. Of the version that stops at "on" it said "my mind keeps supplying the missing 'in you'", which is how the song now ends.

## Listeners

**One (`vale-101`, the opening; `amber-436`, the ending; two versions, one of them twice).** The hidden pair was called identical both times.
- What worked: the road before anything is known ("something enormous and unfamiliar was approaching"), the moment it turns into a chord ("the first wonderful deception… big enough to be satisfying"), the slowing ticks and the wait after them ("I started anticipating each one… the quiet was right").
- What didn't: a bass man with a hard d and a bright "uh", the same every bar. "Quite comic… a very solemn man doing the bass part of a novelty a cappella song." At the end, "a cartoon bass singer who has missed his cue. The last entrance almost becomes a punchline." With only a hum there, he wasn't noticed as a man at all.
- So: his mouth is nearly shut now ("doo-doom"), he is cut from long notes really held, and no two are the same stretch (`stairwell.doom`). The last word is a breath and half a hum.
- The stop was heard as a crash, "a car accident". It must not be. The car now holds back, stops short, idles, is switched off, and the driver breathes out.
- "Give the lead a genuinely surprising second phrase at 21 seconds… a much longer, more exposed note… while that immense sound comes back underneath." Done: "your LAMP" goes up and stays, and the stairwell opens under it.

**Two (`cedar-233`, the opening; `umber-949`, the ending; the new version against the hummed one, and one of them twice).** Both hidden pairs were called identical.
- The ending: the new one first, "fairly confident". "Around 23s someone draws breath very close to me… suddenly there's somebody there, and I'm wondering what they've seen or done… That's where I stopped listening to a song and started listening for somebody." Nobody heard a crash. Against it: the last syllable is still said too clearly, "a deadpan joke, especially if heard as dumb". It should be "involuntary, almost too difficult to get out". Done: no d, a hum that catches, starts again and runs out.
- The opening: the hummed one was preferred, because of a "tss, dss" on every beat of the new one. That was a fault, not a choice: rubbish above 10 kHz on the bass man, now filtered out. "I wanted the sound to continue expanding for another few seconds": the four now climb and grow through the whole lock.
- The lead again: "rather cute, almost like a little creature calling", from the swoops. "By twenty-two seconds I felt I could predict the next sound." Now "LAMP" hangs on the seventh, which nothing under it explains, and a plainer way of singing is on trial.

**Three (`thistle-433`, the opening, two ways of singing the lead; `slate-650`, the ending, new against round two).** Both hidden pairs were called identical.
- The ending: the new one first. "The little second breath is what stays with me… Those are what made me stop listening to the arrangement and start worrying about the person." "The quiet was right." It pictured "somebody sitting stunned in a car that had just come to a stop". Against it: the lone last joint was "a little nasal toot" (now a spoken "da", shut off), and the hum was too round to be the same throat (now the breath runs through it).
- The opening: "I start hearing a mouth… the engine is becoming music." The moving lead was preferred to the plain one, "someone absorbed in singing the tune", with little confidence. The people above were still "a bank of horns". From 15 seconds it turns "cute", "jaunty", "a cheerful little song".
- "Let the low, mysterious voice from the beginning come back underneath and sing a short descending reply." Done: he answers the lamp, and in the second verse the belt light (`reply`).
- So the verse now starts on the shadow side (Dm over F, and C over F under the long note), the people on the stairs are the voices lane's tenor and treble, and the guitars are on the beat: they had been written in sixteenths for a tool that counts beats, which the guitar lane noticed.
- "Tss": the bass man's oohs carry a hiss at 4 to 8 kHz. The first filter was above it; now it is gone (measured).

**Four (`inlet-825`, the opening; `ember-687`, the ending; new against round three).** Both hidden pairs were called identical, and the new version came first both times.
- The opening: "suddenly a great open ahhh. I realise the engine was a musical build-up… several voices apparently singing together". The old one was still "warm brass". "Those first eight seconds are the strongest part for me." Against: "the danger seems to disappear almost completely when the cheerful tune arrives", around 14 seconds; the high calls "cute, almost comical".
- The ending: "This landed the hardest for me… it sounds like one person struggling to get a breath out." "The quiet made me hold my own breath a little… the length felt right." Against: the spoken half of the name, "that's the most accidentally funny moment… remove the little dop".
- Done since, and **not heard by anybody yet**: the half is under the wheel and hardly there; the people on the stairs and the ringing road go on under the first verse; the guitars wait for the pre-chorus.

## Turn two, 03:00

The parent agent's order, after hearing what the first listeners said: the lead grown up ("somebody who has driven since Macon: low, dry, near, half spoken, straight notes, no swoops, short words short; the high calls belong to the doo-wop voices behind"); nothing cheerful after 14 seconds, "so the first bright
chord of the song is the chorus"; a middle that is "3am at ninety miles an hour"; everything really off at "turn your lights off", and the last chorus the biggest thing in the song. Later, after a listener had compared all eight openings (this one seventh, "sounds like a film trailer"; the ending second, "painfully bodily", leave it):
no acceleration, no wash of voices, one man and then a second by the other door, and "the drums should be the road".

- **The lead went down a fourth** (C4 to C5) and lost the gestures measured from Josh's humming, which are what swooped. The verse is close to one note. In the chorus he opens his mouth.
- **The verse stands on D and the chorus on F.** The road and the bass man are F all night; with the bass on D under them that F is a sad note, and when the bass comes up to it on "who" it is the first bright chord. The rule "the bass never moves until the middle" became "it stands on two notes until the middle".
- **The car is at speed when we join it.** The back wheel turns out to be a mouth over five joints: shut, humming, open (`voice.man`). Then a second man on the right doing the same, a third, a fourth, and snaps (`voice.corner`), dry.
- **In the verses the kick is the joints.** The drummer's own kick waits for the chorus.
- Gone: the bass man's answers to the lamp and the belt light, the stairwell under the verse, the ringing guitars in threes everywhere but the pre-chorus.
- **The middle is twelve bars** and a guitar climbs through it to the highest note in the song and stays there until the lights go (`band.cry`).
- **In the dark there is only the road and him.** The bass man is gone too, until he is asked "is it yours?".

**Five (`inlet-952`, 12 to 40 s, first new lead against round four).** Pairs identical. The new lead "generally grown-up, low and understated"; the old "distinctly cute and cartoonish". But the old arrangement first: "more spacious, more hypnotic and a little eerier". The palm-muted guitar in the verse was "springy", the tune "bobs". Both changed.

**Six (`kelp-218`, the verse, against round four).** Heard three copies of the new one as identical and put them first, "fairly high" confidence. "Much more grown-up. I picture a man in his thirties, quiet, thoughtful… Hypnotic, gently moving, faintly eerie… The higher melody feels earned after the restrained verse." Asked for him to commit to the first big note of the chorus.

**Seven (`kelp-322`, `pine-970`, the middle; `larch-428`, the return).** Pairs identical. The first middle "circles"; with the climb, "a much clearer destination… the sudden disappearance of everything feels earned… I wouldn't sacrifice that size". The return "a genuine release… that wait is what makes the chorus feel earned". Against: a bright wash over him in the last
chorus (a ride and a tambourine, since turned down or gone), and a voice that begins, holds and leaves every note the same way.

**Eight (`willow-626`, `quartz-771`, `cedar-750`, `maple-701`, the opening at a steady speed).** Pairs identical every time.
- The first steady opening lost to the old accelerating one: "dum, bum, ah… a little rhythmic vocal routine. It's quite catchy, but it lets some of the mystery escape." The acceleration stays out all the same: another song of tonight has it.
- Then a version that lost badly, and why: his notes joined up (nobody could say he was a man), an open "ah" at the drop ("comically grand… an old keyboard choir"), and breath at half the level of the lead ("rough, sweeping, scraping"). All three undone. Air in the lead is .07 to .14 now.
- Then: "I was hooked around 7–8 s, when something apparently human appeared in that rather inhospitable sound." The answers became one long hum to a bar: "more haunting… the arrival feels more earned". "I want to hear where that new instrument goes."
- `reed-145`, on that version: "leave the opening alone… the strongest invitation into the song. I'd keep listening." At the drop the bass man breaks his pattern once and holds a note over the next joint.

**Nine (`maple-203`, the return; `pine-666`, the second verse).** The return "the most affecting thing in the excerpt… from someone apparently alone to a room full of sound". The second verse "a man about 35–45, fairly reserved".

**Ten (`kelp-135`, `reed-417`, the ending).** Both would leave the ticks, the wait and the voiced breath alone: "the part where I stopped listening to a song and started worrying about somebody." The half name went unnoticed, so it stays. The falling, ringing road under the brakes was "a little cartoonish", "an electronic notification": now the bass man's
mouth shuts as the car slows, the opening backwards, and the next listener put that first.

**Eleven (`grove-527`, the whole song).** Would play it again, "for the guitar, the winding vocal melody and the last return of the band. Fairly confident." Best: 2:06 to 2:13. Weakest: the regular grunts at 0:07 (now hums), the ticks (left, on the parent's order), and the second chorus not going anywhere (now the bright guitar and the lamps stop for "I could
read the map by you", which he nearly says). Its first wish, and everybody's: a lead with "more individual phrasing… I wouldn't confidently identify the lead as a person singing". That is the stand-in.

**Twelve (`juniper-771`, the whole song, a second person).** "I'd play it again… I'm fairly confident about wanting another listen." Best: 2:07 to 2:15, "the full return felt earned". Weakest again 0:07 to 0:14: "like somebody repeatedly pressing a button that makes a funny voice". So his notes before the drop have different lengths and
strengths, one is left out, and his mouth stays half shut until the floor goes. Three listeners asked for one vulnerable moment at 0:22: his voice gave out for a tenth of a second on the way up to "hungry", with breath in the gap. `maple-542` heard "a conspicuous rushing, swiping sound across the high note… distracts me from the best part of the melody", so it is out again. That moment needs a real mouth, not an envelope. On the opening the same listener: "leave the opening alone. That's the most distinctive idea in the whole excerpt." The bass man's repeats before the drop are still "slightly funny, like a solemn cartoon procession".

**Last (`grove-537`, `fjord-168`, the opening).** With the bass man's mouth kept shut until the drop, `grove-537` could not tell it from the one before and still heard "bah, bah… a separate short ah answers him". That was the second man, doubling every joint. He hums one long line now. `fjord-168`, pair identical, put it first, "quite confident":
"Much more serious and mysterious. Nothing particularly cute or jolly… The entrance feels bigger here because the preceding sound leaves more room for it… In B and C I keep wondering what's making that sound and where I am." Against: the lead "somewhere between a singer and a soft horn", and once more the wish for one human catch at 0:22.

**Weakest thing left at the end of turn two:** the lead. Everybody hears the feeling in the tune and nobody is sure there is a man. A real take, or a better person on the high notes, would change this song more than anything in the arrangement. After it: the second verse, 0:48 to 1:04, where both listeners to the whole song drifted a little.

From other lanes tonight: the verse and first-chorus guitars listen to the singer (`accompany.Part`), and the snare has its body back (`weight=8`).

## Turn three, 05:15: he has the words

The voices lane had him sing this page on the hum's own line; two blind listens put him over the hum (6 and 7 of 10 for a person, the hum 1 to 2). The hummed one is `versions/v7`, and `voice.hum()` still makes it.

**What was asked.** The question in the chorus should be asked and not followed; shorter long notes; "toll booth charged me" was misheard; and the opening, last of eight side by side ("the first 11 seconds repeat the same ominous promise… in a familiar film-score way… put the first sharp metallic crack at about 4 seconds, leaving an unexpected
hole in the next pulse"), should have something only this song has by four seconds.

**The opening now.** A window down an inch, a real engine, rubber on joints without the boom under them. The fifth joint is a steel plate (`score.PLATE`), the sixth isn't there (`score.GAP`), and in the hole he says, under his breath, "say it again". The road does, and that is the first time it is a voice. He winds the window up to hear better. The long hums before
the band are gone: the three men come in one a bar, answering the road as they do in the verse, with a snap. `ember-104` heard it against "the moon's in the passenger seat" in the same place. Pair apart by one step, ranking 60% sure. It first: "**4.4 seconds.** 'Say again' immediately requires another person… I want to hear the missing half of the conversation."
Of the moon line: "a lovely, lonely image… I decided to stay at 5 seconds"; it is still the first line of the verse. Asked for two seconds less before the verse: the men have three bars now and not four.

**The question.** `heath-527`, three ways, the pair heard as identical.
- As the hum sang it: "mostly asking… the second question feels like a very faithful repetition of the first".
- Said as if about the car, "in you" added after a gap, then LIGHTS leaned on, too early: last. "Lights, ON, in you has such pronounced individual placements that the sentence briefly comes apart… a little theatrical."
- Turned over slowly, then late and left unfinished, then to somebody: first. "The most convincing person asking somebody a question… it feels like he loses his nerve or lets the other person finish it… I found myself supplying the words in the gap." Its last "on in you" had a joint in it, so that one goes in one breath again.

**So the rule for the whole song:** he varies when he starts, what he holds and whether he finishes. He never puts a gap inside a sentence he does finish. Each chorus has its own order; the second leaves one unfinished before "I could read the map by you", and in the last the brakes finish it for him. "Seat", "car", "door" and "road" are a third shorter, because long
even vowels are where the machine shows.

"The girl at the toll took money for two", on the same notes.

**The whole song (`quartz-138`, a new listener, the hummed one hidden beside it).** The one with words first, "high confidence": "I'd play it again to hear the ordinary details change meaning now that I know where the song goes. The question stays with me… One makes me wonder what's making a sound. Two makes me wonder who used to be in the passenger seat."
"I decided to stay at 0:05. 'Say again' made me wonder who had just spoken, what he'd missed." Best: 2:00 to 2:09, "the song trusts me to remember a word". The man: "roughly 24 to 32, slightly awkward, gentle, observant, with a dry sense of humour"; not old, not theatrical; "close to bored" at 0:47.
Against, and what was done: the toll verse "the least convincing vocal sound… let the toll line run together naturally" (its words now run on, and "I keep telling it no" is one quick sentence); a split in "yours" (one note now); "lamp in the car" and "peach in the door" "a singalong for children" (a quarter softer); "I'd love to hear one asked very quietly"
(the second question of the second chorus); him a little far back at the end, and a guitar that pokes out at 1:43 (up 1 dB and down 1.2). The ticks were "a little deliberately illustrative": left, because two listeners before wanted them left alone.

**The second verse sung again (`amber-331`, against the one before, pair heard as identical).** The new one first, "roughly 75%": "'I keep telling it no' is particularly conversational… more interested in the man and what happened to him." Of the two questions after it: "the first sounds more like a question. The second sounds like he's repeating it to himself, almost
accepting that nobody will answer… resist making the second question more dramatic." Still there: "the electronic catch" in "telling it", and a little nose on "name" and "me".

**Weakest thing left:** a machine edge on a few of his words, "telling it" most of all. Nobody has heard the last quiet part and last chorus since they were sung again ("yours" on one note, a clearer "who" at 2:23, him 1 dB up).

## Sounds

All CC0, listed one by one in `found/SOURCES.json` (FSD50K and the USC Hefner archive). The four singers are SoulX-Singer with made-up people's voices behind it (`soundings/instruments/stairwell.py`, `banks/README.md`); the driver is the made-up man in `soundings/voice/worded.py`; the steel plate is `clanks` from `banks/trains`; bass, drums and guitars are ours.

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |
| The night's version, with all eight | 23 Dec 2026, 09:10 | "These are terrible. You took creative and did creepy and weird and raspy and minimal. They should still sound full and beautiful. Most of the voices are super creepy." | My reading: A made-up man; somebody missing in the passenger seat; narrow (.16) | Stopped. Nothing here goes on as it is |
