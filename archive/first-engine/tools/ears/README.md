# Ears: how far our acoustic guitar is from a recorded one

The agents building the guitar cannot hear. This folder measures the distance
between our rendered acoustic guitar and real recorded acoustic guitar, checks
that the measure moves for the right reasons, and works out what makes ours
different.

Short answer, measured on 21 Dec 2026:

- **The measure is trustworthy as a "does it sound like this guitar on this
  microphone?" detector, and for ranking changes against each other.** Level,
  sample-rate path and mono summing leave it exactly at the floor. Every kind of
  known damage moves it in step with how bad the damage is. It is **not** a
  measure of "real in general". GuitarSet is one guitar, one room and one mic,
  and some of the distance is "a different recording chain" (see *What it cannot
  separate*).
- **Our guitar is far from real.** Playing GuitarSet's own notes and timing
  through our engine gives 63 on the CLAP scale (MMD x100), against a
  real-player-vs-real-player floor of 6.5 (about 10x). On MERT it is 22 against
  4.7 (about 5x). That matches what real guitar sounds like through a 32 kbit/s
  MP3 or with noise 20 dB down (CLAP), or with a 2 s reverb added (MERT). The
  sketches score 52–89 (CLAP) and 41–70 (MERT) per file, and the Cold Enough
  acoustic stem 80 / 57.
- **The notes and the playing are not the problem; the sound is.** Giving our
  engine the real player's exact notes, strings, timing and dynamics barely
  closes the gap: CLAP 64 → 63, MERT 34 → 22. At the single-note level our notes
  sit within the spread of five other real guitars and recording chains.
- **About a quarter to a third of the gap is the recording around the
  guitar**, not the string model. It comes from the room rumble real rooms have,
  the low-end balance, and our 1.3 s room. Fixing those three closes 23% (CLAP)
  and 36% (MERT) of the gap. Adding per-note brightness variation on top of
  that brings CLAP to 30%. **The remaining two thirds did not respond to any
  single per-note property** I could change: attack brightness, rise time,
  pick and hand noise, note-to-note brightness variation, high-partial decay,
  beating, pitch glide, release, body plate. Each of those changes moved its own
  measurement onto the real value and left the embedding distance within ±5%.

## Running it

```sh
cd /home/t3code/Music/Soundings
.venv-ears/bin/python -m tools.ears.score build/sketch --glob '*-guitar.wav'
.venv-ears/bin/python -m tools.ears.score "lab/listen/Tracks/01 Acoustic.flac"
```

For each file, and for a folder pooled, it prints:

| column | meaning |
| --- | --- |
| `MMD` | RBF-kernel distance (squared MMD x100; 0 = same, 200 = disjoint) of the file's 5 s windows to 716 GuitarSet windows |
| `floor med/p90` | the same distance for a held-out real player's windows (same count) against the other five players, over 200 draws |
| `x floor` | MMD divided by the floor's 90th percentile. At or below 1 means the measure cannot tell it from a different real player |
| `P(ours)` | probe probability that a window is our engine. It saturates (see Validation); use it as a yes/no only |

The first run downloads CLAP and MERT weights into `.hf-ears/`, about 1 GB.
Embeddings are cached by content hash under `lab/ears/cache/`, so a re-run costs
only new audio. It runs at 4 threads.

The full pipeline, for when the engine changes:

| step | command | environment |
| --- | --- | --- |
| render GuitarSet scores through our engine | `python -m tools.ears.render --kind comp` (and `--kind solo`) | project `.venv`, `PYTHONPATH=$PWD/lab/birds-vox/deps:$PWD` |
| render a causal variant (every 2nd comp take) | `build/ears/run-variants.sh <variant>` | project `.venv` |
| window, match, embed | `python -m tools.ears.collect real ours sketch damage` · `... notes` · `... impose` · `... variant:<name> --every 2` | `.venv-ears` |
| validation tables | `python -m tools.ears.validate --models clap,mert,mfcc` | `.venv-ears` |
| paired signal diagnosis | `python -m tools.ears.diag [--variant v --kind comp]` | `.venv-ears` |
| causal ranking | `python -m tools.ears.causes` | `.venv-ears` |
| note spectra vs other guitars | `python -m tools.ears.spectra` | `.venv-ears` |
| texture, top-octave test | `python -m tools.ears.texture`, `python -m tools.ears.bandtest` | `.venv-ears` |

