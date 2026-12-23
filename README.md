# Soundings

Write a song as code, play it with recorded instruments, mix it, check it, film it.

A song is a score, a few players and a table of levels. The instruments are recordings, played note by note from the page,
and every sound can be traced to a line of code. The singer is a stand-in: a hum the program makes itself, for a person to
sing over, or somebody who doesn't exist and has the words. Those words are the one thing here a model makes, and it is
told every note: the pitch, the timing and how hard each one is sung come from the page.

```bash
uv sync --extra listen --extra video     # Python 3.12, and the models' libraries
soundings setup                          # builds the engine, says what is missing
soundings banks get                      # the recorded instruments, about 2 GB
cd songs/stay-till-the-static-recut
soundings round                          # render everybody, mix, run every check
```

To start from a tune somebody hums: open the humming page (`/soundings/hum`), hum over a loop, and `soundings take` writes down what they did.

To write one: `soundings new "Title"`, put a dozen hooks in `song/hooks.txt` and run `soundings hooks`, then write the
whole song in `song/song.txt`. `songs/running-out-of-land` is the one to read.

`soundings help` lists every command.

| Folder | What is in it |
| --- | --- |
| `soundings/` | The program; the table below |
| `songs/` | One folder a song: `song/` is its words, tune, players and levels, `NOTES.md` is what was asked for and what he said |
| `albums/` | Which songs play one after the other on one page |
| `starter/` | What `soundings new` copies |
| `skills/` | How to use all this to make something good: `make-song` and `make-music-video` |
| `banks/` | The recorded instruments (fetched, not in git), where each came from and its licence |
| `native/` | The engine's inner loops, in Rust |
| `tests/` | Every song still loads and scores, and the promises the program makes. `pytest tests`, under half a minute |
| `archive/` | The first engine and the sessions before this one. Kept to look at, not to build on |

Inside `soundings/`, from the ground up:

| | |
| --- | --- |
| `sound`, `measure`, `engine` | One place for making and changing sound, one for measuring it, one that talks to the Rust |
| `recordings`, `instruments/` | Everything that can be played, all in the same shape: notes and seconds in, sound out. `soundings instruments` lists them; its README says how to add one in a dozen lines. `instruments/guitar/` is every guitar |
| `world/`, `voice/`, `person/` | Places and passing things; the stand-in singers, `voice/lead.py` first: who has the lead is one word, `hum`, `said`, or the name of somebody who sings the words; and the engine that sings them |
| `score`, `sheet`, `ensemble` | Bars to seconds; a song as one page; the players most songs start from |
| `mixer/`, `moves` | Rooms with names, levels as tables (`Desk`) or as lines drawn by hand (`Hand`), and what happens once |
| `parts`, `made` | Renders the players side by side, and leaves out whoever would play exactly what is already there |
| `check/`, `listen/`, `taste/`, `page/`, `video/` | Measures, prepares blind tests, knows what he likes, publishes, draws |

After a change in here, `soundings same OTHER` renders songs in two checkouts and says how far apart they are, sample by sample.

Listening pages are built into `site/` and served by `soundings serve`; on Kraken they are at
<https://kraken.tail922cf9.ts.net/soundings/>, for the tailnet only. `soundings album albums/NAME.json` puts several finished songs on one page.

Reference songs are measured, never sampled, and never stored here. The voice is never a recording of a real singer.
