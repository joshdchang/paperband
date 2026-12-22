# The Water Is Rising · Take III

An instrumental in D, 2:25. The acoustic guitar enters at 8.36 seconds. The pulse settles around 117 BPM and moves slightly with the phrasing. The upper line of the chorus begins A–A–B, D–A–F♯, E–C♯. Try tapping the first three notes, then singing the leap up from A to F♯. The electric guitar plays an answer an octave lower.

## Listening

| Time | Listen for |
| --- | --- |
| 0:08 | The horn decays through the first stroke. The acoustic player's low D carries the change from G to G minor. |
| 0:16 | A piano takes over. The snare lands once per bar, and the bass moves between the drum hits. |
| 0:33 | The strings climb while the bass moves from E to D to G. A short G minor chord cuts the band off. |
| 0:41 | The melody lands on D, falls to A and leaps to a high F♯. The F♯7 chord under the next line pulls the music into B minor. |
| 0:49 | The backbeat doubles. Two electric parts answer the piano. |
| 0:58 | The guitar gets a four-bar tune that will return at the end. |
| 1:06 | The second verse starts without the beat. The electric picks up the second half of the piano line. |
| 1:26 | The second chorus starts without the first big stop. |
| 1:43 | The band leaves D hanging over B♭maj7 and Cadd9 before the bass finds D. The harbor returns higher. |
| 1:54 | The piano picks up the hook. The rhythm section waits until the high note at 1:56. |
| 2:11 | The slide comes back. The piano takes the opening three notes, then settles on D. |

The companion listening room groups the fourteen tracks into eight faders. **Opening**, **Verse** and **Chorus** switch between Takes II and III at the same point in each phrase. Their volumes are matched within each excerpt. Use the WAV for the full master.

## Session

The stereo FLACs are 24-bit, 48 kHz. Place them all at zero with automatic stretching off. The sum is the mix before mastering. The MIDI file includes the tempo map, chord labels, section markers and performance guides. Use the audio for the slides, tuning movements, pedal tails and room sound.

| Fader | Files in stems |
| --- | --- |
| Piano | piano |
| Bowed melody | bowed, strings |
| Electric pair | lead, harmony |
| Acoustic | guitar |
| Driven guitars | edge |
| Bass | bass |
| Drums & rigging | drums, shore |
| Water & space | distance, horizon, reverse, room |

## Rebuild

Unpack the separate Soundings archive. From the folder containing the studio launcher, with Rust, Python and FFmpeg available, run the following.

```sh
./studio setup
./studio render examples/rising-iii.json -o build/surge/print
```

For the optional comparison room, render the previous version as well.

```sh
./studio render examples/rising-ii.json -o build/take2/print --no-stems --wav-only
.venv/bin/python -m tools.room_iii
```

The [score](../examples/rising-iii.json) is editable. Save your changes under a new name. Running the [arrangement](../tools/rising_iii.py) as a module regenerates the example. The opening comes from [the revised first four bars](../tools/shoreline.py).

The live score accepts **piano**, **bowed** and **harmony** parts. Each row gives onset in quarter notes, pitch, duration in quarter notes and level in dB. List rows in time order. Piano notes can overlap. The bowed line uses connected bow changes for close notes. Harmony drives a second electric performance.

A bar's optional **kit** has separate **kick** and **snare** lists of beat offsets and a **bass** line. Write the bass as offset, MIDI pitch, duration and level trim. Notes must fit before the cut. A beat with a kick and bass together gets a low-frequency phase check. An independent bass pickup preserves its own attack.

For the harbor, **harbor_join** set to **ring** leaves the original decay intact and lets the acoustic player supply the first attack. **cut** recalls the earlier stop and reinforced strum. The optional **master_gains_db** pair recalls the trims before and after bus compression in place of automatic loudness matching. The opening-only study uses that setting. Take III uses automatic matching.

[Recording credits](../CREDITS.md)
