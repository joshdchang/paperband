# Band: real recorded instruments, playable from a score

Every sound here is a recording of a real instrument, except `sub_synth`, which is a sine and says so.
All recordings are CC0 apart from one CC BY electric piano and the CC BY drummer MIDI used for timing.
Nothing here has been listened to. The numbers below are measurements; they say nothing about taste.

```python
import numpy as np
from tools.band import kit, keys, feel

one = kit.hit("kick_soft", 0.8, np.random.default_rng(1))         # (n, 2) float32, 48 kHz
stems = kit.play([(0.0, "kick_soft", .8), (0.6, "snare", .7)], 4) # {"kick": ..., "snare": ...}
events = feel.humanize(grid_events, bpm=100, amount=0.5, seed=1)   # drummer timing and accents
piano = keys.play("piano_soft", [(0.0, 60, 1.5, .5)], seconds=4)  # (start s, midi, length s, velocity)
sub = keys.play("sub_synth", bass_notes, seconds=20)              # synthesized; 30-60 Hz only
```

`python -m tools.band.demo` renders the 20 s test (G C Em D at 100 BPM: two near-empty bars, two
sparse bars, then four wide bars) to `build/band/demo.wav` and one wav per stem.
`python -m tools.band.check [drums|loops|tonal]` re-runs every measurement below. It takes about 6 minutes at 4 processes.

Run from the project root with the usual environment, plus `NUMBA_CACHE_DIR=$PWD/build/band/numba`
for the check (it uses librosa from `lab/listen-deps`).

## Instruments

### Drums: `kit.hit(name, velocity, rng)` and `kit.play(events, seconds, seed)`

