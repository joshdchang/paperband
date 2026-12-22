# The Water Is Rising · Take II

Instrumental, 2:25. The first downbeat falls 8.36 seconds into the file. A 117 BPM pulse flexes slightly with the performance. The low D is the point of reference. Listen for the middle of the chord moving B–B♭–A over that D. The electric melody, a retuned ship horn and the bowed strings each get a turn at carrying it.

## Follow the song

| Time | What changes |
| --- | --- |
| 0:00 | The water and two pitched ship calls widen. Rigging starts to tick in the distance. |
| 0:08 | A close steel string breaks through the swell. The low D rings across the first chord change. |
| 0:16 | The kick takes over the pulse. Bass plays every other beat. |
| 0:38 | The backing falls away. A high call and the start of the electric line carry the count. |
| 0:41 | The guitar is already sliding when the rhythm section arrives. The bass now pushes ahead into the beat. |
| 0:58 | A second verse takes the place of the old bridge. The guitar trails off to let the acoustic answer. |
| 1:22 | The same refrain arrives with a shorter pickup. |
| 1:39 | The kit drops out. B♭maj7, Cadd9 and D give the sustained D a different role on each chord. The opening swell returns three semitones higher. |
| 1:55 | A second long slide calls in the final refrain. The upper line stretches out over familiar bass changes. |
| 2:11 | The band releases together and the opening chords ring out by the water. |

## Listening room

Open the companion HTML locally. On **The band**, solo *Rigging* and *Drums* together to hear how the knock becomes part of the beat. On **The drop**, switch between the previous master and this one during playback. Both excerpts are matched for loudness after the landing. **The bridge** separates the close instruments and room from the distant layers, then plays them together. The previews are compressed. Use the WAV for the final mix.

## Editing

The session archive includes 11 aligned stereo 48 kHz, 24-bit FLAC tracks. Line them up at zero with stretching disabled. Their sum is the mix before mastering. The room return is shared. Import the tempo map and markers from the MIDI sketch if useful. The guitar slides, touch, response of the amp and field recordings are in the audio.

For the complete instrument use the Soundings source archive. Run these commands from its root with Rust, Python and FFmpeg installed.

```sh
./studio setup
./studio render examples/rising-ii.json -o build/take2/print
```

To rebuild the optional comparison room, also render the earlier arrangement.

```sh
./studio render examples/rising.json -o build/rising/print --no-stems --wav-only
.venv/bin/python -m tools.room_ii
```

The [chart](../tools/longplay.py) writes [the score](../examples/rising-ii.json) when run as a module. Save variations under a different filename. The score opts in to the new parts with `"director": "tide"`, `"lead": "electric"` and `"performance": "live"`. The name refers to the performance model. The guitars use individually sampled notes, slides, hand sounds and processing. There is no singer.

## Score cues

Positions and durations are quarter notes. Levels are in dB. Cues may ring beyond the last bar into the tail. The two new tracks are **shore** for rigging and wind, and **horizon** for sustained tones and selective echoes. The room, string and distance tracks remain separate.

| Key | Fields, in order | Action |
| --- | --- | --- |
| markers | beat, label | Places a named marker in the MIDI guide. |
| field | beat, source, length, level, pan | Plays mast, dock or wind. Negative beats are available for the opening. |
| pedals | beat, pitch, length, level | Holds a low bowed note across moving harmony. |
| echoes | beat, from, to, length, level | Bends a horn partial and guitar harmonic in sympathy. |
| glass | beat, pitch, length, level | Plays the tail of a piano note in both directions. |
| memories | beat, length, level, semitones | Brings the opening swell back at a new pitch. |
| resonances | beat, level | Carries the B–B♭–A line in the ship call. |
| answers | beat, level | Places a picked acoustic response in a gap. |
| trails | beat, length, level | Sends a phrase of the electric lead into a longer, drifting reflection. |

The answers and resonances were written for this piece in D. Edit the notes in **soundings/wharf.py** before using those two cues over unrelated harmonies. The electric player can join consecutive slurred notes with one attack. A *lean* approaches the note from below. A *bend* gives a sustained note a larger pitch arc. Place the occasional bend at a phrase boundary so a change of chord can answer it.

[Recording credits](../CREDITS.md)
