# Banks

Recorded sounds shared by every song. `make-song` songs read them from here. Do not edit them in place.

| Folder | What | Source | Licence |
| --- | --- | --- | --- |
| `guitar` | Electric guitar straight off the pickups, bridge pickup, hard and soft, 4 takes each | FreePats FSBS electric guitar | CC0 |
| `bass` | Electric bass with a pick, soft / medium / hard / short | Karoryfer Growlybass | CC0 |
| `drums` | A 24" rock kit, each piece through its own microphone plus a pair overhead | Karoryfer Big Rusty Drums | CC0 |
| `field` | Dogs, gates, crickets, cicadas, swallows, drumsticks, one man whistling. Names are the numbers on the site | bigsoundbank.com, Joseph Sardin | CC0 (its licence page) |
| `water` | A pool at night, a dive, a ladder, a sprinkler, and humpback whales. Numbers are Freesound's | freesound.org (site previews); NOAA and US Navy SanctSound HI01 for the whales | CC0, each read on its page 22 Dec 2026; the whales are a US government recording with no licence line, so credit NOAA / US Navy SanctSound |
| `usc` | Noises made for old films: `wheel` (a flapper wheel, clean separate ticks), `tenspeed` (bicycle freewheel, close), `bell` (bicycle), `shack` (wooden screen door, creak and slam), `rainbird` (sprinkler, ticks eighths at 168), `wings`, `dogsmall` and `dogout` (single barks), `kids` (playing outside), `church`, `train` (English whistle, long), `swallows` | USC Optical Sound Effects Library on archive.org, items `SSE_Library_*` and `Red_Library_*` | CC0 |
| `trains` | A railway as an instrument: freight on a boxcar floor (a kick), a boxcar door, rail joints one at a time, couplings, struck rail, chains, a crossing bell (F), a station chime, a diesel's horn, four steam whistles that hold a note (`haunting` is a boat at A3 with 19 clean overtones, good enough to sing with), wheels at 20 and 50 mph, a departure board. Where the good hits are: `paperband/world/railway.py` | archive.org, USC Hefner Archive / Sunset Editorial, digitised by Craig Smith; the board is Freesound 261244 | CC0, each in `trains/SOURCES.json` |
| `street` | A street at the end of the day, numbers are Freesound's: 541151 and 541154 children playing (one calls C then B flat at 10.98 s of the second), 393657 a ball on concrete, 616862 a skipping rope, 399449 a cemetery gate, 788015 a wooden gate's latch, 513359 running along a porch and a screen door, 441335 a small bell, 350320 a Victrola being wound, 18627 the surface of a 78 | freesound.org (site previews) | CC0, each read on its page 22 Dec 2026 |
| `street/tine` | One tine of a small music box (FSD50K 157263, "spieluhr10.wav" by baujahr66): the comb in `paperband/instruments/musicbox.py` | FSD50K | CC0 |
| `dusk` | A street in summer, each good enough to be an instrument: `lighthum` (a bulb's hum, B flat 2 less a little, steady for minutes: a bass or a buzzing pad), `f173047` `f173048` `f173054` (a toy guitar strung with elastic, a rubbery pluck), `f268586` (a blown bottle that holds a note), `doorchime` `storechimes` (clean bells), `dropball` (a ball bouncing, close), `screendoor` `screendoor2` `shackdoor` `f89739` (slams that make a snare), `sprinkler` (ticks straight eighths at 163 beats a minute), `f433861` (a bicycle hub, single clicks), `f335983` `f394174` (fireworks, for a crash cymbal), `f420400` (running on a road), `playground`, `dagwood` (a man calling "Blondie" on two falling notes). Where the good hits are and what note each plays: `songs/not-yet/song/band.py` | USC Hefner Archive / Sunset Editorial on archive.org, digitised by Craig Smith; `f` numbers are Freesound's, through the FSD50K set | CC0, each in `dusk/SOURCES.json` |
| `records` | Three old records at true speed, cleaned: "Dengozo" by marimbas (1923, in B flat, 160 to the minute) and by a brass band (1914), and "I Am the Edison Phonograph" (1906, a man speaking as the machine). Times of the useful bars and words: `songs/suppers-almost/song/samples.py` and `world.py` | archive.org, see `songs/suppers-almost/NOTES.md` | Public domain in the US (recordings published through 1925); other countries differ |
| `video` | What every film is drawn on and with. `tex`: paper, wax, hatching, holes and film grain, made in code (`paperband film setup` makes them again). `fonts`: three handwritings, rarely needed | `tex`: `paperband/video/engine.py` and `wax.py`. `fonts`, Google Fonts: Reenie Beanie (James Grieshaber, Typeco), Nothing You Could Do (Kimberly Geswein), Gaegu (The Gaegu Project Authors) | `tex`: ours. `fonts`: SIL Open Font License 1.1 |
| `acoustic` | A steel guitar: six strings, each note alone at three strengths (`NM_note.ogg`: string, strength, pitch), plus strums, muted strokes, grip noises and rakes | Notes: Meta Steel Guitar, in Meta Open Sound. Strum and slaps: deadrobotmusic, Freesound 610011 and 570837. Chords, grips and rakes: eqavox, Freesound 683953. Mutes: Karoryfer Shinyguitar, D. Smolken | CC0, `acoustic/LICENSE`; every note's origin is in `acoustic/Source-map.txt` |
| `band` | A band, one folder an instrument: basses, pianos, a Rhodes, mallets, strings, kicks, snares, hats, hands. Each folder's own README names its source | See the table below | CC0, except `rhodes` and `groove_midi` (CC BY 4.0) |
| `guests` | Players who are not in the usual band: harmonium, button accordion, a worn piano from the inside, a flute, three brass players, a harmonica, people stamping and clapping. One folder each, whose README names its source | See "What is in `guests`" below | CC0 |
| `piano_open` | An upright piano with its lid open: 20 keys at three strengths, 16 seconds of each. Played by `paperband/instruments/piano.py` | The Knight upright in VCSL, https://github.com/sgossner/VCSL, Versilian Studios; read on its page 23 Dec 2026 | CC0 |
| `shimmer` | Single strings of a Hungarian zither and a strumstick, and the tongues of two mbiras. Played by `paperband/instruments/shimmer.py`, cut by `banks/tools/shimmer.py` | Hungarian zither, https://github.com/sfzinstruments/hungarian_zither; Strumstick and Kalimba (Kenya, Tanzania) in VCSL, https://github.com/sgossner/VCSL, Versilian Studios; read on their pages 23 Dec 2026 | CC0 |
| `skins` | Single strokes of a large and a small frame drum, a very large hand drum, a darbuka and a cajón, by hand. Played by `paperband/instruments/skins.py`, cut by `banks/tools/skins.py` | Frame Drum, Darbuka and Cajon in VCSL, https://github.com/sgossner/VCSL, and "ethnic/giant" in VSCO 2 Community Edition, https://github.com/sgossner/VSCO-2-CE, Versilian Studios; read on their pages 23 Dec 2026 | CC0 |
| `marching` | A marching band: trumpets, trombones, horns and tubas, short and held, marching snares, tenors, bass drums, clash cymbals, a whistle. Played by `paperband/instruments/marching.py`, fetched by `banks/tools/marching.py` | VCSL and VSCO 2 Community Edition, Versilian Studios; Frankensnare, Karoryfer | CC0 |
| `orchestra` | An orchestra, note by note: violin, viola and cello sections and a double bass (held, bounced, plucked; the violins trembling too), one violin, a flute, a clarinet, a bassoon, a horn, a harp, timpani, a bass drum, a suspended cymbal, and a Steinway B in `orchestra/grand`. Bow noise and breath between the overtones of the held notes turned down 9 dB. Played by `paperband/instruments/orchestra.py`, fetched and cut by `banks/tools/orchestra_fetch.py` and `banks/tools/orchestra.py`; the hall they sit in is `paperband/mixer/stage.py` | VSCO 2 Community Edition, https://github.com/sgossner/VSCO-2-CE (strings, wind, horn); VCSL, https://github.com/sgossner/VCSL (piano, harp, timpani, drum, cymbal), Versilian Studios | CC0 |
| `bows` | Cello and violin sections, held notes, folded to mono | VSCO 2 Community Edition, Versilian Studios | CC0 |
| `phrases` | Whole tunes one violinist and one cellist really played, near a microphone, with where every note in them is (`notes.npz`). `paperband/instruments/onebow.py` bends runs of their notes onto ours; found and measured by `banks/tools/phrases.py`. Violin piece 07 and the cello after 95 s are left out: they are what ours is held against | Violin: "Expressive Solo Violin", https://doi.org/10.5281/zenodo.5765676. Cello: "Vibrotactile cello performance dataset", https://doi.org/10.5281/zenodo.7802367 | CC BY 4.0: print the lines below |
| `edge` | Electric guitar for amplifiers: 14 notes from E2 to F sharp 5, two strengths, two takes, and hand noises | Karoryfer Emilyguitar | CC0, `edge/LICENSE` |
| `tubes` | A trumpet, a horn, a flute, an alto and a bass flute, a clarinet, a bass clarinet, an alto and a tenor saxophone: every semitone, soft, plain and loud, held. No sound is kept: each note is taken apart into how its overtones and its air moved, by `banks/tools/blown.py`, and `paperband/instruments/tube.py` blows them | University of Iowa Musical Instrument Samples, Lawrence Fritts, https://theremin.music.uiowa.edu/MIS.html (all but the tenor); Versilian Community Sample Library, https://github.com/sgossner/VCSL (the tenor) | Iowa: "may be downloaded and used for any projects, without restrictions", read on its page 23 Dec 2026; VCSL: CC0 |
| `electric` | A clean electric guitar, eleven notes from C3 to F sharp 5, two takes | Karoryfer Shinyguitar, D. Smolken | CC0 |
| `people` | Made-up men and women singing one syllable at a time (fa sol la mi, ah oh ooh, dum doh bom, sha wah), one folder each, with where the vowel starts in `index.json`. Played by `paperband/voice/people.py`, made by `banks/tools/people.py`. Nobody in it is a real singer: each is a talker played slower or faster and sung anew by a model, and measured to be like nobody, that talker included | Talkers: VCTK. Singing: SoulX-Singer (Apache 2.0) | CC BY 4.0: print the line below |

## What needs credit when used

Everything above that says CC0 needs none. These do:

| What | Used by | The line to print |
| --- | --- | --- |
| `band/rhodes` | any song that plays `instruments.play("rhodes", ..)`; none does yet | jRhodes3d by Jeffrey Learman, https://github.com/sfzinstruments/jlearman.jRhodes3d, CC BY 4.0 |
| `band/groove_midi`, and what is measured from it in `paperband/instruments/feel.json` and `paperband/instruments/hands.json` | any song that calls `feel.humanize`, or `ensemble.drums(kit="live")` or `ensemble.feet` | Jon Gillick, Adam Roberts, Jesse Engel, Mark Sandler and David Bamman, "Learning to Groove with Inverse Sequence Transformations", ICML 2019. Groove MIDI Dataset, Google Magenta, CC BY 4.0 |
| `phrases/violin` | any song where `fiddle`, `viola`, `solo_cello` or a cello with the tune (`told` too) plays | Fabio Jose Muneratti Ortega, "Expressive Solo Violin", https://doi.org/10.5281/zenodo.5765676, CC BY 4.0; changed (cut into runs of notes, moved in pitch and length, evened and made darker) |
| `phrases/cello` | any song where `solo_cello` or a cello with the tune (`told` too) plays | Hanna Järveläinen, "Vibrotactile cello performance dataset", https://doi.org/10.5281/zenodo.7802367, CC BY 4.0; changed (the same) |
| GuitarSet: not a bank and never heard, but `paperband/instruments/guitar/hand.json` and `fingers.npz` are measured from it | `acoustic.charted` (Hold Still) and the guitar stems of Stay Till the Static | Q. Xi, R. Bittner, J. Pauwels, X. Ye and J. P. Bello, "GuitarSet: A Dataset for Guitar Transcription", ISMIR 2018, https://zenodo.org/records/3371780, CC BY 4.0 |
| The man who sings words, `paperband/person/who.py`. Not a bank: four sentences read by one of VCTK's talkers (p363) are what he is made from, and they are never heard themselves | any song with words sung by `him` | Junichi Yamagishi, Christophe Veaux and Kirsten MacDonald, "CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit (version 0.92)", University of Edinburgh, The Centre for Speech Technology Research, https://doi.org/10.7488/ds/2645, CC BY 4.0; changed (played slower, and sung anew by a model as another man) |
| `people` | any song that calls `voice/people.py` or `square.side` | the same line as the man who sings words, ending: changed (played slower or faster, and sung anew by a model as other people) |
| WeSpeaker's `voxceleb_resnet34_LM`, which tells one speaker from another. Never heard: it only checks that he is nobody | `python -m paperband.person.who far` | WeSpeaker, https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM, CC BY 4.0 |
| How a bodhrán is struck, and which notes its skin has: measured, never heard. The numbers are in `paperband/instruments/skins.py` | any song with `hand_drum` | Hinnerk Rümenapf, "Bodhran-improvisation", https://commons.wikimedia.org/wiki/File:Bodhran-improvisation_hinnerk-ruemenapf.ogg, CC BY-SA 3.0; measured only, no sound of it is used |
| How a hand crosses an autoharp: measured, never heard. The numbers are in `paperband/instruments/shimmer.py` | any song with `autoharp` | John McCutcheon, "This Land Is Your Land", Eddie Owen Presents, https://commons.wikimedia.org/wiki/File:John_McCutcheon_%22This_Land_Is_Your_Land%22_(Woody_Guthrie)_%40_Eddie_Owen_Presents.webm, CC BY 3.0; measured only, no sound of it is used |
| The whales in `water` | `paperband/world/whales.py` | NOAA Office of National Marine Sanctuaries and US Navy, SanctSound (no licence line is printed beside it; credit them) |

`band/strings` asks, but does not require, that its raw samples not be sold. `records` is public domain in the US only.

`paperband/instruments/guitar/steel.npz`, the table behind the guitar that is made in code, is measured from a few seconds of a commercial recording ("Paper Teeth"). It
holds how loud each overtone is and how fast it fades, no sound. `archive/first-engine/tools/ice/maple_analysis.py` made it.

Songs of the first engine used more, and its credits are in `archive/CREDITS-v1.md`: the Salamander piano (CC BY 3.0) and one bend by 18hiltc (CC BY 3.0). Neither is in these banks.

## What is in `band`

| Source | Folders |
| --- | --- |
| Karoryfer Pastabass, recorded by spacecoyote | `bass_electric` |
| Karoryfer Sneakybass | `bass_upright` |
| Karoryfer Swirly Drums | `brush`, `kick_soft` |
| Karoryfer Frankensnare | `clap`, `snare`, `snare_low`, `tambourine` |
| Virtuosity Drums, Versilian Studios and Karoryfer | `floor_tom`, `hat`, `kick_tight`, `rim`, `shaker` |
| Versilian Community Sample Library (VCSL) | `glockenspiel`, `mallet`, `marimba`, `vibraphone` |
| VSCO 2 Community Edition, Versilian Studios, Sam Gossner | `strings` |
| Osiris Piano, Versilian Studios and Karoryfer | `piano_soft` |
| Upright Piano KW, FreePats | `piano_upright` |
| Body Percussion, sfzinstruments | `snap` |
| jRhodes3d, Jeffrey Learman (CC BY 4.0) | `rhodes` |
| Groove MIDI Dataset, Google Magenta (CC BY 4.0) | `groove_midi` |

What is in `field`: 0112 dog indoors, 0288 dogs, 0303 grinding metal gate, 0425 night insect, 0716 suburb, 0868 dogs, 0916 dog, 1015 swallows,
1020 field cricket, 1125 gate opening, 1126 gate closing, 1162 man whistling a melody, 1488 1489 1969 1970 drumsticks, 1779 1781 sun and heat
(insects), 1803 1804 hatch opening and closing, 2352 2353 old dog, 2355 2357 metal barrier, 2954 2955 dog, 3002 cicadas, 3187 insect,
3572 barn swallows in a city, 1567 grandfather clock ticking, 0165 footsteps on a wooden floor, 3054 squeaking parquet, 3341 freight train crossing.

What is in `water`: 209459 bottom of a pool, 399247 gate made of metal pipes (a pitched ring), 435223 struck tube, 529787 busy outdoor pool, 529794 feet on a
five-metre board and a dive, 637823 body splash, 675573 sprinkler ticking, 679390 hand slapping water, 767343 hands and feet on a metal ladder,
whaleHI01 one humpback close up, whale-pod-a and -b a whole pod, whale-cry one clear cry, whale-whoop two whoops cut from the same pod recording. `paperband/world/whales.py` turns the whales into an instrument that sings any line
and a choir that follows the chords.

`guitar`, `bass` and `drums` were cut, tuned and indexed by `banks/tools/rock.py` from the original downloads, which are still in `/home/t3code/Music/Dog-Star/downloads`.

More instruments are in `/home/t3code/Music/Soundings/assets` (`front`, `groove`, `keys`, `rhythm`, `rising`, `space`, `strumming`, `wharf`). Only the archived engine used them, so they are not here.

`models/rvm.onnx` finds the people in a clip (`paperband film clip NAME FILE --person`). It is Robust Video Matting, `rvm_mobilenetv3_fp32.onnx` from the
releases of github.com/PeterL1n/RobustVideoMatting. Its code is GPL-3.0. Only its answers, black and white shapes, are ever in a film.

## What the acoustic guitar is measured from

`paperband/instruments/guitar/flattop.py` plays no recording. Two sets of measurements are in it, and they need a credit where credits are given:

- **The body** (`paperband/instruments/guitar/body.npz`, made by `banks/tools/body.py`): R. Mores, "Archive for the acoustical documentation of classical Spanish guitars, flamenco guitars and romantic guitars",
  bridge mobility, https://zenodo.org/records/4604577, CC BY 4.0. Guitar 19, changed: its balance was brought to that of a steel-string guitar.
- **How long each overtone rings, and that balance**: fitted to the 375 single notes of Meta Steel Guitar v1.0.1, https://github.com/facebookincubator/Meta-open-sound, CC0.

Five solo guitars from FSD50K (90062, 33189, 180633, 369676, 369427, all CC0) were measured for how a hand keeps time and how unlike each other its notes are. None of them is in anything.

- **The banjo and the mandolin** (`paperband/instruments/guitar/family.py`, made by `banks/tools/family.py`): the balance and ring of 74 banjo and 39 mandolin notes of the Philharmonia Orchestra's sound samples, fetched from
  https://github.com/skratchdot/philharmonia-samples. The page's words: "free to use these samples as you wish, including releasing them as part of a commercial work". Not credited anywhere yet, and not asked for.

## What is in `guests`

Each licence was read on the source's own page or in its own files on 23 Dec 2026, and all are CC0 1.0. None needs credit; the line is there for whoever wants to give it.
Played by `paperband/instruments/reeds.py`, `horns.py` and `harp.py`. The synthesiser, `synth.py`, is code and has no source.

| Folder | What | Source | Credit, if you like |
| --- | --- | --- | --- |
| `harmonium` | Hand-pumped harmonium, 31 keys from C2 to G5, 7 to 12 seconds each | https://github.com/evanyerburgh/euterpea-harmonium, whose LICENSE is CC0. Its page says the recordings were first Freesound 330410; that page was not opened, because the site does not allow automated visits | Donya Quick, Euterpea Studio, Yale University; Evan Yerburgh |
| `accordion` | Button accordion, 17 keys, one to two seconds each, and the sound of every button let go | https://github.com/freepats/button-accordion-HN | FreePats |
| `piano_felt` | The piano of `band/piano_soft` (a worn Yamaha C2 with the soft pedal down), but from the microphones inside it and with nothing cleaned off. The felt is ours, in code | https://github.com/sfzinstruments/Osiris_Piano | Versilian Studios and Karoryfer Samples |
| `piano_noise` | A piano's pedal going down and coming up, keys let go | https://github.com/sgossner/VCSL, Upright Piano, Knight | Versilian Studios |
| `flute` | One flute, held notes; the tape keyboard is made from it | https://github.com/sgossner/VSCO-2-CE | Versilian Studios, Sam Gossner |
| `horns` | A trumpet, a horn and a tenor trombone, held notes, two or three strengths. `paperband/instruments/horns.py` bends one of them through each breath | https://github.com/sgossner/VSCO-2-CE | Versilian Studios, Sam Gossner |
| `harmonica` | Two Hohner harmonicas, every reed blown plainly, softly and with vibrato. `paperband/instruments/harp.py` holds it | https://github.com/sgossner/VCSL | Versilian Studios |
| `guests/people` | Eight people's feet on wood and ten people's hands, cut into single hits | FSD50K, the USC Red Library on archive.org, https://github.com/sfzinstruments/body_percussion and VCSL; every clip and its maker is in the folder's README | none asked |

Looked for and left out, 23 Dec 2026:

- **A gang or a choir ("ooh", "ah", "hey").** Nothing was found whose singers are known to have agreed to be sampled and whose licence allows a released song.
- Elektrisk Salmesykkel (its recordings are sold separately), Squidpipes and the G-Town Church set (terms that limit what a song may do), a harmonium by Piotr Grabowski (no licence given), and soundfonts of unknown origin.

Measured and never heard, all CC0 from FSD50K: 95 harmonica clips (cbeeching 116869 to 116955 and others), 12 falls and a vibrato by an old trombone (374733 to 375075), a bass riff (104616), five accordions
(255223, 328870, 368497, 402416, 424598), two drum loops (431873, 242590), 34 saxophone notes (13402 to 13483, 46686 to 46798)
and 20 clips of flutes, bowed strings and reeds (639, 17599, 88492, 118612 to 429671), and two accordion reels from the USC Red Library (R05-34, R17-06). They told us how a breath, a slide or a pair of reeds behaves, and the bass, harmonica and drum clips stood beside ours in blind listening.

## What the piano's hand and the Wurlitzer are measured from

No sound of either is in a song or in a bank. Licences read on the sources' own pages, 23 Dec 2026; both ask for credit where credits are given.

- **How a great player weighs a tune** (`paperband/instruments/piano.py`): numbers from 55 quiet pieces in GiantMIDI-Piano, ByteDance, https://github.com/bytedance/GiantMIDI-Piano, CC BY 4.0.
- **The Wurlitzer** (`paperband/instruments/wurlitzer.py`): its reeds are fitted to the overtones of a real EP200 in Greg Sullivan E-Pianos, https://github.com/sfzinstruments/GregSullivan.E-Pianos, CC BY 3.0. Credit: Greg Sullivan.

## What the dobro is measured from

No sound of it is in a song or in a bank. The cone's curve (`paperband/instruments/guitar/cone.npz`, made by `banks/tools/cone.py`) is fitted to the overtones of a man playing "Red Wing" on a Beard Radio dobro: "Red Wing played on a dobro" by
Ragesoss, Wikimedia Commons, CC BY-SA 4.0, read on its own page 23 Dec 2026. Credit where credits are given: Ragesoss. It stood beside ours in two blind listens and is kept in `private/`.
