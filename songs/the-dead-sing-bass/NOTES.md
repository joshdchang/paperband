# The Dead Sing Bass

**The idea:** a square of singers with one side empty keeps calling "come in" to it, and leaves a hole the size of the answer; by the end the call is coming from the empty side.

**Somebody wants something:** one person on the tenor bench wants the people in the empty chairs to come in on time. She is never sad about it. She says to them what you say to anybody: come in, don't get up.

**He asked for** (23 Dec 2026, of all eight songs tonight): "I want each of them to be a fusion of something. As Pharrell Williams likes to talk about it. Reese's peanut butter cup. Something that taking 2 elements and going really deep and confidently into each of them… not overdoing it." "I want you to try sort of crazy things, interesting things that haven't been tried before." "I think the most important part is the intro, and the ending, and everything else can come through, through that." "They should feel momentous, like something you kind of are just hooked immediately." On words: "Instead of something sort of interesting and direct. And mystical almost."

**Where the two touch:** the feet. The tramp on one and three is the half-time of a break at 170, and the break's snares fall on two and four, exactly between the feet. And the bass: the missing side of the square is the sub.

## World A: the hollow square

- Four sides facing each other, nobody listening; the leader stands in the middle facing the tenors, who have the tune, women and men an octave apart ([Wikipedia](https://en.wikipedia.org/wiki/Sacred_Harp), [fasola.org](https://fasola.org/hollowsquare/)).
- No instrument. The keyer sings the note, each side answers with its own first note, and it starts at once (Wikipedia). The keynote of a minor tune is la ([Ginnie Ely's guide](https://home.olemiss.edu/~mudws/ely/)).
- The shapes come first, then the words. Fa sol la fa sol la mi. A minor tune ends on la, so ours is written in the major key above it (D flat now, A flat at first) and comes home to 6: what the square sings here are the right names for the notes.
- Down on one, up on three, forearm and feet; "Songs are generally sung in strict time, without pauses at the ends of phrases"; downbeats are louder.
- Full voice, hardly any vibrato, "The goal is not delicacy but presence" ([Tom Daniel](https://drtomdaniel.substack.com/p/why-is-sacred-harp-so-loud)). Fourths and fifths before thirds. "the sound comes back at you."
- A room tapping its feet together is normal; one person stamping is frowned on ([USM capstone](https://aquila.usm.edu/cgi/viewcontent.cgi?article=1284&context=dnp_capstone)). "a half-hundred people stomped their feet."
- The memorial lesson: the names of those who died since last time are read out, and a song is sung for them ([Fyffe 1959](https://archive.culturalequity.org/field-work/southern-us-1959-and-1960/fyffe-959/memorial-lesson-united-sacred-harp-convention), [fasola minutes](https://fasola.org/minutes/search/?n=4198)). An empty chair or an empty side is NOT a custom I found anywhere; that is ours.
- What outsiders get wrong: making it a choir (blend, sweetness, swells), a church service, or a show.

## World B: jungle

- A break is cut into single strokes or sixteenths and put back in another order; the big snares stay put and everything else moves from bar to bar; the roll comes from the ghost notes between ([freshwax](https://freshwax.co.uk/blog/jungle-drum-pattern/), [KAN](https://kansamples.com/blogs/learn/how-to-chop-amen-break)).
- 136 played at 165 is about three semitones up: that, 12 bits and a squeeze are the colour ([Reverb, by a search summary; the page refused us](https://reverb.com/news/the-samplers-behind-90s-jungle-and-drum-and-bass)). Bars that delay a snare or leave the first beat empty are what people remember ([Amen break](https://en.wikipedia.org/wiki/Amen_break)).
- Bass from reggae: a tune of its own, at half the speed of the drums.
- Not read anywhere, my own reading: things are taken away more than added, and the sub has nothing else near it.
- Ours is played by `instruments/drummer.py` at 138, two bars, and cut up on the page. No famous break is anywhere in it.

## What is withheld, and when it arrives

Hole after the call: feet only (3 s) → the break (10 s) → the sub, for the first time, on "bass" (first chorus) → the sub singing the two notes back → her, when it is the sub that calls (last chorus) → nobody (the end). Nobody on the right-hand side is heard as a person until the last line of the song.

## Decisions

- Made-up people only, from the voices lane's syllables (`VOICES/people`), through `instruments/square.py`. No real singer.
- The hook, three rounds, listeners told only the scene. Round 1, twelve: "come in, come in" first, "don't get up" second. "The person in the empty chair actually has somewhere to come in." So the second call is sometimes left empty. Round 2, six: "come in, come in, the dead sing bass, don't get up, don't get up" first, both times it was in the pile; "send the second *up* to the high note and cut it dead". Round 3, four, one of them the second half of the chorus: "come in / (hole) / the dead come in from underneath" first, both times it was in the pile ("I can summon the whole call-and-answer shape immediately"); then the clipped "up"; the old version last. "Put *in* an octave below its first appearance and cut it off… for just an instant, she's singing their part." Done: cut off in the first two choruses, and in the last one she stays down there. The chorus is the clipped "up" half and then this.
- One word changes in the last chorus: "I kept the low one warm" is "you kept the low one warm".
- The title first got a big falling tune of its own (`plunge`). It came tenth of twelve. It is now the line the call lands on.

- The opening and the ending, first listener (kelp-611, told nothing): "The gap with the two exposed drum hits", "a very good payoff", "I was fooled by the first ending"; the room of people 5 of 10, "the voices seem to change shape and stop together
  extraordinarily neatly", and the S of sol with the break's hats "a fierce spray". So: everybody on a bench now stops, leans and wanders by himself, one in four can be picked out, the s is 8 dB down, and the second time round only the women call, upwards.
- The break answers the second call, at 7.5 s, and not the third at 10: one empty hole is enough to know that it is a hole.

- Second listener (yarrow-131, the earlier opening and a duplicate hidden among them): the new one first, duplicate tied, the people 6.5 against 5.5, "That change of scale is the hook. It made me sit up immediately"; the ending "a performance finishing,
  everybody leaving the listener waiting, and then somebody remembering there's one last thing to say". Still wrong: held notes fuse into one bright thing; wants one singer you can follow. More throats come with the bank.

- The chorus's last line, rounds four (twelve endings, vale-946) and five (six, fjord-731). "I can feel you in my teeth" came sixth of twelve; "I've got your note", up to the top, a hole, "in my teeth" low, came first: "It was the one where I felt the
  premise happen in the music itself." Then the listener's own advice, "Make 'teeth' the opening 'in' exactly one octave lower", which is the song's idea said better than I had. The rhythm that won leans back over the bar (4 3 3 6): "she comes back in
  high on I've... the first time I could hear her getting cross with them". The break, the sub and the dead throw that rhythm back, one each chorus.
- Three choruses: the hole is filled by the break, by the sub, by the dead. The answer was at 33 Hz until 03:00, where hardly any speaker goes; it is the call itself now, 65 to 87 Hz.
- The middle, first listener (heath-737): "a funeral procession that breaks into a dance, and eventually the dead get to lead it", 7.5 of 10, weakest 1:04 to 1:24. A rewind there read as "a playback malfunction": gone. One man on the empty side who can't wait came in
  instead, just before "you're in before the tune". Under "who's that keeping time" the break itself comes up through the boards.

- Heard beside seven other openings and endings, ours was "the funniest of the record, at both ends": three tentative la's, and "one last rather pathetic la and a final emphatic blow". That is the wrong song; calling the dead in has to raise the hair. So the keyer
  is one man on one low breath, the answer is there before he has finished and all on the note at once, and the side that comes in at the end is eighteen people, low and soft and near, on her own two notes, with nothing after them. Breaths are kept for the empty
  side only; everybody else has feet. In verse two whoever is there low under her lines says "ooh" and not "la".

- The choir (heath-273, maple-791, blind, eight and seven squares of the same fourteen seconds, with duplicates). What the song had been singing with came last or next to last, 2.5 to 3 of 10, "a bright, comic instrumental quality": every syllable stretched
  slowly, pushed by a big lift at 2.9 kHz and a filter for each mouth. The people lane's own throats beat it, and then what each singer does inside a note mattered more than which throat: his own swell, his own 15 to 40 cents away from the note and back, his own mouth
  opening while the next one's shuts. 2 went to 6, "stirring", "haunting". That is `instruments/square.py` now. Still short of real: "the sound settles into one very stable, polished mass".
- The break's snare (larch-191, five drops with a duplicate): damped with its body 8 dB forward first, "weighty, cracking, rounded, carries well"; the rest a near tie.
- Verse two (umber-422 and grove-987 both put the weakest twenty seconds there; the low answers were too far behind her): she can't finish anything now. He says her last word for her and the band stops to let him; by the last line they get to the end of the tune an eighth
  before she does, on "you're in before the tune". The door lines lost two bars.

- Whole song, quartz-970: 8 of 10 ("the song delivering on its premise" at the third chorus's first call; "I actually wanted a little more" of the crowd having it to itself). Asked for: a short reply you could sing round the house, in all three choruses; an
  interruption in verse one near 0:25; the return of the lead after the shapes shorter. So the reply is one rhythm now, 4 3 3 6, by one man in the first chorus, several with the sub in the second, all of them in the third; verse one stops dead after "nobody in it";
  the square answers "one long line" with one; shapes has four more bars in which the two sides pass it back and forth; the last song of hers lost its first four.
- The two ends, slate-672: this opening first, 80% sure, "Moved, 7", people 7 of 10 against 5. The older ending first, 80%: held breaths beat re-entries, "several fellows trying to get a phrase started together". They hold it now, and the few who come back do it on a
  closed mouth. More quiet after it.

- Whole song, birch-285: 7.5. The one man's reply at 0:49 is "my favorite compositional idea in the song", "it grows from one very intelligible fellow to a whole row of basses"; best ten seconds 2:24 to 2:34, "the dead have learned the song and can now sing it
  themselves". Against it: "darker as it gets bigger", the middle too long round 1:53, the crowd changes vowel together, "teeth" wants a destination. So: she asks the floor once and not twice, and the reply is down there already; the low middle of every bench is
  thinned and the break's top comes all the way out in the last chorus; the feet stamp "in my TEETH" with her and are silent in the hole before it. The middle is 3 to 4 dB quieter.
- The ending, pine-785: the new one, 8 of 10 sure, "Moved, 7", comic 1. "Its last phrase feels more human and less like an effect."

- Whole song, kelp-356: 7.5, "haunted". "The men have already announced themselves"; "that is the cleverest piece of development in the song"; two listeners running lost interest from 0:17 to 0:37, wanted the last line's first notes "cleaner, more decisive", and heard one
  man at the end. So: verse one begins with no break at all; in the lines about who sits where each side answers from its own place when she names it, and nobody names the fourth; feet and the chord hit "I've got your NOTE" with her; the man who couldn't wait is in every
  chorus by name; the last four bars of the shapes are feet and people only; and at the end three pairs stay on her first note while the rest go up to her second.

- Whole song, pine-728: 8. Ends, thistle-861: the open fifth at the end, 8 of 10 sure, "Moved, 8 ... unexpectedly communal"; the last of three rounds in a row that kept the new ending. Weakest is verse one still, 0:17 to 0:37, "I was waiting for the people to come
  back". "Know your part, it's one long line" is cut (a good line in the slackest place). After "nobody in it" a man on the empty side breathes in, a bar goes by, nobody sings, and she says "come in".
- The choir again (umber-456): everybody with his own mouth for "la", some climbing up to the note, and 5 dB more of the room: 5 to 6 of 10, first for being human and first for a record. The one who stands out front on each bench was "a small brass instrument" when he
  was 4.5 dB over the rest; 2.5 now.

- Whole song, pine-981: 7, "haunted"; verse one is out of the weak list ("an extraordinary inhaling sound around 0:24"). "The low men are its best idea", "the thing I came away wanting to sing was the low men's answer": they come up 2 dB everywhere and the break and the sub
  step back for their words. Weakest is 1:49 to 1:59, so when she says there is nobody at the window he answers her, an arm's length away and hardly singing, and when she says it of the stove he starts to and leaves it.
- Her bends (osier-420: all of them, six tenths, three tenths, with a duplicate): nobody could tell them apart, so she stays as she is. The last line's rhythm could be sung back, 9 of 10 sure, the notes 8.

- Whole song, thistle-724: 8, "haunted", "the sense that the dead gradually learn the song, and eventually don't need her to sing it for them". The near man's "fah" after the window was "a very serious man doing a funny voice", so he hums with his mouth shut; the middle is two
  bars shorter; the low middle of the last chorus thinner; the last stamps are boots on boards and not metal.

- Whole song, umber-426: 8, "haunted", best 1:58 to 2:08, "that's the song in miniature"; "Especially that wait. I thought the song was over, and then somebody was still there." Two in a row at 8 that would play it again. Still said against it: the first verse while she is
  alone (0:25 to 0:32), a crowd 6 of 10, and the two tunes at the climax on top of each other. The dead sit on the right now, where their chairs are, with the drums and the sub a decibel lower there.

- The last chorus before and after that move (amber-290, with a duplicate, heard in mono, so not where they sit): no difference, 8 and 8 and 7 of 10 for following both tunes. Kept, because the right is where their chairs are.

### Round three: her words, and nine people in the square

- Four women, the hum and a hidden duplicate over a verse and a chorus (willow-681): the words 6 of 10 to play again, the hum 3. The four women were called one singer: who she is didn't matter. Where she sang did: at the top she was "a different, much smaller person".
- How high (umber-864, everything twice, there and back): where it was written 4.5, three semitones down 6.75, five down 8. Then five against seven (juniper-378): 7 and 8, one person all through 6 and 8. "The first makes me miss somebody." So the song is in B flat minor and she
  sings F3 to B flat 4. What was named each time was "I kept the low one warm".
- The square down there with her was duller and more comic, 6/4/4 against 7/5/6 where it was (reed-730). In the new key it can go up five instead of down seven, the same notes: 8/6/7 against 6/5/6, thrilling 8, "somebody trying to outsing everybody else" (fjord-839). The dead went up with it,
  two of every six of them an octave under. The sub plays an octave over what is written, 58 Hz for home.
- The bigger choir apart from her words: the old five people against the nine, same key, same hum (juniper-834, there and back): 6/5/4 and 7/6/6, 85% sure, "how the low men belong to the crowd". The old one was "frightening" and the new one "thrilling"; the bellow that made people smile is gone. An earlier
  listen said the same by more, but its files were called "old" and "people", so it doesn't count. A rough man among the dead, and looser starts: 7 against 6 (cedar-531, not there and back).
- Words against hum in the real mix, same square (juniper-938, there and back): play again 8 and 6, a living person 6 and 4. For the hum: it blends better.
- Her rhythm is written for words: nearly a note to a line, "dead" shut before "sing", a hole after "note". A word reader (whisper) still writes "dancing bass" for the first "the dead sing bass"; the listeners who heard it wrote it down right.
- Whole song (quartz-866): 7, "haunted", nearly every word written down. Weakest was the second chorus, "I know what comes into them", and the low men sat on the wedding line. So in the second chorus she sings "the dead sing" and leaves them the word, and they are alone on it; they are
  3.5 dB further back in that verse; the breath on the empty side at 0:21 is quieter.
- That second chorus against the one before it (willow-120, there and back): 9 and 8 to play again. "The biggest surprise in the four listens. It's funny for an instant and then quite creepy."
- Whole song, pine-487: 8, "haunted". "I put my foot down and somebody put it back" is the line it kept; best 1:56 to 2:06, "an actual event happens in the music". Still said against it: 1:23 to 1:43 is the weakest stretch even now (it heard the men on "the dead sing" as an enlargement, not an event);
  the crowd 5 of 10, "the same jaw"; she 6.5, "thin, slightly pinched" on the high "come in"; "tune" at 1:14 is lost under the low men; the first man's answer is near a comedy bass. The ending has a long tail.
- Her hum is kept for whoever sings it: `soundings render hummed`, mixed in her place.

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |
| The night's version, with all eight | 23 Dec 2026, 09:10 | "These are terrible. You took creative and did creepy and weird and raspy and minimal. They should still sound full and beautiful. Most of the voices are super creepy." | My reading: The dead answer from empty chairs. Listeners' praise was "haunted" and "creepy", and I took it for praise | Stopped. Nothing here goes on as it is |

## Sounds used

| Sound | Source | Licence |
| --- | --- | --- |
| The break, kick, snare | the live kit, `banks/drums`; hands from the Groove MIDI Dataset | CC0; CC BY 4.0 (credit in banks/README.md) |
| Feet | `banks/guests/people` | CC0 |
| Chair, breath, a step | FSD50K, see `found/SOURCES.json` | CC0 |
| The square | people who don't exist, `banks/people`, nine of them, made from VCTK talkers | CC BY 4.0, credit as below |
| Her | a made-up woman, `voice/worded.py`, from the talkers in `banks/people` | CC BY 4.0. Print: Junichi Yamagishi, Christophe Veaux and Kirsten MacDonald, "CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit (version 0.92)", University of Edinburgh, The Centre for Speech Technology Research, https://doi.org/10.7488/ds/2645, CC BY 4.0; changed (played slower or faster, and sung anew by a model as other people) |
| Sub | ours, `instruments/floor.py` | ours |
