# Singers

How real singers turn notes into a line, learned and used by `carry.written()`.
Only statistics are kept. No one's recording plays in any render. No agent here
can hear, so every claim below is a measurement.

| file | what it does |
| --- | --- |
| `fetch/` | how the public sets were downloaded |
| `corpus.py` | pairs each written note with the pitch, loudness, brightness and clarity sung |
| `gesture.py` | one sung note as 39 numbers, and what the page says around it |
| `timing.py` | how syllables sit against a steady beat |
| `again.py` | how much of the singing returns when a motif does |
| `fit.py` | learns `singer.npz` |
| `singer.py` | `Singer.load().perform(phrases, seconds, rng)` |
| `evaluate.py` | holds out one whole singer or song at a time |
| `measure.py` | prints the tables below |
| `before.py` | the old hand-set rules, kept only for the comparison |
| `render.py` | the reference hook three ways, in build/singers |

Rebuild with `python -m tools.singers.corpus`, then `fit`, `evaluate`, `measure`.

## Data

40,359 sung notes in 7,378 phrases: 12 GTSinger singers, and the three private
references (373 notes; statistics only). Timing is from 6,160 syllables in 46
Children's Song Dataset takes by one singer. vocadito's 29 singers are only
for testing. Sources and licenses are in [gtsinger](../../assets/gtsinger/README.md),
[csd](../../assets/csd/README.md) and [vocadito](../../assets/vocadito/README.md).
GTSinger and CSD are licensed for noncommercial use. Whether numbers fitted
to them carry that limit is unsettled, so check before selling music made with this.

- **Octave errors.** The pitch search is held to nine semitones either side of
  the notes, after a first wide pass finds which octave the singer used.
- **Consonants.** Frames without a pitch count as silence in the loudness curve
  and are bridged with a straight line in the pitch curve. Notes whose middle is over a
  semitone from the page are dropped as marking errors.

## What singers do

10th, 50th and 90th percentiles throughout. "Real width over old" is how much
wider the real 10 to 90 range is than the old rules'. The middle columns are the
median over held-out singers.

| 10th / middle / 90th | real | learned | old rules | real width over old |
| --- | ---: | ---: | ---: | ---: |
| pitch at a phrase's first vowel, cents | -248 / -25 / 83 | -248 / -67 / 94 | -222 / -160 / -94 | 2.6 |
| settled pitch against the page, cents | -48 / -1 / 48 | -55 / -1 / 51 | -16 / -0 / 8 | 4.0 |
| slope across a held note, cents | -124 / 1 / 88 | -96 / -6 / 71 | -8 / 0 / 9 | 12.5 |
| vibrato depth on a held note, cents | 0 / 13 / 64 | 0 / 15 / 49 | 0 / 29 / 54 | 1.2 |
| held note without vibrato | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 1.0 |
| loudest point in a note, 0 to 1 | 0.08 / 0.38 / 0.93 | 0.08 / 0.38 / 0.92 | 0.15 / 0.46 / 0.62 | 1.8 |
| range inside a note, dB | 2.4 / 9.2 / 35.0 | 3.5 / 8.4 / 29.6 | 2.3 / 4.9 / 10.6 | 3.9 |
| dip at the start of a syllable, dB | -19.5 / -4.1 / -0.1 | -13.2 / -4.4 / -0.2 | -12.5 / -3.4 / -1.0 | 1.7 |
| loudness of a note, dB | -11.7 / -5.1 / -0.6 | -10.8 / -4.8 / -0.8 | -5.7 / -2.2 / 0.5 | 1.8 |
| pitch at the vowel after a fall, cents | -66 / 35 / 186 | -88 / 41 / 194 | 55 / 117 / 270 | 1.2 |
| pitch 90 ms after a fall, cents | -51 / 2 / 77 | -61 / 12 / 99 | 5 / 21 / 81 | 1.7 |
| loudness step between notes, dB | -6.1 / -0.2 / 6.0 | -5.6 / -0.1 / 5.3 | -3.4 / 0.0 / 3.9 | 1.6 |
| pitch at the vowel after a rise, cents | -234 / -48 / 32 | -229 / -63 / 44 | -302 / -116 / -57 | 1.1 |
| pitch 90 ms after a rise, cents | -82 / -6 / 48 | -101 / -10 / 57 | -113 / -20 / -6 | 1.2 |
| pitch at the end of a phrase, cents | -189 / -9 / 91 | -181 / -33 / 93 | -145 / -87 / -33 | 2.5 |
| level at the end of a phrase, dB | -40.6 / -37.6 / -11.5 | -40.6 / -32.4 / -8.9 | -40.6 / -37.9 / -33.8 | 4.2 |
| dip into a repeated note, cents | -93 / -14 / 25 | -107 / -15 / 39 | -38 / -1 / 0 | 3.1 |