Disk: `build/ears/r2/` holds about 25 GB of renders (360 base takes and 30
variants × 90 takes, 24-bit 48 kHz stereo). Embeddings are keyed by audio
content, so the variant folders can be deleted once embedded. `.hf-ears/` holds
1.9 GB of weights, `.venv-ears/` 1.5 GB.

Results land in `lab/ears/`: `validation.json`/`.txt`, `causes.json`/`.txt`,
`diag-*.npy`, `spectra.json`. Renders go to `build/ears/r2/<variant>/`.

## Method

**Real reference.** GuitarSet ([assets/guitarset](../../assets/guitarset/README.md),
CC BY 4.0): 6 players × 30 lead sheets × comping and solo takes, recorded with
one microphone. Up to 2 playing 5 s windows per take give 716 windows.

**Ours, matched.** `render.py` plays each GuitarSet take's annotated notes
through `tools/ice/maple_voice.render_hand` and the sketch engine's mix chain
(copied from `tools/sketch/engine.py`; nothing in `tools/ice` or `tools/sketch`
was edited). It uses the same string per note, the same onsets and the same note
ends. Loudness per strum comes from the real take's level at each attack, and
up/down from the order the strings were struck. Real take and render are cut at
the same moments. The difference is the sound, not the part. 360 takes,
716 windows.

**Ours, as is.** The 12 sketch guitar stems in `build/sketch/*-guitar.wav` (the
brief said six; there are twelve now) and `lab/listen/Tracks/01 Acoustic.flac`.

**Matching, so the measure does not hear trivia.** Mono (stereo averaged),
44.1 kHz (ours resampled from 48 kHz), 5 s windows, each loudness-normalised to
−23 LUFS.

**Embeddings.** Three models that heard different training data:

- CLAP (`laion/clap-htsat-unfused`, 48 kHz, general sound and music, contrastive with text);
- MERT (`m-a-p/MERT-v1-95M`, 24 kHz, self-supervised on music; mean over time of all 12 layers, concatenated). Its remote code ignores `output_hidden_states` under transformers 5, so the layers are read with forward hooks;
- a plain MFCC baseline (mean/std of 20 MFCCs and deltas).

AST (AudioSet) is wired in `embed.py` but was **not run**. At about 2.3 s per
clip on this shared host it did not fit the CPU budget.

**Distance.** Features are standardised with the real set's statistics. The
primary distance is unbiased squared MMD with an RBF kernel, bandwidth fixed
per model at the median real-to-real distance. I tried KID (cubic polynomial
kernel) first. A few far outliers dominate it (sketch KIDs of 1e5 against a
floor of 300), so it is kept only in `metrics.py`. A Fréchet distance on 16 PCA
dimensions is in `validation.json`.

**Floor.** For each player, that player's windows against the other five
players' windows. This is the real-vs-real distance between *different players*
on *the same guitar, room and mic*.

**Probe.** Logistic regression (C = 0.1) on standardised embeddings, with folds
grouped by take so a take and its render never sit on both sides.

## Validation

### Does the measure ignore trivia and track damage? (30 comp windows, one per 6th take)

The clean set's distance to the other players is 12.3 (CLAP), 6.9 (MERT) and
9.5 (MFCC). It is higher than the all-player floor because it uses fewer
windows. Damage is applied before loudness normalisation.

| change | CLAP | MERT | MFCC |
| --- | ---: | ---: | ---: |
| gain −12 / +12 dB | 12.3 / 12.3 | 6.9 / 6.9 | 9.5 / 9.5 |
| 44.1 → 48 → 44.1 kHz | 12.3 | 6.9 | 9.5 |
| MP3 128 / 64 / 32 kbit/s | 14.3 / 51.8 / 58.5 | 6.9 / 7.1 / 13.1 | 9.8 / 10.1 / 11.6 |
| Griffin-Lim phase rebuild, 64 / 16 / 4 iterations | 12.8 / 14.2 / 22.3 | 9.1 / 9.6 / 14.9 | 9.4 / 9.4 / 9.5 |
| percussive part removed (HPSS margin 1 / 2 / 4) | 33.6 / 48.9 / 57.5 | 11.6 / 14.8 / 18.4 | 20.7 / 26.9 / 32.1 |
| low-pass 8 / 4 / 2 kHz | 54.9 / 70.8 / 68.7 | 9.1 / 17.9 / 30.1 | 9.5 / 36.3 / 44.4 |
| pink noise at 40 / 30 / 20 dB SNR | 23.0 / 40.6 / 62.1 | 8.9 / 14.5 / 25.9 | 12.7 / 26.9 / 58.0 |
| diffuse reverb RT 0.4 / 1.0 / 2.0 s | 19.5 / 30.1 / 39.8 | 12.1 / 18.2 / 22.6 | 17.4 / 34.9 / 49.6 |
| our matched renders, timing snapped to a 150 ms grid (vs unsnapped) | +8.8 | +3.8 | – |

