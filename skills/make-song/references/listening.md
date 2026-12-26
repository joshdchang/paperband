# Having it heard: the blind listener

You can't hear. Codex on this machine can take sound in directly, so it can
listen for you. Josh asked for this loop: "use codex to blind listen and improve
stuff via a review loop". The usual rule that nothing runs on Codex doesn't cover
it: "the skill overrides the codex rule its for listening to music not coding".
Use Codex here for listening and nothing else.

**Promising, not settled.** First used on 22 Dec 2026. In two auditions it was
given the same file twice under different names. Once it called the two
identical; once it leaned slightly to one and added "I wouldn't swear to the
difference". So its ear is steady, and its small preferences are noise.
The first song from the loop that Josh judged, Gold in the Throat, he disliked:
"chaotic", "no emotional resonance", the voice "a bit grating". The listener had
picked that voice out of eleven and preferred each new mix. The loop removes
faults; it can't tell you the song is worth making. Write what he says in
verdicts.md, and here if it changes how far to trust the listener.

**Never steer by how much it likes something.** On 26 Dec 2026 thirteen drafts of *The Ground Lets Go* were steered by its marks for "epic" and "inspiring". It put the last one above both of Josh's references; he said "your judge is
miscallibrated this sucks". The same reports had called it "orchestral" and "stock" every time. So:

- Its words for what is wrong are the verdict. A word he uses against music ("orchestral", "melodramatic", "cute", "corporate") outweighs any mark.
- Ask what gives a piece away within five seconds, whether it could stand on the same record as his references, and what he would say. Don't ask whether it is moving.
- Before believing it about something new, try the brief on pieces he has already judged, unnamed, from two places in each. Told about this person and warned that earlier marks were wrong, two listeners put draft 13 ("melodramatic",
  "Disney" for draft 2) and draft 3 ("cute", "jazzy") at the bottom, as he had. Both still liked *Light Under the Door* better than he did and *Stay Till the Static* less, so it is better, not right.

## Contents

1. A full listen · 2. One word, one passage; an audition · 3. How to read what it says · 4. The loop ·
5. When it goes wrong

## 1. A full listen

```bash
paperband blind ~/Downloads/Honey-in-the-Wires/honey-in-the-wires.mp3 ~/Downloads/Stay-Till-the-Static/Stay-Till-the-Static.mp3
```

This cuts the whole song and three pieces of each other song into 29-second
clips, evens the loudness, shuffles the names, and writes the brief beside them
in a folder whose name gives nothing away. It prints a title and a one-line task.
Always include one or two songs Josh has already judged: without them you can't
tell a hard listener from a bad song.

Start it with `delegate_task`, using the printed title and task exactly:

```
target: {providerInstanceId: "codex", model: "gpt-6.3-astra", options: {reasoningEffort: "medium"}}
```

Only that model takes sound. It usually reports back within a few minutes. Don't add
anything to the task: not which song is yours, not what you changed, not what you
hope. It will find what it is told to look for. The key is in `build/blind/`;
open it after the report.

## 2. One word, one passage

He says a word about how something sounds ("scratchy"). Export every player at the level it has in the mix
into a folder, then `paperband point "scratchy" 54 13 build/solo`. The listener gets his word, the passage, and each
player alone and unnamed. It named two guitars and the bass in v5, then the voice's own breath in the next
mix, which no measurement had put first. Send it again after the fix, to somebody new.

And for hooks, `paperband hooks ask`: it hears each once and then has to sing back what it remembers.

## An audition

For one decision (a voice, a sound, a hook), compare versions of the same 15 to
29 seconds instead of asking about whole songs.

```bash
paperband try softer                  # a copy of the song in tries/softer; the stems are links
#   change tries/softer/song/..., then: cd tries/softer && paperband round lead
paperband audition 11 24 build/print/SLUG.wav tries/softer/build/print/SLUG.wav tries/darker/build/print/SLUG.wav
```

