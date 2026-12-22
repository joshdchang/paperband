# The archive

What came before the shared program. It is kept to read, not to build on, and nothing here is run or tested.

| Where | What |
| --- | --- |
| `CREDITS-v1.md` | The first engine's sound credits |
| `first-engine/` | The first engine and every session made on it, 20 to 22 Dec 2026, copied from `~/Music/Soundings` |
| `lab.bundle` | The whole git history of the `lab` repo, where the Static films were drawn before they moved here: every earlier cut, the pastel look he turned down, the one-off editing scripts. `git clone archive/lab.bundle FOLDER` opens it |

Start with `first-engine/HANDOFF.md`: it tells the whole story in order, with his reactions and the commands for each song.

## The engine

| Folder | What it made |
| --- | --- |
| `soundings/` | The first engine: a score (`score.py`, `write.py`, `arrange.py`) goes to players (`acoustic.py`, `front.py`, `electric.py`, `edge.py`, `groove.py`, `keys.py`, `bows.py`) and out as stems and a mix (`engine.py`, `export.py`) |
| `studio`, `examples/` | Its command line, and the scores it played: Breakwater, Side Street, From the Steps and three takes of The Water Is Rising |
| `docs/` | Notes on each take, and the score format (`Score.md`) |
| `tests/` | Its tests |

Its Rust source is the same as `native/src` in this repo, so it is not here twice.

## The songs

| Song | Files, in `first-engine/tools/` | Notes |
| --- | --- | --- |
| Stay Till the Static | `sketch/`: `static*.py`, `first_light*.py`, `strum.py`, `opening.py`, `reprise*.py`, `afterglow*.py`, `full_*.py` | `songs/stay-till-the-static/NOTES.md`, stage by stage |
| The Water Is Rising | `rising.py`, `longplay.py`, `rising_iii.py`, `shoreline.py`, `room*.py`, `package_*.py` | `songs/the-water-is-rising/NOTES.md` |
| Call Me In | `call/` | `songs/call-me-in/NOTES.md` |
| Cold Enough | `ice/` | `songs/cold-enough/NOTES.md` |
| Come On, Thunder | `thunder/` | `songs/come-on-thunder/NOTES.md` |
| What Did You Tell the Crows? | `crows/` | `songs/what-did-you-tell-the-crows/NOTES.md` |
| Daymoon | `halflight/` (first), `daymoon/` (Low Tide) | `songs/daymoon/NOTES.md` |
| All the Birds Go White, thrown out | `tide/`, `flight/`, `arrival/`, and `birds_vox/`, which mixed his own singing into it | |
| Shortcut and Slow Down, thrown out | `shortcut/`, `slow/` | |

## The studies

| Folder, in `first-engine/tools/` | What it found out |
| --- | --- |
| `sketch/` | Half-minute hooks he could rate (`songs*.py`, `page.py`), and what should carry a tune without a singer (`carry.py`, `ladder.py`, `belt.py`, `phrase.py`). The hum came from here |
| `players/` | How real guitarists time and weight a strum, measured from GuitarSet. It made `soundings/guitar/hand.json` |
| `band/` | The recorded band: how the folders in `banks/band` were fetched, tuned and checked |
| `ears/` | How far a guitar made in code is from a recorded one, and why |
| `singers/` | Phrasing learned from many singers. He rated it 1 of 5, "creepy" |

## Left out, and why

- `tools/benchmarks/`, all of it: rebuildings of three commercial songs, with their words, tunes and timings written out.
- The table of notes in `tools/sketch/songs2.py`: a commercial song's hook, measured from its singer. The line says it was cut.
- `docs/Listening measurements.json`: measurements of commercial recordings.
- The tables of numbers: `tools/ice/maple.npz` and `decay.npz` (measured from commercial recordings), `tools/ice/hammers.npz` (from the Salamander piano) and `tools/singers/singer.npz` (from singers, some of them on commercial recordings, the rest licensed for noncommercial use only).
- `lab/`, `build/`, `takes/` and `assets/`: reference recordings, prints, his own voice takes and sound banks.
- The engine copies inside Leave It On and Hold Still. They are earlier states of eleven files in `tools/sketch/`, with nothing in them that the later files or the shared program lack.
