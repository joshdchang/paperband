// A street at dusk, seen from the road. The dark comes up out of the ground like water: knees, ribs, chin.
// The sprinkler turns in eighths, the child jumps on every "yet", and in the bridge we follow the ball: a house for every bounce, a lamp for every landing.
const mix = (a, b, k) => a + (b - a) * Math.max(0, Math.min(1, k)), ease = k => (k = Math.max(0, Math.min(1, k))) * k * (3 - 2 * k);
const hue = (a, b, k) => 'rgb(' + a.map((v, i) => Math.round(mix(v, b[i], k))).join() + ')';
const along = (rows, t) => { let i = rows.findIndex(r => r[0] > t); if (i < 0) return rows[rows.length - 1][1]; if (!i) return rows[0][1]; const [a, p] = rows[i - 1], [b, q] = rows[i]; return mix(p, q, ease((t - a) / (b - a))) };
const rand = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x) };

function house(g, kind, u, wall, roof, glow, lamp, door) {
  // u: a metre in pixels. Drawn standing on 0, centred on 0. glow: how many windows are lit 0-1. lamp, door: 0-1.
  const box = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x * u, -y * u - h * u, w * u, h * u) }, poly = (c, ...p) => { g.fillStyle = c; g.beginPath(); p.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x * u, -y * u)); g.fill() };
  const win = (x, y, w, h, i) => { const on = i < glow * 4; if (y > 3.5 && kind === 0 && !on) return; box(x, y, w, h, on ? '#ffc76b' : roof); g.fillStyle = wall; g.fillRect((x + w / 2) * u - u * .04, -(y + h) * u, u * .08, h * u) };
  if (kind === 0) { box(-3.6, 0, 7.2, 3, wall); poly(roof, [-4.1, 3], [4.1, 3], [0, 6.2]); box(1.7, 4.4, .7, 2, roof); win(-2.7, 1.1, 1.3, 1.2, 0); win(1.3, 1.1, 1.3, 1.2, 1); win(-.45, 3.6, .9, .9, 2) }
  if (kind === 1) { box(-4.6, 0, 9.2, 2.7, wall); poly(roof, [-5.1, 2.7], [5.1, 2.7], [3.6, 4.1], [-3.6, 4.1]); box(-3, 3.4, .8, 1.5, roof); win(-3.9, 1, 1.9, 1, 0); win(1.2, 1, 1, 1, 1); win(2.7, 1, 1, 1, 2) }
  if (kind === 2) { box(-2.7, 0, 5.4, 5.3, wall); poly(roof, [-3.1, 5.3], [3.1, 5.3], [2.4, 7], [-2.4, 7]); win(-2, 3.4, 1.1, 1.3, 0); win(.9, 3.4, 1.1, 1.3, 1); win(-2.1, 1, 1.1, 1.3, 2); win(1, 1, 1.1, 1.3, 3) }
  if (kind === 3) { box(-3.9, 0, 5.2, 3.2, wall); box(1.3, 0, 2.7, 2.4, wall); poly(roof, [-4.3, 3.2], [-1.3, 5.6], [1.7, 3.2]); poly(roof, [1.3, 2.4], [4.4, 2.4], [1.3, 3.7]); win(-3.2, 1, 1.4, 1.2, 0); win(2, .9, 1.2, .9, 1) }
  box(-.5, 0, 1, 2.05, door > 0 ? '#ffc76b' : roof); box(-1, -.12, 2, .14, roof);
  if (door > 0) { g.globalAlpha = .34 * door; poly('#ffc76b', [-.5, 0], [.5, 0], [.5 + 2.6 * door, -2.6], [-.5 - .6 * door, -2.6]); g.globalAlpha = 1 }
  box(.78, 1.78, .16, .26, lamp > 0 ? '#fff0c4' : roof);
  if (lamp > 0) { const x = .86 * u, y = -1.9 * u, r = u * (1.7 + 1.5 * lamp), l = g.createRadialGradient(x, y, 0, x, y, r); l.addColorStop(0, `rgba(255,214,130,${.75 * lamp})`); l.addColorStop(1, 'rgba(255,199,107,0)'); g.fillStyle = l; g.fillRect(x - r, y - r, 2 * r, 2 * r) }
}

