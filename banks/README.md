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
| `trains` | A railway as an instrument: freight on a boxcar floor (a kick), a boxcar door, rail joints one at a time, couplings, struck rail, chains, a crossing bell (F), a station chime, a diesel's horn, four steam whistles that hold a note (`haunting` is a boat at A3 with 19 clean overtones, good enough to sing with), wheels at 20 and 50 mph, a departure board. Where the good hits are: `soundings/players/railway.py` | archive.org, USC Hefner Archive / Sunset Editorial, digitised by Craig Smith; the board is Freesound 261244 | CC0, each in `trains/SOURCES.json` |
| `street` | A street at the end of the day, numbers are Freesound's: 541151 and 541154 children playing (one calls C then B flat at 10.98 s of the second), 393657 a ball on concrete, 616862 a skipping rope, 399449 a cemetery gate, 788015 a wooden gate's latch, 513359 running along a porch and a screen door, 441335 a small bell, 350320 a Victrola being wound, 18627 the surface of a 78 | freesound.org (site previews) | CC0, each read on its page 22 Dec 2026 |
| `dusk` | A street in summer, each good enough to be an instrument: `lighthum` (a bulb's hum, B flat 2 less a little, steady for minutes: a bass or a buzzing pad), `f173047` `f173048` `f173054` (a toy guitar strung with elastic, a rubbery pluck), `f268586` (a blown bottle that holds a note), `doorchime` `storechimes` (clean bells), `dropball` (a ball bouncing, close), `screendoor` `screendoor2` `shackdoor` `f89739` (slams that make a snare), `sprinkler` (ticks straight eighths at 163 beats a minute), `f433861` (a bicycle hub, single clicks), `f335983` `f394174` (fireworks, for a crash cymbal), `f420400` (running on a road), `playground`, `dagwood` (a man calling "Blondie" on two falling notes). Where the good hits are and what note each plays: `songs/not-yet/song/band.py` | USC Hefner Archive / Sunset Editorial on archive.org, digitised by Craig Smith; `f` numbers are Freesound's, through the FSD50K set | CC0, each in `dusk/SOURCES.json` |
| `records` | Three old records at true speed, cleaned: "Dengozo" by marimbas (1923, in B flat, 160 to the minute) and by a brass band (1914), and "I Am the Edison Phonograph" (1906, a man speaking as the machine). Times of the useful bars and words: `songs/suppers-almost/song/samples.py` and `world.py` | archive.org, see `songs/suppers-almost/NOTES.md` | Public domain in the US (recordings published through 1925); other countries differ |
| `video` | What every film is drawn on and with. `tex`: paper, wax, hatching, holes and film grain, made in code (`soundings film setup` makes them again). `fonts`: three handwritings, rarely needed | `tex`: `soundings/video/engine.py` and `wax.py`. `fonts`, Google Fonts: Reenie Beanie (James Grieshaber, Typeco), Nothing You Could Do (Kimberly Geswein), Gaegu (The Gaegu Project Authors) | `tex`: ours. `fonts`: SIL Open Font License 1.1 |
| `acoustic` | A steel guitar: six strings, each note alone at three strengths (`NM_note.ogg`: string, strength, pitch), plus strums, muted strokes, grip noises and rakes | Notes: Meta Steel Guitar, in Meta Open Sound. Strum and slaps: deadrobotmusic, Freesound 610011 and 570837. Chords, grips and rakes: eqavox, Freesound 683953. Mutes: Karoryfer Shinyguitar, D. Smolken | CC0, `acoustic/LICENSE`; every note's origin is in `acoustic/Source-map.txt` |
| `flattop` | **The acoustic guitar to use.** A steel-string, every fret of all six strings to the twentieth, three strengths, cut from the 24-bit originals (`acoustic` holds small compressed copies of the lower frets, mono, for the older songs), and 20 soft noises of a string being let go. `STRING STRENGTH_MIDI.flac`, played by `soundings/guitar/flattop.py`, made by `banks/tools/flattop.py` | Notes: Meta Steel Guitar v1.0.1, https://github.com/facebookincubator/Meta-open-sound. Let-go noises: Karoryfer Shinyguitar, D. Smolken, https://github.com/sfzinstruments/karoryfer.shinyguitar | CC0, `flattop/LICENSE` |
| `band` | A band, one folder an instrument: basses, pianos, a Rhodes, mallets, strings, kicks, snares, hats, hands. Each folder's own README names its source | See the table below | CC0, except `rhodes` and `groove_midi` (CC BY 4.0) |
| `bows` | Cello and violin sections, held notes, folded to mono | VSCO 2 Community Edition, Versilian Studios | CC0 |
| `edge` | Electric guitar for amplifiers: 14 notes from E2 to F sharp 5, two strengths, two takes, and hand noises | Karoryfer Emilyguitar | CC0, `edge/LICENSE` |
| `electric` | A clean electric guitar, eleven notes from C3 to F sharp 5, two takes | Karoryfer Shinyguitar, D. Smolken | CC0 |

## What needs credit when used

Everything above that says CC0 needs none. These do:

| What | Used by | The line to print |
| --- | --- | --- |
| `band/rhodes` | any song that plays `keys.play("rhodes", ..)`; none does yet | jRhodes3d by Jeffrey Learman, https://github.com/sfzinstruments/jlearman.jRhodes3d, CC BY 4.0 |
| `band/groove_midi`, and the timings measured from it in `soundings/band/feel.json` | any song that calls `feel.humanize` | Jon Gillick, Adam Roberts, Jesse Engel, Mark Sandler and David Bamman, "Learning to Groove with Inverse Sequence Transformations", ICML 2019. Groove MIDI Dataset, Google Magenta, CC BY 4.0 |
| GuitarSet: not a bank and never heard, but `soundings/guitar/hand.json` is measured from it | `acoustic.charted` (Hold Still) and the guitar stems of Stay Till the Static | Q. Xi, R. Bittner, J. Pauwels, X. Ye and J. P. Bello, "GuitarSet: A Dataset for Guitar Transcription", ISMIR 2018, https://zenodo.org/records/3371780, CC BY 4.0 |
| The man who sings words, `soundings/person/who.py`. Not a bank: three sentences read by two of VCTK's talkers (p363 and p245) are what he is made from, and they are never heard themselves | any song with words sung by `him` | Junichi Yamagishi, Christophe Veaux and Kirsten MacDonald, "CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit (version 0.92)", University of Edinburgh, The Centre for Speech Technology Research, https://doi.org/10.7488/ds/2645, CC BY 4.0; changed (two voices put one after the other, their balance altered, and sung anew by a model as one man) |
| WeSpeaker's `voxceleb_resnet34_LM`, which tells one speaker from another. Never heard: it only checks that he is nobody | `python -m soundings.person.who far` | WeSpeaker, https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM, CC BY 4.0 |
| The whales in `water` | `soundings/players/whales.py` | NOAA Office of National Marine Sanctuaries and US Navy, SanctSound (no licence line is printed beside it; credit them) |

`band/strings` asks, but does not require, that its raw samples not be sold. `records` is public domain in the US only.

`soundings/guitar/steel.npz`, the table behind the guitar that is made in code, is measured from a few seconds of a commercial recording ("Paper Teeth"). It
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
whaleHI01 one humpback close up, whale-pod-a and -b a whole pod, whale-cry one clear cry, whale-whoop two whoops cut from the same pod recording. `soundings/players/whales.py` turns the whales into an instrument that sings any line
and a choir that follows the chords.

`guitar`, `bass` and `drums` were cut, tuned and indexed by `banks/tools/rock.py` from the original downloads, which are still in `/home/t3code/Music/Dog-Star/downloads`.

More instruments are in `/home/t3code/Music/Soundings/assets` (`front`, `groove`, `keys`, `rhythm`, `rising`, `space`, `strumming`, `wharf`). Only the archived engine used them, so they are not here.

`models/rvm.onnx` finds the people in a clip (`soundings film clip NAME FILE --person`). It is Robust Video Matting, `rvm_mobilenetv3_fp32.onnx` from the
releases of github.com/PeterL1n/RobustVideoMatting. Its code is GPL-3.0. Only its answers, black and white shapes, are ever in a film.