What this shows:

- Level and sample-rate path leave all three exactly at the clean value, with probe AUC 0.50.
- Every damage type grows with severity. The one exception is CLAP on low-pass, which saturates at 4 kHz (70.8, then 68.7 at 2 kHz).
- The two pretrained models hear things MFCC statistics cannot. MFCC barely moves for Griffin-Lim phase smearing or 64 kbit/s MP3; CLAP and MERT do.
- CLAP is very sensitive to the top octave: 8 kHz low-pass alone gives 55. MERT is the more balanced of the two.
- Quantising the matched renders' timing raises the distance, so the measure hears performance timing as well as timbre.

### The probe is a detector, not a scale

A linear probe tells any of these sets apart almost perfectly. Real player vs
the other players gives AUC 0.95 (CLAP), 0.99 (MERT) and 0.92 (MFCC). Even
noise 40 dB down gives 0.98. Ours vs real is 1.000 for every model. So probe AUC
says "different", not "how different". Use MMD for distance. The probe's
average probability is still useful in the causal tests below, where it can fall
from 1.0.

### Real vs real, different instrument and chain (second corpus)

NSynth ([assets/nsynth](../../assets/nsynth/README.md), CC BY 4.0) has single
notes from five other acoustic guitars, each sampled in its own room and chain.
It only has single notes at 16 kHz, so this comparison is at note level:
1 s from the onset, band-limited to 8 kHz. The other sets are 304 isolated
GuitarSet notes, our engine playing those same notes (cut from the matched
renders), and our engine playing 255 single notes at NSynth's pitches and
velocities.

| note-level distance to GuitarSet notes | CLAP | MERT |
| --- | ---: | ---: |
| GuitarSet players 0/2/4 vs 1/3/5 | 3.9 | 3.1 |
| each NSynth guitar (5) | 39.7 – 57.9 | 12.4 – 18.3 |
| ours, same notes in context | 44.2 | 9.5 |
| ours, single notes at NSynth pitches | 59.6 | 11.6 |

Also, NSynth guitars against the other NSynth guitars score 13–32 (CLAP) and
2.5–11 (MERT), and ours against all NSynth notes scores 49.9 (CLAP) and 13.5 (MERT).

So **a different real guitar and chain costs 40–58 (CLAP) and 12–18 (MERT) at
note level, and our notes fall inside that range.** The spectra agree. The
median note spectrum of each NSynth guitar differs from GuitarSet's by 9.4–15.2 dB
RMS across 20 bands from 70 Hz to 5.7 kHz. Ours differs by 5.2 (single notes) and
6.2 dB (same notes in context) (`spectra.py`). **Static tone colour is not what
gives us away.** Single isolated notes in the bottom 8 kHz are not where the gap
is. It is in performance windows: overlapping, ringing, strummed, full-band.

### What it cannot separate

- **This guitar and mic vs "real".** The 5 s reference is one guitar, one room
  and one mic. The measure rewards sounding like that recording. No openly
  licensed second corpus of isolated *performances* (strums, chord changes) on a
  different guitar and room was found under 1 GB. IDMT-SMT-Guitar has acoustic
  takes but is CC BY-NC-ND and 1.27 GB; NSynth is single notes only. So "real vs
  real, different chain" has a baseline only at the note level. Some of what the
  causal tests credit, especially the low-frequency floor and EQ, is "sound more
  like GuitarSet's room". That is a defensible direction (most close-miked rooms
  have that rumble and low end), but it is **unverified** as general realism.
