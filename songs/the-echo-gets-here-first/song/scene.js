// A valley before the sun is in it. Somebody small with a light walks towards the rock their voice comes back from. Each call is a ring that crosses, touches the rock and comes back, exactly as late as it is heard.
// g: canvas context, W H: its size in pixels, t: seconds into the song, beat: seconds per beat (0 while nothing plays), cue: CUE from song/page.py, calm: the reader has asked for less motion.
function scene(g, W, H, t, beat, cue, calm) {
  const clamp = x => Math.max(0, Math.min(1, x)), ease = x => { x = clamp(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a.map((c, i) => c + (b[i] - c) * clamp(k)), rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  const px = Math.max(1, Math.min(W, H) / 700), noise = i => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); }, tall = H > W;

  // how far they have come: 0 across the valley, 1 with a hand on the rock; then the rock opens and the echo goes on ahead
  const come = t < cue.wall ? .92 * Math.pow(clamp(t / cue.still), 1.25) + .08 * ease((t - cue.still) / (cue.wall - cue.still)) : 1;
  const open = ease((t - cue.wall) / (cue.ahead - cue.wall) * .55) * .45 + .55 * ease((t - cue.ahead + .6) / 7), away = ease((t - cue.last + 1.2) / 4);
  let glow = 0, high = 0; for (const [u, m, d] of cue.big) if (t >= u && u > cue.still) { const k = Math.exp(-(t - u) / Math.max(.35, d * .9)); glow = Math.max(glow, k); if (t < u + d + .3) high = clamp((m - 62) / 16); }
  if (t > cue.last) glow *= .2;
  const day = clamp(.08 + .3 * come * come + .5 * ease((t - cue.wall) / 8) + .12 * open) * (1 - .35 * away);

  // the sky, and what the sun will do to it
  const top = mix([18, 25, 42], [86, 124, 168], day), low = mix([70, 74, 104], [255, 210, 156], day), line = H * (tall ? .66 : .68);
  let q = g.createLinearGradient(0, 0, 0, line); q.addColorStop(0, rgb(top)); q.addColorStop(.6, rgb(mix(top, low, .45))); q.addColorStop(1, rgb(low)); g.fillStyle = q; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 70; i++) { const a = (1 - day * 2.2) * (.25 + .5 * noise(i + 5)); if (a > 0) { g.fillStyle = rgb([230, 236, 255], a); const z = (.6 + noise(i + 9)) * px; g.fillRect(noise(i) * W, noise(i + 31) * line * .7, z, z); } }

  // hills behind hills, with the mist standing between them
  const pan = come * .5 + .25 * open;
  for (let k = 0; k < 4; k++) {
    const deep = k / 3, y0 = line - H * (.17 - .13 * deep), c = mix(mix([44, 50, 76], [150, 158, 186], day), mix([22, 28, 44], [70, 86, 104], day), deep);
    g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W + 10; x += 10) { const u = x / Math.max(W, H * .9) + pan * (.12 + .5 * deep) + k * 3.7; g.lineTo(x, y0 - H * (.05 * Math.sin(u * 3.1 + k) + .028 * Math.sin(u * 7.3 + 2 * k) + .008 * Math.sin(u * 23))); } g.lineTo(W, H); g.closePath(); g.fillStyle = rgb(c); g.fill();
    q = g.createLinearGradient(0, y0 - H * .03, 0, y0 + H * .13); q.addColorStop(0, rgb(low, 0)); q.addColorStop(1, rgb(mix(low, [220, 226, 240], .3), .34)); g.fillStyle = q; g.fillRect(0, y0 - H * .03, W, H - y0 + H * .03);
  }

  // where they stand, and where the rock is
  const fx = W * (tall ? .24 : .3) + W * .1 * ease((t - cue.still) / 6), feet = x => line + H * (.085 + .012 * Math.sin(x / W * 4 + pan * 6)), fy = feet(fx), size = H * (.05 + .035 * come) * (1 - .45 * away);
  const rock = fx + (W * (tall ? .62 : .6)) * (1 - come) + size * .9 + W * .2 * open, face = y => rock + H * .012 * Math.sin(y / H * 19 + 1) + H * .03 * (1 - y / fy) * (.5 + come);
  const roof = H * (.34 - .5 * come), stone = mix(mix([54, 56, 78], [196, 158, 132], day), [255, 222, 170], glow * (.18 + .35 * day));
  g.save(); g.beginPath(); g.moveTo(W + 9, roof - H * .02); for (let i = 0; i <= 14; i++) { const x = W + 9 - (W + 9 - face(roof)) * i / 14; g.lineTo(x, roof + H * .02 * Math.sin(i * 1.9) * noise(i + 2)); } for (let y = roof; y <= fy + H * .03; y += 8) g.lineTo(face(y), y); g.lineTo(W + 9, fy + H * .03); g.closePath();
  q = g.createLinearGradient(rock, 0, rock + W * .45, 0); q.addColorStop(0, rgb(stone)); q.addColorStop(1, rgb(mix(stone, [30, 32, 50], .62))); g.fillStyle = q; g.fill(); g.clip();
  for (let i = 0; i < 26; i++) { const y = roof + (fy - roof) * (i + noise(i)) / 26; g.strokeStyle = rgb(mix(stone, [26, 24, 40], .55), .12 + .2 * noise(i + 80)); g.lineWidth = (.6 + 2.2 * noise(i + 50)) * px; g.beginPath(); for (let x = rock - 20; x <= W + 20; x += 26) g.lineTo(x, y + H * .012 * Math.sin(x / W * 5 + i) + (x - rock) * .06); g.stroke(); }
  // everybody at once: it goes up the rock, as high as the note is
  if (t > cue.still && glow > .02) { const y = fy - (fy - Math.max(roof, 0)) * (.18 + .75 * high), r = H * (.3 + .35 * glow), b = g.createRadialGradient(rock, y, 0, rock, y, r); b.addColorStop(0, `rgba(255,236,196,${.75 * glow})`); b.addColorStop(1, 'rgba(255,214,150,0)'); g.fillStyle = b; g.fillRect(rock - r, y - r, 2 * r, 2 * r); }
  // and the way through, once there is one
  if (open > .01) {
    const w = W * .11 * open, mid = y => rock + W * .17 + H * .03 * Math.sin(y / H * 7 + 2) + H * .012 * Math.sin(y / H * 23), half = y => w * (.28 + .72 * Math.pow(clamp((y - roof) / (fy - roof)), 1.6)) * (1 + .12 * Math.sin(y / H * 31));
    const cleft = k => { g.beginPath(); for (let y = roof - 9; y <= fy + H * .03; y += 7) g.lineTo(mid(y) - half(y) * k, y); for (let y = fy + H * .03; y >= roof - 9; y -= 7) g.lineTo(mid(y) + half(y) * k, y); g.closePath(); g.fill(); };
    for (let i = 7; i > 0; i--) { g.fillStyle = `rgba(255,222,170,${.075 * open})`; cleft(1 + i * .22); }
    q = g.createLinearGradient(0, roof, 0, fy); q.addColorStop(0, rgb(mix(top, [255, 236, 200], .55), open)); q.addColorStop(.75, rgb([255, 228, 182], open)); q.addColorStop(1, rgb([255, 212, 154], open)); g.fillStyle = q; cleft(1);
  }
  g.restore();

  // the ground
  const earth = mix([16, 20, 32], [64, 62, 66], day); g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W + 10; x += 10) g.lineTo(x, feet(x)); g.lineTo(W, H); g.closePath(); q = g.createLinearGradient(0, line, 0, H); q.addColorStop(0, rgb(earth)); q.addColorStop(1, rgb(mix(earth, [8, 10, 18], .7))); g.fillStyle = q; g.fill();
  const gone = calm ? 0 : pan * W * 2.2; for (let i = 0; i < 60; i++) { const d = .3 + .7 * noise(i + 90), x = ((noise(i + 31) * 1.2 * W - gone * d) % (1.2 * W) + 1.2 * W) % (1.2 * W) - W * .1, y = feet(x) + d * d * H * .1, h = H * .02 * d; g.strokeStyle = rgb(mix(earth, [210, 190, 150], .28 * day + .1), .6 * d); g.lineWidth = px; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + h * .1, y - h * .6, x + h * .5, y - h); g.stroke(); }

  // the rings. Out from the light, across, and back off the rock
  const mouth = fy - size * .74, ring = (x, y, r, a, c, w) => { if (r <= 0 || a <= .01) return; g.strokeStyle = rgb(c, a); g.lineWidth = w * px; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); };
  for (const [u, m, late] of cue.calls) {
    const far = Math.max(H * .05, rock - fx), way = Math.max(.12, Math.abs(late) / 2), speed = Math.max(H * .25, Math.min(far / way, H * .9)), warm = [255, 214, 150], cool = [214, 228, 255], ry = mouth - H * (m - 74) * .012;
    const a = t - u, b = t - u - late;
    if (a > 0 && a < 3) for (let k = 0; k < 3; k++) ring(fx, mouth, speed * (a - k * .07), .75 * Math.exp(-a * 1.3) * (1 - k * .3), warm, 2.4 - .6 * k);
    if (b > 0 && b < 3 && !(t > cue.wall && t < cue.ahead)) for (let k = 0; k < 3; k++) ring(Math.max(rock, fx + H * .05), ry, speed * (b - k * .07), (.35 + .5 * come) * Math.exp(-b * 1.5) * (1 - k * .3), t > cue.ahead ? warm : mix(cool, warm, come), 2.2 - .5 * k);
  }

  // somebody, with a light
  const lit = Math.max(.25, ...cue.calls.map(([u]) => t > u ? Math.exp(-(t - u) * 1.6) : 0), glow * .9), walking = beat && !calm && t < cue.still && t > .5 || (t > cue.ahead && t < cue.last && beat && !calm), step = walking ? Math.sin(Math.PI * t / beat) : .35, dark = rgb(mix([10, 12, 20], [38, 32, 40], day));
  const lx = fx + size * .27, ly = fy - size * .55, L = g.createRadialGradient(lx, ly, 0, lx, ly, size * (1.2 + 2.4 * lit)); L.addColorStop(0, `rgba(255,232,184,${.95 * Math.min(1, .4 + lit)})`); L.addColorStop(.08, `rgba(255,214,150,${.55 * lit + .15})`); L.addColorStop(1, 'rgba(255,200,130,0)'); g.fillStyle = L; g.fillRect(lx - size * 4, ly - size * 4, size * 8, size * 8);
  g.save(); g.translate(fx, fy + H * .004); g.strokeStyle = g.fillStyle = dark; g.lineCap = 'round'; g.lineWidth = size * .11;
  for (const d of [step, -step]) { g.beginPath(); g.moveTo(0, -size * .45); g.lineTo(d * size * .17, 0); g.stroke(); }
  g.lineWidth = size * .2; g.beginPath(); g.moveTo(0, -size * .46); g.lineTo(size * .02, -size * .74); g.stroke(); g.beginPath(); g.arc(size * .035, -size * .94, size * .09, 0, 7); g.fill();
  g.lineWidth = size * .07; g.beginPath(); g.moveTo(size * .02, -size * .72); g.lineTo(size * .24, -size * .6); g.stroke(); g.restore();
  g.fillStyle = 'rgba(255,244,214,.95)'; g.beginPath(); g.arc(lx, ly, size * .055, 0, 7); g.fill();

  q = g.createLinearGradient(0, H * .76, 0, H); q.addColorStop(0, 'rgba(12,15,24,0)'); q.addColorStop(1, 'rgba(12,15,24,.5)'); g.fillStyle = q; g.fillRect(0, H * .76, W, H * .24);
  q = g.createLinearGradient(0, 0, 0, H * .34); q.addColorStop(0, 'rgba(24,26,42,.72)'); q.addColorStop(.45, 'rgba(24,26,42,.42)'); q.addColorStop(1, 'rgba(24,26,42,0)'); g.fillStyle = q; g.fillRect(0, 0, W, H * .34);
}
