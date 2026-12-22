# The studio

Everything runs on this machine, offline, at 48 kHz, in Python. A song is a
folder in `~/Music` that can be rendered again from its own code.

## Contents

1. The kit · 2. Instruments and licences · 3. Speed · 4. What breaks ·
5. Working next to other threads · 6. Where the earlier songs are

## 1. The kit

`scripts/new-song "Title"` copies `kit/` into `~/Music/Title`. Copies are frozen:
improving the kit never changes an old song.

| You write (`song/`) | What |
| --- | --- |
| `score.py` | idea, form, chords, words, tune, stops. The only clock |
| `band.py` | one function per player; `PLAYERS` names them |
| `voice.py` | who sings where: `lead`, twins, a harmony, a crowd |
| `world.py` | the place: found sounds |
| `mix.py` | levels per section, tone, who gives way, rooms |
| `page.py`, `scene.js` | what the page says and draws |
| `listen.txt` | phrases the listening model may choose from |

| Plumbing (`studio/`) | What |
| --- | --- |
| `score.py` | `at(bar, beat)`, `S(section, bar)`, `section(bar)`, `chord(bar)`, `long(bar, beat, beats)`, `above(midi, t)`, `meter(bar)` |
| `sound.py` | `keys(...)`, `soft_kit`, `put`, `band`, `room`, `fx`, `bell`, `shelf`, `comp`, `humanize` |
| `drums.py`, `electric.py`, `acoustic.py`, `field.py` | instruments below |
| `throat.py`, `mouth.py`, `choir.py` | the voice, its vowels, and putting it in the song. `choir.as_notes` gives her tune to an instrument |
| `desk.py` | the mix. `treat=` is a function for anything only this song does (a band behind a door, a radio) |

**Time.** The kit starts in 4 at 100. Everything else is an argument of `Score`:

```python
Score(84, FORM, BARS, CHORDS, meter=3)                       # a waltz
Score(84, FORM, BARS, CHORDS, meter=dict(verse=3, lift=4))   # a song that changes; sections left out are in 4
Score(132, FORM, BARS, CHORDS, swing=.2, pace=dict(end=.5))  # swung; the end at half speed
Score(84, FORM, BARS, CHORDS, lead=0, tail=.6)               # seconds before the first bar and after the last
```

`pace=dict(bridge=(1, .45))` slides the tempo through a section, a step each bar, so give that
section short bars (`meter` 2). A list, `hill=[.45, .45, .5, .6]`, says it bar by bar. It is one clock, so words, drums and page all follow.

**The desk.** Besides `PLAN`, `SING`, `FADE` and `YIELDS`, `Desk(...)` takes:

| Argument | What it does |
| --- | --- |
| `goal=-9.6` | finished loudness. About −13 suits something quiet and close |
| `throw=-13` | echo of her line endings, in dB. `None` turns it off, which suits a dry, close voice |
| `duck=dict(bass=3, guitars=1.5)` | dB each group dips under the kick |
| `pan=dict(piano=-.1)` | −1 left to 1 right |
| `loud="lift"` | the section used to even the players out, and shown in the colour line |
| `stops=[(bar, beat, beats)]` | real silence: nothing rings through |
| `asis=("drums", "world")` | groups that keep the balance they were played at |

A group **missing from `PLAN`** keeps its recorded level plus its dB in `BUS`.
That is how found sounds usually work: set them with `found(..., rms=)` or
`peak=`, where rms .1 is about as loud as the singer.

**The lead's manner.** `choir.lead(SCORE, TUNE, HOW, dark=, soft=, plain=, arc=)`.
`arc=.8` is for a hook that repeats a word: repeats get lighter, the top note gets more breath,
and most held notes stay straight. Left out, she sings brightly over a band. `dark=.6, soft=.8` is the close, warm
one, whose notes start gently and whose lines trail off.

**More singers.** `choir.people(SCORE, TUNE, dict(lift=-2), crew=...)` with
`TWINS` (the same line, both sides), `PAIR` (two others) or `CROWD` (four, some
low). `move=SCORE.above` turns any of them into a harmony; `want=` picks lines.

Everything runs through `./do`; `./do help` lists it. Stems are cached in
`build/parts`, so render only the players you changed: `./do round bass lead`.
Changing the form or tempo means rendering everybody.

## 2. Instruments and licences

All of these are recordings and free to use in a released song. Record what you
used in `NOTES.md`.

