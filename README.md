# Soundings

Write a song as code, play it with recorded instruments, mix it, check it, film it.

Nothing here generates audio with a model. A song is a score, a few players and a table of levels; the instruments are
recordings, the singer is a stand-in that hums the vowels so a person can sing over it, and every sound can be traced to
a line of code.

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
| `soundings/` | The program. A song is one page (`sheet`) that says what everybody does under each word; `desk` mixes it and `moves` does what happens once. Between them are `players/`, `voice/`, `band/` and `guitar/`. `check/` measures, `listen/` prepares blind tests, `taste/` knows what he likes, `video/` draws, `page/` publishes |
| `songs/` | One folder a song: `song/` is its words, tune, players and levels, `NOTES.md` is what was asked for and what he said |
| `albums/` | Which songs play one after the other on one page |
| `starter/` | What `soundings new` copies |
| `skills/` | How to use all this to make something good: `make-song` and `make-music-video` |
| `banks/` | The recorded instruments (fetched, not in git), where each came from and its licence |
| `native/` | The engine's inner loops, in Rust |
| `tests/` | Every song still loads and scores, and the promises the program makes. `pytest tests`, under half a minute |
| `archive/` | The first engine and the sessions before this one. Kept to look at, not to build on |

Listening pages are built into `site/` and served by `soundings serve`; on Kraken they are at
<https://kraken.tail922cf9.ts.net/soundings/>, for the tailnet only. `soundings album albums/NAME.json` puts several finished songs on one page.

Reference songs are measured, never sampled, and never stored here. The voice is never a recording of a real singer.
