# How Paper Band works

Paper Band makes music from text. You write what everybody plays on one page, in columns. The program plays it with
recorded instruments, mixes it, checks it and hands you a finished file. There is no music generator inside: nothing is
"prompted". Every note you hear was written down, and every sound can be traced to a line you can change.

This file explains the whole thing, and in most detail how to **score a music video with instruments only, nobody singing**.
It is written so that a person can read it, or so that you can hand it to an AI agent and say "explain this" or "score this
video". What the music should *feel* like for Josh is in [TASTE.md](TASTE.md).

1. [The idea in one minute](#1-the-idea-in-one-minute)
2. [Setting it up](#2-setting-it-up)
3. [Scoring a music video, step by step](#3-scoring-a-music-video-step-by-step)
4. [The page: how music is written down](#4-the-page-how-music-is-written-down)
5. [Who can play](#5-who-can-play)
6. [Who has the lead when nobody sings](#6-who-has-the-lead-when-nobody-sings)
7. [The mix](#7-the-mix)
8. [Moments: making a cut land](#8-moments-making-a-cut-land)
9. [Checking it, and what checking can't tell you](#9-checking-it-and-what-checking-cant-tell-you)
10. [Using what you make: rights and credits](#10-using-what-you-make-rights-and-credits)
11. [If you are an AI agent](#11-if-you-are-an-ai-agent)
12. [Where everything is](#12-where-everything-is)

## 1. The idea in one minute

```
 song.txt            band.py  voice.py  world.py        mix.py                 finished
 what is played  ->  who plays it, one stem each   ->  how loud, where,   ->  .wav .mp3
 (one page)          (recorded instruments)            what happens once       and under your video
        \____________________ score.py: the clock: bar and beat <-> seconds ____________________/
```

A piece is a small folder:

| File | What it says |
| --- | --- |
| `song/song.txt` | The music. Every player has a row; one character is a sixteenth note |
| `song/score.py` | What the chords are, and when bar 1 begins. Everything asks this file what time it is |
| `song/band.py` | Who the players are: a felt piano, a bass, a drummer |
| `song/voice.py` | Who has the lead. In a score with nobody singing this is an instrument |
| `song/world.py` | Real sounds from a real place, if the piece has one |
| `song/mix.py` | How loud everybody is in each section, and the things that happen only once |
| `NOTES.md` | What was asked for, what was tried, what was said about it, every sound used and its licence |

Change one row and only that player plays again. A whole round, from page to finished file with checks, takes under a
minute for a short piece.

## 2. Setting it up

You need Linux or a Mac, about 6 GB of disk, [uv](https://docs.astral.sh/uv/), [Rust](https://rustup.rs) and `ffmpeg`.

```bash
git clone https://github.com/joshdchang/paperband && cd paperband
uv sync                                  # Python 3.12 and its libraries
. .venv/bin/activate
paperband setup                          # builds the fast part, says what else is missing
paperband banks get instruments          # the recorded instruments, 2.8 GB, no login
```

`paperband setup` also lists things you only need for other work: singers with words, a listening model, page pictures. A
score with nobody singing needs none of them. `paperband help` lists every command.

## 3. Scoring a music video, step by step

### Step 1. Watch it with a pencil

Before any music, write down four things in `NOTES.md`:

- **The one idea.** One physical picture from the video that can decide the music: a train window, a match, a door. It should
  tell you how the music starts, what its little tune is, how it moves, and how it ends. If it only helps you describe the
  video, keep looking.
- **The three or four moments that matter.** The first face, the turn, the biggest shot, the last one. Not every cut.
- **Where the music should do nothing.** Silence and thin places are most of what makes a big moment big.
- **What is held back, and when it arrives.** The bass, the drums, the width, the high tune. If it is all there in the first
  five seconds, there is nowhere to go.

### Step 2. Ask the video about its tempo

```bash
paperband picture video.mp4
```

It finds the cuts and tries every tempo from 60 to 160 to see which ones the cuts agree with:

```
video.mp4: 197.2 s, 120 cuts, one every 1.1 s in the middle case

tempo    cuts on a beat   by luck   on beat 1   lead=
112.00     96 of 120         20       62     0.33
 84.00     67 of 120         15       18     1.76
```

Read it like this: at 112 beats a minute, 96 of the 120 cuts fall on a beat, where chance would give about 20. That video was
cut to a song at 112, and the tool found it from the picture alone. `lead=0.33` is how many seconds of picture go by before
bar 1.

If no tempo is far above luck, the video wasn't cut to a beat. That is fine and common. Choose the tempo from how people move
(count somebody's steps), and make only the moments from step 1 land. A dissolve isn't found, and a flash can be mistaken for
a cut, so look at the list.

### Step 3. Start the piece

```bash
paperband new "Night Swim" score         # score = nobody sings
cd songs/night-swim
```

It works at once: `paperband round` gives you a 53 second placeholder. Everything in it is there to show how things are
written, so replace all of it. Put your tempo at the top of `song/song.txt` and the `lead=` number in `song/score.py`.

### Step 4. Lay the form on the picture

`form` is the list of sections and how many bars each has. In four, a bar lasts `240 / bpm` seconds, so at 112 a bar is
2.14 s and eight bars are 17.1 s. Choose the lengths so that a new section starts on each moment that matters:

```
bpm 112
key D
form open 4, walk 8, water 12, under 4, wide 16, end 4
```

Then ask again, from inside the piece:

```bash
paperband picture ../../video.mp4
```

Now every cut is named in the music's own terms: `21.79 s   water bar 1 beat 1   on it`, or `-108 ms` when it isn't. When an
important cut won't land, there are four honest ways to move the music to it, in the order to try them:

1. change the tempo a little (a tenth of a beat a minute moves the end of a three minute piece by about a sixth of a second);
2. make one section a bar longer or shorter;
3. give one section bars of another length: `Sheet(.., meter={"under": 5})`, or `beats 4 4 5` at the top of the page;
4. let a section slow down or speed up into it: `Sheet(.., pace={"under": (1, .9)})`.

### Step 5. Write one figure, then pass it around

A score without a singer lives on **one short figure**: five to eight notes somebody could hum after hearing it twice. Write
ten of them and keep one. Then make the piece out of what happens to it:

- one instrument plays it alone and close, so people learn it;
- somebody answers it in the gaps;
- the same notes come back underneath, in the bass, or twice as slow;
- the chords change under it while it stays still, so it means something else;
- it goes away, and you notice;
- everybody plays it at once, once, on the biggest shot.

[`songs/while-it-catches`](songs/while-it-catches/song/song.txt) is the piece here to read for this: one guitar has the
figure from the first second, and a twelve-string, a mandolin, a banjo and a piano join it one row at a time.

Write a phrase for everybody at once, never one player from start to finish. The columns are there so that you can see who is
in whose way.

### Step 6. Give each player one job

Few players, each with a reason: the one with the figure, the one with the lead, the low end, the pulse, and something wide
behind for the big places. If two do the same job, cut one. Sections 5 and 6 below say who there is.

### Step 7. Play it

```bash
paperband score          # reads the page and checks it, before any sound
paperband round          # everybody plays, it is mixed, every check runs
paperband round lead     # only the lead again, then the mix and the checks
```

The finished files are `build/print/night-swim.wav` and `.mp3`. `night-swim-band-only.mp3` is the same without the lead, for
putting under speech, or for somebody to sing over one day.

### Step 8. Put it to the picture

```bash
paperband picture ../../video.mp4 lay
```

This makes `build/print/night-swim-picture.mp4`: the picture untouched, with the score in place of its own sound. **Watch it.**
Then change what is wrong and go round again; the second round is much faster than the first.

If the video doesn't exist yet, do it the other way: make the music first, and `paperband film` draws a video whose every cut
is timed from the same score. `paperband film help`, and [`skills/make-music-video`](skills/make-music-video/SKILL.md) for how
to make a good one.

### What usually makes a score bad

| It feels | Usually because |
| --- | --- |
| like wallpaper | nothing is held back, and nothing changes when the picture does |
| corny | the music says what the picture already says. Let one of them be plain |
| like a trailer | strings and big drums carry it. Start from one close instrument and add the low end, not an orchestra |
| like a machine | every note as hard as the last. Write the `!` rows |
| cluttered | parts come in on bar lines instead of where the picture or the tune leaves a hole; hits have no room around them |
| late | the big thing arrives *on* the cut with nothing before it. Pull the band away for a beat first (section 8) |
| pasted on | every cut is hit. Hit three or four, and let the rest of the picture run across the music |

## 4. The page: how music is written down

This is real, from the starter:

```
bpm 100
key C
form open 4, walk 8, wide 8, end 2

== walk 1-4
chords   Am|Am|F|F
figure   6,-.1-3-..2-1---|%|4,-.1-3-..2-1---|%
lead     ................|........3---5---|6---------------|----5---3-......
kick     7.......5.......|%|%|%
bass     r---------------|r---------..r---|r---------------|r-----------r-r-
```

`|` separates bars. A bar of four beats is 16 characters, a sixteenth each. It may be written in 8 or 4 when nothing is that
quick.

| You write | It means |
| --- | --- |
| `1` to `7` | the steps of the key. In C: C D E F G A B |
| `'` and `,` after a note | an octave up, an octave down |
| `#` and `b` after a note | raised, lowered |
| `-` | hold it |
| `.` | nothing |
| `%` | the bar before again. `%2`: the one before that |
| `== wide 5-8 like wide 1-4` | the same again, except the rows written here |
| `figure!` | a second row under a player: how hard, 1 to 9, in the same columns |
| `strum~` | that player up or down in the mix, in dB, bar by bar: `0\|-3\|%\|0` |
| `figure.2` | a second line for the same player, at the same time |

Some players have their own letters:

| Player | Letters |
| --- | --- |
| drums (`kick` `snare` `hat` `floor` `crash` `ride` `clap` `shaker` ..) | `1` to `9`: how hard |
| `bass` | `r` the root of the chord, `o` its octave, `f` its fifth, or a step of the key |
| `strum` | `D` `d` down, `U` `u` up, capitals dig in, `x` hands flat on the strings, `H` one stroke left to ring |
| picked guitar | `1` to `6` the string, `l` the chord's bass string, `p` bass and top together |
| `piano` with `page.chords` | `C` `c` the whole chord, or single steps of the key |

`paperband read wide` shows a section as it will be played, with everything repeated written out.

## 5. Who can play

About sixty instruments, all from recordings or built from measurements of real ones. `paperband instruments` lists every one
with its range and settings; `paperband instruments cello` plays you a phrase on it.

| For | Try |
| --- | --- |
| a figure, close | `piano_felt`, `guitar`, `kalimba`, `clean_guitar`, `music_box`, `celesta` |
| carrying a tune | `saxophone`, `clarinet`, `flute`, `solo_cello`, `pedal_steel`, `fiddle`, `trumpet`, `harmonica` |
| glitter on top of a figure | `twelve_string`, `mandolin`, `banjo`, `dulcimer`, `autoharp`, `glockenspiel`, `vibraphone` |
| the low end | `bass_played`, `bass_upright`, `trapdoor_bass`, `sub_synth`, `tuba` |
| warmth nobody should notice | `harmonium`, `tape_strings`, `tape_flutes`, `organ`, `pad`, `strings`, `cello` |
| a pulse | the live drum kit, `hand_drum`, `marimba`, a palm-muted `electric_guitar`, a shaker, somebody's footsteps |
| size | wide strummed guitars, `driven_guitar`, `horns`, the kit's `floor` and `crash` |

Any of them is one line in `band.py`. The page has the notes; the number says which midi note is step 1 for that player:

```python
from paperband import ensemble as p

def marimba():
    return p.on(s, "marimba", page.notes("marimba", 60, .5))      # a row called marimba, 1 = middle C, .5 = how hard unless the ! row says

PLAYERS = dict(figure=figure, marimba=marimba, ...)
```

Then give it a place in `mix.py`: add it to `BUS`, and give that bus a level in `PLAN`.

Real sounds go in `world.py`: rain, a street, a train, ice, a door. `paperband found` lists what is here, and `paperband gather
find "rain on glass"` searches 22,000 recordings that are free to use. The best ones share the music's pulse or its notes, so
that the band seems to come out of the place.

### One acoustic with the hand written out

Use `p.sweep` for one exposed guitar. The open strings can keep ringing while a fretted note moves.
Write each stroke as (sixteenth, strength, strings in order, milliseconds late, milliseconds spent crossing them).
String 6 is the low E. Negative delay anticipates the beat.

```python
def guitar():
    grips = {"Em": [(0, "022000"), (9, "024000")], "G": "320003"}
    def play(bar):
        if s.bars[bar] in grips:
            return [(0, .75, "643", 0, 47), (5, .31, "123", -9, 19), (10, .54, "432", 6, 38)]
    return p.sweep(s, grips, play, seed=3, space=1.2)
```

An integer bar index in `grips` overrides the chord name. A missing grip quietens the guitar.
For an alternate tuning pass six MIDI numbers, low to high, before the capo.
Raise `lift` to lighten the brief return strokes. Raise `sustain` to let more ring through them.
`space` controls the reflections. The strings are separated in memory from four CC0 chords
by eqavox, [Acoustic Guitar Chords](https://freesound.org/people/eqavox/sounds/683953/) in the acoustic bank.
There can be some bleed where two strings share overtones.

## 6. Who has the lead when nobody sings

One instrument stands where a singer would, on the bus called `voice`. This matters more than it sounds: **every other level in
the mix is set against the lead**, so there has to be one, and it has to deserve it.

`voice.py` in the score starter is this:

```python
def lead():
    return p.on(s, "saxophone", page.notes("lead", 60, .55), who="lead")
```

- **One player near you, not a section.** A single close instrument is a person. Many of them are a film score.
- **Let it breathe.** Leave a real gap every two or four bars, as somebody blowing or speaking would.
- **Steady, plain, warm.** The lead that worked best here is a low, close, almost whispered saxophone (it is the default sound
  of `saxophone`). An instrument that bends, sags and cracks to imitate a singer was called "a whiny voice cracking up"; one
  that swells on every note, "robotic and pulsey".
- **It can be handed over.** Few instruments carry three minutes. Give the first half to a felt piano and the second to a
  cello: two rows on the page, two players in `voice.py`. For a second instrument that answers the first, put it on another
  bus with its own level.
- **Or nobody has it.** For a stretch with only the figure, leave the `lead` row empty. The other levels stay where they
  were.

Don't use these in a score with nobody singing: a `sing` row, words, `sung_by("hum" ..)`, `joiners`, `choir`, `people`. Those are
the program's stand-in singers.

## 7. The mix

`mix.py` is a table. The lead stays put, and everybody else is so many dB above or below it, section by section:

```python
PLAN = dict(drums=dict(walk=(-6, -3), wide=6),      # (from, to): it grows through the section
            bass=dict(walk=-2, wide=6),             # a section that isn't here is silent for that bus
            keys=dict(open=(-3, -1), walk=-2, wide=-2, end=(-2, -7)))
SING = dict(walk=0, wide=4)                         # the lead itself, louder in the big place
FADE = dict(open=-2, end=-3)                        # one last hand on everything
```

3 dB is a change you notice; 10 dB is about twice as loud. The other settings do what an engineer does without thinking:

| Setting | What it does |
| --- | --- |
| `yields` | how much a player gives up of the middle range while the lead is playing, so that the lead is clear without being loud |
| `clear`, `duck` | the band steps back for a moment under every drum hit, so that hits have room |
| `wide` | makes a player wider at the edges: a bigger chorus without a louder one |
| `hall`, `near` | how much of each player goes into the big room and the small one |
| `STOPS` (in `score.py`) | real silence: nothing rings through |

`paperband mix` mixes again without playing anything again, in seconds. `paperband mix wide..end` does only those sections.

To make something big, take something away just before it, bring in the low end, and get wider. Getting louder comes last.

## 8. Moments: making a cut land

Things that happen once go in `treat(x, d)` in `mix.py`. Each takes a place as `(bar, beat)`:

```python
from paperband import moves

def treat(x, d):
    cut = s.S("wide")                                  # the first bar of the section called wide
    moves.suck(x, d, (cut, 0), beats=1)                # everybody but the lead is pulled backwards into the cut
    moves.back(x, d, "figure", (cut, 0), beats=2)      # the coming notes, reversed, swelling into it
```

| For a picture that | Use |
| --- | --- |
| cuts to something big | `moves.suck`, then the low end on the first beat |
| cuts to black, or to a face | a stop in `STOPS`, and `moves.ring_out` so that the silence has a tail |
| goes under water, behind glass, into memory | `moves.under` |
| leaves somebody behind | `moves.far`: those players go to the other end of the pier |
| opens slowly | `moves.open_up`: a sound that starts shut |
| repeats one gesture | `moves.throw`: one note echoes away |
| starts before we know where we are | a cloud of reversed notes, `paperband/world/swoops.py` |

A hit that is exactly on the cut feels right to the eye even when nobody notices why. A hit that is a tenth of a second late
always feels wrong.

## 9. Checking it, and what checking can't tell you

`paperband round` prints what it measured:

| Check | Finds |
| --- | --- |
| the mix report | a lead that is buried, and by whom; a piece whose loudest part is no louder than its start |
| `tune` | a lead that is out of tune, players that are early or late |
| `rub` | two notes a semitone apart that sound together for most of a beat, bar by bar |
| `look` | the whole piece as a picture: walls, holes, clicks |
| `last` | clipping, gaps and clicks in the exact files you will play |

These find faults. **None of them has ever predicted whether a piece was good.** Pieces that passed everything have been called
boring, and nothing in the program can hear. So:

- listen to it yourself, against the picture, from the first second, on headphones and once on a phone;
- ask somebody who hasn't seen the notes when they stopped listening, and what they would hum an hour later;
- when something is wrong, say what you felt and when ("0:58, cluttered"). Then mute one player at a time around that moment until
  it goes away: put -60 in that player's `~` row and mix again. That is quicker than guessing.

Two passes over the *music* are worth twenty over the mix. If the figure isn't something you would hum, no instrument will save it.

## 10. Using what you make: rights and credits

- What **you** write with this is yours. The program is [MIT](LICENSE).
- The songs, words and films in `songs/` and `films/` are Josh's. Read them, learn from them, run them. Please don't release them.
- Nearly every recorded instrument is CC0 and needs no credit. A few need a line of credit, which
  [`banks/README.md`](banks/README.md) gives word for word. The ones a score is most likely to meet:

| If you use | Credit |
| --- | --- |
| the live drum kit, or `p.feet` | Groove MIDI Dataset (Gillick, Roberts, Engel and others), CC BY 4.0: how a drummer's hands move |
| `fiddle`, `viola`, `solo_cello` | the violin and cello recordings of Ortega and of Järveläinen, CC BY 4.0 |
| `rhodes` | jRhodes3d by Jeffrey Learman, CC BY 4.0 |
| `hand_drum`, `autoharp` | what their playing was measured from; see the table |
| found sounds | whatever the file's own page says. Note it in `NOTES.md` when you fetch it, not later |

- Reference songs are measured, never sampled, and never stored here.
- For somebody else's video, you still need their yes to put your music on it.

## 11. If you are an AI agent

**Asked to explain this:** sections 1 and 3 are the explanation. Use everyday words, and say early that it isn't a music
generator, and that nothing in it can hear.

**Asked to score a video:**

1. Look at the video first: `paperband picture`, then stills from it, one at each cut that matters. Write the one idea, the
   moments and what is held back in `NOTES.md` before any notes.
2. Read [TASTE.md](TASTE.md) if it is for Josh, and ask nothing you can decide yourself. For anybody else, his taste doesn't
   apply; ask them for two pieces they love.
3. Write at least ten figures, choose one, and say why in `NOTES.md`.
4. Build the first big moment early and play it to the person. Don't polish an opening for an hour before they have heard
   anything.
5. Send one finished thing, laid under the picture. Don't send versions to choose from.
6. Say what you measured and that you didn't hear it. Never write that it "sounds" like anything.
7. When they react, write their exact words down before changing anything, and find the cause before the fix. "Too much" is
   answered by removing the cause, not by removing energy.

[`skills/make-song/SKILL.md`](skills/make-song/SKILL.md) is the long version of this, written for songs, with everything that has
gone wrong before.

## 12. Where everything is

| Folder | What is in it |
| --- | --- |
| [`paperband/`](paperband) | The program. `sheet.py` reads the page, `ensemble.py` is the usual players, `instruments/` is every instrument, `mixer/desk.py` the mix, `moves.py` the moments, `cuts.py` the scoring to picture |
| [`starter-score/`](starter-score/song) | What a score with nobody singing starts from. `starter/` is the same for a song |
| [`songs/`](songs) | Every piece made so far, with its notes. `while-it-catches` is the one to read for instruments; `stay-till-the-static-recut` is the one Josh likes most |
| [`films/`](films) | Animated films made with the same clock |
| [`taste/`](taste), [TASTE.md](TASTE.md) | What Josh likes and doesn't, in his words |
| [`skills/`](skills) | How an agent should go about making a song or a video |
| [`banks/`](banks/README.md) | Where every instrument came from, and its licence |