From second 11, 24 seconds long, two to six versions. Each is in there twice,
the second time round in the opposite order, because **what plays first has an
advantage**: on the ending of Put Your Ear On It (23 Dec 2026) six listeners
split three and three, and all six preferred whichever came first, by a point or
so. A version's place is the middle of its two. If its two copies land as far
apart as the versions do, you learned nothing. Until that day only one version
was doubled and the order was simply shuffled, so an older win of a point or
less, from one listener, may have been the order. Make the versions properly
different: small changes come back as "the same". When it stays a tie, decide on
what listeners said about that passage inside the whole song.

For an instrument, `paperband players a.wav b.wav ..` sends different short pieces and asks of every
instrument in them: what is it, is a person playing it, what gives it away? Read a score beside the ones it gives the rest of the
band in the same clip (our guitar gets 6 or 7, the drums 3 to 5), and send the bare recording too: it tells you whether the fault
is in the recording or in the player.

Evening the loudness removes "louder is better". It also hides a change that is
only about overall level.

## Several songs side by side

A listener with one song hears whether it works. Only one with all of them hears that two are the same trick. When songs are made
together, or before a new one joins the old, `paperband ends a.mp3 b.mp3 ...` sends the first and last 24 seconds of each
and asks which stops you, which you'd skip, which two do the same thing, and whether the voice is the same person every time.

On the eight of 23 Dec 2026 each had already been through its own listens. Side by side three of them sped up into the music, two ended on a big finish,
a gap and one small sound, and six had the same singer: "the pitch curves beautifully, but the sound stays remarkably unchanged through the curves". None of that is audible
in one song. Two things won: **a question asked out loud and answered wrong** (two knocks, a wait, a different knock back), and **something violent beside something gentle with no
reason given**. What came last each time was a striking first sound followed by an agreeable band, which "settles the question quite quickly".
A second listener, two hours and a round of changes later, put the same song first at both ends "by a considerable margin", and said of the rest what one song at a time never showed: the same smooth hum "arrives after an extraordinarily individual opening", and "those worlds start to sound much more alike".
Both listeners put Stay Till the Static last or nearly last at both ends ("very assured, very familiar"). It is the song Josh loves most. So this finds which of ours are alike and which has nothing to say for itself; it doesn't find what he will love.

## 3. How to read what it says

| It says | Trust |
| --- | --- |
| What an object or instrument sounds like | High. This is the best reason to use it. It has caught sounds the listening model was sure about |
| Where attention sharpened and drifted | High |
| Harsh, buzzy, buried, too close, comic | High, above all when the mix report points the same way |
| The hook, sung back | Useful: if it can't, or sings back something else, the hook isn't clear |
| Which version is better | Only if the hidden pair came out together |
| Which song is better | Weak. Its taste isn't Josh's |
| Exact levels, chords, "missing bass" | It is guessing. Measure |

That table is about the Codex listener. The small listening model behind `paperband ears`
only sorts sounds into the phrases you give it, and its word for a *style* means
little: it calls the opening of Honey in the Wires 63% "a circus or novelty song".
Use it to check that an object reads as that object. When a style label worries you,
ask the same question about songs he has already judged.

**How often it agrees with him, measured** (22 Dec 2026, `paperband taste`): given his
past remarks and his old songs in blind pairs, it picked the one he had preferred
in 44 of 65 pairs, 67%. On short clips of one hook it was right 9 times out of 9;
on versions of one passage about 7 in 10. On whole songs it was right 8 times and
wrong 8, a coin flip, and it put a song he disliked first. The remarks it read
were partly about those same songs, so the true figures are lower. So let it
choose between hooks and between versions of a passage. Never let it choose the
song, and never take "it won" as a reason to send one.

Where it differs from Josh, so far:

- It called the opening of Honey in the Wires "quite abrasive", and another
  time wanted its telephone and footsteps turned down. He called that opening
  "like incredible".
