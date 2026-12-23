# The studio

Everything is one program, Soundings (`/home/t3code/soundings`, private repo
`joshdchang/soundings`). It runs on this machine, offline, at 48 kHz. Every song
is a folder in its `songs/` that can be rendered again from its own code.

## Contents

1. The program · 2. Instruments and licences · 3. Speed · 4. What breaks ·
5. Working next to other threads · 6. Songs worth reading

## 1. The program

```bash
cd /home/t3code/soundings && . .venv/bin/activate     # or call .venv/bin/soundings
soundings new "Title"          # songs/title, from starter/
cd songs/title && soundings round
soundings help                 # every command, one line each
```

A song holds only what is true of that song. Players, singers, the desk and the
checks are shared, so an improvement reaches every song. **That cuts both ways:**
changing a shared default changes songs he has already approved. Put a new way of
playing behind a setting, and let `soundings same ../before SONG` (a second checkout,
`git worktree add --detach ../before main`) say what moved.

| You write (`songs/<title>/song/`) | What |
| --- | --- |
| `song.txt` | **the song**: tempo, form, chords, her words and tune, and what every player does, in the same columns |
| `hooks.txt` | the hook contest, written the same way |
| `score.py` | opens the page; chord notes, vowels for unknown words, stops. The only clock |
| `band.py` | who the players are: which instrument, how it is held. What they play comes from the page |
| `voice.py` | who sings where |
| `world.py` | the place: found sounds |
| `mix.py` | levels per section, tone, who gives way, rooms |
| `page.py`, `scene.js` | what the page says and draws |
| `listen.txt` | phrases the listening model may choose from |

| The program (`soundings/`) | What |
| --- | --- |
| `score.py` | `at(bar, beat)`, `S(section, bar)`, `section(bar)`, `chord(bar)`, `long(bar, beat, beats)`, `above(midi, t)`, `meter(bar)` |
| `sound.py`, `measure.py` | `put`, `add`, `band`, `room`, `fx`, `bell`, `shelf`, `comp`, `trim`; and `level`, `held`, `strongest` |
| `instruments/` | everything that can be played, in one shape: `instruments.play("cello", [(when, midi, long, 0-1)], seconds)`, or `ensemble.on(s, "cello", page.notes("cello", 48))` on the song's clock. `soundings instruments` lists them with their settings and the ways a note can be played, and makes one to listen to. Its README says how to add one in a dozen lines |
| `ensemble.py` | **start here.** The band most songs share: `pick` `strum` `ring` `chime` `mutes` `glide` `bass` `bowed` `vibes` `piano` `strings` `drums` `whistle`. You write a function that says what each plays in a bar. `KIT` and `DESK` are levels, tones and rooms that already suit them |
| `world/` | places and passing things: `field` (`found`), `foley`, `railway`, `whales`, `ice`, `road`, `milking`, `van`, `distance` (how far away something is), `passing` (a whole song going by), `clicks` |
| `sheet.py` | the page: `SHEET.bass("bass")`, `.pick`, `.strum`, `.ring`, `.notes("cello", 46)`, `.chords`, `.drums()`, `.sings("crowd")`, `.when("word")`, `.lifts()` |
| `moves.py` | what happens once: `throw` `back` `suck` `under` `far` `ride` `open_up` `ring_out`, called from `treat` in `mix.py` |
| `voice/take.py`, `loops.py`, `page/hum.html` | **his humming.** A loop is a small page in `loops/NAME.txt` with its players in `NAME.py`; `soundings loops NAME` plays it round and round and puts it on the page. What he hums lands in `private/takes`. `take.hear` measures pitch, strength and how open the mouth is; held notes are moved into the key with their bends left alone. `librosa.pyin` crashes on this machine: use `take.hear`. A loop needs room for a tune: bowed strings playing a pulse were heard as film music, and an instrument with a melody of its own stops people humming |
| `voice/` | `close` is the singer he likes best, alone or in front of a band: `lead`, `many` (a crowd or a harmony), `joiners` (others who come in as she lets go). `vary` changes how each note starts, `reach` is how far she scoops up to one; keep `reach` near .03 in a low, talked line. `choir` is the older, brighter singer; `whistle`, `talk`, `wordless` and `carrier` are other kinds of voice |
| `voice/lead.py` | **who has the lead, in one word.** `sung_by(WHO, s, TUNE, HOW, vary=, reach=, touch=, gestures=)` in the song's `voice.py`. `"hum"`: only vowels, the one to sing over. `"said"`: the words near a whisper, on the tune; the name of a speaker (`"am_michael"`) says them too. `"tenor"` `boy` `deep` `uncle` `rough` `him`, or `"treble"` `girl` `alto` `high` `aunt` `gran`: the words sung by a man or a woman who doesn't exist. Everything else about the line stays the same whoever it is, so trying another is one word. Keep `hummed()` (`return lead("hum")`) beside it: `soundings mix hum` puts it where the lead stands |
| `voice/worded.py` | the words sung, underneath `sung_by`. The hum's own line, a verse and its chorus in one go. `gestures=Person`, the class and not `Person()`, keeps a change in one section from making him sing the others again. `down=` is semitones under the page (left out, a man 12, a woman 0), `seeds={"v2": 2}` another take of the go v2 is in, `begins=("unpack",)` starts a new go there, `sounds={"unpack": "AH1 N P AE1 K"}` says a word your way. `worded.others(s, page.sings("two"), "treble", pan=.2)` is somebody beside them. Takes are kept; the first time is a queue and some fifteen minutes a song, so run it in the background. Needs `soundings banks get people`. Don't lay the hum's breath or grit over it |
| `voice/told.py` | **several instruments heard as one singer**: a fingertip begins the word, a steel or a saxophone holds it, a cello is under it, one hand on all of them. `told(s, TUNE, how={"v1": "low", "c1": "open"})`, or `sung_by("told", ..)`. Ways: `low` `open` `keys` `blown` `blown_open`. Whatever is changed in it is put beside the first one with `soundings alive`: steady, warm and even is what he likes |
| `voice/said.py` | the words said, underneath `sung_by`. A line is said whole by a small speech model and bent on to the tune; how each word is said comes from the dictionary, and `says={"every": "ˈɛvɹi"}` puts one right. `said.lines(s, page.sings("other"), "af_nicole")` is somebody answering, `said.told(row, who)` one line to do something of your own with: a crowd in the street, a word that only the vowels are left of |
| `mixer/` | the mix. `Desk`: tables of levels; `treat=` is a function for anything only this song does (a band behind a door, heard through water), and `d.fader(seconds, values)` in it is a hand on a fader, in the song's own seconds. `Hand`: every level drawn as a line, for a song that never sits still |
| `voice/people.py` | **a room of made-up people on syllables**: a choir, a quartet, a crowd, somebody answering. `people.sing(s.N, dict(bass=[(second, midi, seconds, "dum", 1.0)], tenor=[..]), people.CORNER, room="corner")`; `people.SQUARE` is twelve on four benches; `people.crowd(12)` sings what is under `all=`; `people.breath(s.N, [second], people.SQUARE)` is the air before; `people.crew(rows)` seats your own. The second is where the vowel lands. Syllables: fa sol la mi, ah oh ooh, dum doh bom, sha wah ba, hm. No queue: seconds to render. `soundings banks get people` first; credit line in `banks/README.md`. Real words: `soundings/person` |

