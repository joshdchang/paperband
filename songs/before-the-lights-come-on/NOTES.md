# Before the Lights Come On

**The idea:** the power goes out on a whole street and everybody comes outside in their socks. She has until it comes back to say something to one person. The hook is the title with a comma in it: "come on, come on, before the lights come on".

**He asked for** (22 Dec 2026, his words): "Okay, make a completely new song."

He had just said "I think we are micro-optimizing this… how can we get to a step change in quality here?… my goal is to make a song that is better than any song I've ever heard", and asked "What are truly the bottlenecks between this and feels like or watch?" My answer was that nobody
performs the tune. A page for him to hum on was made the same evening; he had hummed nothing yet, so this one was written from nothing.

**What the idea decides:**

- *The opening.* She hums along with the fridge. The switch goes on the note where the word "lights" will be, the motor runs down from G to E, and a guitar is standing on E.
- *The harmony.* The fridge is real and hums a G chord. Nobody else is ever home on G: the band goes round it (C, D, E minor) all song. Home is where the lights are on.
- *The hook.* Two calls on one note, then LIGHTS flies up, then a hole.
- *The second tune.* A quick line the guitar plays in the dark at 0:04. The street gets words for it at 0:51 and it goes into the hole in the hook from the second chorus on. At 2:08 it is all there is under the street, who sing her own tune to her until she takes it back.
- *The end.* She never sings the last word. The switch does.
- *Why it is fast.* It has to be said before the power is back.

**What is withheld, and when it arrives:** the bass until the first chorus. Anybody in the hole after "come on" until the second. The last "on" goes up each time: E, G, and B, the note she was humming with the fridge. The home chord until the last bar.

**The singing.** 57 takes he hummed on another day were measured, 469 notes: how he gets onto a note, what he does on it, how he lets go, how late he is. For every note here the nearest of those moments is found and she does what he did (`paperband/voice/gesture.py`). No sound of his is in the song.

**How the hook was chosen.** Twelve, then nine more made from the best two, blind (`song/hooks/`). Two listeners put "long" first in round one; in round two "hold", which was there twice, came first and level with itself. "skip" was "the most distinctive", so it became the street's tune.
"long" is what she sings over the street at 1:28.

## Versions

| Heard | What it said | What changed |
| --- | --- | --- |
| The same tune sung by the rules and by his gestures, two listeners, five clips | Both sorted them correctly without being told, and both preferred his: "playful, impatient, already pulling me along. I believe her" | She moves his way. The climb onto a high note is twice as quick as he does it, because over a band it was heard as a slide |
| First mix, whole, beside Honey and Static | "The most memorable hook, the most satisfying guitar playing, and an ending that makes the opening more interesting." Second of three, close behind Static. Against it: the crowd at 1:59 "startlingly loud", a rubbery run at 1:01, high notes like a muted horn, talk in the background it kept trying to make out, less surprise each time the last chorus came round | Crowd down 11 dB. The second verse has fewer, longer notes. High notes darker, "on" with a rounder mouth, an L made with the tongue ("lights" was "waah"). The street too dark to have words. In the last chorus the band drops out and she and the street change places |

