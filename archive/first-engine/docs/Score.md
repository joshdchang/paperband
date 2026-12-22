# Score guide

For the optional Tide ensemble, see [the performance and transition guide](Tide.md).

A score is UTF-8 JSON. Begin with a copy of one of the three examples. Times in the score use quarter notes counted from zero. Every bar contains four beats. The shared tempo follows the same anchors for every player. Keep the melody in concert pitch.

## Write a phrase directly

```json
{
  "title": "Open window",
  "bpm": 110,
  "feel": "folk",
  "lead": "wood",
  "seed": 81,
  "bars": [
    {"chord":"G", "pattern":"hush", "groove":"none", "energy":0.55},
    {"chord":"D/F#", "pattern":"flow", "groove":"pulse", "energy":0.67},
    {"chord":"Em7", "pattern":"flow", "groove":"pocket", "energy":0.75},
    {"chord":"Cadd9", "pattern":"ring", "groove":"end", "energy":0.52}
  ],
  "melody": [[0,"B4",1.6,0.78,"pick"],[1.75,"A4",0.55,0.6,"slur"],[2.5,"G4",1.3,0.69,"trail"],[4,"F#4",1.6],[6,"E4",0.8],[7,"D4",0.55],[8,"G4",2.4],[12,"E4",2.9]],
  "bends": [{"beat":9.2,"from":"B4","to":"G4","length":4.1,"db":-25}],
  "swells": [8]
}
```

A melody event is `[beat, pitch, length, velocity, touch]`. The last two fields default to 0.68 and pick. Text pitches use a capital letter and octave. You can provide MIDI numbers from 50 through 79. A negative beat of at most two quarters allows a pickup. Use velocity between 0 and 1. Touch can be `pick`, `soft`, `accent`, `slur`, `slide` or `trail`. The different players interpret only the touches that fit their instruments.

## Controls

| Field | Meaning |
| --- | --- |
| bpm | 66 to 178. Start near 110 for the acoustic examples. |
| bars | One to 64. A chord name alone uses a moving strum and full pocket. |
| feel | folk uses the longer fingered bass. pop uses short rounded notes and a different percussion pattern. |
| lead | wood, finger, pick, natural, plain, electric or piano. Wood is the preferred open-string nylon performance. |
| strum | natural, strings or plain. The last two remove the recorded hand or the movement as well. |
| energy | Per bar, 0 to 1. Changes dynamics, attack selection and the balance of the strummed parts. |
| pattern | hush, flow, drive, stop, ring or rest. Ring is suitable for the final chord. |
| groove | none, bass, pulse, pocket, lift, break or end. These determine when the kick, snare, hand percussion and bass play. |
| bed | off, keys, bow or horizon. The bow setting is a sustained guitar texture. Section strings use the separate strings field. |
| intro | none or harbor. The latter carries the original G and B and is fixed at 8.36 seconds before beat zero. |
| capo | 0 to 7. Applies to named rhythm guitar shapes. Use the sounding tonic for the writer. |
| root | Optional MIDI bass note number or pitch per bar. The default comes from the bottom sounding string. |
| voicing | Six MIDI pitches in low-to-high string order, −1 for mute. Custom shapes override named fingerings and include capo displacement. |
| timing_ms | Increasing pairs of beat and cumulative offset in milliseconds. The clock interpolates between them. Use small shifts. |
| levels | Beat and gain in dB for the whole arrangement. Supports a quiet verse without reducing the sound of the player's attack. |
| mix | Gains in dB for guitar, lead, bass, drums, distance, bed, room, reverse and strings when present. Changes affect the corresponding sends. |
| strings | Optional cello and violins parts. Write each as a list of [beat, pitch, length, gain in dB]. |
| bends | Distant electric calls, written with beat, from, to, length and db. A pan value in −1 to 1 places the direct sound. |
| swells | Beat positions for a short reversed pickup made from the upcoming notes. |
| tail | Half a second to eight seconds after the final bar. |
| seed | Changes correlated performance choices. A fixed seed and score reproduce the take. |

## Generate pitches over changes

A recipe can use `write` without `melody`. See [Side Street](../examples/side-street.json). Each phrase has a zero-based start bar, a rhythmic shape and a center pitch. The built-ins are wake, cross, arc, air, tide, lamp, skip and answer. The choice `choose` draws from a feel-dependent set. The writer accepts major, minor, dorian, mixolydian and pentatonic scales. A shared recall label encourages a return to the hook. The quote parameter sets how much of it to emphasize. A pin can force the opening or closing pitch.

Custom cells use `[beat within two bars, duration, scale steps from center, stress]`. Stress usually runs from −1 through 2. Write the pitches to an editable score with `./studio write examples/side-street.json build/my-take.json`. An explicit melody always wins. For an exact repetition, duplicate the actual melody events with a new beat offset. Change a section by editing the pattern, groove and energy of its bars.
