// A milking barn, looking down the row from the door. Eight stalls, a lamp over each: it swings awake when that machine is switched on and blinks when it knocks.
// On the floor of the picture is a pail of milk, and there is glitter in it. The louder the song the more of the light it catches. At the end one empty bottle.
function scene(g, W, H, t, beat, cue, calm) {
  const css = k => getComputedStyle(document.documentElement).getPropertyValue(k), ease = x => x * x * (3 - 2 * x), at = (a, z) => ease(Math.max(0, Math.min(1, (t - a) / (z - a))));
  const rnd = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
  let loud = 0; for (const [a, z] of cue.loud) loud = Math.max(loud, at(a - .05, a + .1) * (1 - at(z - .2, z + 1.2)));
  const awake = beat > 0 || t > 0, dawn = at(cue.open, cue.back) * .8 + .2 * at(cue.back, cue.cut), dark = at(cue.cut, cue.cut + 3), step = t - cue.start, u = step / cue.beat;
  const sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, '#07080d'); sky.addColorStop(.55, `rgb(${16 + 22 * dawn | 0},${18 + 16 * dawn | 0},${27 + 16 * dawn | 0})`); sky.addColorStop(1, '#0a0b0f'); g.fillStyle = sky; g.fillRect(0, 0, W, H);
  const cx = W * .5, cy = H * .43, far = 1.42, size = Math.min(W, H * 1.3);
  const spot = j => { const z = 1 + j * .62 * far, side = j % 2 ? 1 : -1; return [cx + side * size * .62 / z, cy - size * .30 / z, size / z]; };
  // the far door, and the morning in it
  g.fillStyle = `rgba(${90 + 120 * dawn | 0},${110 + 60 * dawn | 0},${150 - 10 * dawn | 0},${.16 + .4 * dawn})`; g.fillRect(cx - size * .035, cy - size * .05, size * .07, size * .085);
  // rails and the vacuum line
  g.strokeStyle = 'rgba(170,180,195,.13)'; g.lineWidth = Math.max(1, size * .002);
  for (const s of [-1, 1]) for (const h of [-.30, .06, .24]) { g.beginPath(); g.moveTo(cx + s * size * .95, cy + h * size * 1.53); g.lineTo(cx + s * size * .035, cy + h * size * .056); g.stroke(); }
  for (let j = 7; j >= 0; j--) {
    const [x, y, s] = spot(j), on = (t >= cue.on[j] && t < cue.rest[j]) || (t >= cue.again[j] && t < cue.off[j]);
    const ph = ((u - j * .25) % 2 + 2) % 2, hit = on ? Math.exp(-ph * 3.2) + .35 * Math.exp(-((ph + 1) % 2) * 5) : 0, glow = on ? .28 + .72 * (calm ? .4 : hit) : awake ? .03 : .16;
    g.strokeStyle = 'rgba(190,195,205,.16)'; g.beginPath(); g.moveTo(x, y - s * .2); g.lineTo(x, y); g.stroke();
    const r = s * (.16 + .05 * loud), b = g.createRadialGradient(x, y, 0, x, y, r); b.addColorStop(0, `rgba(255,214,150,${.85 * glow})`); b.addColorStop(.18, `rgba(255,190,110,${.34 * glow})`); b.addColorStop(1, 'rgba(255,170,90,0)'); g.fillStyle = b; g.fillRect(x - r, y - r, 2 * r, 2 * r);
    const w = s * .035; g.fillStyle = `rgba(255,236,205,${.12 + .88 * glow})`; g.beginPath(); g.arc(x, y, w * .42, 0, 7); g.fill();
    // what the lamp finds: the flank of somebody warm
    g.fillStyle = `rgba(${150 + 60 * glow | 0},${130 + 40 * glow | 0},${115 + 15 * glow | 0},${.05 + .16 * glow})`; g.beginPath(); g.ellipse(x, y + s * .29, s * .17, s * .085, 0, Math.PI, 0); g.lineTo(x + s * .17, y + s * .36); g.lineTo(x - s * .17, y + s * .36); g.fill();
  }
  // the pail
  const px = cx, py = H * .76, rx = Math.min(W * .34, size * .3), ry = rx * .27, milk = .72 + .2 * loud - .6 * dark;
  g.fillStyle = 'rgba(120,130,145,.25)'; g.beginPath(); g.ellipse(px, py + ry * .12, rx * 1.05, ry * 1.12, 0, 0, 7); g.fill();
  const m = g.createRadialGradient(px - rx * .3, py - ry * .3, 0, px, py, rx); m.addColorStop(0, `rgba(250,246,236,${milk})`); m.addColorStop(1, `rgba(170,172,182,${milk * .75})`); g.fillStyle = m; g.beginPath(); g.ellipse(px, py, rx, ry, 0, 0, 7); g.fill();
  const many = 26 + 60 * at(cue.floor, cue.open) + 40 * loud, spin = calm ? 0 : t * .05;
  for (let i = 0; i < many; i++) {
    const a = rnd(i) * 6.283 + spin * (.5 + rnd(i + 70)), q = Math.sqrt(rnd(i + 200)) * .93, x = px + Math.cos(a) * q * rx, y = py + Math.sin(a) * q * ry, w = Math.pow(Math.max(0, Math.sin(t * (.9 + 2.2 * rnd(i + 9)) + i * 2.4)), 6 - 3 * loud), c = ['255,120,170', '120,200,255', '255,205,90', '190,150,255'][i % 4];
    g.fillStyle = `rgba(${c},${(.35 + .65 * w) * (1 - .9 * dark)})`; const z = rx * (.006 + .010 * w); g.fillRect(x - z, y - z * .6, 2 * z, 1.2 * z);
    if (w > .75 && !calm) { g.fillStyle = `rgba(255,255,255,${(w - .75) * 2.4 * (1 - dark)})`; g.fillRect(x - z * 3, y - .5, z * 6, 1); g.fillRect(x - .5, y - z * 3, 1, z * 6); }
  }
  if (t > cue.glass - .02) { // the bottle
    const s = size * .1, b = Math.exp(-(t - cue.glass) * 1.1), y = py - ry * .2; g.strokeStyle = `rgba(235,242,250,${.4 + .6 * b})`; g.lineWidth = Math.max(1.2, s * .03); g.beginPath();
    g.moveTo(px - s * .16, y - s * 1.5); g.lineTo(px - s * .15, y - s * 1.1); g.quadraticCurveTo(px - s * .36, y - s * .9, px - s * .36, y - s * .65); g.lineTo(px - s * .34, y); g.lineTo(px + s * .34, y); g.lineTo(px + s * .36, y - s * .65); g.quadraticCurveTo(px + s * .36, y - s * .9, px + s * .15, y - s * 1.1); g.lineTo(px + s * .16, y - s * 1.5); g.closePath(); g.stroke();
  }
}