function child(g, u, up, run, col) { // u: her height in pixels. up: 0-1 arms and jump. run: the stride, 0 when standing
  g.save(); g.translate(0, -up * u * .16); g.strokeStyle = g.fillStyle = col; g.lineCap = 'round'; g.lineJoin = 'round';
  const line = (w, ...p) => { g.lineWidth = w * u; g.beginPath(); p.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x * u, -y * u)); g.stroke() }, k = Math.sin(run) * (run ? .13 : 0), b = up * .07;
  line(.062, [-.045, .42], [-.07 - k * .5 - b, .22], [-.075 - k * 1.4 - b * .4, .035 + Math.max(0, k) * .5]); line(.062, [.045, .42], [.07 + k * .5 + b, .22], [.075 + k * 1.4 + b * .4, .035 + Math.max(0, -k) * .5]);
  g.beginPath(); g.moveTo(-.115 * u, -.36 * u); g.lineTo(.115 * u, -.36 * u); g.lineTo(.085 * u, -.75 * u); g.quadraticCurveTo(0, -.79 * u, -.085 * u, -.75 * u); g.fill();
  line(.044, [-.09, .73], [mix(-.16, -.2, up) + k * .4, mix(.57, .86, up)], [mix(-.17, -.24, up) + k, mix(.42, 1.03, up)]); line(.044, [.09, .73], [mix(.16, .2, up) - k * .4, mix(.57, .86, up)], [mix(.17, .24, up) - k, mix(.42, 1.03, up)]);
  g.beginPath(); g.ellipse(0, -.885 * u, .078 * u, .092 * u, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(-.062 * u, -.93 * u + up * .02 * u, .07 * u, .05 * u, -.7 - up * .5, 0, 7); g.fill();
  g.restore();
}