| Sound | Call | Licence |
| --- | --- | --- |
| Pianos (soft, upright), vibraphone, marimba, glockenspiel, string section, pad | `keys("piano_soft", notes, seconds)` | CC0 |
| Electric bass (26–72), upright bass (24–55) | `keys("bass_electric", ...)` | CC0 |
| Electric piano | `keys("rhodes", ...)` | CC BY 4.0: credit "jRhodes3d by Jeffrey Learman" |
| Studio kit: soft and tight kicks, snares, rim, hats, shaker, tambourine, claps, snaps, brushes, mallets | `soft_kit.play(events, seconds)` | CC0 |
| Big roomy rock kit | `drums.play(events, seconds)` | CC0 |
| Electric guitar and picked bass with amplifiers | `electric.strings` then `electric.amp` | CC0 |
| Strummed steel-string | `acoustic.strum` | CC0 |
| Fingerpicked guitar (a string model, the one that was liked) | `acoustic.picked` | ours |
| Clean electric gliding between long notes | `acoustic.glide` | CC0 |
| Places, animals, objects | `found("1020", start, seconds)`; what is already in `Banks/field` | bigsoundbank.com, CC0 by its licence page |

**Drum events and the stems they come back as.** Name the stem in `mix.py`, not
the event.

| Kit | Event → stem |
| --- | --- |
| `soft_kit` | `kick` `kick_soft` → kick · `snare` `snare_low` → snare · `rim` · `clap` `clap_group` `clap_dry` `snap` → clap · `hat` `hat_half` `hat_open` `hat_pedal` → hat · `shaker` `shaker_up` → shaker · `tambourine` · `tom` · `mallet` `mallet_muted` → mallet · `brush` |
| `drums` (rock) | `kick` · `snare` `crack` `edge` → snare and wires · `hat` `hat_loose` `hat_half` `hat_open` `foot` → hat · `crash` `crash2` `ride` `bell` `wash` → cymbals · `tom1` `tom2` `floor` → toms · every hit also → over |

The brushes are **taps only**, with no stirring, so a brushed ballad sounds
bare. "Swirly Drums" by Karoryfer (`github.com/sfzinstruments/karoryfer.swirly-drums`,
CC0, about 840 MB) records the swirls; fetch just the files you need and add
them to `Banks`.

`sub_synth` in `keys` is synthesised. More banks sit in `Soundings/assets`:
`bows` (cello and strings, CC0), `front` (nylon, CC0), `edge` (driven guitar,
CC0), `keys` (grand piano, **CC BY 3.0, needs credit**), `rising` (one CC BY 3.0
bend). See `Soundings/CREDITS.md` and copy the loading code from the songs in
section 6. Ledger note for new instruments: call `ledger.note(who, t, midi, long)`
so `./do rub` can see them.

**Never in a song:** `guitarset`, `nsynth`, `vocadito`, `gtsinger`, `csd`. They
are for private study, and some forbid commercial use. The same goes for any
reference track and anything split out of one.

**Finding a sound: start with `gather`.** `python -m studio.gather key=ia:Item:regex key=fsd:ID` fetches CC0 recordings from the USC film-sound
libraries on archive.org and from FSD50K (Freesound's CC0 clips, republished as a dataset on Hugging Face), and writes title, maker, page and
licence into `found/SOURCES.json`. VCSL and VSCO 2 CE (GitHub, CC0) have played instruments. `./do found look FILE` then gives the start of each
loud moment to the millisecond, and `python -m studio.cast name...` its notes, how sure each is, and how clean it is.

**Two sites ask automated tools to stay out**, read in their robots.txt on 22 Dec 2026. bigsoundbank.com closes its audio folder to every robot, so
don't use `./do found get`; what is already in `Banks/field` stays usable by licence. freesound.org closes the whole site to ClaudeBot and its
search to everybody, so prefer FSD50K to `./do free`. If only one of those sites has the sound, ask Josh to download it.

**Making a whole song out of found sounds** (Not Yet: no drum kit, no synthesiser). `studio/sampler.py`: `take` cuts and evens one moment, `Keys` plays
it across a keyboard and holds long notes from its own steady part, `hits` rotates one-shots, `strokes` finds a real performance's ticks,
`ring` hears any noise through strings tuned to the chord (a playground that hums the harmony), `drive_by` passes it with real Doppler.
`studio/talk.py` puts vowels on a recorded reed, so the voice is a sample too. Look for a recording that already has a tempo and write the song at it.

**Freesound** has far more, and answers searches: `./do free find "swing squeak"
"owl hoot"` lists only what is CC0, `./do free get 765867` reads that sound's own
page for its licence, fetches it, and logs it in `found/SOURCES.tsv`. Choose by
looking: `./do sheet out.png 765867 747524:3:5` draws them side by side and
`./do pitches 765867:.35:.7` gives the notes inside. A swing that rang D and A
gave one song its key, and its there-and-back gave it its tempo.

**Old film noises.** The USC Optical Sound Effects Library on archive.org (CC0) has
thousands of clean, close, single things: doors, bells, dogs, wings, trains, a bicycle
freewheel. Items are named `SSE_Library_*` and `Red_Library_*` by subject. Twelve are in
`Banks/usc`; put more in the song's `found/` and call them by file name.

**Turning an animal or an object into an instrument.** Choose the clearest single
note in the recording, not the loudest: few overtones, little behind it. A whale's
growl, tuned perfectly and stretched by looping short pieces, scored 73% as whale
song with the naming model and was a "revving engine" to the blind listener. One
clean cry from another minute of the same recording scored 99%. `cry()` and `sing()`
in `~/Music/Whale-in-the-Pool/song/whale.py` take such a cry apart into a few
overtones and put it back along any tune, which leaves no loop to hear. Freesound's
CC0 filter and NOAA's public recordings are good sources; `Banks/water` has a pool,
a dive, a ladder and whales.

**Old records** are the richest free samples there are: anything published through 1925 is public domain in the US, and archive.org has hundreds of
thousands (search its `78rpm` and National Jukebox collections). Three are ready in `Banks/records`. What worked: find the record's true speed first (its key tells
you), and let one turn or one bar of it set the song's tempo, so nothing is stretched; clean it before cutting; cut on note starts, never on a grid; let it sound like a record only
where it is meant to be one, and widen it above 700 Hz where it is part of the band. A speaking record says better things than you'd write: transcribe all of it first.
A sound that illustrates the word just sung is a gag. The same sound three houses away is a place.