- **Player vs guitar vs session.** Real-vs-real floors mix player and session
  differences: player ID is 0.95–0.99 separable. The floor is therefore
  generous, not tight.
- **Listener preference.** Nothing here is a listening test. It says how far,
  and in which direction, not how much a listener minds.

## Where our guitar sits

Matched scores, the same 716 moments as real (median over the 6 held-out-player folds):

| | CLAP | MERT | MFCC |
| --- | ---: | ---: | ---: |
| floor, real player vs other players | 6.5 (2.6–10.0) | 4.7 (2.4–5.3) | 4.8 (1.9–9.3) |
| **ours, GuitarSet scores** | **63.4** (58.4–64.5) | **22.4** (20.2–24.6) | **45.0** (39.1–49.6) |
| comp takes only: floor / ours | 12.0 / 66.1 | 7.6 / 25.5 | 9.5 / 52.3 |
| solo takes only: floor / ours | 15.9 / 76.0 | 10.4 / 30.5 | 10.2 / 51.3 |
| sketch guitar stems, pooled (63 windows) | 65.9 | 34.5 | 55.5 |

Per file, from `tools.ears.score`. The floor's 90th percentile at 3–7 windows
is 12–19 (CLAP) and 8–12 (MERT).

| file | CLAP | MERT |
| --- | ---: | ---: |
| a-thing-that-size | 89.3 | 68.3 |
| changed-the-door | 84.2 | 48.8 |
| forty-one | 77.2 | 40.8 |
| it-is-june | 51.8 | 50.2 |
| leave-it-running | 59.3 | 41.1 |
| lie-back | 73.6 | 45.6 |
| ruler | 65.7 | 69.8 |
| say-it-down-here | 64.3 | 47.3 |
| somebodys-home | 77.7 | 62.3 |
| stay-till-the-static | 76.8 | 50.0 |
| stay-till-the-static-2 | 75.6 | 59.3 |
| you-can-have | 78.2 | 63.8 |
| Cold Enough `01 Acoustic` (25 windows, 2 guitars; `score` with 12 windows: 77.6 / 52.2) | 80.0 | 57.1 |

Every file is 3–8x the floor's 90th percentile on both models. Fingerpicked and
strummed sketches score alike. The sketches are further from real on MERT than
our matched renders are (34.5 vs 22.4). That extra part is the sketches' own
parts and voicings, which MERT, a music model, hears as different from
GuitarSet's styles. It is a content difference, not a sound difference.

## Diagnosis

### Paired signal measurements (360 takes, real vs our render of the same score)

`diag.py` measures each property in both versions of the same take, at the same
notes. `d` is the paired effect (mean of ours − real, divided by its sd).
"Consistency" is the share of takes where ours differs in the same direction.
"AUC" is how well the measurement alone separates real from ours.

| measurement | real | ours | d | consistency | AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| note-to-note brightness spread, same string and pitch (dB) | 4.2 | 2.0 | −1.89 | 0.99 | 0.98 |
| 4–12 kHz level at the attack peak, relative to full band (dB) | −23.7 | −15.0 | +1.76 | 0.99 | 0.95 |
| attack rise time, −20 dB to peak (ms) | 14.4 | 23.7 | +1.21 | 0.90 | 0.87 |
| pitch at 20–60 ms vs settled (cents) | 0 | +10 | +0.52 | 0.75 | 0.82 |
| partial level wobble around its decay (beating, dB) | 1.07 | 2.24 | +0.57 | 0.82 | 0.81 |
| level between notes, relative to loud level (dB) | −27.5 | −36.6 | −0.75 | 0.84 | 0.79 |
| decay of partials 6–10 (dB/s) | −32.6 | −21.7 | +0.72 | 0.81 | 0.79 |
| envelope modulation at 2–8 Hz (dB share) | −4.1 | −5.2 | −1.07 | 0.86 | 0.74 |
| level drop in 80 ms after a note's end (dB) | 9.0 | 4.8 | −0.67 | 0.74 | 0.72 |
| decay of partials 1–3 (dB/s) | −14.4 | −10.4 | +0.51 | 0.74 | 0.71 |
| inharmonicity B (log10) | −4.11 | −4.24 | −0.45 | 0.69 | 0.64 |
| attack level spread on repeats (dB) | 3.2 | 2.8 | −0.85 | 0.80 | 0.67 |
| steady-pitch spread (cents) | 4.3 | 3.8 | −0.22 | 0.56 | 0.58 |