- Asked which of eleven voices was best, it chose the clear, high one he then
  called "grating". For a voice, start from the hum in Stay Till the Static, which
  he loves, and use an audition only between versions near it.
- It never said Gold in the Throat had no feeling in it. Ask yourself that before
  sending anything to be heard; the loop won't.
- In one listen it ranked Leave It On over Honey. He prefers Honey.
- For anything that sings, it is no guide to him. It gave 8 for a person to a fiddle he called "robotic and pulsey", and 8 and 8.5 to a blend he called
  "terrible… a whiny voice cracking up"; and it called "lounge" and "a cello" the whispered saxophone he likes most. Use it there for one question: which
  of these two is the machine, and at what second did you know (`paperband machine`)? Then let him hear it.
- It leans quieter, safer and more tasteful. He asked for creative risks.
- It praised the slow, bare opening of the first One, Two, Three, Nobody. He said
  "this starts too dark and slow for too long i got bored". It had also said its
  attention drifted at 0:28 to 0:38, twice, and that was treated as a footnote.
  **When it says it drifted, that is the first thing to fix**, ahead of any sound.
- It called the second version's opening "instantly interesting" and its rhythm
  "the song's strongest asset". He said the intro "just sort of pumps" and the
  whole thing was "a clown show". The same report did say the voice was "so
  distinctly cartoonish that it briefly makes the song sound like a novelty
  record". **A word like cartoonish, comic or novelty is about the whole song**,
  not one sound. Stop and question the idea; don't start an audition.
  The brief now asks every listener whether a song is comic and what it made them
  feel. Asked that way, a fresh one put that song last and called it "a novelty
  record" and its ending "a punchline".

So fix what is *wrong* on its word, and leave what is *bold* to Josh. If its
advice is to soften the strangest thing in the song, that is usually the thing to
keep. Anything he has praised stays, whatever it says.

## 4. The loop

1. **Full listen** once the song is complete and passes the checks.
2. Open the key. Set its complaints beside the mix report and what Josh has said
   before. Pick the **one** problem that costs the most.
3. **Audition** three to five real answers to that problem.
4. Copy the winner's change into the song, `paperband round`, read the report.
5. **Full listen with a new listener**, old version against new, with no hint of
   what changed. If it can't tell them apart or prefers the old one, go back.
6. Repeat while the same listener's worst moments are still faults and not
   matters of taste. Two or three rounds is normal; then it is Josh's turn.

Give each full listen a fresh listener, since one that has heard the song before
is no longer hearing it for the first time. To ask a follow-up about the same
clips ("what exactly buzzes at 0:12?"), write to the same one with
`t3_thread_send`.

Tell Josh it was heard by a listening model and what that model disliked. It is
not the same as a person hearing it, so don't say "it sounds good".

**Recutting a song he already loves** (Stay Till the Static, 22 Dec 2026): put the
original in every listen. The first recut lost to it, 65 to 35, on two gimmicks;
with those gone the second won narrowly, and the third won both short passages it
had changed, with the hidden pair tied each time. Listeners named the same faults
independently, which is the sign to act. Josh's verdict on it isn't in yet.

**The first time through** (One, Two, Three, Nobody, 22 Dec 2026): the first
listener called the lead a saxophone; an audition picked a darker, softer voice; a
new listener, told nothing, heard "the same song with quite different treatment of
the lead voice" and preferred the new one with high confidence. A creak it
couldn't place was moved further away and still couldn't be placed. An unclear
sound usually needs replacing or removing, not turning down.

**On Whale in the Pool** (22 Dec 2026) it caught what the naming model had passed:
the whale was "almost a revving engine", and a rattle that "grabs me" before the
first chorus "feels pasted in" before the second. It ranked that song first of
three. A new listener then heard the fixed version against the old one and preferred
it with high confidence, for the softer low voice. Josh had not judged either
version yet, so the rankings prove nothing.

