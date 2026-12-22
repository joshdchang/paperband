# The Water Is Rising

An instrumental in D, 34 bars of 4/4 at a nominal 117 BPM. The 8.36-second harbor opening stands outside the bar count. The arrangement, melody and cue points are written by hand.

## The two moments to compare

Open the listening room in a browser. In each study, press A or B as it plays. Neither switch moves the playhead. The same few seconds repeat so you can focus on the landing. Both B takes come from the finished piece. The studies match level in the common passage after the first drop and before the bridge.

**The drop, 0:33–0:47.** In A, the band accompanies the pickup. In B, the last low hit is at 0:37.07, and the rhythm section stops at 0:37.84. A distant guitar call is left hanging. Two picked notes lead into a slide at 0:40.60. When the band returns at 0:41.21 the slide is already reaching B. Listen for how the ear can still place the next downbeat during the gap.

**The bridge, 0:53–1:04.** The high guitar reaches D at about 0:57.28. In A the bass lands on D beneath it, the expected resolution after A. In B the bass moves up by one fret to B♭. That same high D is now the third of B♭ major 7. B♭ was already there in the second chord of the acoustic opening. The bass carries it to C and finally D at 1:01.69 as a bend breaks through. Both versions change the harmony under the same written melody.

**The guitar, 0:56–1:11.** Hear the center guitar, then add the driven pair and the distant call. The full take places the exposed bend against the return to D. Most of the band lets go at 1:09.34. The quieter A starts in the gap, carrying across the return of the acoustic guitar at 1:09.91.

## How to use the idea in another song

First decide what an ear could carry through a missing bar. A rhythmic pickup, a ringing string or a single target note will do. In this piece the first chords are G/D, Gm/D and D. Two D strings keep ringing while a middle voice moves B, B♭, A. The melody borrows the same fall. One time, change the space under the line. The next time, keep the line and choose a bass note that gives it another meaning. Let the biggest sound arrive on the eventual resolution. This leaves room for a final, very quiet surprise.

In *Feels Like* around 0:23–0:41, the vocal phrase has already picked up before the low end lands. Near 1:45–2:00 a higher, more urgent line carries the music into a much wider section. *Keep Driving* gives a useful reverse example when the accompaniment drops away around a continuing phrase. *Past Crimes* lets short electric guitar hits announce the larger sound. Here the instrumental lead has to carry the phrase by itself. No reference audio or vocals are part of the production.

## Write another performance

Start with a copy of [the score](../examples/rising.json). The hand-written [chart](../tools/rising.py) generates the example JSON. Running the chart again overwrites the example. The two listening alternatives are score edits in [turns.py](../tools/turns.py). Only scores that set `director` to `tide` use this ensemble. Set `lead` to `electric`.

- Time is in quarter notes. Beats for notes, bows, calls, rides and transitions are global. Bar 1 starts at beat 0. In each bar, `accents` and `cut` use local beats from 0 to 4. The clock interpolates a common change of tempo for every player.
- A bar takes a chord, optional voicing, bass root, energy and section. A sounding bar starts with an accent at zero. Further accents are at least 0.16 beats apart and precede the cut. A missing accent list defaults to 0, 1.5, 3 up to the cut. The players can leave some accents unplayed. Mark a silent bar with pattern `rest` and an empty accent list. `cut` damps the acoustic and driven guitars and releases bass and percussion. The written lead, bowed notes, calls and the shared effects may carry across the stop.
- `shore` and `ebb` keep the rhythm section out. `verse` adds a soft kick and bass, then a small hand sound. `rise` introduces the low toms and the driven pair. `breath` is a single ensemble hit. `flood` adds the half-time backbeat. `crest` opens the room mics and adds upper kit detail. In this director the section and accents determine the groove. The older mode still reads `groove`.
- In addition to the ordinary touches in the [score guide](Score.md), `mute` damps the string, `hang` presses into a held note and `accent` adds drive to the attack. `slow`, `quick`, `fall` and `cry` play recorded gestures. The pitch is the arrival note. Give a gesture enough space to reach it. Large transpositions change its speed as well as its pitch.
- A `turns` entry like `[64, "edge", 2.52, -23.8]` takes the upcoming electric sound at beat 64, excites a room with it and reverses the tail over 2.52 beats. The last number sets the loudest short RMS window in dBFS. The envelope ends just before the incoming attack. Use this field in place of the older `swells` list.
- `rides` maps a track name to increasing pairs of beat and gain in dB. The tracks are guitar, lead, edge, bass, drums, distance, strings, reverse and room. `mix` adds a static offset to any track. The stereo prints already contain automation. Soloing a source in the listening room leaves out its shared room return.

## Rebuild

From the engine directory, run the following commands. The first command installs the environment and builds the native library. Rendering uses the supplied banks offline.

```sh
./studio setup
./studio render examples/rising.json -o build/rising/print
PYTHONPATH=. .venv/bin/python tools/turns.py
PYTHONPATH=. .venv/bin/python tools/room.py
```

The room is written to `build/rising/Listening-room.html`. It contains all the audio it plays. The master is a separate file. Use the FLAC stems for production. Their unity sum feeds the same final bus as the master. To reconstruct it from Python use `soundings.engine.print_mix(total, score["target"])` on a 48 kHz float32 stereo sum. The MIDI contains seven guide tracks including a tempo map and section markers. The guitar bends, speaker interaction and room are in the audio.

The renderer is an offline sampler with modeled processing and a finite library of attacks. A long recorded gesture sounds distinctive if repeated frequently. Its timing and pitch are linked. The complete arrangement is an example of authoring for the engine. The `new` command still drafts simpler arrangements.