The quietest 5% of frames show the floor. Real takes have about 20 dB more
energy at 70–110 Hz (room rumble and the body's lowest mode); above 200 Hz the
floors match. Over whole windows, real has more percussive and noise energy:
HPSS percussive share −11.3 dB for real against −14.8 dB for ours (`texture.py`).
The long-term spectrum of ours vs real (comp takes) is −10 dB at 112 Hz, +5 dB
at 280 Hz, −4 dB at 1.1 kHz and +4 to +7 dB at 4.5–11 kHz.

Isolated-note measures (decays, inharmonicity, glide, beating) come from the
115 takes that have isolated notes, mostly solos.

### Causal tests

Each variant changes one thing in our render: an exact source edit on a private
copy of `maple_voice`, with random draws preserved, or a change to the chain.
It is scored on the same 90 comp windows as the unchanged render. The columns:

- **gap%**: the share of the distance from base to floor that the change closes;
- **axis%**: the share of the average real-to-ours offset in embedding space it removes;
- **P**: the probe's mean "ours" probability, where base is 1.00. The probe is trained on other takes.

| variant (what changed) | CLAP gap% | CLAP axis% | CLAP P | MERT gap% | MERT axis% | MERT P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **low_floor + eq_real + short_room** | **23** | **58** | **0.53** | **36** | **48** | **0.59** |
| low_floor + eq_real | 24 | 46 | 0.80 | 21 | 34 | 0.89 |
| low_floor: the real low-frequency room floor, measured band by band | 15 | 43 | 0.83 | 7 | 15 | 0.98 |
| eq_real: static EQ onto the real long-term spectrum | 3 | 4 | 1.00 | 21 | 22 | 0.99 |
| short_room: 0.5 s room instead of 1.3 s | −1 | 14 | 0.99 | 9 | 13 | 1.00 |
| fast_release: notes stop in 15 ms | 1 | 3 | 1.00 | −2 | −1 | 1.00 |
| exact_pitch: real per-note tuning | 1 | −1 | 1.00 | 1 | 3 | 1.00 |
| steady_pitch: no attack glide or wobble | −0 | 4 | 0.99 | 1 | 1 | 1.00 |
| half_split / no_split: beating halved / removed | 0 / −0 | 1 / 1 | 1.00 | −0 / −1 | 0 / 0 | 1.00 |
| no_plate: body impulse response removed | −0 | −0 | 1.00 | −4 | −0 | 1.00 |
| soft_attack: strike modes and pick contact at 30% | −2 | 12 | 0.97 | −2 | 4 | 1.00 |
| bright_var: per-note spectral tilt, sd 3 dB/oct | −2 | −4 | 1.00 | 0 | 6 | 1.00 |
| hf_decay: partials above 1 kHz decay up to 1.7x faster | −2 | 1 | 1.00 | −0 | 1 | 1.00 |
| sharp_attack / no_brush / no_strike / no_contact | −1 to −3 | −22 to 13 | ≥0.96 | −1 to −5 | −1 to 7 | 1.00 |
| more_noise: pick, brush, fret noise x2.5–3 | 2 | −5 | 1.00 | −23 | 3 | 1.00 |
| combo: all per-note fixes at once | −1 | −8 | 1.00 | −20 | 5 | 1.00 |
| dry: no reflections or room | −8 | 13 | 0.98 | −8 | 23 | 1.00 |
| room_tone: steady pink noise 31 dB down | −11 | 55 | 0.53 | −18 | 15 | 0.98 |
| (damage check) quantised: onsets on a 150 ms grid | −15 | −17 | 1.00 | −19 | −1 | 1.00 |

**Interaction: per-note fixes once the chain is fixed.** Measured on the same 90 windows, on top of `low_floor + eq_real + short_room`:

| variant | CLAP gap% | CLAP axis% | CLAP P | MERT gap% | MERT axis% | MERT P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| chain alone | 23 | 58 | 0.53 | 36 | 48 | 0.59 |
| chain + bright_var | **30** | 58 | 0.50 | 34 | 53 | 0.50 |
| chain + soft_attack | 25 | 62 | **0.37** | 26 | 51 | **0.35** |
| chain + all per-note fixes (combo) | 21 | **69** | 0.45 | 26 | 52 | 0.66 |

On a realistic chain, per-note brightness variation adds 7 points of CLAP's gap
and is neutral on MERT. The darker attack makes both probes least sure the clip
is ours (0.35–0.37). On MERT's distance, though, it costs 10 points. The two
read different things. MERT's distance penalises losing the attack, while the
probe's linear direction rewards the darker peak. So the attack needs a
different shape, not just less level.

The per-note variants were checked to see whether they actually moved what they
target (`lab/ears/diag-<variant>.txt`, 90 takes):

- `soft_attack` brought the attack's 4–12 kHz level from −17.1 to −24.4 dB (real −28.2) and the rise time from 23 to 14 ms (real 15).
- `bright_var` brought the brightness spread from 2.2 to 5.1 dB (real 4.4).
- `dry` turned the gaps into silence (−86 dB) and stopped notes 41 dB in 80 ms (real 9).
- So the null results are real nulls. Those properties differ, but the embeddings do not key on them, at least not one at a time and not while the chain is wrong.

Imposing our properties on real windows (30 comp windows) gives the same
picture. The column "share of the real-to-ours offset" is how far along the
average offset from real to ours the change moves real.

| real window with... | distance to real | distance to ours | share of the real-to-ours offset |
| --- | --- | --- | ---: |
| our whole mix chain (EQ, reflections, 1.3 s room, compressor) | CLAP 12.3 → 26.1, MERT 6.9 → 17.3 | CLAP 61.5 → 54.0, MERT 21.3 → 16.6 | 18% / 30% |
| our long-term spectrum | CLAP 12.3 → 17.5, MERT 6.9 → 10.2 | CLAP 61.5 → 58.2, MERT 21.3 → 16.2 | 7% / 25% |
| our body plate | CLAP 13.1, MERT 8.7 | unchanged | ≈0 |
| gaps gated to our silence | unchanged | unchanged | 0 |

Among the generic damages, these make real most like ours: for CLAP, a 2 s
reverb (61.5 → 39.8) and removing the percussive part (→ 42.0); for MERT, our
spectrum (→ 16.2) and a short reverb (→ 17.3). Band-limiting both real and ours
to 8 kHz cuts CLAP's distance from 61.5 to 45.9, so a quarter of what CLAP hears
lives above 8 kHz; MERT is unchanged (21.3 → 21.0).

### Ranking of causes, by measured effect

1. **The recording around the guitar: about 25–35% of the gap, the largest
   thing measured to close it.** Three parts. Real rooms have a low-frequency floor
   (70–110 Hz, 20 dB above ours) under and between the notes: 15% / 7% alone,
   the strongest single change for CLAP. The low-end and treble balance:
   +5 dB at 280 Hz, −10 dB at 112 Hz, +4 to +7 dB at 4.5–11 kHz, giving 21% for
   MERT. And our 1.3 s room against a short natural one: 9% for MERT, 14% of
   CLAP's offset. Together: 23% / 36%, with the probe falling from 1.00 to
   0.53 / 0.59. Our whole chain imposed on real moves it 18–30% of the way to
   ours.
2. **Something in the string-and-body sound in performance that no single
   per-note property explains: the remaining 65–75%.** Plausible components,
   **unverified as causes**, in order of measured paired difference:
   - our attacks are bright at the peak but carry less percussive and noise
     energy overall (CLAP: removing the percussive part makes real like ours);
   - one fixed colour per string, where real hands vary brightness note to note;
   - high partials that ring 1.5x too long;
   - twice the real beating;
   - slow, smeared onsets;
   - a 10-cent attack glide where real is 0.

   Each, changed alone on today's chain, moved its own measurement onto the real
   value and the embedding distance by ≤5%. More hand noise made MERT worse by
   23%: it is the wrong kind of noise, not too little. On a fixed chain, per-note
   brightness variation adds 7 points (CLAP) and the darker attack makes the
   probes least sure. The best combination measured still leaves about 70%
   (CLAP) and 64% (MERT) of the gap.
3. **Content (parts, voicings, style): about a third of the sketches' MERT
   distance (34.5 vs 22.4), almost none of CLAP's.** This is a composition
   difference from GuitarSet's styles, not a realism defect.

## The three engine changes I would make first

1. **Give the mix chain a real room's floor and a natural low end.** The
   measurement: `low_floor` + `eq_real` + `short_room` closes 23% / 36% of the
   gap and halves the probe's certainty. This is the only family of changes that
   closed the gap at all. Concretely, in `tools/sketch/engine.py` `guitar()` and
   the `tools/ice` mix:
   - add a steady low-frequency room floor, the per-band excess in
     `lab/ears/floor-real.npy` minus `floor-ours.npy`, about 20 dB at 70–110 Hz,
     nothing above 200 Hz (the current `air()` in the sketch master is 900 Hz-up
     and too quiet);
   - shorten the room from 1.3 s / 0.74 to about 0.5 s / 0.45;
   - move the long-term balance toward `lab/ears/ltas-real-minus-ours.npy`:
     +10 dB at 112 Hz, −5 dB at 280–355 Hz, −4 to −7 dB at 4.5–9 kHz. These are
     GuitarSet's room and mic, so make them a few presets rather than one fixed
     curve (see *What it cannot separate*).
2. **Re-examine the sustained tone of a ringing chord, not the single-note
   recipe.** The measurement: single isolated notes already sit inside the
   real-guitar spread, while 5 s strummed windows sit at 10x the floor. Nine
   per-note fixes, alone or together, moved nothing. The next probe I would run
   is a *strum-level* comparison: real and ours for the same chord, 0.2–2 s after
   the strum, with the modal resynthesis swapped for real per-partial envelopes
   measured from GuitarSet's hexaphonic pickup recordings (not downloaded here;
   `audio_hex-pickup_debleeded.zip`, CC BY 4.0). That tests directly whether the
   gap is in how strings sum and couple on one body (sympathetic ringing,
   bridge coupling, shared body response) rather than in any one string. The
   paired measurements that point there: 2x the beating, high partials decaying
   1.5x too slowly, and real having 3.5 dB more non-tonal energy across the
   window.