| name | what it is | stem |
| --- | --- | --- |
| `kick_soft` | 20" marching kick, felt beater, resonant head + beater mics, slowed 4 semitones (rings at 52-60 Hz) | kick |
| `kick` (`kick_tight`) | jazz-club kit kick, snares off, kick mic + room-ish mid mic, slowed 2 semitones (75 Hz) | kick |
| `snare` | 14x6.5" maple snare muted with a towel, top/bottom/overhead | snare |
| `snare_low` | 14x8" birch snare tuned low, top/bottom/overhead | snare |
| `rim` (`cross_stick`, `rimshot`) | cross-stick, snare mic + overhead (no true rimshot was taken) | rim |
| `clap`, `clap_group`, `clap_dry`, `snap` | three people clapping, stacked claps, dry hand claps, finger snaps | clap |
| `hat`, `hat_half`, `hat_open`, `hat_pedal` | hi-hat, overhead pair; a new hat hit chokes the last one | hat |
| `shaker`, `shaker_up` | shaker down and up strokes (play() starts them early so the stroke's peak lands on the beat) | shaker |
| `tambourine` | tambourine, 5 layers | tambourine |
| `tom` (`floor_tom`) | low tom, slowed 2 semitones | tom |
| `mallet`, `mallet_muted` | concert bass drum with a soft mallet, open and hand-muted | mallet |
| `brush` | snare struck with brushes | brush |

Each hit picks among the five recorded takes nearest in loudness to the velocity, never one of the last two takes used for that drum, then trims the rest of the difference with gain.
Velocity 1 is the loudest recorded take. Each halving of velocity takes off 10 dB. Where gain has to make a take quieter, a gentle treble cut comes with it.
Microphones keep their recorded time offsets.

### Pitched: `keys.play(instrument, notes, seconds, seed)`

| name | midi | recording | layers used |
| --- | --- | --- | --- |
| `bass_electric` (`bass`) | 26-72 | Squier Bass VI, flatwound, fingered, neck pickup; 4 takes per note | 4 |
| `bass_upright` | 24-55 | 1958 double bass, plucked quietly; up to 4 takes per note | 1 |
| `piano_soft` (`piano`) | 24-98 | grand piano with the soft (una corda) pedal, one stereo pair, white keys | 2 |
| `piano_upright` | 36-98 | Kawai upright | 2 |
| `rhodes` | 27-98 | 1977 Rhodes Mark I with a gentle stereo chorus baked in | 3 of 5 |
| `vibraphone` | 53-90 | soft and hard mallets, no motor | 3 |
| `marimba` | 41-98 | marimba | 2 of 3 |
| `glockenspiel` | 76-110 | glockenspiel. The nearest openly licensed thing to a celesta; none was found | 3 |
| `strings` | 36-88 | cello section below midi 56, violas to 66, violins above; sustained with vibrato | 2 |
| `pad` | 36-88 | the same sections layered (cello centre, violas right, violins left), soft layer only, 0.9 s rise, low-passed, 2 s release. Real recordings made soft, not a synth | 1 |
| `sub_synth` (`sub`) | any | **synthesized**: sine with tanh saturation, every note folded into 30-60 Hz | - |

Seven more answer to the same call and are played by `guests.py`, which says what each takes besides notes: `harmonium` and `accordion` (`bellows`), `piano_felt` (`pedal`), `tape_flutes`,
`tape_strings` (`wide`, `pedal`). `synth` is a synthesiser, in `synth.py`: ten patches (`patch`), a hand on the filter (`knob`), a `gate`, and any setting turned for once. `kit.play` also knows `stomps` and `claps_all`, a stem each. Their recordings are the bank `guests`.
`python -m soundings.band.show FOLDER [NAME ..] [solo]` renders each of them in a small band; `python -m soundings.listen.blind players a.wav ..` prepares that for somebody who can hear.
What blind listeners said is at the end of this page.

How a note is made:

- **Choosing a recording.** The nearest recorded note is used, never more than 3 semitones away. If a velocity layer has none that close, the next layer is used.
- **Pitch.** Every recording's true pitch was measured when it was imported (`index.json`: the weighted median of partials 1-6, or the fundamental for struck bars). Playback corrects to equal temperament in the same single resampling step that converts to 48 kHz.
- **Variation.** Repeats rotate through the recorded takes. Where a note has only one take, it alternates with a neighbouring note no more than 2 semitones away.
- **Velocity and layers.** Velocity picks the layer. Within ±0.05 of a layer boundary both layers sound, crossfaded and time-aligned so they reinforce instead of cancelling. A gentle treble tilt of about 7-13 dB across the whole velocity range makes harder notes brighter as well as louder.
- **Level.** Every note is set by measurement to −20 dBFS RMS over its first 0.4 s at velocity 1. That level drops 3 dB an octave above C5, and each halving of velocity takes off 8.4 dB.
- **Note-off.** The note falls 60 dB over 0.15-2.2 s, depending on the instrument and register, with a 20 ms rounded start. Piano notes from midi 90 up, marimba and glockenspiel ring on, as real ones do.
- **Held notes.** `strings` and `pad` notes longer than the recording loop back with a 0.6 s correlation-matched crossfade. Slow swells are first evened out by 80%, so the loop does not repeat a swell.

## Sources and licenses

Fetched 21 Dec 2026. Every folder has its own README naming the source, license and credit. Files are unmodified copies.

| instrument folder | source | license | attribution needed |
| --- | --- | --- | --- |
| kick_soft, brush | [Karoryfer Swirly Drums](https://github.com/sfzinstruments/karoryfer.swirly-drums) | CC0 | no |
| kick_tight, rim, hat, shaker, floor_tom | [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums) (Versilian Studios, Karoryfer Samples) | CC0 | no |
| snare, snare_low, clap, tambourine | [Karoryfer Frankensnare](https://github.com/sfzinstruments/karoryfer.frankensnare) | CC0 | no |
| snap (snaps, dry claps) | [Body Percussion](https://github.com/sfzinstruments/body_percussion) | CC0 | no |
| mallet | [VCSL](https://github.com/sgossner/VCSL), Bass Drum 3 | CC0 | no |
| vibraphone, marimba, glockenspiel | [VCSL](https://github.com/sgossner/VCSL) | CC0 | no |
| strings (also `pad`) | [VSCO 2: Community Edition](https://github.com/sgossner/VSCO-2-CE), section sustains | CC0 (its readme *asks* for credit and that the raw samples not be resold) | no (credit given anyway) |
| bass_electric | [Karoryfer Pastabass](https://github.com/sfzinstruments/karoryfer.pastabass) (fetuccine) | CC0 | no |
| bass_upright | [Karoryfer Sneakybass](https://github.com/sfzinstruments/karoryfer.sneakybass) (pluck) | CC0 | no |
| piano_soft | [Osiris Piano](https://github.com/sfzinstruments/Osiris_Piano), una corda, mic B | CC0 | no |
| piano_upright | [FreePats Upright Piano KW](https://github.com/freepats/upright-piano-KW) | CC0 | no |
| rhodes | [jRhodes3d](https://github.com/sfzinstruments/jlearman.jRhodes3d) by Jeffrey Learman | **CC BY 4.0** | **yes**: "Electric piano samples from jRhodes3d by Jeffrey Learman, https://github.com/sfzinstruments/jlearman.jRhodes3d, CC BY 4.0" |
| groove_midi (timing only) | [Groove MIDI Dataset](https://magenta.tensorflow.org/datasets/groove), Google Magenta | **CC BY 4.0** | **yes**: Gillick, Roberts, Engel, Sandler, Bamman, "Learning to Groove with Inverse Sequence Transformations", ICML 2019 |

Two licensing notes:

- **jRhodes3d.** The repository's LICENSE file was changed by its author from CC BY-NC to CC BY on 22 Nov 2026. The comment headers inside its `.sfz` files still say "CC-SA-BY", from 2022. We use only the samples, under the current LICENSE file. If that ever matters, `rhodes` is the only instrument it affects; drop the folder.
- **NSynth.** It was not used for the band. Its notes are 16 kHz and 4 s long, and every instrument here has a full-band 44.1/48 kHz recording instead.

Total downloaded: about 990 MB (21 instruments) plus 3.2 MB of MIDI. After leaving out unused microphones and articulations, 801 MB is kept in `assets/band/`.

## Measurements (21 Dec 2026)

### Pitch, every semitone in range, velocities 0.25, 0.6 and 0.95

Two independent measures: a long FFT (weighted median of partials, as used to tune) and librosa pYIN (searching ±1.5 semitones).

| instrument | notes x vel | worst cents, FFT | worst cents, pYIN | pYIN over 10 cents | level spread across pitch | brighter at higher velocity | worst step at note-off | first / last sample |
| --- | ---: | ---: | ---: | --- | ---: | --- | ---: | --- |
| bass_electric | 141 | 8.2 | 10 | 1 note | 0.00 dB | 40 of 47 notes | 1.8 | 0 / 0 |
| bass_upright | 96 | 7.2 | 16 | 9: midi 31, 32 (+12 to +16), 35, 45 | 0.00 | 32 of 32 | 1.7 | 0 / 0 |
| piano_soft | 225 | 3.4 | 8 | none | 0.00 | 73 of 75 | 1.6 | 0 / 0 |
| piano_upright | 189 | 3.5 | 20 | 25: midi 36-44 read +12 to +20 | 0.00 | 59 of 63 | 1.4 | 0 / 0 |
| rhodes | 216 | 1.6 | 6 | none | 0.00 | 72 of 72 | 1.8 | 0 / 0 |
| vibraphone | 114 | 1.0 | 52 | 5 (see below) | 0.00 | 35 of 38 | 1.5 | 0 / 0 |
| marimba | 174 | 2.9 | 6 | none | 0.00 | 58 of 58 | - | 0 / 0 |
| glockenspiel | 105 | 0.3 | 49 | 7 (see below) | 0.00 | 26 of 35 | - | 0 / 0 |
| strings | 159 | 16.2 | 14 | 4: midi 81, 83 | 0.00 | 49 of 53 | 1.9 | 0 / 0 |
| pad | 159 | 4.4 | 8 | none | 0.00 | 53 of 53 | 1.4 | 0 / 0 |

Mean level by velocity is −38 / −27 / −22 dB RMS for 0.25 / 0.6 / 0.95 on every instrument; the glockenspiel is 4 dB lower, by design. "Level spread across pitch" is the standard deviation of first-0.4 s RMS after the intended 3 dB/octave ease above C5. It is zero because level is set by measurement.

The "step" columns compare the largest third-difference of the waveform with the median of its surroundings, in 5 ms blocks: a smooth signal reads about 1-2 and a hard cut reads in the tens. First and last samples are exactly zero on every note.

What the pitch numbers mean:

- **Vibraphone and glockenspiel.** pYIN misreads them: struck bars have non-harmonic overtones and pYIN assumes harmonics. Their fundamentals measure within 1 cent by FFT.
- **Upright piano, midi 36-44.** pYIN reads +12 to +20 cents; the FFT reads 3.5 or less. The bass strings of a small upright are stiff, so their upper partials run sharp, and pYIN follows those. Notes below 36 read +30 to +40 and were removed from the range.
- **Double bass.** Recordings whose partials disagreed with each other by more than 10 cents were left out when importing (17 recordings). So were the four E2 takes, which are 64 cents flat; 127 recordings remain. Midi 28, 32 and 44 therefore borrow from the next semitone.
- **Strings.** The worst FFT reading (16 cents, midi 81) comes from the players' own drift. Readings over 0.5 s windows of one note move by 10-15 cents, because sections play with vibrato and intonation drifts.

### Loops (strings and pad notes held 40 s)

The worst waveform step after the attack is 1.5-2.5 times its surroundings on 17 of 18 notes. The same recordings without a loop read 1.4-2.5. The exception is strings midi 48 at 4.6, near 29 s. Level drift over 2-39 s is 0.5-3.0 dB.

### Drums (10 hits per velocity per sound)

| sound | peak Hz | <100 Hz | >5 kHz | level v .3 / .6 / .9 dB | brightness v .3 / .9 Hz | two hits in a row, correlation |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| kick_soft | 52 | 0.89 | 0.00 | −29 / −18 / −13 | 55 / 60 | 0.99 |
| kick | 75 | 0.93 | 0.00 | −29 / −18 / −13 | 77 / 85 | 1.00 |
| snare | 273 | 0.00 | 0.04 | −33 / −22 / −17 | 3170 / 2139 | 0.92 |
| snare_low | 186 | 0.00 | 0.02 | −32 / −21 / −16 | 1448 / 1029 | 0.88 |
| rim | 1346 | 0.00 | 0.10 | −40 / −30 / −24 | 2057 / 2415 | 0.52 |
| clap | 1777 | 0.00 | 0.11 | −39 / −27 / −22 | 1706 / 2293 | 0.52 |
| hat | 3643 | 0.00 | 0.78 | −50 / −39 / −34 | 7334 / 9582 | 0.03 |
| hat_open | 4890 | 0.00 | 0.34 | −49 / −37 / −33 | 3059 / 4539 | 0.29 |
| shaker | 4431 | 0.00 | 0.45 | −55 / −42 / −34 | 5347 / 5483 | 0.05 |
| tambourine | 7692 | 0.00 | 0.97 | −44 / −32 / −27 | 10237 / 10214 | 0.05 |
| tom | 101 | 0.00 | 0.00 | −32 / −21 / −16 | 134 / 158 | 0.88 |
| mallet | 129 | 0.19 | 0.00 | −32 / −21 / −16 | 106 / 181 | 0.74 |
| brush | 444 | 0.00 | 0.01 | −38 / −27 / −22 | 1220 / 782 | 0.21 |

`<100 Hz` and `>5 kHz` are shares of energy. Kicks have 89-93% of their energy below 100 Hz, and the closed hat 78% above 5 kHz. "Two hits in a row" is the correlation of the first 0.1 s of two consecutive velocity-0.9 hits: 1.00 would be the same file. The two kicks are near 1.00 because a kick's first 0.1 s is mostly the drum's low ring, which barely changes from take to take; their takes are different files. The full table is in `build/band/drums.txt`.

### Drummer feel (`feel.json`, from 61 Groove MIDI performances, 1,841 bars)

The drummers' timing against the click has a median spread of 17 ms, and each hit carries 38% of its lateness into the next one. Snares sit 7-11 ms early on the backbeat sixteenths around them, and hats 1-5 ms late. Accents follow the sixteenth (downbeat hats 0.72 vs off-sixteenths 0.32-0.49). `humanize` applies half of this by default.

### Demo (`build/band/demo.wav`)

| stem | peak dBFS | RMS dBFS |
| --- | ---: | ---: |
| kick | −2.8 | −28.1 |
| snare | −9.7 | −37.2 |
| rim | −14.8 | −52.4 |
| clap | −21.4 | −54.4 |
| hat | −10.5 | −50.5 |
| shaker | −25.0 | −49.6 |
| bass_electric | −18.0 | −34.3 |
| sub_synth | −22.4 | −29.1 |
| piano_soft | −12.7 | −31.2 |
| pad | −14.7 | −30.9 |
| strings | −24.1 | −42.2 |
| **mix** | −1.0 | −23.1 |

The stems are scaled by the same factor as the mix and sum to it. Per-bar RMS goes −34.6, −30.5, −24.0, −23.9, then −21.5 to −20.9 over the wide half. Energy above 2 kHz rises 11-14 dB from the first half to the second, and left-right correlation falls from 0.81 to 0.75.

### Realism score, as a sanity check only

`tools/ears/score` compares audio with **one real acoustic guitar** (GuitarSet). It is not a test of drums, keys or a band, and a high number here does not mean unrealistic.

| file | CLAP MMD (floor p90 19.2) | MERT MMD (floor p90 12.1) |
| --- | ---: | ---: |
| demo.wav | 59.8 (3.1x) | 34.5 (2.9x) |
| demo-piano_soft.wav | 90.9 (4.7x) | 61.8 (5.1x) |

For orientation, the project's synthesized guitar scored 63 CLAP / 22 MERT on guitar material, where this measure is meant to apply. The piano scoring further from "guitar" than the mix is expected.

## What is weak or missing

- **No measurement of taste or realism for drums or keys.** Nothing here has been heard, and no reference set exists in this project for them.
- **No felt piano.** No openly licensed felt piano was found; every felt piano library found was commercial or had unclear terms. `piano_soft` is a real grand played una corda: the closest honest substitute. It has only 2 velocity layers and white keys only, so black keys borrow a neighbour a semitone away.
- **No celesta**: the glockenspiel stands in for it. **No true rimshot**, only cross-stick. No ride or crash cymbals were imported, though both are available in the same CC0 kits.
- **Kicks.** Both are acoustic kicks, slowed down. Neither is the electronic 808-style boom of the reference records. `sub_synth` can sit under them.
- **One layer each** on the double bass, shaker, clap_group and snap; velocity there is gain plus a treble cut. The soft double-bass layer ("finger") was too noisy to use: its harmonic share of energy was 0.10-0.46 on several notes.
- **The snares get darker as they get louder** (3170 → 2139 Hz brightness). That is how these drums were recorded: the snare wires dominate soft hits. If a brighter loud snare is wanted, `snare_low` with more of its bottom mic is the lever.
- **Short sections.** The strings were sampled every 3-4 semitones, with vibrato, at 2 dynamics. There is no legato and no bow change, and notes are joined only by overlap.
- **Rendering cost.** Rendering takes a few seconds per instrument-minute. The first call per recording resamples it; later calls reuse the cached copy.

## Rebuilding

`python -m tools.band.build <downloads> [folder ...]` re-imports a folder from downloads. It measures pitch, onset and level, writes `index.json`, and copies the files unmodified. Download each instrument into `<downloads>/<folder>/` with `tools/band/fetch.py`, using the repository and path given in that folder's README.

Then:

- `python -m tools.band.check` re-runs the pitch, click, level and drum measurements above.
- `python -m tools.band.feel_fit <groove folder>` re-derives `feel.json`. It needs `mido`, which is in `lab/band-deps`.

## The guests: what blind listeners said (23 Dec 2026)

Each listener was new, was told nothing, and marked every instrument in a short piece by a small band from 0 (certainly a machine) to 10 (certainly a person). In the same clips our guitar got 6 or 7, the bass 5 or 6
and the drums 3 to 5, so that is the bar. A listening model said these things; nobody in the project has heard them.

| | Marks, first version to last | What gave it away, or didn't |
| --- | --- | --- |
| `harmonium` | 4, 6, 3, **7** (the same notes from the bare recordings: 3) | "I can much more readily imagine someone working bellows." What fixed it: uneven strokes, and a phrase that runs across chords instead of a swell on each |
| `accordion` | 5, 5, 6, **6** (bare: 4) | Its long notes: every recording is under two seconds and has to be looped. High and alone over a band it is taken for a fiddle; with thirds under it, for an accordion |
| `piano_felt` | 7, then 6 to **8** | "Believable differences in emphasis, soft attacks and overlapping ringing notes" |
| `stomps`, `claps_all` | 7 and 6; 8 and 7; **7 and 6** alone, 3 to 6 under a full kit | "People dancing on a wooden floor in a crowded pub." Too loud, they are "somebody moving furniture" |
| `tape_flutes`, `tape_strings` | 3, **3** | "Several keys being held down together", which is what it is. Not a stand-in for flutes or strings |
| `synth_bass`, `synth_poly` | 2, **2** | Deleted on 23 Dec 2026: `synth.py` took their place |

## Built from records: round two (23 Dec 2026)

Josh: "It's not copyright infringement to listen to the sounds of an instrument in a song and try to recreate it on your own. That is what we are doing here. We are taking multiple songs as reference here."
Nine records he sent were measured, never sampled. A new kind of listen came with it: ours beside a free recording of a real person, neither named. That is the only bar that means anything, because
these listeners don't give a real drum loop more than 6 to 8 either, and in a full band they mark every instrument down to 3 to 6.

| | By itself, beside a real player | In a band, old then new | What it took, what is left |
| --- | --- | --- | --- |
| `drummer.py` | **snare 7, hats 7, kick 6**. Real loops: 6 to 8, and 4 to 6. "Probably my favourite groove of the three" | 3, then 3 to 5 | The balance of nine records' drums, octave by octave, within 1 dB; a real drummer's lateness, accents, ghost strokes and fills. Under a band they still say the snare is the same each time |
| `bassist.py` | 2, 4, **6**. Real riffs: 8, and 3 for one that repeats | 4, then 4 to 6 | A string made of overtones was "an almost pure humming" (2). Recordings with the grain of a round-wound string, moved by a hand, got 6. "Rubbery" on hard notes |
| `harp.py` | 4, 5, **5**. Real phrases: 6 and 8 | 3 to 5 before; 5 | Taken for a harmonica by most, for an accordion by some. Sustained high notes are "a very uniform buzz" |
| `horns.py` | not tried | 3 and 4 before; 3 made of overtones; then **lead 5, low brass 4** | One recording bent through a whole breath beats joining several. Long chords: "someone holding down several keys" |
| `accordion` | not tried | 5 or 6, still 5 to **6** | Two reeds a note, beating three times a second as five real ones do |
| `stomps`, `claps_all` | 6 to 8 | 3 to 6; still 3 to 4 when bare in a mix | "Somebody walking across a wooden floor very close to the microphone": keep them 5 dB under the players, and let the room answer. Hands were "the same flat smack"; now cupped or flat, and never all of them |
| `tape_*`, `synth_*` | not tried | tape 3, synth bass 1, poly 2 | As wide as the keys on Feels Like, Wildest Dreams and Watch, and moving as much. Still heard as keyboards, "and works that way" |

"Together" made again (`show.py together`), two parts of it beside the old one, blind. First listener: the old one first, for its rolling picked strings, and the new one's bare feet too heavy. With a picked
guitar rolling from bar 6 to the end, and the feet 4 dB lower and farther off, a second listener put both new parts above the old: "The quiet guitar passage gives it a tenderness that makes the return of
the full band feel earned." One listener each, so a lean and not a proof. Something that keeps moving under the tune counted for more than any single instrument. The shaker was turned down after that.

The lesson under all of it: a tone made of sines is found out at once, however well it is played. Keep a recording underneath and let the hand, the breath or the string move it.

## Round three (23 Dec 2026): a synthesiser, the held note, the snare

**`synth.py`**, asked "a cheap preset or a loved machine?" (0 to 10): chord figure 8, then 7.5; off-beat bass 8, 8; wide pad 8, 8; sequenced bass 7, 7 ("early Depeche Mode"); string machine 6, 7.5; the leads 5 and 6, then 6 and 7 once
the vibrato only came to notes that last. The high pluck got 5.5, was made rounder, and now gets **8, 8** ("that satisfying little bwup"). `glass` alone with a beat 7, 7 beside a new one with more
grain, **8** ("makes me want to hear the hook again"): that is `singing`, added so that a song using `glass` doesn't move, with its top closed a little as the listener asked. `sub` alone 7, `warm` 8.

**`hold.py`**. Sixteen partials of 252 real held notes were followed for half an hour in all. Each moves by 1 to 6 dB, and neighbours have nothing to do with each other: that is what a loop, a filter or a tremolo never does. In real
phrases half of all notes are loudest in their first tenth and leak away; ours all swelled in the middle. Slow phrases alone, old then new, blind:

| | Believed | Alive inside | What was said |
| --- | --- | --- | --- |
| Accordion | 3, **7** | 3, **7** | "Much more continuous, breathing sound", 98% sure |
| Horns | 5, **7** | 6, **7** | "The clearest preference." The first try lost its swell and had a catch at the start: 5 against 6 |
| Harmonica | 7, **8** | 7, **8** | "I hear a person varying their effort", 75% sure |
| Tape strings | 6, **7** | 6, **8** | "A sense of players putting weight into the sound and then letting it relax" |
| Harmonium | 8, 7; 7, 6 | 8, 7; 8, 6 | Worse, so it is as it was: its recordings are long and move already |
| `strings` | 5, 4; 6, 6 | 5, 7; 6, 6 | "Watery", then no difference: left as it was |

**The live kit's snare, and three drum parts.** A quiet stroke used to be a different drum: across six bands its tone was 3.7 dB from a loud one's, now 2.3. Loud strokes were all as loud as each other, because the drummer's hands
in his hard takes had hit the top of what his pads could tell; they now differ as in the takes where the pads could (about 8% in strength, brighter and longer the harder). Where the left hand lands wanders instead of jumping. Parts in `grooves.py`, 0 a machine to 10 a person, one listener each time:

| | Snare | Hats, cymbals | Kick |
| --- | --- | --- | --- |
| headlong | 7, 3, 4, then 6 | 7, 4, 4, then 6 | 6, 4, 5, then 5 |
| motorik | 5, 6, 6, then 4 | 5, 5, 5, then 5 | 5, 6, 6, then 4 |
| chopped | 4, 5, 5, then 4 | 6, 4, 5, then 4 | not marked, 5, 6, then 5 |

"Everything tumbling forward" (headlong); "the one I'd most happily nod along to" (motorik). Not there yet: every listener still hears "switching between recorded hits" somewhere. One listener's number moves by two or three from the next one's on much the same sound, so these say where it stands, not that it got better. Old and new snare side by side on the same page, blind, one of them there twice, is the fairer test: 7, 7 against **8**; then, once the loud strokes differed, 5 against **7, 7**. Each listener found the twin.
Making every stroke's first bite different as well was a step too far (5 against 7, 7: "switching between recorded hits") and is not in.
Recordings of real drummers got 6 to 8 and 4 to 6 from these listeners, so 7 or 8 is about as far as they can tell us anything. Still wrong: soft strokes in a row have "a remarkably uniform, papery attack".

**The band together**, half a minute of `show.together`, the last round's against this one's, one of them there twice: before the loud strokes differed the old one won, 6 against 5.5, 5.5; then 5 against **6, 6**, and 6, 6 against **7** once the bass, the
piano's hands and the tambourine's arm wandered too. "They give the performance extra movement." First thing to fix, every time: the snare, "the repeated acoustic fingerprint of the drum". Then the tambourine's even subdivision and the horns arriving as one.

## Round four (23 Dec 2026): the drummer

**The snare.** Alone, blind, beside two loops by real drummers (CC0, 144480 and 144484, which got 8, 9 and then 8.5, 9): ours **5**, "switching between hits". Its low note rang three times too long and came and went from stroke to
stroke; stopped as a real one stops (`cloth`), 7 and **7.5**. In a band nobody could tell. What a band leaves of a snare is another matter. On three of the four records measured the drum's body (120 to 300 Hz) stands 12 to 22 dB over
everybody else at the stroke (War: 2 or 3); ours stood 4 over, and the next two octaves were 8 under. Every listener for three rounds had said "short, papery". With that body given back (`weight`), two listeners put both strengths of it
above the third Together, 5, 5, 5 against 4 and 6, 6 against 5, 5, and found the twins: "a pleasingly substantial thwack" against "a thinner, more papery crack". Both sticks on some backbeats (`flams`): 7, 7 against 5.

What lost, each against the snare as it was: crack, shell and wires each moving on their own, 4 against 7, 7, and half as much of it with fuller ghosts, 4 against 7, 7; a longer ring, no difference; more soft strokes between the
backbeats of Together, 5, 5 against 6 (they took the loud ones' accents away, and that was what people liked). A big room behind a gate on the loud strokes, 4 dB and 9 dB under the snare: nobody heard it, 5, 5, 5 both times. "The repeated acoustic fingerprint" is still the first thing every listener would fix.

**Parts with a shape** (`grooves.shaped`), asked "does your head move?" The minute that builds, `gathering`: alone 7 to 7.5 however it was changed; beside a plain beat under the same band **8 against 6**, "more reasons to keep moving",
where the plain one "gets a little repetitive in the second half". The fast one, `racing`: alone 7 to 7.5 too, and beside a plain beat it lost, **6 against 8 and 8**. It stopped twice and took the foot away before the chorus: "the
quieter passage pulls my attention away from the pulse". Rebuilt so the foot and the backbeat never stop: **8.5 against 7 and 7**, then 8 and 8 against 6. Two more tries from there: the rolling kept for the last two
beats only, 7 and 7 against 8, though a listener had asked for it; a two-bar figure for the foot in the chorus, 8 and 8 against 7 from one listener and 7 against 8 and 8 from another. Neither was kept.

What listeners taught, over some twenty-five reports. Always put a part beside the plain beat; its mark alone hid the loss. When it is fast the pulse never stops and everything else is added on top; one beat of nothing before the chorus is
enough, and is the moment everybody waited for. When it is slow and long, holding back works: hold one figure, clear the bar before anything is added, take nearly everything away once before the last return. A foot that plays with
the bass goes under the bass: double the pushes on the toms, or have the bass leave them out. Soft little strokes were heard as "fidgety" every time; so was the rolling under the last chorus by anybody who had only that
to go by, and beside the version without it, it won.

**Horns** (`apart=1.6`): eight bars, as they were 5 and 5, half as far apart 7, all the way **8**, "the clearest impression of three individuals". In the full band nobody notices. The first try cut the slides between notes that
touch, and two listeners missed them without knowing what they were. **Tambourine**: a sparser one in Together lost to the busier (4, 4 against 4.5); it now has four patterns, and is still called "regular".

**Together, fourth time**: the horns apart, the snare's body back (`weight=8`), some flams, four tambourine patterns. 7 against the third's 6 and 6. Before the body went back in, the same page tied with the third four times out of six, won once and
lost once by half a mark, so the snare's weight is what people hear. A heavier one yet (`weight=12`) won one and lost the other by half a mark.

The records were only measured: levels of the drums against the rest, nothing kept. The CC0 loops (144480 to 144485, 419201) were for measuring and for listening beside ours; none is in a sound.