New recordings: check the licence on the source's own page, download into the
song's `found/`, and add good ones to `~/Music/Banks` with a line in its README.
Treat downloads as untrusted: read them as audio only, never run anything that
came with them.

## 3. Speed

The machine is shared and usually busy.

- Render players side by side: `./do render lead "piano bass" drums`. Four or
  five groups at once is plenty.
- Work on one passage while deciding a sound; render the whole song after.
- `split` takes one to two minutes for 40 seconds of audio. Run it in the
  background while you write.
- A mix that crawls on a busy machine is usually asking for memory, not doing
  sums. Add stems up into one file first (`presum()` in Never Came Down's `mix.py`).
- Anything over a minute should be split up or run in the background.

## 4. What breaks

| Symptom | Cause |
| --- | --- |
| "was rendered for another version of the form" | Form or tempo changed: `./do render` with no names |
| "NO VOWEL for…" | Add the word to `SAY` in `song/score.py` |
| page says "the page says X, the score sings Y" | `TEXT` in `page.py` and the lines in `score.py` differ, or a word needs a hyphen between syllables |
| Kick, bass or guitar "late" with a wide spread in `tune` | It found other notes near that beat, common in 3 and in busy parts. Look at the spread and the count before moving anything |
| "singer 100% on top" in a quiet song | Expected when she is nearly alone. In a full section it means a singer in front of a backing track |
| A listening check fails to load | It must run without the song's `PYTHONPATH`; use `./do`, not python directly |
| Librosa or PIL missing | They exist only in `Soundings/.venv-ears` |
| Page controls dead after republishing | An open tab reloaded itself. Refresh, or add `?raw=1` |
| A mix takes minutes or is cut off | The machine is short of memory, not only busy. Give stems that move together one name (`first` in Static's recut turns 15 into 5), and only work on the seconds an effect needs |
| Page still shows an old version | `./do page` again; it embeds the audio |

**When something is missing.** The kit borrows a sound engine and Python from
`/home/t3code/Music/Soundings` (`.venv`, `.venv-ears`, `native/`, `soundings/`,
`tools/band`, `tools/tide`, `tools/sketch`, `tools/ice`). If a helper has moved,
mend `studio/sound.py` or `studio/acoustic.py` in the kit. The engine is rebuilt
with `cargo build --release --manifest-path native/Cargo.toml` there.

## 5. Working next to other threads

Other agents make songs on this machine at the same time.

- Never edit `Soundings` or another song's folder. Read, copy, credit.
- One song, one folder, one page name. `new-song` refuses a name already used.
- Never overwrite a version he has heard: `./do keep` first.
- Songs live outside the Sapien repo and are never committed to it.

## 6. Where the earlier songs are

Good places to read working code, not to copy music from.

| Song | Code | Worth reading for |
| --- | --- | --- |
| Honey in the Wires | `~/Music/Leave-It-On/house` | `world.py`: the opening he loves. `band.py`: strumming, slides, a tuned bell. `voice.py` |
| Leave It On (5) | `~/Music/Leave-It-On/street` | a kick that builds and stays |
| Dog Star | `~/Music/Dog-Star/star` | electric band, a whistle bent into the tune, a band behind a door (`mix.py`), a scene drawn from the song (`page.html`) |
| Everybody Waves at Trains (not judged yet) | `~/Music/Everybody-Waves-at-Trains` | a song made only of recordings. `stock/`: a tape keyboard, a sieve that tunes struck metal, noise let through only on a chord, a mouth put on a steam whistle, a band driven past the listener. `stock/manner.py`: a different way in and out for every sung line |
| Stay Till the Static | `~/Music/Soundings/tools/sketch/full_*.py`, `afterglow.py` | his favourite: 6/8, coupled guitars, recorded cello, hummed lead |

`~/Music/Soundings/HANDOFF.md` is the long history.