**Time.** The starter is in 4 at 100. Everything else is an argument of `Score`:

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
| `clear=dict(bass=6, wide=5)` | dB each group gets out of the way of every kick, snare and clap, back within a tenth of a second |
| `lifts=SHEET.lifts()` | the `strum~ 0|-3` rows on the page: dB for one player in one bar |
| `wide_from=125` | from how low the sides are allowed. 220 keeps the body of the song in mono |
| `throw=-13` | echo of her line endings, in dB. `None` turns it off, which suits a dry, close voice |
| `duck=dict(bass=3, guitars=1.5)` | dB each group dips under the kick |
| `pan=dict(piano=-.1)` | −1 left to 1 right; `[(bar, where), ...]` for one that walks |
| `hall=dict(lead=.2)`, `near=...` | how much of each stem goes into those two rooms |
| `sends=dict(church=dict(lead=.3))` | any other room by name (`kitchen` `barn` `church` `stairwell`), or your own: `rooms=dict(tin=Room(seconds=.2, size=.3))` |
| `rides=dict(strum=[(16, 0), (24, 3)])` | dB for a stem or a whole group, in straight lines between bars |
| `faint=("low",)` | groups that stay 40 dB down where the plan leaves them out. Without it, who is left out is gone a third of a second later |
| `loud="lift"` | the section used to even the players out, and shown in the colour line |
| `stops=[(bar, beat, beats)]` | real silence: nothing rings through |
| `sides=1.0` | how much guitars give way at the edges, where she isn't standing. `.25` leaves them wide and loud while the middle clears for her |
| `wide=dict(strum=6)` | dB more of whatever a stem has at the edges. The cheapest way to make a chorus bigger without burying anybody |
| `yields=dict(ring=7)` | dB a stem gives up between 500 Hz and 4 kHz while somebody sings |
| `asis=("drums", "world")` | groups that keep the balance they were played at |

A group **missing from `PLAN`** keeps its recorded level plus its dB in `BUS`.
That is how found sounds usually work: set them with `found(..., rms=)` or
`peak=`, where rms .1 is about as loud as the singer.

**How wide.** `soundings journey A.mp3 B.mp3` prints width beside songs he likes.
The body of a chorus he likes sits around −9 there; −13 sounded small.

`soundings round` plays whoever changed, mixes and runs every check. If you delete a player, delete its stem in `build/parts` and its
notes in `build/notes` too, or the checks keep reading it.

## 2. Instruments and licences

All of these are recordings and free to use in a released song. Record what you
used in `NOTES.md`.

