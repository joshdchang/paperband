# Words, tune and phrasing

Numbers were measured on songs he sent (Caves, War, Paper Teeth, Feels Like,
Wildest Dreams, Watch) unless marked as a reading. They describe good singers;
hitting them does not make a tune good.

## Words

He wants images, not a plot: surreal, natural, specific, said plainly, a little
mystical, never decorated. Aim for lines that stand alone and mean more the
second time.

- Point at things. A noun you can see beats a feeling you can name.
- One strange step per line, in ordinary words: "The dark is warm as a horse."
  "It dripped a lake in the road."
- Let lines differ in length. A short one after two long ones lands hardest.
- No thesis, no moral, no "we were young", no weather standing in for sadness.
- The title phrase should be singable by someone who has heard it once.
- Images need a person in them. A string of lovely strange things with no "you",
  no want and nothing at stake left him cold. Keep the plot out and the feeling in:
  who is she singing to, and what does she want from them?
- Read it aloud. If you wouldn't say it that way, neither would she.

Write far more than you need, then keep the lines you'd be sorry to lose. A
usable test for each: is it something you could point at, does it surprise, and
would anybody else have written it?

## Tune

- **Hook first.** Three to six notes with their own rhythm, repeated with one
  thing changed. His favourite hook in a reference is two chords and one motif
  said four times; clever harmony is not what he responds to.
- **A tune is somebody saying something to somebody.** Sing the hook on "la" with
  nothing under it: if it doesn't ache, tease or plead by itself, it isn't the
  hook. One song took its hook from a blackbird, slowed four times. It was a neat
  idea, and he heard "chaotic", "I don't really like the melody", "no emotional
  resonance for me". A found shape can start a tune; rewrite it until a person
  would sing it.
- **Make sections different in kind.** If the verse talks (narrow, quick, low),
  the chorus sings (wider, longer, higher), or the other way round. Try humming
  verse and chorus back to back: they should not be mistaken for each other.
- **Speed inside a breath.** His singers move at about 3.4 to 4 notes a second,
  with 27 to 36% of notes under a fifth of a second, and breaths of 4 to 18
  notes. Early tunes here ran at 2.5, with 14%, and 5 to 9 notes every time,
  which is why they sounded like hymns.
- **Steps with one leap.** The leap goes on the word that matters. Avoid long
  sweet stepwise climbs to a held high note; that is where "sappy" came from.
- **Repeat, then break it.** Say a shape twice, and change the third.
- **Leave holes.** Space after a line is where the band, a harmony or nothing at
  all answers.
- Keep it in a range a person can sing, about an octave and a half, because he
  sings over it.
- Held notes should sit in the chord, or lean on it on purpose. `soundings score`
  lists held notes a semitone from a chord note.

## Phrasing

This is most of what makes the voice feel human, more than its tone.

1. **Say the line out loud**, as you'd say it to someone. Mark what you leaned
   on. Those syllables, and only those, get CAPITALS, length or height.
2. **Long notes mostly don't land on the beat.** In Caves about 40% do; many
   others arrive early. If every long note is on a beat it marches.
3. **Little words** (the, a, of, to, and) are quick, light and off the strong
   beats.
4. **The vowel lands on the note's time, the consonant before it** (about 45 to
   110 ms). The kit does this; writing the note late to "fit" the consonant
   makes it a beat behind.
5. **One thought per breath**, and real time to breathe. She is loudest near the
   start of a line; the last note is softest and let go, not cut, unless the word
   itself shuts.
6. **Open vowels on held notes** (ah, oh, ay). "ee" and "ih" held high are thin.
7. No scoops or wide vibrato as a habit. Notes change in 50 to 110 ms; vibrato is a
   few hundredths of a semitone and only late in long notes.
8. A vowel that turns ("night", "road") turns late.

9. **Direct her, line by line.** Left alone she makes one gesture all song, and every
   listener has said so. Write how each phrase is said, the way you'd tell a singer:

   | Mark on a syllable | What she does |
   | --- | --- |
   | `GAIN!` | cuts it off and leaves a hole |
   | `GAIN<` | holds back, then means it |
   | `WIDE_` | lets it fall |
   | `SEA=` | barely there, swells and goes |
   | `GAIN^` | her voice breaks into the light one. Once or twice in a song |
   | `SALT/` | slides up to it. Rare |

   And how hard, per line: `close.lead(..., touch={("alone", 0): .5})`. When a line comes
   back, change at least two of: where it starts, where it is cut, how hard, the top note.

Then test it the way he will: tap the beat and speak the words in rhythm. Any
spot where your mouth trips is a spot he'll trip.

## Writing it down

In `song/score.py`, one line is one breath:

```python
L((-.5, 62, "it"), (0, 66, "DRIPPED"), (1, 66, "a"), (1.5, 69, "LAKE"), (3, 62, "~"), 5.5)
```

Each entry is (beat in the section, note, syllable); the last number is where
she lets go. CAPITALS are leaned on, `~` carries the vowel to a new note, beats
may be negative for a pickup. `moved(16, line)` repeats a line later. Unknown
words go in `SAY` with a vowel from `soundings/voice/mouth.py`; `soundings score` lists them.