**The old line was restrained mostly in tuning, held notes, consonants and motifs**, and
its vibrato was too regular: 25% of real notes of 1 to 2.5 s have none.
The old rules also began four phrases in five 0.9 to 2.2 semitones below. Fewer than half of real
phrases do anything like it (45% scoop by over 50 cents, 22% by over 150).

| change of pitch | count | 10 to 90% ms | half done, ms from the vowel | past the note, cents |
| --- | ---: | ---: | ---: | ---: |
| up 1 to 2 | 6745 | 20 / 55 / 150 | -137 / -15 / 24 | -0 / 43 / 117 |
| up 3 to 4 | 1692 | 40 / 85 / 205 | -124 / -22 / 50 | -9 / 42 / 131 |
| up 5 to 7 | 813 | 60 / 118 / 220 | -156 / -35 / 45 | -13 / 44 / 143 |
| up 8 or more | 276 | 65 / 125 / 205 | -198 / -38 / 36 | -15 / 40 / 145 |
| down 1 to 2 | 6467 | 15 / 55 / 155 | -198 / -68 / 17 | 10 / 77 / 264 |
| down 3 to 4 | 2247 | 30 / 75 / 185 | -195 / -70 / 17 | 1 / 77 / 261 |
| down 5 to 7 | 1004 | 45 / 85 / 190 | -197 / -76 / 40 | 2 / 83 / 283 |
| down 8 or more | 193 | 59 / 95 / 165 | -201 / -86 / 38 | 5 / 104 / 281 |

- The pitch change is usually more than half done before the vowel sounds. The old rules centred it 12 to 32 ms after.
- Half of small steps take 55 ms or less, larger ones 85 to 125 ms. Size matters less than chance.

| note length | notes | no vibrato | depth cents, when there | starts after ms | rate Hz | last third over first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.45 to 0.7 s | 8206 | 66% | 11 / 27 / 78 | 70 / 70 / 250 | 4.4 / 5.1 / 6.3 | -1.0 / 0.0 / 0.8 |
| 0.7 to 1 s | 4180 | 40% | 11 / 29 / 81 | 70 / 100 / 480 | 4.5 / 5.1 / 6.1 | -4.1 / 0.2 / 4.3 |
| 1 to 1.5 s | 2915 | 25% | 11 / 33 / 79 | 70 / 165 / 715 | 4.6 / 5.2 / 6.0 | -4.4 / 0.1 / 4.1 |
| 1.5 to 2.5 s | 1623 | 24% | 12 / 34 / 86 | 70 / 190 / 1100 | 4.7 / 5.2 / 5.8 | -4.2 / 0.1 / 4.4 |
| 2.5 to 9 s | 469 | 20% | 11 / 39 / 89 | 70 / 230 / 1597 | 4.8 / 5.2 / 5.8 | -4.5 / 0.1 / 4.5 |

- Vibrato can be measured from 70 ms after the vowel, so 70 there means "at once".
  It does not grow on average. Depth is as likely to fade as to swell.
- Singers' own mean rates are 5.2 Hz give or take 0.15. Notes differ by 0.65.

**Timing.**
- GTSinger could not be used. Every one of its written lengths at the two main grids is within half a step
  of the sung one, spread evenly: the "score" is the singing, rounded.
- Against a steady track, syllables scatter by 33 ms (middle half within 20 ms). The old rules gave about 13 ms.
- 9% of that lasts a phrase and 13% passes to the next syllable. Lateness hardly persists.
- Syllables with a consonant start 14 ms earlier, and the vowel waits for the consonant.
- The Feels Like and Paper Teeth vowels fall 31 and 22 ms behind their bands' measured clocks.
- Sung again with the same words, half of the timing returns. With other words, 12% does.

**Loudness.** Higher notes are louder by 0.6 dB per semitone within a phrase (r 0.33). A phrase
falls 1.5 dB from its first fifth to its last. Most of the range is note to note, and in consonants.

**Phrase ends.** Pitch at the end runs from 189 cents under to 91 over, middle 9 under. In half of
phrases the voice has all but stopped when the last syllable's mark ends. There is no
breathy release on average: last notes are as clear as the others (+0.3 dB, range -3.4 to +4.4).

