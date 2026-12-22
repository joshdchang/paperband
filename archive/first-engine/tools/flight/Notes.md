# All the Birds Go White · Take II

F major, 106 BPM, 4/4. Everything here comes from the score, seeded noise and instruments built in code. No microphone recording or reference audio supplies any part of the sound.

## An alternate chorus to try

Chorus-Experiment has four ten-second passes over exactly the same backing. First comes the sustained guide. At 0:10 a short, dry instrument plays the same notes. At 0:20 that instrument tries a different melody with the same lyric. At 0:30 you get the backing alone. The first five syllables of the new version all sit on A3. “Birds go white” jumps up, then falls D4, C4, G3. “All at once” uses the same rhythm. “First one turn” brings back the original three notes a little sooner.

Try-It-Lower gives you just the proposed line three semitones lower, C♯3 to B3. After four taps, echo the line into the quiet. Come in at 0:10.55.

> You move  
> and all the birds go white  
> all at once.  
> I never see the first one turn.

The alternate is a writing test. The full mix, MIDI, interactive page and stems retain Take II.

## Listening

In One-Hook-Four-Ways, each pass takes six seconds. First, eleven evenly paced syllables. Next, the same pitches with the actual rhythm and dynamics. Then the opening chorus, followed by the last. All four have the same loudness target.

The words are “You move / and all the birds go white / all at once.” Let the three short words fall away together. On the last pass the leap into “birds” stretches to an octave and “white” comes down instead of reaching higher.

At 1:52 the ferry comes into view. The little figure on “by the inch and a half” climbs the second time. The high G on “opens” passes into the opening of the chorus. Leave a breath there. The band comes back under the second line.

## Session

Import the 18 stereo FLAC files together at time zero, 48 kHz, 24-bit. Leave time stretching off. Keep the stereo tracks centered at unity gain. The first metered downbeat is 8.360 seconds in. The clock breathes in places. The MIDI starts at file zero and includes the intro and the performed timing.

Tracks 01 through 16 make the backing. Add 17 for the harmony guide and 18 for the main melody. These instrumental guides can be muted when you sing. All stems use one shared gain before final mix processing. Their sum leaves headroom. The released mixes also have stereo bus processing and loudness adjustment. The file gain.txt gives the linear scale already applied to the stems.

Melody.mid contains the line, markers and syllables. Cues.json gives each syllable's start and end in seconds, text and MIDI pitch. Sing.html works locally. Open it in a browser. Listen first or choose Try it. Record needs microphone permission. Save the WAV before closing the page.

The full melody covers C3 to G4. The first hook covers F3 to E4. A second hook in C covers C3 to B3. The lower key is a short range check. Try it gently and skip any pitch that hurts. In Hook-in-F-and-C, listen in F, wait four taps and echo it into the quiet. The exercise repeats in C at 0:16.

## Rebuild from Source.zip

Extract the source to a new directory. Use Python 3.12, a Rust toolchain with Cargo and FFmpeg with libmp3lame on PATH. Run the following in that directory on Linux. The exact Python package versions used for this render are in requirements-tested.txt.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-tested.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cargo build --release --offline --manifest-path native/Cargo.toml
cargo test --offline --manifest-path native/Cargo.toml wire::tests
python -m unittest tools.flight.test_music
python -m tools.flight.render
python -m tools.flight.room
python -m tools.flight.study
python -m tools.flight.audition
```

The mixes and practice files land in build/flight/Second-take. The stems and guide go in build/flight/studio. For a mix-only change, use `python -m tools.flight.render --mix` on a completed build and run room and study again. For changes to notes or instruments, do a full render. To typeset the included lyric sheet again, optionally install Python Playwright and its Chromium browser, then run `python -m tools.flight.sheet`.

Edit melodic placement in tools/flight/score.py, the performance in lyric.py, the fretting and strumming in hands.py and the orchestration in ensemble.py. Wire motion and pick contact live in native/src/wire.rs and tools/flight/wire.py. The shared clock and backing instruments live in tools/tide. This is an offline production engine.
