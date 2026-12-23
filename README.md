# Paper Band

Write music as text, play it with recorded instruments, mix it, check it, put it to a picture.

The band plays exactly what is on the paper. There is no music generator in here. A piece is a page of notes, a few players and a table of levels, and every sound can be
traced to a line of text you can change. It makes songs, instrumental scores for video, and the animated films that go with them.

- **[GUIDE.md](GUIDE.md): how it works**, and step by step how to score a music video with instruments only, nobody singing.
- **[TASTE.md](TASTE.md): what Josh likes**, in detail and in his words. Every decision in here is aimed at it.

```bash
git clone https://github.com/joshdchang/paperband && cd paperband
uv sync && . .venv/bin/activate          # Python 3.12
paperband setup                          # builds the engine (needs Rust and ffmpeg), says what is missing
paperband banks get instruments          # the recorded instruments, 2.8 GB, no login
paperband new "Title" score && cd songs/title
paperband round                          # everybody plays, it is mixed, every check runs
```

`paperband banks get` with no name also fetches the found sounds most of the older songs were made with, .8 GB more. The newest songs' found sounds aren't uploaded yet, so those can be read
but not rendered elsewhere: *While It Catches*, *Still August*, *Before the Lights Come On* and the eight of `albums/one-night.json`. `uv sync --extra listen --extra video` adds
the models that name sounds and follow a pitch, and the drawing library for films.

For a song: `paperband new "Title"`, put a dozen hooks in `song/hooks.txt` and run `paperband hooks`, then write the whole song in
`song/song.txt`. `songs/running-out-of-land` is the one to read. The tune can be carried by an instrument, by a hum the program makes
itself for somebody to sing over, or by a singer who doesn't exist and has the words; those sung words are the one thing here a model makes,
and it is told every note. To start from a tune somebody hums, `paperband take` writes down what they did.

`paperband help` lists every command.

| Folder | What is in it |
| --- | --- |
| `paperband/` | The program; the table below |
| `songs/` | One folder a song: `song/` is its words, tune, players and levels, `NOTES.md` is what was asked for and what he said |
| `films/` | Animated films: Blender for the light, our own drawing over it, timed by the same clock as the music |
| `albums/` | Which songs play one after the other on one page |
| `starter/`, `starter-score/` | What `paperband new` copies: a song, and what is different when nobody sings |
| `skills/` | How to use all this to make something good: `make-song` and `make-music-video` |
| `banks/` | The recorded instruments (fetched, not in git), where each came from and its licence |
| `native/` | The engine's inner loops, in Rust |
| `tests/` | Every song still loads and scores, and the promises the program makes. `pytest tests`, under half a minute |
| `archive/` | The first engine and the sessions before this one. Kept to look at, not to build on |

Inside `paperband/`, from the ground up:

| | |
| --- | --- |
| `sound`, `measure`, `engine` | One place for making and changing sound, one for measuring it, one that talks to the Rust |
| `recordings`, `instruments/` | Everything that can be played, all in the same shape: notes and seconds in, sound out. `paperband instruments` lists them; its README says how to add one in a dozen lines. `instruments/guitar/` is every guitar |
| `world/`, `voice/`, `person/` | Places and passing things; the stand-in singers, `voice/lead.py` first: who has the lead is one word, `hum`, `said`, or the name of somebody who sings the words; and the engine that sings them |
| `score`, `sheet`, `ensemble` | Bars to seconds; a song as one page; the players most songs start from |
| `mixer/`, `moves` | Rooms with names, levels as tables (`Desk`) or as lines drawn by hand (`Hand`), and what happens once |
| `parts`, `made` | Renders the players side by side, and leaves out whoever would play exactly what is already there |
| `check/`, `listen/`, `taste/`, `page/`, `video/` | Measures, prepares blind tests, knows what he likes, publishes, draws |

After a change in here, `paperband same OTHER` renders songs in two checkouts and says how far apart they are, sample by sample.

Listening pages are built into `site/`, and `paperband serve` serves them. They live on Josh's own machine, so links to `kraken` in the notes don't
open for anybody else. `paperband album albums/NAME.json` puts several finished songs on one page.

Reference songs are measured, never sampled, and never stored here. No singing in here is a recording of a real singer, and nothing in here is a recording of Josh.

## Licence

The program is [MIT](LICENSE). The songs, films, words and remarks are Josh's, all rights reserved: read them, run them, learn from them, but don't
release them. Recorded instruments keep their own licences, nearly all CC0; the few that need a line of credit are in [banks/README.md](banks/README.md).
