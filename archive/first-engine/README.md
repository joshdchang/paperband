# Soundings

A local, instrumental production engine for acoustic pop. Give it an exact melody or a chord loop plus a few choices about the hook. A performance pass plans how to play it, a shared clock keeps the players together, and the mix exports as audio, separate tracks and a MIDI sketch.

## Session 05 · Call Me In

A vocal arrangement of The Water Is Rising. [Recording and build notes](docs/Call-Me-In.md) explain the 13 tracks, timed lyric events, four-key practice room and microphone recording. The audio arrangement lives in the Call Me In modules. The usual score renderer still plays the earlier instrumental sessions.

## Session 04 · The Water Is Rising, Take III

The [song and editing guide](docs/Take-III.md) follows the chorus through three different entrances, with a separate piano, bowed melody and second electric part. The [score](examples/rising-iii.json) includes independent kick, backbeat and bass lines. The player supports a continuous harbor transition.

```sh
./studio setup
./studio render examples/rising-iii.json -o build/surge/print
```

## Session 03 · The Water Is Rising, Take II

The [listening and editing guide](docs/Take-II.md) covers the 64-bar arrangement, the three returns of the hook, and the field recordings. The electric player connects several notes on one attack. The eleven aligned tracks include a new rigging part and the bowed notes, reversed piano and drifting guitar reflections behind the melody.

```sh
./studio setup
./studio render examples/rising-ii.json -o build/take2/print
```

## Session 02 · The Water Is Rising

The [listening and editing guide](docs/Tide.md) covers the drops, the alternate harmonies and the new guitar performance. The score has nine printed parts, new recorded slides and bends, two independently played rhythm guitar parts, an open-D acoustic, bass and percussion driven by a shared accent pattern. The code uses Python to schedule musicians and Rust for sample trajectories, space, stereo width and limiting. The current native audio API is version 2. Rebuild it with `./studio setup` after upgrading.

```sh
./studio render examples/rising.json -o build/rising/print
```

## Session 01 · Breakwater

The listening room is a self-contained HTML file in the companion listening folder. Open it in a browser with sound enabled. The Breakwater tab runs nine synchronized previews of the printed tracks. Tap M to mute a track, S to solo a group, or a chapter to start there. The other tabs let you change a take without restarting the phrase. The final WAV files have additional bus processing. The listening room uses compressed previews.

*Breakwater* uses the water opening from *Last Ferry*. The steel guitar arrives at 8.36 seconds, the high bend at about 9.5, and the close, fingered melody just after 12. I wrote this melody and its variations explicitly around the earlier three-note idea. At 25.37 the band enters after a held breath. The cello and violins take longer notes behind the moving strings. The drums stop at 42.37.

*Side Street* starts with piano, short rounded bass and a pulse. The hook reappears over different harmonies, following a specified contour with notes selected by the melody writer. *From the Steps* is an example of the default arranger with eight chord shapes and a seed. All three pieces and the sound banks are vocal-free.

## Start a session

The working copy on this host has already been set up. For an unpacked copy, use a current Rust toolchain with Cargo, Python 3.12 and FFmpeg with MP3 support. Setup uses uv if available or standard venv and pip. Python dependencies are installed in this folder. The native library has no third-party Rust dependencies. Audio rendering runs locally without network access. These commands have been tested on Linux x86-64. Run them from the project directory.

```sh
./studio setup
./studio render examples/breakwater.json -o build/first
./studio new build/loop.json --title "Night Swim" --chords "G D/F# Em7 Cadd9" --tonic G --bpm 112 --feel folk --seed 38
./studio write build/loop.json build/notes.json
./studio render build/notes.json -o build/second
```

Use a new folder for a new print. Rendering to an existing path replaces the corresponding output files. The score creation commands protect existing input files. To skip MP3 or the separate tracks, pass `--wav-only` or `--no-stems`. Inspect an input with `./studio check examples/side-street.json`.

The [score guide](docs/Score.md) explains the inputs. The [listening notes](docs/Choices.md) explain the most audible decisions. See the [recording credits](CREDITS.md) for source and attribution details.

## Inside the render

1. The writer assigns pitches to rhythmic cells in two-bar phrases. It keeps up to 32 candidates in play, scoring contour, repeated hooks, chord tones, dissonance resolution and leap size. You can pin individual notes or replace the result. This is a bounded musical search, with no training on the reference songs.
2. The guitar player chooses string and fret positions across a phrase. It accounts for hand travel, articulation, decay, available open strings and finger movement. The steel guitar combines independent strings with the hand motion of a real strum. A shared clock supplies phrase-level tempo, kick and bass timing.
3. The Rust kernel plays rate and gain trajectories through cubic interpolation, runs a modulated eight-line feedback delay network, and limits peaks across linked stereo channels. Python schedules the performances and handles the score, analysis and mix. Native numerical, resampling and effects libraries do additional processing.
4. The mix retains separate foreground, accompaniment, distance and effects paths. Reverse swells use a decay from the coming chord. The large room and the short reflections do different jobs. The instrument tracks sum to the pre-master mix. Final EQ, gain, compression, oversampled soft saturation, limiting and fades are then applied.

## Files you can reuse

- `mix.wav` is a stereo 48 kHz, 24-bit master. The MP3 is 320 kb/s.
- `stems/` contains aligned 24-bit FLAC files. Load all at zero at unity gain and turn off time stretching. The room return is shared.
- `score.json` includes the resolved guitar voicings and actual lead notes. Edit the original recipe to generate variations. Edit the resolved score to preserve individual notes.
- `sketch.mid` is a type 1 file with tempo, markers, melody, chord guide and bass guide. It omits the rendered strum detail, drum hits, audio effects and noise. Use the stems for the performance.
- `render.json` reports wall times and downbeat positions.

## Speed and checks

In [five local runs](docs/benchmark.json), 49.17 seconds of music rendered in a median 1.18 seconds, including the mix and master. Median time with file export was 2.05 seconds. This used three instrument workers and includes the first uncached run. The timer starts after interpreter imports. The hot loop test measured 1.52 ms for a ten-second mono pitch trajectory in Rust and 6.99 ms with a vectorized NumPy implementation of the same cubic formula. The peak absolute sample difference was 4.5 × 10⁻⁸. These measurements apply to this host and score.

```sh
cargo test --manifest-path native/Cargo.toml
.venv/bin/python -m unittest discover -s tests
PYTHONPATH=. .venv/bin/python tools/benchmark.py
PYTHONPATH=. .venv/bin/python tools/bench_session.py examples/breakwater.json
```

The extra source auditions used by the listening room are included under lab. With FFmpeg available, run `PYTHONPATH=. .venv/bin/python tools/output.py` followed by `PYTHONPATH=. .venv/bin/python tools/deck.py` to rebuild its recordings and HTML. The prepared banks are complete. The separate bank preparation scripts document the original recording session and are unnecessary for normal use.

## Limits

This is an offline instrument for 4/4, with a monophonic foreground melody. Most memory scales with song duration and the number of tracks. The engine keeps whole stems in memory to support editing, noncausal reverse tails and linked mastering. It has no DAW plug-in or live MIDI audio path. The basic arranger writes short forms with a limited set of phrase rhythms. Its suggestions benefit from listening and editing. Repeated strumming can expose the two-bar source. The original player models slides and hammer-ons. The new player also has four recorded gestures. The harbor intro is a preserved, pitched recording and should be used over compatible harmony.
