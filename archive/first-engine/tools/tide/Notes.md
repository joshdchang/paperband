# All the Birds Go White

A score for six strings, a moving surface of water and a voice. The two stereo prints are instrumental. Melody includes a pitched performance of the words. Instrumental leaves that space free for a singer.

## First take

Open Sing.html in a browser, select Hook, then choose Listen. Try it plays the example and four taps and waits through a silent answer. Record does the same and captures the answer from your microphone. Save the WAV before leaving the tab. The page has no server, account or upload step. Use your phone’s voice recorder after listening if a file viewer blocks mic access.

Start gently on “You move”. Keep “and all the” quick. Land on “birds” with the band. Leave a little air between “white” and “all at once”. One phone take is enough to try the key.

## Session

F major, 106 BPM, C3–A3 in the guide. Everything begins at zero. Import the stereo tracks at 48 kHz without stretching or normalizing them. The first acoustic downbeat is at 8.36 seconds. The MIDI melody uses the same performance times, with lyric events at 960 ticks per quarter on a fixed tempo grid. The JSON includes the exact time of every syllable, the chord changes and the shared stem gain.

The first 12 tracks together give the instrumental before stereo compression, tone shaping and final peak control. Track 13 carries the melody. The muted gap in the second verse leaves space for the piano on track 10. The high sliding guitar and the short replies are on separate tracks. The final stereo instrumental can also be used on its own.

## Source build

The source edition contains the score, Python renderer and Rust kernel. It uses no recorded instrument files. The strum in the first four bars comes from six modeled strings. Fretting changes, picking direction and the carry of common notes determine which strings remain in motion. The body transfer models the port, back, top, braces and nearby reflections. Each electric pickup weights the modes by its location along the string. The soft melody instrument, drums, shore, slow pad and sliding tones are generated from oscillations and filtered noise. A reversed copy of a freshly modeled chord feeds the recurring swell.

Use Python 3.12, Rust with Cargo, and FFmpeg with MP3 encoding on the executable search path. From the extracted source directory run the following.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cargo build --offline --release --manifest-path native/Cargo.toml
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -m tools.tide.render
.venv/bin/python -m tools.tide.room
```

The output is under build/tide_v. The first command after the export creates the prints, exercise, stems and timings. The last creates the local singing room and melody MIDI. The cache contains only generated material. Rebuild the whole piece after editing the notes, player or synthesis. For mix changes alone, add --mix-only to the render command.

The played fingerings and body response are in strings.py. Player movement is in player.py. The words and melody share timing in lines.py. The repeated fragment is FIGURE. The long answers, upper strings and felt hammers are in answer.py. The opening and its later appearances are in air.py. The files pulse.py and mix.py contain the rhythm section and level changes.

Optional PDF printing uses Playwright for Python with Chromium. Once they are installed, run tools/tide/sheet.py with Python. You can supply a Chromium executable as the first argument.
