// A hallway before dawn: a shut door with a lamp on behind it. Every note of the figure slips out under the door and slides over the boards. The day comes in at a window behind us and climbs down the wall.
// In the last bar the figure gets home and the lamp goes off. By then nobody needs it.
// g: canvas context, W H: its size in pixels, t: seconds into the song, beat: seconds per beat (0 while nothing plays), cue: CUE from song/page.py, calm: the reader has asked for less motion.
function scene(g, W, H, t, beat, cue, calm) {
  const clamp = x => Math.max(0, Math.min(1, x)), ease = x => x * x * (3 - 2 * x), S = scene;
  const at = (rows, u) => { for (let i = 1; i < rows.length; i++) if (u < rows[i][0]) { const [a, p] = rows[i - 1], [b, q] = rows[i]; return p + (q - p) * ease(clamp((u - a) / Math.max(.01, b - a))); } return rows[rows.length - 1][1]; };
  const day = at(cue.day, t), lamp = t < cue.off ? 1 : Math.max(0, 1 - (t - cue.off) / .16);
  const mix = (a, b, k) => a.map((c, i) => Math.round(c + (b[i] - c) * k)), rgb = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  const three = (n, d, m, k) => k < .5 ? mix(n, d, k * 2) : mix(d, m, k * 2 - 1);  // night, first light, morning
  const wall = three([13, 15, 23], [38, 42, 60], [112, 92, 80], day), low = three([9, 10, 16], [28, 30, 44], [86, 66, 56], day), wood = three([15, 16, 23], [36, 37, 50], [98, 80, 70], day), dark = three([5, 6, 10], [17, 18, 28], [50, 38, 34], day);
  const LIT = [255, 200, 118], SUN = three([120, 140, 190], [158, 160, 196], [255, 194, 116], day);
  const line = H * .665, dh = Math.min(H * .45, W * .98), dw = dh * .47, cx = W * .5, x0 = cx - dw / 2, y0 = line - dh, px = Math.max(1, H / 900);

  // the wall, papered in stripes
  let q = g.createLinearGradient(0, 0, 0, line); q.addColorStop(0, rgb(mix(wall, dark, .55))); q.addColorStop(.45, rgb(wall)); q.addColorStop(1, rgb(mix(wall, low, .7)));
  g.fillStyle = q; g.fillRect(0, 0, W, line);
  const st = dh * .085; g.fillStyle = rgb([255, 255, 255], .012 + .014 * day);
  for (let x = cx % (2 * st) - 2 * st; x < W; x += 2 * st) g.fillRect(x, 0, st, line);

  // the floor: boards running away from us
  q = g.createLinearGradient(0, line, 0, H); q.addColorStop(0, rgb(mix(low, dark, .35))); q.addColorStop(1, rgb(dark)); g.fillStyle = q; g.fillRect(0, line, W, H - line);
  const vy = line - (H - line) * 1.15, f = y => (y - vy) / (line - vy), fx = (u, y) => cx + u * f(y);  // u: sideways, measured at the foot of the wall
  const bw = dw * .24, many = Math.ceil(W / bw);
  g.lineWidth = px; for (let i = -many; i <= many; i++) { g.strokeStyle = rgb([0, 0, 0], .34); g.beginPath(); g.moveTo(fx((i + .5) * bw, line), line); g.lineTo(fx((i + .5) * bw, H), H); g.stroke(); }
  for (let i = -many; i <= many; i++) { const a = ((i * 37 + 101) % 17) / 17, y = line + (H - line) * (.12 + .8 * a * a); g.beginPath(); g.moveTo(fx((i - .5) * bw, y), y); g.lineTo(fx((i + .5) * bw, y), y); g.stroke(); }

  // skirting board, and the frame of the door
  const sk = dh * .055; g.fillStyle = rgb(mix(wood, wall, .3)); g.fillRect(0, line - sk, W, sk); g.fillStyle = rgb([0, 0, 0], .3); g.fillRect(0, line - sk - px, W, px); g.fillRect(0, line - px, W, px * 2);
  const fr = dw * .085; g.fillStyle = rgb(mix(wood, [255, 255, 255], .05 + .05 * day)); g.fillRect(x0 - fr, y0 - fr, dw + 2 * fr, dh + fr); g.strokeStyle = rgb([0, 0, 0], .45); g.lineWidth = px; g.strokeRect(x0 - fr, y0 - fr, dw + 2 * fr, dh + fr);

  // the door: four panels and a handle
  const gap = Math.max(3, dh * .013); g.fillStyle = rgb(wood); g.fillRect(x0, y0, dw, dh - gap);
  const pane = (a, b, w, h) => { const X = x0 + a * dw, Y = y0 + b * dh, w_ = w * dw, h_ = h * dh, e = dw * .022; g.fillStyle = rgb([0, 0, 0], .26); g.fillRect(X, Y, w_, h_); g.fillStyle = rgb([255, 255, 255], .03 + .05 * day); g.fillRect(X + e, Y + h_ - e, w_ - e, e); g.fillRect(X + w_ - e, Y + e, e, h_ - e); g.fillStyle = rgb(mix(wood, [255, 255, 255], .025)); g.fillRect(X + e, Y + e, w_ - 2 * e, h_ - 2 * e); };
  pane(.12, .07, .34, .43); pane(.54, .07, .34, .43); pane(.12, .6, .34, .29); pane(.54, .6, .34, .29);
  g.fillStyle = rgb(mix([58, 50, 40], [226, 184, 118], day)); g.beginPath(); g.arc(x0 + dw * .925, y0 + dh * .55, dw * .028, 0, 7); g.fill();
  g.fillStyle = rgb([255, 240, 214], .25 + .5 * day); g.beginPath(); g.arc(x0 + dw * .917, y0 + dh * .546, dw * .008, 0, 7); g.fill();

  // the day, through a window behind us: six panes, coming down the wall and across the door
  if (day > .02) {
    const a = Math.pow(day, 1.25), go = clamp((t - cue.day[1][0]) / (cue.off - cue.day[1][0])), w = dh * .62, h = dh * .74, X = cx - w * 1.18 + w * .5 * go, Y = y0 - h * .22 + h * .34 * go, lean = w * .2;
    g.save(); g.beginPath(); g.rect(0, 0, W, line); g.clip(); g.globalCompositeOperation = 'screen';
    for (let c = 0; c < 2; c++) for (let r = 0; r < 3; r++) {
      const p = (u, v) => [X + u * w + v * lean * -1, Y + v * h + u * w * .16], m = .035, u0 = c / 2 + m, u1 = (c + 1) / 2 - m, v0 = r / 3 + m * .8, v1 = (r + 1) / 3 - m * .8;
      const path = o => { g.beginPath(); [[u0 - o, v0 - o], [u1 + o, v0 - o], [u1 + o, v1 + o], [u0 - o, v1 + o]].forEach((k, i) => g[i ? 'lineTo' : 'moveTo'](...p(...k))); g.fill(); };
      g.fillStyle = rgb(SUN, .05 * a); path(.03); path(.018); g.fillStyle = rgb(SUN, .52 * a); path(0);
    }
    g.restore();
    const wash = g.createRadialGradient(X + w / 2, Y + h / 2, 0, X + w / 2, Y + h / 2, dh * 1.5); wash.addColorStop(0, rgb(SUN, .13 * a)); wash.addColorStop(1, rgb(SUN, 0)); g.globalCompositeOperation = 'screen'; g.fillStyle = wash; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
    // dust in it; a quick run of notes shakes it
    let stir = 0; for (const u of cue.runs) if (t >= u && t < u + 1.6) stir = Math.max(stir, 1 - (t - u) / 1.6);
    for (let i = 0; i < 46; i++) { const r1 = (i * .6180339) % 1, r2 = (i * .7548777) % 1, r3 = (i * .5698403) % 1, u = calm ? 0 : t, mx = X + w * (1.5 * r1 - .2) + Math.sin(u * .21 + i) * w * .05, my = Y + h * (((r2 - u * (.006 + .012 * r3)) % 1 + 1) % 1) * 1.15; g.fillStyle = rgb([255, 236, 204], a * (.12 + .5 * stir * r3) * (.5 + .5 * Math.sin(u * .8 + i * 2.1))); g.beginPath(); g.arc(mx, my, px * (.7 + 1.3 * r3), 0, 7); g.fill(); }
  }

  // the lamp: the gap itself, what spills on the boards, and somebody's feet going past inside
  if (lamp > 0) {
    let hit = 0; for (const [u, , v] of cue.notes) if (t >= u && t < u + .5) hit = Math.max(hit, v * (1 - (t - u) / .5)); if (calm) hit = 0;
    const L = lamp * (.8 + .2 * hit), over = 1 - .55 * day, deep = (H - line) * .72;
    g.save(); g.globalCompositeOperation = 'lighter';
    q = g.createLinearGradient(0, line, 0, line + deep); q.addColorStop(0, rgb(LIT, .5 * L * over)); q.addColorStop(.18, rgb(LIT, .2 * L * over)); q.addColorStop(.55, rgb(LIT, .06 * L * over)); q.addColorStop(1, rgb(LIT, 0));
    for (const o of [1, 1.12, 1.3]) { g.fillStyle = q; g.globalAlpha = .42; g.beginPath(); g.moveTo(cx - dw / 2, line - gap * .4); g.lineTo(cx + dw / 2, line - gap * .4); g.lineTo(cx + dw / 2 * o * f(line + deep) * 1.06, line + deep); g.lineTo(cx - dw / 2 * o * f(line + deep) * 1.06, line + deep); g.fill(); }
    g.globalAlpha = 1;
    // the notes, sliding out: low ones on the left, high ones on the right
    for (const [u, m, v] of cue.notes) { const age = t - u; if (age < 0 || age > 2.4) continue; const k = age / 2.4, go = calm ? .12 : 1 - Math.pow(1 - k, 2.2), y = line + deep * 1.1 * go, x = (clamp(m / 20) - .5) * dw * .86, w = dw * .062, h = gap * (.7 + 3.2 * go); g.fillStyle = rgb([255, 214, 146], (1 - k) * (1 - k) * (.35 + .75 * v) * (1 - .3 * day)); g.beginPath(); g.moveTo(fx(x - w, y), y); g.lineTo(fx(x + w, y), y); g.lineTo(fx(x + w, y + h), y + h); g.lineTo(fx(x - w, y + h), y + h); g.fill(); }
    g.restore();
    const glow = g.createRadialGradient(cx, line, 0, cx, line, dw * 1.1); glow.addColorStop(0, rgb(LIT, .22 * L * over)); glow.addColorStop(1, rgb(LIT, 0)); g.globalCompositeOperation = 'lighter'; g.fillStyle = glow; g.fillRect(cx - dw * 1.2, line - dw * 1.2, dw * 2.4, dw * 2.4); g.globalCompositeOperation = 'source-over';
    g.fillStyle = rgb([255, 226, 170], L); g.fillRect(x0, line - gap, dw, gap);
    if (t < cue.nod[0] - .5 || t > cue.nod[1]) {  // up and down, while they think; in the middle they have sat down
      const u = calm ? 1 : t, walk = Math.sin(u * .23 + 1) * .9, step = Math.sin(u * 1.9) * .035 * Math.abs(Math.cos(u * .23 + 1)), show = Math.min(clamp((cue.nod[0] - .5 - t) / 1.5) + (t > cue.nod[1] ? 1 : 0), 1);
      for (const [d, s] of [[-.075, step], [.075, -step]]) { const x = (walk * .62 + d + s) * dw, w = dw * .042; if (Math.abs(x) + w > dw / 2) continue; g.fillStyle = rgb(dark, .92 * show); g.fillRect(cx + x - w, line - gap, 2 * w, gap); const z = g.createLinearGradient(0, line, 0, line + deep * .5); z.addColorStop(0, rgb(dark, .55 * show)); z.addColorStop(1, rgb(dark, 0)); g.fillStyle = z; g.beginPath(); g.moveTo(cx + x - w, line); g.lineTo(cx + x + w, line); g.lineTo(fx(x + w * 1.5, line + deep * .5), line + deep * .5); g.lineTo(fx(x - w * 1.5, line + deep * .5), line + deep * .5); g.fill(); }
    }
  } else { g.fillStyle = rgb(dark); g.fillRect(x0, line - gap, dw, gap); }

  // darker towards the edges
  q = g.createRadialGradient(cx, line - dh * .35, dh * .4, cx, line - dh * .35, Math.hypot(W, H) * .62); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, `rgba(4,5,9,${.72 - .22 * day})`); g.fillStyle = q; g.fillRect(0, 0, W, H);
}
