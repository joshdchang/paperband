// Only the night, until the whole song is made. Draw the road and the glow here, and let the music move it.
// g: canvas context, W H: its size in pixels, t: seconds into the song, beat: seconds per beat (0 while nothing plays),
// The page writes over this: the title along the top (a long one takes two lines on a phone) and the sung line along the bottom. Keep both clear.
// cue: CUE from song/page.py, calm: true when the reader has asked for less motion.
function scene(g, W, H, t, beat, cue, calm) {
  g.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--ground'); g.fillRect(0, 0, W, H);
}
