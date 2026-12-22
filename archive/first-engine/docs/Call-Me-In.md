# Call Me In

The Water Is Rising, arranged for a voice. D major, 106 BPM, just over two and a half minutes. The home movie is the thread through the song. There are six minutes of water on a tape. The person operating the camera is missing from the picture. In the blue after the recording, you hear them call you home.

## Try one phrase

Open the downloaded Call-Me-In.html in a browser. Try the first two lines after four taps. The opening tone is the starting pitch. Hum first and then try the words. Save a short take before committing to the key. The low note in “frame” and the high note in “call” should both feel easy. The studio guide spans G3 to F♯4. The four practice choices run from G through B♭ and D to F. Singing an octave away from the piano works too.

The room plays offline. Headphones keep the music out of the microphone. Allow microphone access only when you want to record. The WAV contains unprocessed mono samples at the browser audio context rate, including the count-in time. Browsers and input hardware can add latency. Check against the first consonant before editing. The tab holds takes in memory until you save the WAV files. A phone voice memo and the guide on a second device also work.

## The record

The stereo strum keeps a single gesture through the first four bars. The electric pair takes over on “wrote”. The larger hand plays the chord, and the other answers on the treble strings. The pickup “I wanna” leads into three different arrivals on the same tune. At the last return the band holds out until “call”. The distant sliding sound can come back in the spaces between sung lines.

The session has 12 stereo mix tracks followed by the pitched piano guide. All are 24-bit FLAC at 48 kHz. The stems share a single trim and sum before the stereo bus. The stereo WAV includes the final bus. The MIDI guide has sung syllables and markers at their elapsed times on a 106 BPM timeline. Align the start of each file to zero. The first acoustic downbeat is at 8.36 seconds.

## Build from source

From the Soundings directory, install the dependencies with the setup script and put FFmpeg on the path. Use the commands in order.

```sh
./studio setup
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -m tools.call.line
.venv/bin/python -m tools.call.record all
.venv/bin/python -m tools.call.practice
.venv/bin/python -m tools.call.room
```

The output is in build/vocal. The practice room, MIDI and timing file are ready after the last command. A complete record pass regenerates the raw players. For mix-only revisions after that you can omit the all argument. The practice pass makes fresh piano performances for each key, shifts the pitched parts and leaves drums and shore sounds alone. D uses the original studio backing.

To print the two-page sheet, run tools/call/sheet.py with a Python environment containing Playwright and an installed Chromium. Pass a Chromium executable path as the first argument if needed. After printing, run the following command to make and verify the stems and both archives.

```sh
.venv/bin/python -m tools.call.session
```

To revise the melody, edit the shared hook or the verse and bridge material in tools/call/line.py. Each syllable takes one onset and one pitch. A trailing hyphen joins syllables into a single displayed word. If you change the number of lines, update the section boundaries in tools/call/room.py. Run the build again to keep all audio and cues together.
