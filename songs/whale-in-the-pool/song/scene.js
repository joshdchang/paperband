// A public pool at night, cut in half so you can see the bottom. The light on the floor of it is the moon she sings about.
// Everything moves on the song's own clock: hands on rungs, the jump, the splash, the whale turning.
function scene(g, W, H, t, beat, cue, calm) {
  const S = Math.min(W, H * 1.6), px = v => v * S / 1000, lerp = (a, b, k) => a + (b - a) * k, cl = v => Math.max(0, Math.min(1, v)), ease = k => k * k * (3 - 2 * k);
  const tall = W < H * 1.15, top = H * (tall ? .50 : .47), deep = H * 1.02;           // the water line, and the floor
  const under = ease(cl(cue.under.reduce((v, [a, z]) => Math.max(v, Math.min((t - a) / 1.2, (z - t) / 1.0)), 0)));   // how far down we are looking
  const cam = under * H * .10, y0 = top - cam;
  const pulse = beat && !calm ? Math.exp(-3.2 * (((t - cue.zero) / beat) % 1)) : 0;
  // night
  let q = g.createLinearGradient(0, 0, 0, y0); q.addColorStop(0, '#0b1420'); q.addColorStop(1, '#1b2a35'); g.fillStyle = q; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 46; i++) { const x = (i * 7919 % 997) / 997 * W, y = (i * 6101 % 991) / 991 * y0 * .8; g.fillStyle = `rgba(235,232,214,${.16 + .22 * ((i * 37 % 10) / 10)})`; g.fillRect(x, y, px(1.8), px(1.8)) }
  // houses, and the street lights that come on when she hums
  g.fillStyle = '#0d161e'; for (let i = 0; i < 9; i++) { const w = W / 8.2, h = px(46 + (i * 53 % 34)); g.beginPath(); g.moveTo(i * w - w * .2, y0); g.lineTo(i * w - w * .2, y0 - h); g.lineTo(i * w + w * .22, y0 - h - px(22)); g.lineTo(i * w + w * .64, y0 - h); g.lineTo(i * w + w * .64, y0); g.fill() }
  cue.lights.forEach(([a, i]) => { if (t < a) return; const x = W * (.10 + .17 * i), y = y0 - px(98), r = px(64), k = cl((t - a) / .5); const c = g.createRadialGradient(x, y, 0, x, y, r); c.addColorStop(0, `rgba(255,176,92,${.85 * k})`); c.addColorStop(.12, `rgba(255,166,82,${.34 * k})`); c.addColorStop(1, 'rgba(255,160,80,0)'); g.fillStyle = c; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.fillStyle = '#0d161e'; g.fillRect(x - px(1.4), y, px(2.8), y0 - y) });
  // water, lit from the bottom
  const lx = W * .40, ly = H * .93, glow = .62 + .10 * pulse + .12 * under;
  q = g.createLinearGradient(0, y0, 0, deep); q.addColorStop(0, '#1d6f78'); q.addColorStop(.5, '#0f4a58'); q.addColorStop(1, '#0a3040'); g.fillStyle = q; g.fillRect(0, y0, W, H - y0);
  q = g.createRadialGradient(lx, ly, 0, lx, ly, S * .62); q.addColorStop(0, `rgba(238,248,214,${glow})`); q.addColorStop(.10, `rgba(170,232,206,${glow * .55})`); q.addColorStop(1, 'rgba(90,190,190,0)'); g.fillStyle = q; g.fillRect(0, y0, W, H - y0);
  // the lanes on the floor bend out of her way
  g.save(); g.beginPath(); g.rect(0, y0, W, H - y0); g.clip();
  const turn = calm ? .4 : t * .105, wx = W * .56 + Math.sin(turn) * W * .17, wy = lerp(y0 + (H - y0) * .60, y0 + (H - y0) * .46, under), dir = Math.cos(turn), big = S * (.40 + .05 * under) * (tall ? 1.12 : 1);
  g.lineWidth = px(5); g.strokeStyle = 'rgba(6,34,46,.42)';
  for (let i = 0; i < 7; i++) { g.beginPath(); for (let s = 0; s <= 24; s++) { const x0 = W * (i / 6.0) + (s / 24 - .5) * W * .10, y = lerp(y0 + (H - y0) * .30, H, s / 24), d = (x0 - wx) / (big * .62), push = 2.2 * d * Math.exp(-d * d) * big * .13 * Math.sin(Math.PI * s / 24), x = x0 + push + (calm ? 0 : Math.sin(t * 1.3 + s * .5 + i) * px(3)); s ? g.lineTo(x, y) : g.moveTo(x, y) } g.stroke() }
  // the whale: drawn as one long line, turning over
  const sing = cl(cue.whale.reduce((v, [a, z]) => Math.max(v, Math.min((t - a) / .4, (z - t) / .6)), 0)), seen = lerp(.55, 1, Math.max(sing, under)), roll = calm ? 0 : Math.sin(turn * 2.1) * .16, fluke = calm ? 0 : Math.sin(t * 1.05) * .10;
  g.save(); g.translate(wx, wy); g.scale(Math.abs(dir) < .16 ? .16 * Math.sign(dir || 1) : dir, 1); g.rotate(roll); g.scale(big, big);
  g.globalAlpha = seen;
  const body = () => { g.beginPath(); g.moveTo(.62, .02); g.bezierCurveTo(.60, -.075, .42, -.135, .20, -.132); g.bezierCurveTo(.02, -.13, -.10, -.125, -.17, -.145); g.lineTo(-.215, -.108); g.bezierCurveTo(-.34, -.078, -.47, -.035, -.58, -.005 + fluke * .5); g.bezierCurveTo(-.62, -.045 + fluke, -.70, -.085 + fluke, -.76, -.075 + fluke); g.bezierCurveTo(-.73, -.03 + fluke, -.70, .0 + fluke, -.66, .012 + fluke); g.bezierCurveTo(-.70, .035 + fluke, -.73, .075 + fluke, -.74, .115 + fluke); g.bezierCurveTo(-.67, .10 + fluke, -.61, .065 + fluke, -.575, .03 + fluke * .5); g.bezierCurveTo(-.40, .065, -.24, .115, -.02, .135); g.bezierCurveTo(.22, .155, .56, .135, .62, .02); g.closePath() };
  q = g.createLinearGradient(0, -.15, 0, .16); q.addColorStop(0, '#0b2b3a'); q.addColorStop(.62, '#0d3444'); q.addColorStop(1, '#5fa8a4'); g.fillStyle = q; body(); g.fill();
  g.save(); body(); g.clip(); g.strokeStyle = 'rgba(10,44,58,.75)'; g.lineWidth = .0045; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(.61 - i * .004, .035 + i * .011); g.bezierCurveTo(.40, .06 + i * .012, .20, .07 + i * .011, .02 - i * .012, .055 + i * .011); g.stroke() } g.restore();
  g.fillStyle = '#0a2836'; g.beginPath(); g.moveTo(.24, .07); g.bezierCurveTo(.18, .20 + fluke * .4, .06, .31 + fluke, -.08, .355 + fluke); g.bezierCurveTo(-.05, .25 + fluke * .6, .04, .13, .13, .06); g.fill();
  g.fillStyle = 'rgba(214,240,214,.9)'; g.beginPath(); g.ellipse(.455, .028, .0085, .0085, 0, 0, 7); g.fill();
  g.restore();
  // her song, as rings
  if (sing > 0 && !calm) for (let i = 0; i < 4; i++) { const k = (t * .42 + i / 4) % 1; g.strokeStyle = `rgba(206,244,222,${.30 * sing * (1 - k)})`; g.lineWidth = px(2.2); g.beginPath(); g.arc(wx + dir * big * .5, wy, big * (.12 + .75 * k), 0, 7); g.stroke() }
  g.restore();
  // the surface
  g.beginPath(); g.moveTo(0, y0); const rough = calm ? 0 : 1; let hit = -9; cue.splash.forEach(a => { if (t >= a) hit = a }); const age = t - hit, dx = W * (tall ? .50 : .60);
  for (let i = 0; i <= 120; i++) { const x = i / 120 * W, d = Math.abs(x - dx) / S, wave = hit > 0 ? Math.sin(d * 46 - age * 9) * Math.exp(-d * 2.2 - age * .75) * px(15) : 0; g.lineTo(x, y0 + rough * (Math.sin(x / px(38) + t * 1.4) * px(1.8) + wave)) }
  g.lineTo(W, y0 + px(4)); g.strokeStyle = 'rgba(190,240,226,.75)'; g.lineWidth = px(2.4); g.stroke();
  // the high board
  const bx = W * (tall ? .74 : .80), by = y0 - px(tall ? 250 : 235), tip = bx - px(150), rung = i => y0 - px(12) - (y0 - px(12) - by) * i / 9;
  const jump = cue.jump.filter(a => t >= a - .02).pop() ?? -9, since = t - jump, land = cue.splash.find(a => a > jump) ?? jump + 3.2, air = jump > 0 && t < land + .1, bounce = jump > 0 ? Math.sin(since * 34) * Math.exp(-since * 2.4) * px(12) : 0;
  g.strokeStyle = '#c9d6d2'; g.lineCap = 'round'; g.lineWidth = px(4); g.beginPath(); g.moveTo(bx, y0); g.lineTo(bx, by - px(26)); g.moveTo(bx + px(30), y0); g.lineTo(bx + px(30), by - px(26)); g.stroke();
  cue.rung.forEach(([a, i]) => { }); let lit = -1, la = 9; cue.rung.forEach(([a, i]) => { if (t >= a && t - a < .7) { lit = i; la = t - a } });
  for (let i = 0; i < 9; i++) { g.lineWidth = px(3); g.strokeStyle = i === lit ? `rgba(255,224,150,${1 - la * .9})` : '#8fa3a2'; g.beginPath(); g.moveTo(bx, rung(i)); g.lineTo(bx + px(30), rung(i)); g.stroke(); if (i === lit) { g.strokeStyle = `rgba(255,214,130,${.5 * (1 - la / .7)})`; g.beginPath(); g.arc(bx + px(15), rung(i), px(20 + 110 * la), 0, 7); g.stroke() } }
  g.strokeStyle = '#e8efe6'; g.lineWidth = px(6); g.beginPath(); g.moveTo(bx + px(34), by); g.quadraticCurveTo((bx + tip) / 2, by, tip, by + bounce); g.stroke();
  // somebody
  const near = cue.rung.filter(([a]) => t >= a - .12), last = near[near.length - 1], step = cue.step.filter(a => t >= a).pop() ?? -9;
  let x = -99, y = 0, lean = 0, hands = 0;
  if (air && since < 3.4) { const k = cl(since / (land - jump)), up = 4 * k * (1 - k); x = lerp(land - jump < .6 ? bx : tip, dx, k); y = lerp(by, y0, k * k * .55 + k * .45) - up * px(96); lean = lerp(0, 2.7, ease(cl((k - .25) / .7))); hands = 1 }
  else if (step > 0 && (!last || step > last[0]) && t - step < 1.6 && jump < step) { const n = cue.step.filter(a => t >= a && t - a < 3).length; x = lerp(bx + px(6), tip + px(8), cl(n / 3)); y = by }
  else if (last && t - last[0] < 1.4) { x = bx + px(15); y = rung(last[1]) + px(6); hands = 1 }
  if (x > 0 && y < y0 + px(6)) { g.save(); g.translate(x, y); g.rotate(-lean); g.fillStyle = g.strokeStyle = '#f3e9d2'; g.lineWidth = px(6); g.beginPath(); g.arc(0, -px(43), px(6.4), 0, 7); g.fill(); g.beginPath(); g.moveTo(0, -px(34)); g.lineTo(0, -px(17)); g.moveTo(0, -px(17)); g.lineTo(-px(4), 0); g.moveTo(0, -px(17)); g.lineTo(px(4), -px(1)); g.lineWidth = px(5); g.moveTo(0, -px(31)); g.lineTo(-px(7), -px(hands ? 47 : 18)); g.moveTo(0, -px(31)); g.lineTo(px(7), -px(hands ? 49 : 18)); g.stroke(); g.restore() }
  // the splash
  if (hit > 0 && age < 1.5) for (let i = 0; i < 34; i++) { const a = -Math.PI * (.14 + .72 * ((i * 61 % 34) / 34)), v = px(190 + (i * 97 % 230)), k = age, X = dx + Math.cos(a) * v * k, Y = y0 + Math.sin(a) * v * k * 1.5 + px(420) * k * k; if (Y < y0 + px(4)) { g.fillStyle = `rgba(222,248,236,${.9 - age * .55})`; g.beginPath(); g.arc(X, Y, px(2 + i % 4), 0, 7); g.fill() } }
}