**Breath.** 1,850 breaths between English phrases: 0.21, 0.36 and 0.77 s. Singers start them as the last
note ends and sing as the breath ends.

**Tone against effort.** A note 10 dB louder is clearer by 3.7 dB (r 0.40). It is not measurably brighter
(+0.6 dB above 2 kHz, r 0.04), because vowels move brightness more than effort does.

**Motifs.** When the same notes return with other words, about 25% of what a singer added to
pitch and loudness returns, 15% of brightness and 7% of vibrato (20,349 pairs). On the Feels Like hook the
passes correlate 0.35 in pitch and 0.75 in loudness. The learned line gives 0.52 and 0.56. The old rules
gave 0.99 and 0.92: nearly the same gesture every time.

**Who sings.** Singers differ less from each other than one singer's notes do: 1 to 6% of the variance.
Copying the three references' habits did not help on any of the three when each was held out, so the seed picks a singer at random.

**No abandon control.** Louder phrases do not come with wider pitch (r -0.05), more vibrato (-0.03),
brighter tone (-0.05) or deeper scoops (0.00), only a wider loudness range (0.32). One knob for all of
them would be invented, so there is none.

| singer | notes | settled pitch sd, cents | scoop into phrases, cents | held notes without vibrato | vibrato depth | loudness of notes, dB 10 to 90 | range inside a note, dB | phrase end, cents |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DE-Soprano-1 | 1355 | 35 | -50 / 35 / 277 | 15% | 12 / 30 / 79 | 14.6 | 16.2 | -206 / -3 / 104 |
| DE-Tenor-1 | 1427 | 40 | -35 / 74 / 539 | 23% | 11 / 36 / 80 | 15.2 | 19.2 | -293 / -48 / 86 |
| EN-Alto-1 | 9282 | 38 | -44 / 40 / 274 | 32% | 11 / 25 / 68 | 12.0 | 9.7 | -140 / -12 / 72 |
| EN-Alto-2 | 7647 | 32 | -61 / 24 / 209 | 57% | 10 / 21 / 55 | 10.5 | 7.4 | -86 / 10 / 108 |
| EN-Tenor-1 | 8624 | 44 | -39 / 51 / 234 | 43% | 10 / 22 / 78 | 7.9 | 5.3 | -262 / -47 / 52 |
| ES-Bass-1 | 1693 | 45 | -78 / 57 / 377 | 29% | 11 / 29 / 79 | 10.4 | 11.7 | -234 / -11 / 100 |
| ES-Soprano-1 | 1899 | 47 | -76 / 67 / 472 | 15% | 13 / 33 / 75 | 13.4 | 10.9 | -136 / -17 / 110 |
| FR-Soprano-1 | 1580 | 35 | -46 / 19 / 121 | 44% | 11 / 26 / 58 | 9.6 | 8.6 | -110 / -22 / 78 |
| FR-Tenor-1 | 1323 | 33 | -5 / 179 / 599 | 27% | 11 / 31 / 79 | 11.9 | 8.1 | -575 / -62 / 36 |
| IT-Bass-1 | 1388 | 37 | -39 / 47 / 257 | 6% | 20 / 59 / 111 | 8.1 | 7.1 | -233 / -11 / 150 |
| IT-Bass-2 | 1433 | 33 | -33 / 31 / 182 | 16% | 16 / 37 / 75 | 9.1 | 7.8 | -219 / -47 / 63 |
| IT-Soprano-1 | 2335 | 43 | -57 / 24 / 233 | 11% | 20 / 58 / 94 | 12.6 | 15.1 | -195 / 9 / 164 |
| feels | 217 | 22 | 1 / 41 / 222 | 56% | 11 / 24 / 79 | 13.1 | 10.5 | -57 / 40 / 238 |
| paper | 63 | 27 | -56 / 32 / 143 | 25% | 23 / 31 / 31 | 10.1 | 5.8 | -42 / 17 / 314 |
| war | 93 | 49 | 39 / 305 / 737 | 20% | 22 / 46 / 137 | 13.2 | 9.7 | -724 / 15 / 123 |

## Held out

Lower is better. The first table is distance between distributions. "Other singers"
is how far real singers in the training set are from the one held out, so it is about the best possible.