| Sound | Call | Licence |
| --- | --- | --- |
| Pianos (soft, upright), vibraphone, marimba, glockenspiel, string section, pad | `instruments.play("piano_soft", notes, seconds)` | CC0 |
| **Harmonium** (36–79), **accordion** (45–81): held chords that breathe. Use one where you would have reached for `pad` | `instruments.play("harmonium", notes, seconds, bellows=[(0, .2), (8, 1)])`; without `bellows` the player leans into each chord and eases off. Give the inner voices something to do. The accordion's long notes hold now: two reeds a note, and a bellows that moves as real ones do | CC0 |
| **How a note is held** (`soundings/instruments/hold.py`): the movement of real held notes, partial by partial, for any new instrument whose recordings are short, looped or bent. Never on top of a long recording of a real player, which has its own | `life(kind, midi, n, rng)`, `contour("blown", long, rng)`, `go_on(y, need, rng, hz)`, `colour(y, hz, parts)` | measured from CC0 |
| **A felt piano**, close enough to hear hammers and pedal (24–100). `piano_soft` is the same piano from its edge, cleaned: not a felt piano | `instruments.play("piano_felt", ..., pedal=[(down, up)], close=1)`; without `pedal` the foot follows the left hand | CC0 |
| **A harmonica** (48–96): it picks the harp that fits the tune, leaks into the next hole, bends the low drawn notes, and has a hand round the back. Low and in the holes a singer leaves; over 80 it is shrill | `instruments.play("harmonica", ...)`; `key=, fat=.5, hands=1, drive=.5` | CC0 |
| **Two people clapping hands**: own, right to right, left to left, both, backs, thighs, a miss; real hands, one person each side, tuned a little to the song | `instruments/hands.py`: a `hands` row of letters on the page, `hands.play(events, seconds, tune=dict(R=74, L=69, B=72))` | CC0 |
| **A bass that is the whole band, and a kick like a door**: slides without being struck again, bottom in one place, its grain wide | `instruments/trapdoor.py`: `low(seconds, notes)` gives (floor, grain), `door(seconds, events)` | ours |
| **Horns**: trumpet, horn, trombone (34–86). Chords are shared out, a single line is doubled. Notes that touch are slurred. A long chord swells and leaves as players do | `instruments.play("horns", ...)`; `fall=.3`; `apart=1.6` for a section that breathes as three people (0 if you don't say) | CC0 |
| **A milking barn**: a row of pulsators that are a sequencer (each stall its own note and its own place in the bar, switched on and off one at a time), the pump they hang on (climbs, hums, falls) | `world/milking.py`: `stalls(s, notes, on, off, woods, knocks)`, `pump(s, hum, start, cut)`; recordings in `songs/glitter-in-the-milk/found` | ours, over CC0 |
| **A marching band**: a drumline that is one player with sixteen hands (rudiments written as letters), tenors, five tuned bass drums that share a phrase out, clash cymbals, brass in unison, boots, sixty people breathing or holding their breath | `instruments/marching.py`: `snares(s, page)`, `tenors`, `basses(s, page, tune=)`, `cymbals`, `brass(s, notes, kinds, up=)`, `feet`, `breathing`; `python banks/tools/marching.py` fetches the recordings | ours, over CC0 |
| **How far away something is**: over a hill, down a lane, at the gate, on the stairs, in the room. The air, the width, the echo and the tail, going from one place to the next | `world/distance.py`: `walk(sound, [(second, "hill"), (second, "lane")], side=[(second, .5)])`, from `treat` in `mix.py`. The fader is still yours | ours |
| **A concrete road**: joints that go da-DUM at the speed of the car (which can be the song's `pace=`), the tyres between them, the same road ringing on any chord, an engine cooling | `road.joints`, `road.thumps(s, places)`, `road.rolling(s, fast, t0, t1, sings=(53, 60))`, `road.cooling(n, times)`; worked example `songs/the-shape-of-a-deer/song/world.py` | CC0 recordings in that song's `found/` |
| **A ring of church bells**, any notes, from one real strike: taken apart partial by partial, tuned as an English founder would, bigger for each lower bell; heard from among them, through two floors, or from the street. Modelled from nothing they were "a keyboard" and "a motor" | `instruments/bells.py`: `ring([(second, midi, hard)], n, STRIKES)`, `above`, `through_the_floor`, `street`; `songs/one-house-to-the-left/song/method.py` writes Plain Bob and plain hunt | ours, over a CC0 church clock (FSD50K 219048, 219050, 219051) |
| **A stairwell**, and a bass man in it with his mouth nearly shut, cut out of notes really held, never the same stretch twice. A hard d and a bright vowel are heard as a novelty song | `stairwell.stairs(y, wet)`, `stairwell.doom(s, breaths, held)`; `stairwell.part` has the singing engine say syllables; `nonsense.part` makes them from nothing in seconds, for drafts only (heard as a cartoon) | made-up people; VCTK credit as in `banks/README.md` |
| **A whisper whose words are understood**, with no voice in it | `voice/whisper.py`: `say("nˈɑk twˈIs", .85)`; `python -m soundings.voice.whisper` fetches the model | ours, over Kokoro (Apache 2.0) |
| **A pedal steel** that people name as one (metal picks, a bar, pedals that pull one string while the others stay, a foot, a spring). Tune on the top string far harder than the chord under it; one string alone on the way up to a note | `instruments/guitar/pedalsteel.py`: `play(n, strings, seed)`, rows as in `ensemble.steel` | ours |
| **A Hammond organ and its turning speaker** (36 to 96): 91 wheels on their real gears, contacts that close one after another, a valve, a horn and a drum that take their time getting up to speed | `instruments.play("organ", notes, seconds, stops="808800008", drive=.5, turn=[(0, "slow"), (12.5, "fast")], swell=[(0, .35), (12, 1)])`; `stops` may be a list of (second, drawbars); `sung_by("organ", ..)` | ours |
| **A Wurlitzer** (33 to 96): reeds that bark when they are leaned on, two small loudspeakers, a tremolo | `instruments.play("wurlitzer", notes, seconds, tremble=.3, drive=.25)`; `sung_by("wurlitzer", ..)` | ours; reeds measured from Greg Sullivan's EP200 (CC BY 3.0, credit in `banks/README.md`) |
| **A synthesiser that sings the tune**: warm and plain, one line and its octave under it, a hand on the filter that follows the words | `sung_by(dict(lift="synth"), s, TUNE, HOW)`, settings in `instruments/breathing.py` | ours |
| **A piano that sings the tune** (a felt one near you for a verse, the same hand on an upright with its lid open for a chorus) | `sung_by(dict(verse="piano_felt", lift="piano_open"), s, TUNE, HOW)`; chords and accompaniment `instruments.play("piano_open", notes, seconds)`, 33 to 96, `bright=`, `near=` | CC0 (`soundings banks get piano_open guests`) |
| **A tape keyboard**: flutes (55–91), strings (43–88). Eight seconds a key, then nothing. Played twice, one to each side, as such keys stand on Feels Like and Watch | `instruments.play("tape_flutes", ...)`, `instruments.play("tape_strings", ..., wide=.85, pedal=[(0, .5)])` | CC0, tape ours |
| **A synthesiser** (`soundings/instruments/synth.py`, which lists every setting). Wide and bright, big trance: `glitter` chords, `beam` lead, `pluck`, `offbeat` bass. Cold, 1981: `sequence` bass, `glass` lead, `singing`, a lead with more grain for the tune itself, `machine`, a plain string machine. `warm` poly, `growl` bass, and `sub`, long and sliding | `instruments.play("synth", notes, seconds, patch="glitter", knob=[(0, .2), (30, 1)])`; any setting turned for once, `res=.6, glide=.2`. A patch that plays one note at a time slides between notes that touch. By the clock, from `soundings.instruments.synth`: `steps(s, "x.xx.x..")` for `gate=` and for `arp(chords, steps, "0213", 2)`, `offbeats`, `echo`, `breathe(sound, kicks)` | ours |
| **A break of our own**: two bars played by the live kit at 138, dirtied, sped up and cut on the page (`brk 0---4-0-4---a-c-`: a character is a place in what was played) | `breakbeat.chop(s, page, "brk", breakbeat.source(PATTERN))`; `heard()` says where the big strokes ended up, for a clean kick and snare under them | ours, from the live kit |
| **A side of a hollow square**: many made-up people singing syllables full out, straight, each a little early or late | `square.side(s, page.sings("tenor", 56), square.seats("tenor", 9, pan=.1))`; every line is kept, so only changed lines are sung again | made-up people (VCTK, CC BY 4.0) |
| **An ice-cream van going by**: a steel comb, its amplifier and the horn on the roof, driven down a street you stand in: distance, delay, Doppler, walls | `musicbox.comb`, `van.horn`, `van.track(points)`, `van.drive(x, t, place, n)`; `van.emitted` says when to play a note so it is heard on the beat. Anything can be driven: an engine, a radio | ours; one tine CC0 |
| **A guitar strummed with the tremolo arm in the hand**: chords lean and sag, through a backwards room. Two are a wall | `arm.lean(s, strokes, seed, deep)`, `arm.guitar(s, play, lean, seed, side)`, `arm.swell` for a chord sucked in backwards before a beat | CC0 strings, the rest ours |
| **A sub that slides, and feet above or below the floorboards** | `floor.sub(s, page.notes("sub", 32))`, `floor.feet`, `floor.below` | ours; feet CC0 |
| **People**: eight pairs of feet on a wooden floor, ten pairs of hands | `X(0, "stomps", .8)`, `X(1, "claps_all", .7)` in `ensemble.drums`, and `drums=KIT | PEOPLE` in the mix. Keep them under the tune | CC0 |
| **One drummer at one kit in one room**: timing and accents of a real performance, ghost strokes, fills that rush and lean, no two strokes alike. The kit for every new song | `ensemble.drums(s, page.drums(), kit="live", loose=.6, ghosts=.5, own=.5, push=0)`: `own` is how many liberties he takes (0, nothing that isn't on the page, if you don't say), `push` ms ahead of the band. Parts that last a whole song, `motorik`, `headlong`, `chopped`: `grooves.groove("motorik", s, first, last)` with `**grooves.HANDS["motorik"]`, and `both(page.drums(), groove(...))`, from `soundings.instruments.grooves`. Parts made to move people: `shaped("racing", s, [("verse", 0, 8), ("lift", 8, 12), ("chorus", 12, 28)], hook="x..x..x.x.x.x...")`, fast, a foot and a backbeat that never stop and everything else added above them; `shaped("gathering", s, [("verse", 0, 16), ("release", 16, 20), ("drop", 20, 21), ("release", 21, 28)])`, a slow build on one figure; both with `loose=.4, ghosts=0`. Stop the bass and guitars at `holes(name, sections)` too. **In a full band give the snare `weight=8`** (its body, without which it is heard as "short, papery") **and `flams=.4`** (both sticks on some backbeats), and turn the kit up a dB. `cloth` (.6) damps the snare, 0 lets its note ring; `beater` is dB of knock on the kick. `KIT` is its balance too. Older songs keep `kit="big"`, which is what you get without it | CC0 recordings; its hands are the Groove MIDI Dataset, CC BY 4.0: credit in `banks/README.md` |
| **Two hands and a foot in place of a kit**: a box somebody sits on (a cajón), or a big frame drum | `drums = skins.carry(s, page.drums(), drum="box", tune=[(second, seconds long), ..])` from `soundings.instruments.skins`: the page a kit would play, the same stems, the same places in the mix. `busy` how many small strokes, `foot` the stomp, `jingle` a tambourine on the foot. Its low note is `note=` in Hz | ours, over CC0 recordings of hands |
| **A bass guitar somebody is holding**: slides, muted strokes, one unbroken line, close behind the kick. The bass for every new song | `ensemble.bass(..., player="fingers", kick=ensemble.feet(s, page.drums()))`, or `"pick"`, `"palm"`; `slides=.12, ghosts=.3`. Give `feet` the same `seed`, `loose` and `ghosts` as `drums` | ours, from CC0 recordings |
| Electric bass (26–72), upright bass (24–55) | `instruments.play("bass_electric", ...)` | CC0 |
| Electric piano | `instruments.play("rhodes", ...)` | CC BY 4.0: credit "jRhodes3d by Jeffrey Learman" |
| Studio kit: soft and tight kicks, snares, rim, hats, shaker, tambourine, claps, snaps, brushes, mallets | `ensemble.drums`, or `drums.play(events, seconds)` | CC0 |
| Big roomy rock kit | `drums.play(events, seconds)` | CC0 |
| **An electric guitar somebody is playing** (a string model on a plank, `instruments/guitar/solid.py`). Tapped and picked clean, in F A C G C E or any tuning | `clean.tapped(s.N, notes, seed, pickup="middle")`; a second guitar gets another pickup | ours |
| the same, pushing a song along in eighths, and singing over it with bends | `driven.eighths(s, play, seed, pan)`, twice, a side each, `driven.lead(s, line, seed)` | ours |
| the same as a person plays it: down and up strokes with gaps, each leaning on other strings, through a loud amplifier and a clean one: the wall | `arm.strummed(s, play, bar, tuning, seed)`, then `arm.stack(di, seed, side)`; `arm.dips` for the arm, `arm.howl` for a held phrase end that feeds back | ours |
| **Breath on a voice** that follows its notes, over 3 kHz only: any lower and it was heard as a growl | `voice.airy.breath(y, seed, lift, soft, low=3000)` | ours |
| The older electric guitar, and a picked bass, with amplifiers | `electric.strings` then `electric.amp` (also inside `ensemble.ring`, `mutes`, `chime`); for songs already made with it | CC0 |
| **The acoustic, picked** (six strings, fingers, a measured body, two microphones, a small room) | `ensemble.pick(..., body="measured", hears=her_lines)`; `sway=.13` when nobody else is playing | ours, body measured by R. Mores: credit in `banks/README.md` |
| **Something small and bright that lifts a chorus**: a hammered dulcimer first, then an autoharp or a celesta. Never alone, never in an opening | `shimmer.joins("dulcimer", s, range(first_bar, last_bar + 1))` from `soundings.instruments.shimmer`, in the mix on a bus of its own under the guitars; or `instruments.play("autoharp" / "dulcimer" / "celesta" / "kalimba", ...)` | ours; autoharp and kalimba from CC0 strings and tongues |
| **The acoustic, strummed** (a string model with a hand that phrases) | `ensemble.strum(..., body="wood")`. Without `body` you get the older guitars, for songs already made with them | ours |
| **A steel guitar that sings** (a bar sliding, a volume pedal, a long room) | `ensemble.steel(s, lane, lane)` | CC0 |
| Clean electric gliding between long notes | `acoustic.glide` | CC0 |
| **A frozen lake**: a drum machine whose every hit is a crack in a sheet of ice, heard from so many metres away (the high notes arrive first, so far means a fall), a crack that runs the whole width of the lake, and any other sound sent through the ice | `ice.drums(s, events, real=..)`, `ice.run(..)`, `ice.through(x, metres)` in `world/ice.py`. One clean break is a laser: give it dozens (`many`) | ours |
| Places, animals, objects | `found("1020", start, seconds)`; what is already in `banks/field` | bigsoundbank.com, CC0 by its licence page |

**Drum events and the stems they come back as.** Name the stem in `mix.py`, not
the event.

| Kit | Event → stem |
| --- | --- |
| the small one (`X` in `ensemble.drums`) | `kick` `kick_soft` → kick · `snare` `snare_low` → snare · `rim` · `clap` `clap_group` `clap_dry` `snap` → clap · `hat` `hat_half` `hat_open` `hat_pedal` → hat · `shaker` `shaker_up` → shaker · `tambourine` · `tom` · `mallet` `mallet_muted` → mallet · `brush` |
| the big one (`H`) | `kick` · `snare` `crack` `edge` → snare and wires · `hat` `hat_loose` `hat_half` `hat_open` `foot` → hat · `crash` `crash2` `ride` `bell` `wash` → cymbals · `tom1` `tom2` `floor` → toms · every hit also → over |

The brushes are **taps only**, with no stirring, so a brushed ballad sounds
bare. "Swirly Drums" by Karoryfer (`github.com/sfzinstruments/karoryfer.swirly-drums`,
CC0, about 840 MB) records the swirls; fetch just the files you need and add
them to `Banks`.

`sub_synth` in `keys` is synthesised. More banks sit in `banks/`:
`bows` (cello and strings, CC0), `front` (nylon, CC0), `edge` (driven guitar,
CC0), `keys` (grand piano, **CC BY 3.0, needs credit**), `rising` (one CC BY 3.0
bend). See `banks/README.md` and copy the loading code from the songs in
section 6. Ledger note for new instruments: call `ledger.note(who, t, midi, long)`
so `soundings rub` can see them.

**Never in a song:** `guitarset`, `nsynth`, `vocadito`, `gtsinger`, `csd`. They
are for private study, and some forbid commercial use. The same goes for any
reference track and anything split out of one.

**Finding a sound: start with `gather`.** `soundings gather key=ia:Item:regex key=fsd:ID` fetches CC0 recordings from the USC film-sound
libraries on archive.org and from FSD50K (Freesound's CC0 clips, republished as a dataset on Hugging Face), and writes title, maker, page and
licence into `found/SOURCES.json`. VCSL and VSCO 2 CE (GitHub, CC0) have played instruments. `soundings found look FILE` then gives the start of each
loud moment to the millisecond, and `soundings cast NAME ...` its notes, how sure each is, and how clean it is.

**Two sites ask automated tools to stay out** (read in their robots.txt on
22 Dec 2026): freesound.org and bigsoundbank.com. The program can't fetch from
either any more. FSD50K holds thousands of Freesound's CC0 clips, and what is
already in `banks/field` stays usable by licence. If only one of those sites has
the sound, ask Josh to download it.

**Making a whole song out of found sounds** (Not Yet: no drum kit, no synthesiser). `instruments/sampler.py`: `take` cuts and evens one moment, `Keys` plays
it across a keyboard and holds long notes from its own steady part, `hits` rotates one-shots, `strokes` finds a real performance's ticks,
`ring` hears any noise through strings tuned to the chord (a playground that hums the harmony), `drive_by` passes it with real Doppler.
`voice/talk.py` puts vowels on a recorded reed, so the voice is a sample too. Look for a recording that already has a tempo and write the song at it.

**Choose by looking.** `soundings sheet out.png A B:3:5` draws recordings side by
side, and `soundings pitches A:.35:.7` gives the notes inside. A swing that rang D
and A gave one song its key, and its there-and-back gave it its tempo.

**A sound that is funny on its own makes the song funny.** Gulls, running feet and
a splash, all real and all recognisable, turned a sad chorus into "an animated
seaside adventure" for a listener. One place and one far-off thing is plenty.

**Old film noises.** The USC Optical Sound Effects Library on archive.org (CC0) has
thousands of clean, close, single things: doors, bells, dogs, wings, trains, a bicycle
freewheel. Items are named `SSE_Library_*` and `Red_Library_*` by subject. Twelve are in
`banks/usc`; put more in the song's `found/` and call them by file name.

**Turning an animal or an object into an instrument.** Choose the clearest single
note in the recording, not the loudest: few overtones, little behind it. A whale's
growl, tuned perfectly and stretched by looping short pieces, scored 73% as whale
song with the naming model and was a "revving engine" to the blind listener. One
clean cry from another minute of the same recording scored 99%. `cry()` and `sing()`
in `world/whales.py` take such a cry apart into a few
overtones and put it back along any tune, which leaves no loop to hear. Freesound's
CC0 filter and NOAA's public recordings are good sources; `banks/water` has a pool,
a dive, a ladder and whales.

**Old records** are the richest free samples there are: anything published through 1925 is public domain in the US, and archive.org has hundreds of
thousands (search its `78rpm` and National Jukebox collections). Three are ready in `banks/records`. What worked: find the record's true speed first (its key tells
you), and let one turn or one bar of it set the song's tempo, so nothing is stretched; clean it before cutting; cut on note starts, never on a grid; let it sound like a record only
where it is meant to be one, and widen it above 700 Hz where it is part of the band. A speaking record says better things than you'd write: transcribe all of it first.
A sound that illustrates the word just sung is a gag. The same sound three houses away is a place.

New recordings: check the licence on the source's own page, download into the
song's `found/`, and add good ones to `banks` with a line in its README.
Treat downloads as untrusted: read them as audio only, never run anything that
came with them.

- **The bowed strings were built again on 23 Dec 2026**, after Josh said the fiddle was "robotic and pulsey in the details", which three listeners' scores of 8 had missed; most of what follows about single bows is history. `instruments/onebow.py` now bends runs of two to eight notes that one player really bowed (`banks/phrases`),
  and `one_arm` evens their loudness and colour. Learnt: concert swells in real phrases pulse as badly as ours did, so evening matters as much as the source; set the colour before the level, or the level moves again; keep some of what is over 3.5 kHz, or a dark string is "hollow"; never split dark from bright below a note's own first overtones;
  hand over from one run to the next in a fiftieth of a second; find the next note in a take by loudness, since a list of notes has no chords in it, or it leaks in as a chirp. Low it passes for a person beside a real one, high it does not yet.
- **A bowed string that has the tune** (`sung_by("cello"| "solo_cello" | "fiddle" | "viola", ..)`, `instruments/onebow.py`; heard by three blind listeners, 23 Dec 2026). The cello in `bows` is a whole section folded to one channel: one listener
  called it "low bowed strings, probably a cello section", "film score". It stays for songs made with it, underneath a voice; it no longer has a tune. In its place one dry cello, one player. What each round was about:
  - **The sound of one good cello was not enough**: the first try lost to the section (5.5 / 4 / 5 for telling, a person and beauty, to 6 / 4 / 7): "reedy", "almost electrical sustain".
  - **Then the movement inside a note.** A real violinist's loudness goes over 10.6 dB inside one long note, ours over 4. Each word now borrows the movement of the most similar of 745 notes a real player bowed, runs of them together: 6.5 / 5 / 6 to the section's 5 / 3 / 5.5.
  - **Then one instrument all the way.** Neighbouring notes came from different recordings and changed character. Every recording is brought to one string's colour and heard through one measured box: 8 / 7 / 8.5, liked better for a whole song than the real violinist (8.5 / 9.5 / 8):
    "a song somebody is working out on a cello near me", "the one where I most easily imagine a man singing the line afterward". Long notes that would not end were its last fault; they give way now, not yet judged.
  - **Then listening to itself.** Words meant alike came out up to 23 dB apart (viola), because each recording carried the room's rumble under the note, louder than the note once the box was taken away. Now everything under the note is cut,
    and each word's weight and edge are measured after the box and corrected most of the way: 6.6 dB between words became 1.5. Recordings differ by 25 dB in how much scratch they begin with, the soft ones worst; the clean ones are chosen.
  - **A gentler box than the measured one.** Its hills and holes held to 4.5 dB, or one overtone jumps out on one note and vanishes on the next: that was the honk and the "saxophone".
  - **Don't smooth the long notes.** With the borrowed unevenness calmed they were "somebody holding a key down", 7 / 6 / 8 to 8 / 7 / 8.5. Only the loudness is smoothed there, where a real player's stumble sounds like the note breaking.
  - **The performance counts for as much as the last changes did**: the same cello with other `seed`s got from 7.5 / 6 / 8 to 8.5 / 7.5 / 8.5. More movement inside the notes was tried as the reason and was not it. For a song, render three or four seeds and have a listener choose.
  - `sings` puts every tune through a 2:1 compressor; the bowed ones opt out (`press=1`), since it held up the ends of words that were meant to fall.
  - **A fiddle is good low and tiring high.** One verse alone 8.5 / 8 / 8.5; in the band an octave over a man's chorus (above about 74) 6.5 / 5.5 / 6.5, "piercing", "film score". With the chorus played where it is written and only the verse an octave up, 8.5 / 8 / 8.5, first both times: "coming down out of the sky and sitting beside you". So a fiddle comes down by itself in any section that would go over 79 (`tires`); `dict(hard=.8, up=12)` in HOW keeps it up. The viola came last in that round, 7 / 6 / 7.5, and has no tune to carry that a cello or a low fiddle does not carry better.
  - In a part, `cut` brushes a small note into a note and `drone` sounds the string beside it: a quick dance tune 8 / 7 / 7, a slow air 8 / 6 / 7.5. A drone wants to be well under the tune (`.26` of its weight); at `.45` it was "disproportionately loud".
  - Real players join two notes in about 30 ms with 3 dB less between them; a folk fiddler's slow air had no vibrato to speak of (4 cents).

### Guitars

He sent Elias Hix's "Something You Keep Around" for its guitars ("soo good"). What is there, measured, and what some forty blind listens said of ours:

- **2:35 to 3:05 is a steel guitar over two picked acoustics.** The bar is nearly always moving: a tone to a fourth takes .4 to .9 s, one leap of ten semitones .6 s. It is picked again every
  1 to 1.6 s, often just as it starts to move. Sometimes one string stays while the other goes. The lowest tone carries it, nothing is left over 4 kHz, and a long room keeps the last note under the next.
- **The acoustic never stops and never jumps.** At 73 beats a minute there are 2.5 plucks a second, a new one lifts the top by only 2 to 5 dB because the rest is still ringing, and the tone is level from
  250 Hz to 1 kHz. Ours had 13 dB less from 500 Hz: that hole was the "less resonant".
- **One guitar beats good recordings of its strings.** All 375 notes from 24-bit originals matched the record's numbers better than anything and lost four times out of four to the string model:
  "different recorded sound triggered", "an electric, amplified twang", "no wood". Don't rebuild it.
- **Then it is the hand.** Every listener's last word was phrasing. `hears=[(seconds, long, how hard)]` makes a guitar ease off under whoever sings and step up in the holes: always give it her lines.
  `sway` lets a guitar that is alone run ahead and hold back (.13 for one by itself, .03 with others); `pace=dict(verse=[1, 1, .97, .9])` lets a whole band linger where a phrase ends. Write no two bars of a picking pattern alike, and thin it at the end of a phrase.
- **Nobody aims at a grid.** Five real players alone (CC0) were 12 to 15 % off from one gap to the next and did not make it up on the next note; so is the record. Ours was 8 % and did. Small
  errors round a beat are what "programmed" sounds like; time that drifts and is gathered in slowly is not. The hand does this now.
- **And no two notes alike.** From one note to the next a real player moved by 4.7 dB, ours by 2; some notes choke, some barely speak, some stop early. A noise before every note is the
  opposite: "a repeated effect". Keep it rare.
- **One guitar for picking, one for strumming.** Picked, always `body="measured"`: 7 of 10 by itself, 8 carrying Before the Lights Come On under the voice, and two of it behind another guitar 7 where the older
  strings got 4. Strummed, `body="wood"`: 7 to 9. The measured strings lost that in every listen, about eighteen ("bright, quite metallic", "triggered"), with the pick, its drag, the hand, the ring and the tone each changed.
  Three points of it are the strings and two the older hand; under 900 Hz ours passes for real, over it not.
- **Its relatives.** `ensemble.pick(..., body="twelve")` is a 12-string, 7 alone and in a band; leave holes, every note is two. `folk.banjo` is a soft one, 6 to 7, though a listener who isn't told says nylon guitar:
  let the short string and the rolls say what it is, and don't lean on it hard. `folk.mandolin` is not ready to lead: 4 to 6. The tremolo gives it away every time, short ones too ("someone holding down a tremolo
  setting on a keyboard"). Single notes behind something, if at all.
  Real notes and real tremolos of an orchestra's player (Philharmonia) were tried in its place: 4 against 3 and liked less, the real tremolo "very mechanical". Don't build that again.
- **The electric is its hands, not its amplifier.** Blind, out of 10 for a person playing, the string model against the older one: tapped alone 8 to 3, the wall 5 to 3, the lead 9 to 2, eighths and
  lead 7 to 3; with bass and drums 5 to 3, 6 to 4 and 6 to 2. On records four guitarists alone were 2 to 7 dB from one note to the next, ours had been under 1. What moved it, in this order: notes that
  differ, a thump of the finger under each, bends that start late and miss a little, an amplifier that is hard over 3.5 kHz. What did not: a phrase shaped by hand, notes a few cents out, more brightness when hit hard.
- **Its page still has to be written by somebody.** Every listener's last word on the electric was the accompaniment: "the lead has personality, but the backing keeps hammering out a fixed pulse". A part that
  goes round without a breath, every eighth or a ring of six notes, stays at 4 or 5 with any guitar. Leave notes out, lean on different ones each bar, ease off under the lead.
- **Let the guitarist listen.** `accompany.Part(s, page.tune, dict(v1=.4, c1=.8))` writes a part from the chords, her lines and how big each section is, or with `page=` plays the strokes the song already
  has the way somebody who hears her would. `.strum()`, `.pick(LOW)`, `.eighths(NOTES)` and `.answer(notes)` go straight into the four players; `but={(bar, beat): None}` overrules it and `print(part.why(bar, 8))`
  says what it changed and why. Nothing in it is random. 180 real accompaniments (GuitarSet) and the guitars under seven singers: hardly ever thinner under her, only softer; up a decibel or two in the second
  after a line, down two or three as the next begins; a bar like the one before it only one time in six, most like the one two before; 2 and 4 the fullest strokes.
- **What that was worth, blind and alone, out of 10 for a person playing:** a picked verse 7 against 5 for the same page played straight, driving eighths in a verse 5 against 2, 4 against 2 and 4 against 3, two guitars of them in a chorus 7 against 6, a line of
  tapped notes 4 against 3. A strum that already had a good page of its own: level, three listens each way. The eighths are made from the chords alone, but a strum or a
  picked part made that way had 5 where a written page had 4 to 8: write the page and let this one play it. In the whole mix, under a stand-in voice, a listener chose it three times and couldn't tell twice. What lost: leaving out every note that meets one of her words (the two
  guitars stopped talking to each other), one bass string alone, plucked or picked ("rubbery", "hollow"), accents harder than the page ("splintery").
- **`play` takes beats** in `ensemble.mutes` and `driven.eighths`, and sixteenths in `ensemble.pick` and `strum`. The wrong one doesn't fail, it stacks bars on each other.
- **What makes a pedal steel** (three free recordings of real ones, the steel in Something You Keep Around, and ours). The guess was that the overtones should move more while a string slides; ours moved as much as theirs
  already. What differed: ours was bright to 6000 Hz (the sixth tone 9 dB under the first; theirs 17 to 24), was held level by the foot (theirs is 4 dB down in half a second), and never had a hand on a string between two
  notes (theirs: a hush of 50 to 110 ms with a touch in it). That is the "reed", the "brass", the "squeezed" sound. Put right, it was chosen over the old one in all four listens inside Glitter in the Milk, 6 against 4 for a person
  playing; a real one alone had 8 where it had 5. A bend made with a pedal is quick and keeps its colour; one made with the bar is slower, goes a little too far, and changes it.
- **Rebuilding that whole song for our own players (23 Dec 2026, practice, not kept in git) found what the guitars had never been asked:**
  - *A note was missing.* The body we play through was measured with the guitar held still, and it and its room lose up to 17 dB at 440 Hz: the open top string at the fifth fret, gone from every chord.
    `ensemble.pick(..., body="measured", even=.9)` evens the narrow holes out. Use it in a new song; without it nothing changes, so the finished ones stay as they are.
  - *A place, not hiss.* `where="place"` puts the picked guitar in a bare room with the microphones a step apart: what is heard between the notes at 2 to 6 kHz came within a decibel of the record's, from four under. It is wide: bring it in with `open_out(y, .7)`.
  - *One string leads.* In a rolling pattern his open top string stands 5 to 18 dB over the fretted one beside it, and the thumb is under both. Our pages gave every string about the same. Write the `!` row by string, not by beat.
  - *A slow bass slides to the next chord and plucks as it arrives:* `ensemble.bass(..., player="fingers", slides=0, reach=.9, lets=.4)`. He repeats the note on beat 4, and the slide starts from that one.
  - *Bars are read off the bass and the crashes.* A grid counted from the guitar was .8 s wrong by the middle, and made up a bar of three beats and a drum loop that slipped. Neither was there.
  - *The top of a record is often the singer.* Over 4 kHz it was his breath and consonants while he sang, and one soft cymbal a beat while the steel played. Look at the separated parts before adding air.
  - Reversed high cries: `world/swoops.py`. Not what Josh means by a swoop: "relatively low-frequency things", "for a second or two, it's like rewinding almost". Quick ones are heard as gulls, slow ones as sirens.
  - *A mix made without the desk has no place in it.* `voice/space.py` `around(line, [two other takes], beat=..)`: performed doubles at the sides and a room that comes up when he stops. Full, atmospheric, nostalgic: 8.5 / 9 / 9 against 7 / 6 / 7
    and 7.5 / 7 / 7.5 without it, two listeners. Give it nothing with a noise floor: it lifts that into a hiss.
  - *Matching the record's picture lost what he loved.* A pass that measured closer was the one that "really loses the fullness".
- **Guitars that sing words** (`guitar/telling.py`, `guitar/dobro.py`; one listener at a time, in the band, telling / a person / beauty): `electric_guitar` 8.5 / 7.5 / 8.5, first of five; `dobro` 8.5 / 8 / 8.5, first of five, but only an octave over
  the page; `pedal_steel` an octave up 8 / 7 / 8, at the page 7.5 / 7.5 / 7; `slide_guitar` 7.5 / 6.5 / 7.5. More difference between one pick and the next made the dobro worse (5.5 / 4.5 / 6); it has been turned down since and that version is not heard.
  Alone beside a real player the dobro has 3 and he has 9: no fingers, no scrapes, a bend like a wheel.
- **A real player beside ours is the yardstick.** The same listeners gave a real CC0 recording (FSD50K 180633) 8 or 9 and ours, alone beside it, 4, then 5. Put one in when you change the hand.
- **Hammer-ons are written as a second shape inside the bar** on a string that is ringing and isn't plucked there.
- `soundings guitars FOLDER` plays the passages that ask a lot of them (`old` for the older guitars); `soundings audition playing 0 29 A B` has them heard as playing, not singing.

### What joins a chorus over the guitars

Blind listens on 23 Dec 2026, chorus with it against without, at equal loudness.

- **The one nobody names is the one that works.** A hammered dulcimer going up through the chord in eighths, everything ringing into everything else, 5 to 7 dB below where it is plainly heard: bigger 8 to 6.5 and rather stay 8.5 and 8 to 7, twice, and both listeners took it for the guitars opening out. A celesta did the same, less. Both together did no more than the dulcimer.
- **An autoharp is one broad stroke, then brushing.** Strummed hard in every bar it made the biggest chorus (8.5) and lost some of the wish to stay. A full stroke where each half begins, and light ones between, was bigger (8 to 8.5, to 6.5) and more wanted (8 to 8.2, to 7 to 7.8) for three listeners. It is heard as a second guitar; its edge is the thing to watch, so keep it under them.
- **A kalimba with a rhythm of its own is another tune.** Twice last: "a bit cute", "a little pop ornament", "almost music-box-like". On the beat and low under the dulcimer it does no harm, and nothing shows it does any good.

### Keys that carry the tune

One tune with words, over the same band (`songs/the-same-tune`), some ten blind listens on 23 Dec 2026. Measured and heard by a listening model, not by us.

- **Sing it where he will sing it.** A piano, a Wurlitzer: at the pitch on the page they were liked best every time (8 / 7 / 8.5 for telling, a person, beauty), "more like a melody waiting for a man's voice". An octave
  up is easier to follow and heard as another instrument walking in, "glassy", "a sentimental piano soundtrack". A long leaned word may have the octave over it, much softer.
- **A verse and its chorus are one player.** Felt below, the lid open above, and the step in brightness between them small: with 16 dB more over 2 kHz the chorus "jumps forward". The band gets big; the tune stays small.
- **What the hand does, from 55 quiet pieces by great players** (GiantMIDI): from one note to the next 6 of 127 in the middle, 18 at times; a falling step 2 to 3 softer, a rising one 1 to 3 louder; the tune 11 or 12 over
  whatever is struck with it. `piano.said` has it, with what a piano must know besides: a note just after a long one is weighed against what is left of it; a consonant is a gap and a vowel an overlap; half a pedal.
- **Nobody says a thing twice the same way.** A line that begins like an earlier one is begun nearly to oneself, a little late. Every listener asked for more of this before anything else.
- **One recording for soft and another for loud is two instruments.** Both are laid wave on wave and the weight decides how much of each.
- **A key let go has a pitch in it.** Picked at random, the release noise was "little high chirps" after every note. It is now that key's own.
- A Knight upright beat a Yamaha grand and a Steinway for this (8 / 7 / 8, 7 / 6 / 7, 5 / 4 / 5): wood, and nobody's concert hall.
- Beside a real pianist's recording (public domain, another piece) it got 7 for "a person playing" and the real one 8. Low down a felt piano alone is still taken for a mellow guitar.
- **One synthesiser line in a man's register is a saxophone to everybody**, whatever the filter does; an octave up and plainer, a whistle; two lines a little apart, a horn. With its octave under it and no scoops nobody
  has said either since: they guess a slide guitar, a cello, a horn. The filter opens at the word and closes behind it: one that opens as the note swells is a trombone.
- **An organ under a chorus is played, not laid.** Held chords at one setting lost to no organ at all ("glassy", "a film score"). The same organ won on both questions, bigger (8 to 6.5) and rather stay (8.5 to 7.5), once it did
  what a player does: the flat of the hand slides up into the first bar (`tonewheel.smear`), the speaker is switched to fast a second before so that it is at speed when the chorus lands, the foot swells into it, and in the
  second half the hand pulls out more drawbars and adds a key (`stops=[(0, "886000000"), (second_half, "888840000")]`). `apart=1.8` puts it wider than the guitars; the tune stays in the middle. Right hand 62 to 82, over 67 in
  the second half where the guitars are thick, and the foot comes up through the last bar so that the tune's last note rings alone: left under it, the turning speaker was "a little ominous". A note at
  the top held through the bar and those under it struck again; the bass note apart, on the two lowest drawbars. The organ's own chorus (`shiver`) and the top drawbars were "scratchy, shivering, almost ominous".
  Close chords any lower, on the sixteen-foot bar and through a hot valve, were "a distorted guitar". As a lead it wants the octave up.
- **No two held notes in one shape.** One comes in small and gathers, the next is given at once and gives way, the last is let go at half its length. Of all the changes to its hand, this is the one a listener put first both times it was played.
- **Edge comes from the valve and an open filter, not from noise or width.** Darker was "a keyboard", brighter still "a film theme". Keep the tune in the middle and the room wide.
- **Two notes that touch are the hand.** On the Wurlitzer, notes that overlap for a moment got 5 for a person; cut clean apart 4 and 3, handed over smoothly 2.5. Its bright loudspeakers lost too, twice: "blunt". Let a reed sound .4 s after its key,
  strike the high notes a third lighter, since the tune has already lifted them, and turn the tremolo half up so that a held note moves: each step was put first by a new listener, alone. In a band nobody could hear the last one.
- **A soft low piano is dark, and that is right.** Between 1 and 2 kHz real soft notes at that pitch lie 26 to 43 dB under the whole, ours 28. Don't chase the brightness of a voice with it.
- **Brightness doesn't rescue a piano.** 3 dB more over 1.5 kHz changed nothing a listener could hear; struck harder as well, it was "played out", "a demonstration of the tune".

### Hands in place of a kit

Blind listens on 23 Dec 2026, in `songs/the-same-tune` with nothing else changed.

- **The box moved all five listeners more than the kit** (7.5 to 8.5, to 5 to 7.5), and four of the five would rather stay in it (8 to 8.5, to 6.5 to 7; the other had the kit first, 8.5 to 8). It carries a chorus. The frame drum sounds most like somebody's hands (8.5) and pulls the ear towards itself: a verse, a bare song.
- **Fewer small strokes, not more**, and no tambourine as a habit: with both, "scattered", "a metal kang". The hands lead on the off-beat eighths; one or two sixteenths belong to a song's figure and stay in the same place for eight bars.
- **A recording for the hand, arithmetic for the skin.** What is under 150 Hz is made, so it can bend, be leaned on and have the weight of a kick (60 to 200 Hz stood 1.2 dB higher than with the kit); the knock, the flesh and the wood are real.
- **A slap is dark unless it is meant.** Equally strong and bright on every backbeat it was "hard and papery". The first of a bar's two is a third weaker, every fourth bar holds back, and the palm's brightness goes with how hard it lands.
- **A boot's scrape is somebody bumping something.** Of a stomp keep what is under 800 Hz and the first tenth of a second.
- **Into something bigger**, two fingers, the second firmer, then a first beat that rings half as long again.

### Blown instruments that carry the tune

The same tune, some twenty-five blind listens on 23 Dec 2026. `sung_by("flute", s, TUNE)`; `instruments.play("flute", notes, seconds)` for notes without words. The sound is `instruments/tube.py`, the player `instruments/blown.py`.

- **Don't join recorded notes; blow one.** Every join of two recordings is a restart, and that is what says "keyboard". Each note is taken apart once into how its overtones and its air moved (`banks/tools/blown.py`);
  one breath is then built along the whole line. A slur has no beginning in it at all: the pitch goes over in 8 to 28 ms and the breath dips 1 to 7 dB. A soft tongue dips 8 to 20 dB, a hard one 15 to 33 (measured on real players' phrases).
- **Loud is brighter, not only louder**, overtone by overtone, from the same note played soft, plain and loud. What is left over once the overtones are taken out is 29 to 40 dB down: breath is a little, close to the note, never a hiss over the top.
- **A low flute is the best singer of them**: alto flute mostly, some of the bass one's body, 9 / 7 / 9 in the band. Rounder won over airier: with more air and less body it was "hollow and windy".
- **Easing off above, leaning in below.** Played evenly, high notes are whistles and low ones vanish. He blows softer above the middle of the tune's range and harder under it.
- **A trumpet wants a felt over it and must never be blown to where it rings.** Take 4 dB off at 1200 Hz and 9 at 3000 and let loud be only a little brighter: 8.5 / 7 / 8.5, where the open one had 7 / 6 / 6.5 ("a hotel lounge", "announcing").
  An octave lower it is "a slightly comic trombone"; all horn, "a keyboard". Air before and round the note helped a little more.
- **A saxophone at a whisper isn't jazz**: at the pitch on the page, soft, most listeners hear a cello and think of a man singing (8.5 / 7.5 / 8 beside the other three). More reed on it was "too declamatory".
- **A clarinet down where a man sings is a bass clarinet.** The ordinary one was "a honk" there, half and half "a ghost", an octave up "a whistle". Take 8 dB off its boom, let 900 Hz through, and it was put first of the four (8 / 7 / 8.5).
- **What a real player does at the start of a note** (measured on eighteen recordings of flutes, saxophones and trumpets): into a line from about 70 cents under, there in a tenth of a second; into a leaned word from 25 to 42 under, in 45 to 70 ms; a held
  note more often drifts 5 to 20 cents up than down. The air is there 100 ms before the tone at nearly its full strength, is most as the tone wakes, and goes last. With these every one of them was liked better alone (the saxophone 8 / 7 / 8 to 7 / 6 / 7), at the same amount of air.
- **A sample library's brass stands still, and that is what says "keyboard".** Let the whole tone lean 1 or 2 dB an octave brighter and darker a few times a second (`Tube.stirs`): 7.5 / 6.5 / 7.5 to 6.5 / 5.5 / 7. Its alto flute is the other way: the player shook every note, all the
  way through, 16 cents wide, under whatever we wrote. Measure 3.5 to 7 Hz in a recording before you blame the vibrato you added (`Tube.still` takes it out). With six tenths of it out the flute was put first alone and in the band, blind; with nearly all of it out, second: "it settles down a little too completely".
- **"Robotic and pulsey in the details"** (Josh on the fiddle, 23 Dec 2026) is the breath starting again at every note, and no listener said so until it was asked the right way: *which of these is the machine, and at what second did you know*, bare, beside a real player (`soundings machine`). Real ones in a slow tune
  sink 2 to 5 dB where two notes touch, a quarter of them 5 to 9, for a twentieth of a second; a soft tongue is 10 to 15 dB, a hard one 20 to 30. Ours sank 10 to 13. Three things did it: a swell to every note, a tongue for every consonant, and two recorded notes mixed together as they are, which cancel half way across.
  Now the breath goes from what one note asks for to what the next one asks, only a t or a k that the line leans on is tongued, and strength and phase go over separately. The saxophone went from 3 to 6 out of 10 a person, the real one 9.
- **What did not make a blown line more like a person**, each asked the same way (23 Dec 2026): a catch between some notes, 5 to 13 dB for a hundredth of a second ("a recurring little push", lost on all four); a darker tone on the flute and the trumpet (3 out of 10 to 5 or 6, three times each, because what tells of a player is above 800 Hz); less difference between big and little words.
  **What did**, on the clarinet: one breath that runs down over a long line and fills with air as it goes (`Player.spends`), a colour that drifts by itself inside a held note (`Tube.turns`), a change of note over in 10 ms, and a shake on only some of the longest notes (3 to 5). On the saxophone the same made it a little more of a person and less good to have near, so it isn't there.
  Every one of them still has 5 or 6 where a real player has 9 or 10. What is left is always the same sentence: each note answers alike, where a player is "continually negotiating with the instrument".
- **Match notes by ear and not by power** (`Tube.heard`): at equal power the low words of a line are hardly there and the high ones pierce.
- **A word carried on to a long note lives on that note.** Weighed as a little syllable it was "blank" for every instrument.
- **Not heard by anybody:** leaned words made heavier against the little ones, a phrase begun more quietly the second time. Nor a flute and a trumpet that ease off lower down, so that the first high line of the chorus was 3 dB softer: two listeners, eight clips each, all tied. What they ask for there is a bigger band.
- **A held note may swell and sink further on a reed than seems polite; on a flute the same is "a wobble somebody applied".** `Player.moves`.
- **Four ways to leave a line, and never the same one twice running.** The same puff of air after each line was the first thing every listener named. Vibrato is a tenth of a semitone at most, late, and not on every long note.

## 3. Speed

The machine is shared and usually busy.

- `soundings render` plays everybody side by side, as many at once as the machine has room for, and leaves out whoever would play exactly what is already in `build/parts`: it knows which
  functions, rows of the page and files each stem was made from. So just say `soundings render`; name players only to hear one alone, and `fresh` to play them anyway.
- Work on one passage while deciding a sound; render the whole song after.
- `split` takes one to two minutes for 40 seconds of audio. Run it in the
  background while you write.
- A mix that crawls on a busy machine is usually asking for memory, not doing
  sums. Add stems up into one file first (`presum()` in Never Came Down's `mix.py`).
- Anything over a minute should be split up or run in the background.

## 4. What breaks

| Symptom | Cause |
| --- | --- |
| "was rendered for another version of the form" | Form or tempo changed: `soundings render` with no names |
| "NO VOWEL for…" | Add the word to `SAID` in `song/score.py` (`SAY` in older songs) |
| page says "the page says X, the score sings Y" | `TEXT` in `page.py` and the lines in `score.py` differ, or a word needs a hyphen between syllables |
| Kick, bass or guitar "late" with a wide spread in `tune` | It found other notes near that beat, common in 3 and in busy parts. Look at the spread and the count before moving anything |
| "singer 100% on top" in a quiet song | Expected when she is nearly alone. In a full section it means a singer in front of a backing track |
| A listening check fails to load | Run it from the song's folder; use `soundings`, not python directly |
| Something is missing | `soundings setup` builds the engine and says what isn't there |
| Page controls dead after republishing | An open tab reloaded itself. Refresh, or add `?raw=1` |
| A mix takes minutes or is cut off | The machine is short of memory, not only busy. Give stems that move together one name (`first` in Static's recut turns 15 into 5), and only work on the seconds an effect needs |
| Page still shows an old version | `soundings page` again; it embeds the audio |

## 5. Working next to other threads

Other agents make songs in the same checkout at the same time.

- Stage your own paths by name. Never `git add -A`, never stash or reset.
- One song, one folder, one page name. `soundings new` refuses a name already used.
- Changing a shared module: change everything that calls it in the same commit (no old
  way kept beside the new one), and run `soundings same` on a song that uses it first.
  A half-made edit there breaks everybody's renders.
- Never overwrite a version he has heard: `soundings keep "what changed"` first.
- `/home/t3code/Music` holds the originals of the older songs. Read only.
- Nothing about songs goes into the Sapien repo. No audio goes into git.

## 6. Songs worth reading

Read them for working code, not for music to copy.

| Song (`songs/`) | Worth reading for |
| --- | --- |
| `stay-till-the-static-recut` | his favourite: 6/8, picked guitars, recorded cello, the hummed lead, other voices joining as she lets go |
| `honey-in-the-wires` | `world.py`: the opening he loves. `band.py`: strumming, slides, a tuned bell |
| `running-out-of-land` | **start here.** The whole song on one page (`song/song.txt`), the hook contest that found its chorus (`song/hooks/`), a soft voice over a full band at 148 |
| `leave-it-on` | a kick that builds and stays |
| `dog-star` | an electric band, a whistle bent into the tune, a band behind a door |
| `everybody-waves-at-trains` | a song made only of recordings, and a different way in and out for every sung line |

`archive/` holds the first engine and its long history.
