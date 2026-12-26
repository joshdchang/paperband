// A long beach early in the day, and a glider that keeps running along it. Every leap in the music is a hop here, as high as it is there. When the ground lets go the sand, the surf and the whole coast fall away under it.
// g: canvas context, W H: its size in pixels, t: seconds into the song, beat: seconds per beat (0 while nothing plays), cue: CUE from song/page.py, calm: the reader has asked for less motion.
function scene(g, W, H, t, beat, cue, calm) {
  const clamp = x => Math.max(0, Math.min(1, x)), ease = x => { x = clamp(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a.map((c, i) => c + (b[i] - c) * clamp(k)), rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  const px = Math.max(1, Math.min(W, H) / 700), noise = i => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };

  // how high: hops, one long hop, and then up for good
  let up = 0;
  for (const [u, d, h] of cue.tries) { const k = (t - u + .1) / (d + .3); if (k > 0 && k < 1) up = Math.max(up, Math.sin(Math.PI * Math.pow(k, .7)) * h); }  // off at the short note, and down slowly
  if (t > cue.hop[0] && t < cue.hop[1]) up = Math.max(up, .2 * Math.sin(Math.PI * (t - cue.hop[0]) / (cue.hop[1] - cue.hop[0])));
  let sky = 0;
  if (t > cue.breath) sky = t < cue.air ? .06 * ease((t - cue.breath) / (cue.air - cue.breath)) : .06 + .62 * (1 - Math.pow(1 - clamp((t - cue.air) / (cue.slow[0] - cue.air)), 1.7)) + .32 * ease((t - cue.slow[0]) / (cue.slow[3] - cue.slow[0]));
  if (t > cue.down - 2.5) sky *= 1 - ease((t - cue.down + 2.5) / 2.7);
  up = Math.max(up, sky);
  const day = clamp(.12 + .3 * t / cue.breath + .6 * ease((t - cue.breath) / 14)), late = ease((t - cue.down) / 8);

  // the sky
  const top = mix(mix([24, 34, 52], [66, 116, 164], day), [58, 78, 116], late), low = mix(mix([96, 92, 104], [246, 214, 170], day), [240, 178, 132], late);
  const line = H * (.62 + .1 * sky), far = line;  // the horizon goes down only a little: it is the near things that fall away
  let q = g.createLinearGradient(0, 0, 0, far); q.addColorStop(0, rgb(top)); q.addColorStop(.7, rgb(mix(top, low, .55))); q.addColorStop(1, rgb(low)); g.fillStyle = q; g.fillRect(0, 0, W, far + H * .04);
  const sx = W * .73, sy = far - H * (.02 + .17 * day), sun = g.createRadialGradient(sx, sy, 0, sx, sy, H * .5); sun.addColorStop(0, rgb([255, 244, 214], .85 * day)); sun.addColorStop(.06, rgb([255, 236, 196], .45 * day)); sun.addColorStop(1, rgb([255, 222, 170], 0)); g.fillStyle = sun; g.fillRect(0, 0, W, far + 2);

  // the sea
  const bend = H * .03 * sky, sea = mix(mix([40, 52, 68], [84, 140, 164], day), [76, 96, 122], late);
  g.beginPath(); g.moveTo(0, far + bend); g.quadraticCurveTo(W / 2, far - bend, W, far + bend); g.lineTo(W, H); g.lineTo(0, H); g.closePath();
  q = g.createLinearGradient(0, far, 0, H); q.addColorStop(0, rgb(mix(sea, low, .5))); q.addColorStop(.25, rgb(sea)); q.addColorStop(1, rgb(mix(sea, [16, 34, 52], .55))); g.fillStyle = q; g.fill();
  const go = calm ? 0 : t;
  for (let i = 0; i < 130; i++) { const d = Math.pow(noise(i), 1.8), y = far + bend * .6 + 2 + d * (H - far), w = (4 + 46 * d) * px * (.4 + noise(i + 40)), x = ((noise(i + 7) * 1.3 - go * (.004 + .05 * d) * (1 - .6 * sky)) % 1.3 + 1.3) % 1.3 * W - W * .15, near = Math.exp(-Math.pow((x - sx) / (W * (.05 + .16 * d)), 2)); g.fillStyle = rgb([255, 240, 210], (.05 + .5 * near) * day * (.5 + .5 * Math.sin(go * 1.3 + i * 2.4))); g.fillRect(x, y, w, Math.max(.7, 1.6 * d) * px); }

  // clouds that turn out to be beside you, then under you
  for (let i = 0; i < 9; i++) {
    const deep = .35 + .65 * noise(i + 60), y = H * (-.35 - .5 * noise(i + 20)) + sky * H * (1.15 * deep + .35) , x = ((noise(i + 3) * 1.6 - go * .012 * deep) % 1.6 + 1.6) % 1.6 * W - W * .3, r = H * .13 * deep;
    if (y < -r * 2 || y > H + r) continue;
    for (let k = 0; k < 6; k++) { const cx = x + (k - 2.5) * r * .72, cy = y - Math.sin(k * 1.3 + i) * r * .16, c = g.createRadialGradient(cx, cy, 0, cx, cy, r * (.7 + .4 * noise(i * 9 + k))); c.addColorStop(0, `rgba(255,248,238,${.2 * deep})`); c.addColorStop(1, 'rgba(255,248,238,0)'); g.fillStyle = c; g.beginPath(); g.arc(cx, cy, r * 1.15, 0, 7); g.fill(); }
  }

  // the beach. It is what falls away
  const gx = W * (W > H ? .42 : .46), stand = H * .79, drop = sky * H * 1.5 + (up - sky) * H * .3, sandY = x => stand + drop + H * (.012 * Math.sin(x / W * 5 + 1) + .02 * Math.sin(x / W * 2.1)) * (1 - .4 * sky) - (x / W - .4) * H * .03;
  if (stand + drop < H * 1.25) {
    const sand = mix(mix([62, 58, 62], [214, 184, 142], day), [176, 142, 116], late), run = go * W * .34;
    g.beginPath(); g.moveTo(0, H + 4); for (let x = 0; x <= W + 12; x += 12) g.lineTo(x, sandY(x)); g.lineTo(W, H + 4); g.closePath();
    q = g.createLinearGradient(0, stand + drop - H * .02, 0, stand + drop + H * .3); q.addColorStop(0, rgb(mix(sand, [255, 240, 210], .16 * day))); q.addColorStop(1, rgb(mix(sand, [30, 28, 34], .4))); g.fillStyle = q; g.fill();
    // where the wet sand is, and grass going past
    g.strokeStyle = rgb([255, 250, 240], .35 * day + .08); g.lineWidth = 1.5 * px; g.beginPath(); for (let x = 0; x <= W + 12; x += 12) g[x ? 'lineTo' : 'moveTo'](x, sandY(x) - H * .004 + Math.sin(x * .02 + go * .8) * 1.5 * px); g.stroke();
    const moving = t > .3 && t < cue.down ? 1 : 0;
    for (let i = 0; i < 46; i++) { const d = .25 + .75 * noise(i + 90), x = ((noise(i + 31) * 1.3 * W - run * d * .5 * (moving ? 1 : 0)) % (1.3 * W) + 1.3 * W) % (1.3 * W) - W * .15, y = sandY(x) + d * d * H * .17 + 4, h = H * .035 * d; g.strokeStyle = rgb(mix(sand, [40, 48, 40], .5), .5 * d); g.lineWidth = px; for (let k = -1; k < 2; k++) { g.beginPath(); g.moveTo(x + k * 3 * px, y); g.quadraticCurveTo(x + k * 5 * px, y - h * .6, x + k * 7 * px - h * .35, y - h); g.stroke(); } }
    // its shadow stays on the sand
    const off = (up - sky) * H * .3 + sky * H, sh = 1 / (1 + 6 * up); g.fillStyle = `rgba(20,18,26,${.34 * sh * (.4 + .6 * day)})`; g.beginPath(); g.ellipse(gx + off * .25, sandY(gx) + H * .018, H * .13 * (.6 + .4 * sh), H * .008, 0, 0, 7); g.fill();
  }

  // the glider: two long cloth wings, struts, and somebody lying between them
  const sway = calm ? 0 : Math.sin(t * .9) * .5 + Math.sin(t * 2.3) * .2, gy = stand - H * .055 - up * H * (t > cue.breath ? .34 : .42) + sway * up * H * .02, u = Math.min(W * .3, H * .27) * (1 - .22 * sky), pitch = -.05 - .22 * clamp(up * 5) * (1 - sky) + sway * .03 * (up > .01);
  let shake = 0; if (!calm && beat && up < .005 && t < cue.breath) shake = Math.abs(Math.sin(Math.PI * t / beat)) * 2.2 * px * clamp(t / cue.hop[0]);
  g.save(); g.translate(gx, gy - shake); g.rotate(pitch);
  const cloth = mix([196, 190, 186], [255, 246, 226], day), wood = rgb([58, 44, 38], .92), wing = (y, w, lift) => { g.beginPath(); g.moveTo(-w * .5, y + lift); g.quadraticCurveTo(-w * .1, y - lift * 1.4, w * .5, y); g.quadraticCurveTo(-w * .05, y + lift * .1, -w * .5, y + lift + u * .018); g.closePath(); };
  g.lineWidth = 1.3 * px; g.strokeStyle = wood; for (const x of [-.32, -.12, .1, .3]) { g.beginPath(); g.moveTo(x * u, -u * .2); g.lineTo(x * u * .97, 0); g.stroke(); } g.lineWidth = .6 * px; g.strokeStyle = rgb([58, 44, 38], .5); for (const [a, b] of [[-.32, -.12], [-.12, .1], [.1, .3]]) { g.beginPath(); g.moveTo(a * u, -u * .2); g.lineTo(b * u, 0); g.moveTo(b * u, -u * .2); g.lineTo(a * u, 0); g.stroke(); }
  for (const y of [-u * .2, 0]) { wing(y, u * .86, u * .035); g.fillStyle = rgb(cloth); g.fill(); g.lineWidth = px; g.strokeStyle = wood; g.stroke(); }
  g.lineWidth = 1.3 * px; g.beginPath(); g.moveTo(u * .3, -u * .1); g.lineTo(u * .62, -u * .07); g.moveTo(-u * .34, -u * .1); g.lineTo(-u * .66, -u * .12); g.stroke(); wing(-u * .07, u * .2, u * .012); g.save(); g.translate(u * .62, 0); g.fillStyle = rgb(cloth); g.fill(); g.stroke(); g.restore(); g.fillStyle = rgb(cloth); g.beginPath(); g.moveTo(-u * .64, -u * .2); g.lineTo(-u * .7, -u * .2); g.lineTo(-u * .7, -u * .04); g.lineTo(-u * .62, -u * .04); g.fill(); g.stroke();
  g.fillStyle = rgb([44, 38, 44]); g.beginPath(); g.ellipse(-u * .01, -u * .035, u * .11, u * .02, 0, 0, 7); g.fill(); g.beginPath(); g.arc(u * .115, -u * .055, u * .021, 0, 7); g.fill();
  if (up < .004 && t < cue.breath) { const s = beat && !calm ? Math.sin(Math.PI * t / beat) : .4; g.strokeStyle = rgb([44, 38, 44]); g.lineWidth = 2 * px; for (const d of [s, -s]) { g.beginPath(); g.moveTo(-u * .06, -u * .02); g.lineTo(-u * .06 + d * u * .045, H * .05 + shake); g.stroke(); } }
  g.restore();

  // at the end, something that was up there all along
  if (t > cue.other - .5) { const k = ease((t - cue.other + .5) / 3), x = W * (.2 + .012 * (t - cue.other)), y = H * .2 - Math.sin(t * .5) * H * .01, f = Math.sin(t * 5) * Math.max(0, Math.sin(t * .9)) * 5 * px; g.strokeStyle = `rgba(28,30,40,${.85 * k})`; g.lineWidth = 1.8 * px; g.beginPath(); g.moveTo(x - 13 * px, y - 3 * px - f); g.quadraticCurveTo(x - 6 * px, y - 7 * px, x, y); g.quadraticCurveTo(x + 6 * px, y - 7 * px, x + 13 * px, y - 3 * px - f); g.stroke(); }

  q = g.createLinearGradient(0, H * .75, 0, H); q.addColorStop(0, 'rgba(14,18,26,0)'); q.addColorStop(1, 'rgba(14,18,26,.42)'); g.fillStyle = q; g.fillRect(0, H * .75, W, H * .25);
}
