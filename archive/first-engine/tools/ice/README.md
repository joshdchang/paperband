# Cold Enough

The opening puts a high bend behind a short phrase. The band pulls back at 0:08 so the melody can enter. The same question gets a different response at each chorus. The first one brings in the low end with the acoustic. The second one holds the rhythm section back a bar. The last one leaves the first few notes hanging, then doubles the backbeat. The last change from D major to D minor recalls the chord under “got to me” in the bridge.

## How the instrument test works

In the previous comparison, **Model** used time-varying pitch, harmonic amplitudes and stereo cues extracted from the piece being reconstructed. **Matched** adjusted local spectral magnitudes repeatedly against the accompaniment estimate. Both systems could lean on the decisions a musician and a producer had already made.

Here the source of truth is the new score. Two pick hands play fretted notes, with contact speed, sweep direction, pressure, fret interference, hammer-ons and shared strings. Previously struck strings can ring until a hand stops or hits them. The kit and bass share a kick pattern. The acoustic, electric, slide, bass and kit share a saturating amp return. The piano guide has its own fader. Its note placements follow the lyric rhythm. Neither master loads a singer, a user take, a source recording or a time map of another song.

### What transferred

The guitar uses a table of pooled string properties estimated from a short acoustic passage in Paper Teeth. The kit has fixed parameters informed by measurements of percussion. One additional calibration estimates how much energy typically remains in three bands after the pick crosses the strings. The production table contains six numbers. The correction changes only the body of an attack and keeps both stereo channels linked.

I first tried predicting the decay from just the first 24 ms. It had little benefit. The revised comparison evaluates all candidates at 92 and 139 ms after each detected attack, relative to the first 24 ms. Each target uses a 24 ms window. I used the mean absolute error in dB across the three bands and two target times. Each row keeps that song out of the calibration for that row. The last row uses the same two-song fit as the third.

| Excerpt | Attacks | Fixed falloff from attack | Regression at 24 ms | Regression at 64 ms | Fixed falloff from settled energy at 64 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| War | 70 | 2.04 | 2.00 | 1.22 | 1.06 |
| Paper Teeth | 125 | 1.92 | 1.90 | 1.34 | 1.28 |
| Something You Keep Around | 35 | 2.88 | 2.99 | 1.92 | 1.83 |
| Past Crimes | 15 | 3.76 | 3.35 | 1.64 | 1.23 |

The last column won. The model in the song uses the medians from War and Paper Teeth. It predicts from the synthesized guitar's own settled energy between 40 and 64 ms. The offline processor compares this with the synthetic decay and nudges it partway toward the prediction. The feature windows are bounded. Onset selection and gain application have lookahead.

The improvement mostly comes from observing the sweep. This is a small development comparison, with overlapping instruments and incomplete isolation. Test passages informed model selection. It cannot measure a listener's preference, the realism of an entire strum or how well someone wrote the part. Some detections may be other instruments.

### Piano

The isolated key calibration uses two dynamics at eleven pitches to estimate the amplitudes and decay rates of short and sustained modes, plus string stiffness. For the development check I left out MIDI pitches 54, 63 and 72 together. I compared the relative amplitudes of the first ten harmonics at five times to a median profile per velocity, with a −45 dB floor. Interpolation helped most on F sharp 3. It was worse on soft C5 and effectively tied on the louder D sharp 4. The print uses all eleven calibrated pitches and generates its own oscillators, detuned unisons, hammer and key noise.

Piano source measurements came from Salamander Grand Piano V3 by Alexander Holm, retuned by Markus Fiedler, under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). See [source and edits](../../assets/keys/README.md).

### Next experiment

Record or license isolated performances of several players doing the same simple moves at different tempos and intensities. Hold out entire players and pieces. First compare a single sustained chord, the second strum over ringing strings, and the move to the next chord. Keep note choice and loudness fixed. Then compare a written part with and without a shared timing and accent plan for bass and drums. Reserve a final group for blind listening after the design is fixed. A melody and its form need their own listening test, including how the return feels after a full verse.

## Reproduction in Soundings

Use the project Python environment and the built native DSP kernel. Run from the Soundings root. FFmpeg must be on PATH for export.

```sh
set -eo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for part in maple pick foot call lake felt mix export
do
    python -m "tools.ice.$part"
done
python -m unittest tools.ice.maple_test tools.ice.skin_test tools.ice.check_test
```

The three small NPZ files alongside the score contain calibration parameters. Recalibration is optional. The guitar measurements require the locally supplied recordings and vocal-isolation estimates. The piano measurements use the local isolated key bank.

```sh
python -m tools.ice.maple_analysis
python -m tools.ice.pick --fit
python -m tools.ice.hammers
```

The calibration checks are in lab/ice/decay-check.json and lab/ice/hammers.csv. The delivered session is under Downloads/Cold-Enough. The earlier singer experiment is separate from the render sequence.