3. **Make the attack darker at the peak but noisier around it, and vary it
   note to note, then re-measure *after* change 1.** The measurement: ours has
   +8.7 dB of 4–12 kHz at the attack peak (AUC 0.95), half the note-to-note
   brightness spread (AUC 0.98) and a 9 ms slower rise; real has more
   percussive energy over the window. `soft_attack` and `bright_var` fix those
   measurements but do not move the distance under the current chain.
   Once the chain is fixed, they start to count. `bright_var` raises the
   share of CLAP's gap closed from 23% to 30%; `soft_attack` brings both probes
   to their lowest certainty (0.35–0.37) but costs MERT 10 points of gap, so
   the attack should be darker at the instant of contact *and* keep a short,
   broadband, percussive component (real has 3.5 dB more percussive energy).
   Concretely, in `maple_voice.voice`:
   - per-note spectral tilt with sd about 3 dB/octave, drawn per pluck;
   - the `strike` family at about 30%, but with a 2–5 ms broadband knock added
     rather than removed;
   - re-check with `tools.ears.causes`.

## Files

| file | what |
| --- | --- |
| `score.py` | the command |
| `clips.py` | loading, matching, windows |
| `embed.py` | CLAP / MERT / AST / MFCC embeddings with an on-disk cache |
| `metrics.py` | MMD, KID, Fréchet, probe |
| `damage.py` | known damage and imposed properties |
| `render.py` | GuitarSet scores through our engine; patched-engine variants; real through our chain |
| `variants.py` | the causal experiments |
| `collect.py` | builds every set under `lab/ears/sets/` |
| `validate.py`, `causes.py`, `diag.py`, `spectra.py`, `texture.py`, `bandtest.py` | analyses |

### Notes on the engine found along the way

- `maple_voice.voice` crashes the modal kernel ("Invalid modal data (-3)") for
  notes high on wound strings: GuitarSet plays low E at fret 14. A partial plus
  the pitch curve crosses Nyquist. `render.NYQUIST` drops partials above 22 kHz
  in the private copy. That fix belongs in `maple_voice`: filter `k` by `f`
  before the tables are built.
- The engine places every partial's frequency deterministically, so the same
  string and pitch always has the same colour apart from ±0.9 dB per partial.
  That is the measured "half the note-to-note brightness spread".