function scene(g, W, H, t, beat, cue, calm) {
  const late = ease(t / cue.home), floor = H * .8, small = W < H * .95, u = small ? W / 13 : Math.min(H / 12.5, W / 22), tall = u * 3.4, step = u * (small ? 11 : 13.5), eighth = beat / 2 || .184;
  // the sky: the last of the light sits low down and goes out slowly
  const sky = g.createLinearGradient(0, 0, 0, floor);
  sky.addColorStop(0, hue([38, 66, 94], [12, 19, 33], late)); sky.addColorStop(.36, hue([86, 122, 138], [22, 34, 54], late)); sky.addColorStop(.6, hue([222, 184, 138], [58, 64, 86], late)); sky.addColorStop(.86, hue([246, 150, 94], [128, 86, 82], late));
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 70; i++) { const on = Math.max(0, late * 1.5 - rand(i) - .15); if (on > 0) { g.globalAlpha = Math.min(.9, on) * (calm ? 1 : .75 + .25 * Math.sin(t * 2 + i)); g.fillStyle = '#fff6e3'; const r = H * (.0012 + .0016 * rand(i + 90)); g.beginPath(); g.arc(rand(i + 200) * W, rand(i + 300) * floor * .62, r, 0, 7); g.fill() } } g.globalAlpha = 1;
  for (const [a, x, y] of cue.bursts) { const k = (t - a) / 1.9; if (k > 0 && k < 1) { const n = 22, r = H * .17 * (1 - Math.pow(1 - k, 3)); g.strokeStyle = '#ffd98f'; g.lineWidth = H * .0035 * (1 - k); g.globalAlpha = 1 - k * k; for (let i = 0; i < n; i++) { const q = i / n * 6.283 + a, m = .72 + .28 * rand(i + a), fall = k * k * H * .05; g.beginPath(); g.moveTo(x * W + Math.cos(q) * r * m * .7, y * H + Math.sin(q) * r * m * .7 + fall); g.lineTo(x * W + Math.cos(q) * r * m, y * H + Math.sin(q) * r * m + fall); g.stroke() } } } g.globalAlpha = 1;
  // where the camera is, in houses. During the ball it rides along with it
  let cam = 0, lit = 0, hop = 0, fly = 0; const b = cue.bounce, going = t >= cue.ball && t < cue.back;
  if (t >= b[0]) { lit = b.findIndex(q => q > t); if (lit < 0) lit = b.length; const i = Math.min(lit, b.length - 1), a = b[Math.max(0, i - 1)], z = b[i]; fly = Math.max(0, Math.min(1, (t - a) / (z - a || 1))); hop = z - a; cam = Math.min(lit - 1 + fly, 24) } else if (going) { fly = (t - cue.ball) / (b[0] - cue.ball); hop = 2.6 }
  if (going && calm) cam = Math.floor(cam / 4) * 4;
  if (t >= cue.back) cam = 24;
  const wall = hue([74, 76, 92], [30, 39, 58], late), roof = hue([52, 54, 72], [20, 27, 43], late);
  // far trees, then the houses, which come round again every four
  g.fillStyle = hue([84, 88, 102], [27, 36, 54], late); const far = cam * step * .35; for (let i = -2; i < W / u / 2.2 + 3; i++) { const j = i + Math.floor(far / (u * 2.6)), x = i * u * 2.6 - far % (u * 2.6), r = u * (1.6 + 1.3 * rand(j)); g.beginPath(); g.arc(x, floor - u * .9 - r * .3, r, 0, 7); g.fill() } g.fillRect(0, floor - u * 1.1, W, u * 1.1);
  const open_ = t > cue.home ? ease((t - cue.home - 2) / 1.2) * (1 - ease((t - cue.shut + .5) / .5)) : t < cue.slam + .3 ? ease((t - cue.slam + 1) / .7) * (1 - ease((t - cue.slam + .12) / .12)) : t > cue.door && t < cue.ball ? .55 * ease((t - cue.door) / .6) : 0;
  for (let i = Math.floor(cam) - 2; i <= cam + 3; i++) { const x = W * (small ? .5 : .33) + (i - cam) * step; if (x < -step || x > W + step) continue; const k = ((i % 4) + 4) % 4, on = i < lit || (lit > 4 && t > b[0]) || t >= cue.back, since = i === lit - 1 ? t - b[i] : 9; g.save(); g.translate(x, floor - u * .55); house(g, k, u * .92, wall, roof, Math.max(0, late * 1.15 - .22 * rand(i % 4 + 5)), on ? mix(1.5, .75, since / .5) : 0, k === 0 ? open_ : 0); g.restore() }
  // the van, two streets over and then one
  cue.van.forEach(([a, z], i) => { const k = (t - a) / (z - a); if (k > 0 && k < 1) { const x = mix(-.1, 1.1, k) * W, y = floor - u * (i ? .55 : 1.5), v = u * (i ? .75 : .34); g.fillStyle = hue([236, 226, 206], [150, 150, 158], late); g.fillRect(x - 2 * v, y - 2.5 * v, 3.2 * v, 2.2 * v); g.fillRect(x + 1.2 * v, y - 1.7 * v, 1.1 * v, 1.4 * v); g.fillStyle = '#ffc76b'; g.fillRect(x - 1.5 * v, y - 2 * v, 1.7 * v, .8 * v); g.fillStyle = roof; for (const w of [-1.1, 1.4]) { g.beginPath(); g.arc(x + w * v, y - .3 * v, .42 * v, 0, 7); g.fill() } } });
  g.fillStyle = hue([70, 88, 78], [23, 34, 45], late); g.fillRect(0, floor - u * .56, W, H); g.fillStyle = hue([58, 62, 76], [20, 29, 43], late); g.fillRect(0, floor + u * .75, W, H);
  // the sprinkler: an arm that ticks round in eighths and loses its place at nine
  const sx = W * (small ? .2 : .13) - cam % 4 * step, n = Math.floor((t - .35) / eighth); if (sx > -step) { const lost = t > cue.nine - 1.5 && t < cue.nine, turn = lost ? 1 - (t * 3 % 1) : (n % 16) / 16, q = -2.75 + turn * 2.35; g.strokeStyle = g.fillStyle = roof; g.lineWidth = u * .09; g.beginPath(); g.moveTo(sx, floor + u * .2); g.lineTo(sx, floor - u * .2); g.stroke(); g.fillStyle = '#e8f1ee'; if (t < cue.shut + 6) for (let i = 1; i < 26; i++) { const k = i / 26, v = q + (rand(i + (calm ? 0 : n)) - .5) * .16, r = k * u * 5.4; g.globalAlpha = .75 * (1 - k); g.beginPath(); g.arc(sx + Math.cos(v) * r, floor - u * .25 + Math.sin(v) * r * .55 + k * k * u * 2.1, u * (.035 + .03 * k), 0, 7); g.fill() } g.globalAlpha = 1 }
  // a bicycle lying down like a deer
  const bx = W * (small ? .8 : .8) - cam % 4 * step; if (bx > -step) { g.strokeStyle = roof; g.lineWidth = u * .07; const spin = t > cue.verse && t < cue.verse + 14 && !calm ? t * 5 : 0; for (const [dx, dy] of [[-.72, 0], [.72, -.16]]) { g.beginPath(); g.ellipse(bx + dx * u, floor + (.3 + dy) * u, .55 * u, .22 * u, -.08, 0, 7); g.stroke(); g.beginPath(); g.moveTo(bx + dx * u - Math.cos(spin) * .5 * u, floor + (.3 + dy) * u - Math.sin(spin) * .2 * u); g.lineTo(bx + dx * u + Math.cos(spin) * .5 * u, floor + (.3 + dy) * u + Math.sin(spin) * .2 * u); g.stroke() } g.beginPath(); g.moveTo(bx - .72 * u, floor + .3 * u); g.lineTo(bx - .1 * u, floor - .02 * u); g.lineTo(bx + .6 * u, floor - .1 * u); g.lineTo(bx + .1 * u, floor + .25 * u); g.closePath(); g.stroke() }
  // the child, and the dark coming up
  const foot = floor + u * .62, yes = Math.max(0, ...cue.yes.map(a => { const k = (t - a + .06) / .5; return k > 0 && k < 1 ? Math.sin(k * 3.1416) : 0 })), nod = beat && t > cue.start && !going ? Math.max(0, Math.sin((t - cue.start) / beat * 6.283)) * .012 : 0;
  let cx = W * (small ? .5 : .56), run = 0, here = 1; const doorx = W * (small ? .5 : .33);
  if (t < cue.start) { const k = ease((t - cue.slam) / (cue.start - cue.slam)); cx = mix(doorx, cx, k); run = k > 0 && k < 1 ? t * 14 : 0; here = t > cue.slam - .1 ? 1 : 0 }
  if (going) { cx = mix(cx, W * .4, ease((t - cue.ball) / 1.5)); run = t > cue.ball + 1.2 && t < cue.note[0] ? cam * 6.283 + t * 9 : 0 } else if (t >= cue.back && t < cue.back + 1) cx = mix(W * .4, cx, ease(t - cue.back));
  if (t > cue.coming) { const k = ease((t - cue.coming - .5) / (cue.shut - cue.coming - .9)); cx = mix(cx, doorx, k); run = k > 0 && k < 1 ? t * 9 : 0; here = 1 - ease((t - cue.shut + .5) / .25) }
  const deep = foot - along(cue.dark, t) * tall, night = 'rgba(13,20,34,';
  if (here > 0) { g.globalAlpha = here; g.save(); g.translate(cx, foot - nod * tall); child(g, tall, calm ? yes * .4 : yes, calm ? 0 : run, '#101827'); g.restore(); g.globalAlpha = 1 }
  // the ball
  if (going || t < cue.ball && t > cue.start) { const x = going ? W * (small ? .62 : .55) : cx + tall * .24, hgt = going ? Math.min(H * .42, 1.2 * hop * hop * u * 1.4) : tall * .16, k = going ? fly : beat ? (t - cue.start) / (beat * 2) % 1 : 0, y = foot - u * .22 - hgt * 4 * k * (1 - k); if (!(t > cue.note[1])) { g.fillStyle = '#d9543f'; g.beginPath(); g.ellipse(x, t > cue.note[0] ? foot - u * .3 : y, u * .24, u * .24, 0, 0, 7); g.fill() } }
  const w = g.createLinearGradient(0, deep - u * .7, 0, deep + u * .9); w.addColorStop(0, night + '0)'); w.addColorStop(.5, night + '.62)'); w.addColorStop(1, night + '.9)'); g.fillStyle = w; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += W / 24) g.lineTo(x, deep - u * .7 + Math.sin(x / W * 9 + (calm ? 0 : t * .7)) * u * .16); g.lineTo(W, H); g.fill();
  if (here > 0 && t < cue.home) { g.save(); g.globalAlpha = here * .55; g.beginPath(); g.rect(0, deep - u * .2, W, H); g.clip(); g.translate(cx, foot - nod * tall); child(g, tall, calm ? yes * .4 : yes, calm ? 0 : run, '#0a101c'); g.restore() }
  // at the very end one door is lighter than all of it
  if (t > cue.home && open_ > 0) { const x = doorx, y = floor - u * .55, k = u * .92, l = g.createRadialGradient(x, y - k, 0, x, y - k, u * 4.2); l.addColorStop(0, `rgba(255,199,107,${.5 * open_})`); l.addColorStop(1, 'rgba(255,199,107,0)'); g.fillStyle = l; g.fillRect(x - u * 4.2, y - k - u * 4.2, u * 8.4, u * 8.4); g.fillStyle = '#ffc76b'; g.fillRect(x - .5 * k, y - 2.05 * k, k * open_, 2.05 * k); g.globalAlpha = .3 * open_; g.beginPath(); g.moveTo(x - .5 * k, y); g.lineTo(x + .5 * k, y); g.lineTo(x + 2.6 * k, y + 2 * k); g.lineTo(x - 1 * k, y + 2 * k); g.fill(); g.globalAlpha = here; g.save(); g.translate(cx, foot - (cx < doorx + u ? u * .8 : 0)); child(g, tall * (cx < doorx + u ? .62 : 1), 0, run, '#0a101c'); g.restore(); g.globalAlpha = 1 }
  const base = g.createLinearGradient(0, H * .84, 0, H); base.addColorStop(0, 'rgba(20,29,43,0)'); base.addColorStop(1, 'rgba(20,29,43,1)'); g.fillStyle = base; g.fillRect(0, H * .84, W, H * .16);
}