**On Everybody Waves at Trains** (22 Dec 2026) three fresh listeners each named hard
clatter close to the ear, and each got tired of a chorus coming back unchanged. The first
was a level; the second was only fixed by writing new lines and cutting bars. By the third
round the listener could not reliably tell the new version from the one before, a sign that
more mixing is wasted and what is left is in the writing or the voice.

**On Supper's Almost** (22 Dec 2026) five listeners named the hummed voice's steady buzz as the
worst thing left. Smoother consonants, darker quiet notes and held notes that swell or let go were
all heard as "the same". Letting her drop out for one line so a far-off voice answers alone was
heard, and preferred. Give the voice rests and partners; don't spend rounds on its tone.

**On Running Out of Land** (22 Dec 2026) real gulls, running feet and a splash made it
"an animated seaside adventure". With those cut and nothing put in their place, the next
listener ranked it below the version with them: "I had heard most of what this passage had to
say". Both reports named the same two causes, and neither was a sound: the second big entrance
copied the first, and "the beginnings seem to come from the same soft swelling gesture over and
over". Its best moment both times was the same: the band gone, the tune alone, the band back.
**Taking the fault away isn't the fix; ask what the song has instead.** With the entrances made
different and every line directed, the third version came first, over Static. A fourth try at her
tone (closing her mouth between notes, starting each one differently) was four identical clips to
a new listener.

**On the second Running Out of Land** (22 Dec 2026) two listeners ranked twelve hooks nearly alike, then five
better ones exactly alike at the top, and a third, given only the whole song, sang the hook back right. The full
listens put the new version over the old twice and over Static twice, from 70% to "fairly high confidence".
**And a short audition caught what the full listens had hidden.** The song had a new singer too, made to match the records'
numbers. Whole-song listeners chose the new version and complained of "a horn"; asked about one passage, a listener preferred the
old version, for the voice. The old singer on the new song then beat three versions of the new one, twice, with the hidden pair tied.
A whole song can win while carrying something worse than before, so **audition each thing you replaced on its own**, on the
same notes, before the last mix. Here the check on the program (closer to the records) and the ear disagreed, and the ear was right.

## 5. When it goes wrong

| What happens | Why |
| --- | --- |
| "Text instead of sound", "audio omitted" | It read a whole clip in one command and the output was cut. The brief explains reading in pieces of 360000 bytes; point it back to that |
| It tries ffmpeg | Broken in its shell. The clips need no conversion |
| It stops before trying | Fine, and better than guessing. Ask what it ran and the joined length |
| Its proof line names nothing that is in the clip | It isn't hearing. Throw the report away |

The clips stay in `/home/t3code/soundings/.blind/`. Delete a folder when its report has been
used.

**When he sends reference tracks, have them listened to before writing a note.** Put 20 to 30 seconds of the part he named in a listen and ask what happens second by second, what is on top, what is withheld, and what makes somebody catch
their breath. Then put the same clips beside every draft, on the same 0 to 10 scales. *Light Under the Door* was written from measurements of the references alone (tempo, chords, colour) and he asked "did you even listen to the
references". The measurements had the harmony right and missed what the pieces do: a sweep, a pulse that never stops, a climb, and something wide open at the top. References stay out of the repo, out of what he is given, and are never sampled.
A listener who scores a draft 7 has not said he will like it: "adventure-score", "toy-like" and "phone advert" were in the report on *The Ground Lets Go*, draft 3, as small faults of a few sounds, and they were the verdict ("scattered video game music"). When a report names a genre he would not want, change the piece, not the sound it was said of.
**When the scores stop moving, stop polishing.** Six drafts of *The Ground Lets Go* went to the listener in one night, each with his first complaint fixed, and "epic" stayed between 7 and 7.5. Two listenings of the same piece differ by about half a point, so half a point is nothing. Every report had also said the same thing lower down: the figure has no identity.
After two rounds without a full point, leave the sounds alone and write the idea again. A blind choice between several ways of doing one thing (six instruments over the same twenty seconds) was worth more than any whole listen: it took one round and gave an answer.