| Second mix, whole, beside Stay Till the Static and Running Out of Land v6 | "The most immediately identifiable sung hook of the three", best from 1:56 to 2:05. Second of three, close behind Running Out of Land. Against it: the jump to LIGHTS was a comic "mwah-WAAH" (she scooped into it and sagged after), 0:50 and 1:26 drifted, the quick run at 2:16 sounded made by a machine, a hard edge at 2:26, the ends of lines curled, the first guitar note startled. It wanted one chorus held back | Any step wider than a tone and a bit now lands fast, and no line ends in a curl: what is kept of his humming is when and how strongly, not how slowly he slides. First chorus alone, no doubles. Both street sections cut to two bars. The street sings the first half of the last chorus. Softer first guitar. The street's part had failed to render in the mix that was heard, so its old one was playing in the last chorus |
| **v3: the first he was given**, 22 Dec 2026. Then whole, beside the Static recut and Running Out of Land v6 | First of three, "fairly confident": "The hook stayed in my head. The guitar, the strange recording and its return give the song an identity I want to revisit." (It heard all of this one and only pieces of the others.) Best: the lights coming back at 1:46. Against it: 2:08 to 2:16, "several broad, loud musical gestures in succession… I miss the space"; the low voice at 0:18 "nasal and rubbery"; the top note close to overpowering. Another listener, given the old and new hook, could not tell them apart, and still heard a muted horn | The third listener in a row to tire in the last chorus. So the band was stopped there for four bars: the street, one guitar, a foot and their hands. A fourth listener, blind, with v3 there twice, was "quite confident" it was worse: "the passage loses momentum, and the exposed lead sounds particularly synthetic", and called the same bars of v3 "a lovely sweep". Put back. **v3 stands.** The low voice is left as it is: it is the stand-in's mouth, and nothing tried on it has helped |

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |
| A test, not a version: the first chorus sung with words by a singing model (SoulX-Singer), a woman | 22 Dec 2026 | "is there a better voice model we can find that's not uncanny?" and, after it, "the voice sounds realistic so it will be good for testing i guess. but i would love a male voice that sounds like elias hix" | | A man, low and warm, not a copy of anybody |
| The same test | 22 Dec 2026 | "one thing i didn't like about the most recent singer is that even though it is somewhat realistic, it is very sappy and the phrasing is weird. it doesn't sound cool like a billy eilish" | The model copies the manner of its example, a trained singer being careful with a nursery rhyme, and every note was held for its full written length | |
| A test: the same chorus, sung by a quiet made-up man (`h1c-m6b-score-5`), an octave down, words late and let go early | 22 Dec 2026 | "much better, but this is maybe too subtle and kinda breaks weirdly. i want it to feel more full and less amateur, like elias hix on a chorus or noah kahan or such" and, a few minutes later, "this one sounds like he is just basically talking", then "also i kind of want to hear it with full production. how do real elite producers modify and layer vocals to produce something that sounds incredible, gives you chills" | Asked for quiet and got only quiet. The words are cut to about half their written length with silence between, a low octave where no chest opens, one voice, nothing done to it afterwards. The offhand man stays for the verses; a chorus is sung up, full, held and stacked |
| A test: verse two low (`m6b`), up an octave on "let go", the first line of a big chorus in full voice (`m4p`) with doubles and a harmony, finished like a record | 22 Dec 2026 | "he sounds too nasaly and old", then "also he starts belting in like astupid opera kind of way" and "think accoustic folk" | The man for the chorus was the one a listener gave the most weight and roughness; nobody had asked it how old he was or whether he sang through his nose. His example is a belted "ah", which rings between 1 and 2 kHz |
| A test: the first chorus by a young made-up man (`h1N-Z76-score-5`), an octave down, at ease, words held, alone over the band | 22 Dec 2026 | "he sounds bored and like he is trying too hard", then "he still sounds too singery, like music theatery instead of raw folksy" | Every example so far is a trained singer doing an exercise: up and down a chord on "ah". That is what bored and trying too hard at once sounds like. On top of it every note was held to its full length at one strength, tuned, and evened out word by word |
| Four records he sent for the voice (Forrest Nolan "thank you i guess", West 22nd "Time Machine", Quarters "Blue Copper", Elias Hix "Something You Keep Around") | 22 Dec 2026 | "here are some helpful audio references, I don't want you to copy any individual singer, but looking deeply at the patterns and structures of the audio they produce can help you find a triangulation that will get us much closer to a sound that is incredibly compelling"; of the last one, "I love the guitar here at 2:35-3:05 ish it's soo good. also I love the accoustic guitar throughout. make sure the software he have is capable of this fidelity"; and "i bought headphones also… so i can sing more easily" | What all four share and we did not is in person.md, "Four records he sent" |
| A test: verse, "one match" and first chorus by the raw man (two talkers, `full3`), the song up three semitones, acoustic band with the new guitars, hardly tuned | 22 Dec 2026 | not heard yet | |

## Given up, 22 Dec 2026

After trying to sing it twice (89 s and 62 s) on the singing page: "I find it really hard to sing when I'm hearing the song for the first time. Is there a way we can make this more structured?"
Then: "Also this song sucks. Very hard to sing when the song is like "Booty Cheeks." It's like monotonous nothingness." And of the made-up man: "Also your voice still sounds quite robotic. It doesn't sound as full and resonant as the real voices."

The page never went wrong and the tune did: the verse sits on one note (3) for most of its length and the hook is two notes said four times. It passed every check and a hook contest here.
He moved to the song he already loves: "Maybe let's try recording a different song, like static."

## Sounds used

| Sound | Source | Licence |
| --- | --- | --- |
| The fridge (`oldfridge`) | "Buzzing old fridge", draftcraft, FSD50K clip 434344 | CC0 1.0 |
| The switch (`toggle`) | "pressing a light toggle switch", hintringer, FSD50K clip 249931 | CC0 1.0 |
| The fan over the stove (`fan`) | "Running Fan", DCPoke, FSD50K clip 350288 | CC0 1.0 |
| Everybody at once (`ooh`) | Crowd reactions, USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith | CC0 1.0 |
| The street (`street`) | An outdoor market, same archive | CC0 1.0 |
| Guitars, bass, piano, cello, violin, drums | The shared banks | [banks/README.md](../../banks/README.md): CC0, and the strummed guitar from Meta Open Sound |

Gathered and not used: `fridge`, `retro`, `stove`.

The title is close to "Leave Before the Lights Come On" (Arctic Monkeys, 2006). Nothing else is: no note or word of it was looked at.
