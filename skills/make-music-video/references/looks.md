# Looks and composition

## Choosing a look

Answer from the song, in this order, before thinking of any style by name:

1. **What is it made of?** The material should do in the picture what the song
   does in sound. A station fading: a drawing rubbed out. A drum machine: stamps
   or cut paper that can only land on a step. One held note: a single line that
   never lifts. A loud garage song: photocopies of photocopies, torn, taped,
   re-shot. A lullaby: light through cloth. These are examples of the reasoning,
   not a menu.
2. **How does it move?** On twos and boiling like a hand drew it; smooth as glass;
   in jumps on the beat; barely at all. The groove decides.
3. **What is the light?** Where is the black? Most moods need a lot of it.
4. **Which few inks?** Two or three plus paper, each with a meaning that holds all
   film (he is red, she is yellow, the signal is orange). A new colour is an event.
5. **What is the ruin?** Dust, static, water, light, folding, bad copying. How
   things break is half of a style.

Take one real medium and study how it fails: wax skips the hollows of the paper,
ink pools at the end of a stroke, a screen print misses its registration. Those
faults are what makes it look made. A filter over footage never does.

**Simulating it.** Texture is a function of position; keep it still while the
drawing moves, and redraw it a few times a second (the kit: `BEAT`, six times)
so it breathes instead of crawling. If the camera moves, texture must move with
the picture (`Tex`), or it looks like a dirty window. Coverage by threshold, not
opacity: a stroke is there or it isn't.

What is in the kit: `soundings/video/crayon.py` (wax, chalk, graphite; dark or cream paper),
`soundings/video/wax.py` (the same box pressed on to the paper's tooth and laid anew, as in The Cut 3)
and `soundings/video/flow.py` (strokes that run round the forms; lush, bright, easily too
much). A look is one function, `render(world, fm, T)`.

## Composing

The difference between the first film and the third was mostly this.

- **Leave room.** One small thing in a big dark is stronger than a full frame. In
  the shot of the car in the snow, four fifths of the picture is empty.
- **Jump in scale.** An eye the size of the screen, then nine tiny schools.
- **Off centre**, unless symmetry is the point; then be exactly symmetrical.
- **Silhouette first.** If the black shape doesn't say what it is, no texture will.
- **Alternate** dark and light, crowded and bare, still and spinning.
- **Put pictures inside things**: a head full of trees, a footprint full of road.
  Two ideas at once is where these films got interesting.
- **A thread for the eye.** One recurring mark (there, an orange ring) says where
  to look next, however strange the picture.
- **Rhyme.** The first image returns changed. The end explains the beginning.

## Lit sets: when a place has to be drawn, not traced

A place drawn from lines alone stays an icon. Build it, light it, then draw the light.
`soundings film sets` does this with Blender as a Python module: `soundings/video/lit.py` is
the kit (car, pines, bare trees, snow, lights, fog), the film's `sets/places.py` the places,
and `lit()` in the Static film's `film.py` turns them into chalk and wax. `film sets bus:12`
draws one still in a few seconds; look at stills before drawing everything.

- One render carries three things in its colour channels: **blue** moonlight (chalk),
  **red** every warm light (orange, yellow where strong), **green** what is painted (the
  car). So the light, not a flat fill, decides where the wax goes.
- Take a floor off the moonlight (about .13), or empty sky fills with scratches. Leave dark
  seams bare in the wax, or lockers and doors melt into one orange block.
- Light from the side, low, so shadows cross the snow; a camera at knee height or far above.
- Make the lamps themselves white: in their own glow a car otherwise vanishes.
- Objects nobody lights (a tyre, a swing) are lost in the dark: give them a little of their
  own chalk, or put the moon on the camera's side.
- Keep trees out of the space between camera and subject; test a still first.
- Footprints: narrow waist, small heel, shallow walls. Deep ones look like loaves.
- Six samples and 960x540 with the denoiser are enough, since chalk hides noise. Forty at
  1280x720 took six times as long and looked the same.
- Still trace the people and lay them on top, placed with the set's own camera (`ppt`).
- Same rate as the people: 12 drawings a second, counted from the cut. If a place looks jerky
  at 12 the staging is wrong. Stand the camera still and let the subject cross; a camera that
  chases a car makes the near trees jump. Measure it: past about 25 pixels a drawing it jerks.
- A camera looking almost straight up or down must keep one bearing, or it spins.
- Render a second pass that says what is what (car, paint, bright parts), so an object stays
  solid with glass and bumper inside its own headlights.
- Wax: pressure against paper tooth, laid anew every second drawing. Never one texture held
  still under moving pictures. Traced people keep the finer pencil; wax makes a mask of a face.

## Timing

- A picture needs about one bar to be read, less if it returns.
- Land on the word or a hair before, never after.
- Big changes on section changes; small ones on the players.
- After the loudest moment, hold still.
- Not everything syncs. If every hit moves something, nothing is felt.

## Endings

- One picture, held, with one thing happening in it. Build it from something already seen.
- Cut on a shape that doesn't move: everything round it changes, it stays (the sun).
- Let the last thing to leave be what the song is about, then a second of nothing.

## Safe to watch

Keep full-frame flashing under three a second, and don't strobe strong red. Colour
that changes on every beat needs slowing down. `soundings film check` counts swings in
brightness; it is a screen, not a certificate.

## Figures and crops, learnt the hard way

- Never build a person from circles and lines, however small ("the stick figures like
  this are kinda wack"). Shrink a traced walk: `_man` and `walker` in
  `~/soundings/songs/stay-till-the-static/film/film.py` do it, moving about .8 of his height a second so
  the feet do not slide.
- That small walker needs three parts apart in tone: pale face and hands, coloured coat,
  outlined scribbled legs. In one colour it is a blob, and with solid pale legs a ghost.
- Bare trees shrunk to an inch look like palms. Use pines from the air.
- Start a coat's colour below the neck, measured from the head, or it paints the
  face; check its lower edge too, or it reads as shorts.
- In a split picture, work out where each face lands in its own half.
- Never split two people's colours at a fixed column: it leaves a hard-edged block when
  they lean. Split at the thinnest place between them, frame by frame, or use one colour.
- Footprints point the way they travel, and if they count, they count upwards.
- Check a still just after every cut and one just before the next: faults hide there.