| | learned | hand-set | other singers | learned closer |
| --- | ---: | ---: | ---: | ---: |
| pitch at a phrase's first vowel, cents | 93 | 171 | 89 | 13 of 14 |
| settled pitch against the page, cents | 14 | 31 | 14 | 16 of 16 |
| slope across a held note, cents | 46 | 73 | 40 | 14 of 15 |
| vibrato depth on a held note, cents | 9.99 | 14 | 11 | 11 of 15 |
| held note without vibrato | 0.12 | 0.18 | 0.15 | 12 of 15 |
| loudest point in a note, 0 to 1 | 0.06 | 0.12 | 0.06 | 16 of 16 |
| range inside a note, dB | 3.94 | 9.28 | 2.80 | 16 of 16 |
| dip at the start of a syllable, dB | 2.49 | 3.54 | 2.10 | 15 of 16 |
| loudness of a note, dB | 1.52 | 3.58 | 1.27 | 15 of 16 |
| pitch at the vowel after a fall, cents | 47 | 99 | 43 | 14 of 16 |
| pitch 90 ms after a fall, cents | 31 | 42 | 26 | 15 of 16 |
| loudness step between notes, dB | 1.09 | 1.81 | 1.08 | 14 of 16 |
| pitch at the vowel after a rise, cents | 52 | 88 | 57 | 14 of 16 |
| pitch 90 ms after a rise, cents | 28 | 37 | 25 | 15 of 16 |
| pitch at the end of a phrase, cents | 75 | 120 | 74 | 15 of 15 |
| level at the end of a phrase, dB | 5.27 | 8.98 | 5.43 | 10 of 15 |
| dip into a repeated note, cents | 30 | 44 | 31 | 11 of 14 |

The second is direct: six drawn lines against the real one, phrase by phrase (energy score, pitch in cents,
loudness on the 0 to 1 scale). Onsets are given, so timing is not part of it.

| held out | pitch, learned | pitch, hand-set | phrases won | loudness, learned | loudness, hand-set | phrases won |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DE-Soprano-1 | 75 | 100 | 93% | 0.242 | 0.450 | 100% |
| DE-Tenor-1 | 83 | 112 | 90% | 0.220 | 0.430 | 100% |
| EN-Alto-1 | 68 | 93 | 88% | 0.195 | 0.368 | 98% |
| EN-Alto-2 | 58 | 79 | 83% | 0.179 | 0.343 | 92% |
| EN-Tenor-1 | 70 | 98 | 90% | 0.180 | 0.282 | 85% |
| ES-Bass-1 | 88 | 122 | 97% | 0.206 | 0.365 | 95% |
| ES-Soprano-1 | 79 | 105 | 95% | 0.230 | 0.400 | 97% |
| FR-Soprano-1 | 61 | 85 | 88% | 0.206 | 0.370 | 95% |
| FR-Tenor-1 | 67 | 86 | 77% | 0.182 | 0.332 | 93% |
| IT-Bass-1 | 75 | 107 | 95% | 0.180 | 0.311 | 97% |
| IT-Bass-2 | 69 | 96 | 93% | 0.179 | 0.307 | 95% |
| IT-Soprano-1 | 82 | 121 | 97% | 0.206 | 0.403 | 100% |
| feels | 83 | 107 | 97% | 0.201 | 0.377 | 100% |
| paper | 77 | 107 | 67% | 0.170 | 0.331 | 100% |
| war | 97 | 123 | 94% | 0.252 | 0.406 | 100% |
| vocadito | 45 | 66 | 83% | 0.178 | 0.309 | 95% |

**Where it loses.**
- One draw is further from the real pitch than one old line: 145 cents against 114. Loudness is even
  (0.385 against 0.399). The old line hugs the page, so it is never far wrong
  and never right about the gesture. The average of the learned draws ties with it (111 and 112).
- Paper Teeth is the weakest: 67% of phrases won on pitch, from 9 phrases.
- Level at the end of a phrase is closer for only 10 of 15.
- Dips into a repeated note are closer for 11 of 14.

## Limits

- Timing comes from one singer of children's songs, checked against two references. The marks
  were made by ear, and in the other songs they had been left on the grid.
- The lag behind the beat (27 ms) is the mean of two songs.
- When the last note ends is taken from the page. No set here has a real written end to compare.
- Brightness here follows vowels, so it moves the mouth more than a wordless hum may need.
- Slips in GTSinger's note marks widen the pitch ranges by an amount not measured.
- The hook's own note times were already sung, so `written()` adds its timing on top there.
- No limit holds the output back. Two rules exist for sense: loudness cannot go below silence,
  and two notes cannot change places.
