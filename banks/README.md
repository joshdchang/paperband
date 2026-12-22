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
| `video` | What every film is drawn on and with. `tex`: paper, wax, hatching, holes and film grain, made in code (`soundings film setup` makes them again). `fonts`: three handwritings, rarely needed | `tex`: `soundings/video/engine.py`. `fonts`, Google Fonts: Reenie Beanie (James Grieshaber, Typeco), Nothing You Could Do (Kimberly Geswein), Gaegu (The Gaegu Project Authors) | `tex`: ours. `fonts`: SIL Open Font License 1.1 |

What is in `field`: 0112 dog indoors, 0288 dogs, 0303 grinding metal gate, 0425 night insect, 0716 suburb, 0868 dogs, 0916 dog, 1015 swallows,
1020 field cricket, 1125 gate opening, 1126 gate closing, 1162 man whistling a melody, 1488 1489 1969 1970 drumsticks, 1779 1781 sun and heat
(insects), 1803 1804 hatch opening and closing, 2352 2353 old dog, 2355 2357 metal barrier, 2954 2955 dog, 3002 cicadas, 3187 insect,
3572 barn swallows in a city, 1567 grandfather clock ticking, 0165 footsteps on a wooden floor, 3054 squeaking parquet, 3341 freight train crossing.

What is in `water`: 209459 bottom of a pool, 399247 gate made of metal pipes (a pitched ring), 435223 struck tube, 529787 busy outdoor pool, 529794 feet on a
five-metre board and a dive, 637823 body splash, 675573 sprinkler ticking, 679390 hand slapping water, 767343 hands and feet on a metal ladder,
whaleHI01 one humpback close up, whale-pod-a and -b a whole pod, whale-cry one clear cry, whale-whoop two whoops cut from the same pod recording. `soundings/players/whales.py` turns the whales into an instrument that sings any line
and a choir that follows the chords.

`guitar`, `bass` and `drums` were cut, tuned and indexed by `banks/tools/rock.py` from the original downloads, which are still in `/home/t3code/Music/Dog-Star/downloads`.

More instruments are in `/home/t3code/Music/Soundings/assets`, with their own licences: read `make-song/references/studio.md` first.

`models/rvm.onnx` finds the people in a clip (`soundings film clip NAME FILE --person`). It is Robust Video Matting, `rvm_mobilenetv3_fp32.onnx` from the
releases of github.com/PeterL1n/RobustVideoMatting. Its code is GPL-3.0. Only its answers, black and white shapes, are ever in a film.
