// A pier at night, seen from the water. She runs along it after a boat; every syllable is a stone skipped towards the lights. In the second verse the harbour's
// lights let go one at a time and swim after it. When the wood stops, so does she, until the last chorus.
const scene = (() => {
  let g, C, calm, W, H, D, sky;
  const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) }, mix = (a, b, u) => a + (b - a) * u, ease = u => (u = Math.max(0, Math.min(1, u)), u * u * (3 - 2 * u));
  const wide = () => W > H * 1.1, shore = () => H * .47, deck = () => H * (wide() ? .735 : .72), herX = () => W * (wide() ? .3 : .27), step = () => (wide() ? W / 9 : W / 5);
  function size() {
    D = Math.min(2, devicePixelRatio || 1); sky = document.createElement('canvas'); sky.width = W; sky.height = H; const q = sky.getContext('2d'), y = shore();
    let k = q.createLinearGradient(0, 0, 0, y); [['#07111a', 0], ['#0d2230', .5], ['#1d4149', .84], ['#4d6a62', 1]].forEach(([v, p]) => k.addColorStop(p, v)); q.fillStyle = k; q.fillRect(0, 0, W, y);
    for (let i = 0; i < 150; i++) { q.fillStyle = `rgba(235,240,225,${.12 + .6 * rnd(i * 3) ** 2})`; q.beginPath(); q.arc(rnd(i) * W, rnd(i + 9) ** 1.4 * y * .92, D * (.5 + rnd(i * 7)), 0, 7); q.fill() }
    k = q.createLinearGradient(0, y, 0, H); [['#37565a', 0], ['#143039', .12], ['#0c1f28', .5], ['#0a151c', 1]].forEach(([v, p]) => k.addColorStop(p, v)); q.fillStyle = k; q.fillRect(0, y, W, H - y);
  }
  const held = t => C.hold.reduce((s, [a, b]) => s + Math.max(0, Math.min(t, b) - a), 0);
  const gone = t => { t = Math.min(t, C.stand); return t < C.run ? Math.max(0, t - C.far) * .25 : (C.run - C.far) * .25 + (t - C.run) - held(t) }; // how far she has run, in seconds of running
  const running = t => t > C.far && t < C.stand && !C.hold.some(([a, b]) => t >= a && t < b);
  const boat = t => { const u = t / C.end, near = t > C.jump ? ease((t - C.jump) / (C.end - C.jump)) : 0; return [W * mix(wide() ? .56 : .5, wide() ? .8 : .78, ease(u * 1.35)), mix(1.15, .5, ease(u * 1.3)) + .3 * near] };
  function glow(x, y, r, a, hue = '255,201,121') { const k = g.createRadialGradient(x, y, 0, x, y, r); k.addColorStop(0, `rgba(${hue},${a})`); k.addColorStop(1, `rgba(${hue},0)`); g.fillStyle = k; g.fillRect(x - r, y - r, 2 * r, 2 * r) }
  function shine(x, y, w, long, a, t) { for (let i = 0; i < 9; i++) { const u = i / 9, s = w * (1 - .6 * u) * (.7 + .5 * Math.sin(t * 1.7 + i * 2.1 + x)); g.fillStyle = `rgba(255,201,121,${a * (1 - u) * .7})`; g.fillRect(x - s / 2 + Math.sin(t * 1.1 + i * 1.7) * 1.6 * D, y + u * long, s, 1.5 * D) } }
  function ship(t, hot) {
    const [x, k] = boat(t), y = shore() + 1.5 * D, s = k * D * (wide() ? 1.35 : 1.05), bob = calm ? 0 : Math.sin(t * .9) * .8 * D;
    shine(x - 22 * s, y + 5 * s, 34 * s, 74 * s, .34 + .3 * hot, t); shine(x + 26 * s, y + 5 * s, 30 * s, 62 * s, .28 + .3 * hot, t + 3);
    g.save(); g.translate(x, y + bob); g.scale(s, s); g.fillStyle = '#081016'; g.beginPath(); g.moveTo(-66, -11); g.lineTo(74, -13); g.lineTo(60, 3); g.lineTo(-58, 3); g.fill(); g.fillRect(-44, -24, 82, 14); g.fillRect(-30, -34, 48, 11); g.fillRect(-4, -48, 11, 15); g.fillRect(44, -46, 1.6, 34);
    for (let i = 0; i < 11; i++) { g.fillStyle = `rgba(255,205,128,${.62 + .3 * hot + .08 * Math.sin(i * 9)})`; g.fillRect(-40 + i * 7, -20, 3.6, 4.6) } for (let i = 0; i < 6; i++) g.fillRect(-26 + i * 7.4, -31, 3.6, 4.4); g.restore();
    glow(x, y - 16 * s, 78 * s, .2 + .34 * hot); glow(x + 45 * s, y - 46 * s, 9 * s, .8) }
  function harbour(t) { // fourteen lights on the left; from the second verse they come loose
    const y = shore(), [bx, k] = boat(t);
    for (let i = 0; i < 14; i++) { const x0 = W * (.02 + .3 * (i + .6 * rnd(i + 3)) / 14), off = C.lights + i * C.beat * 1.15, u = (t - off) / 21; let x = x0, h = y - (1 + 5 * rnd(i * 5)) * D, a = .85;
      if (u > 0) { const v = ease(u); x = mix(x0, bx - 30 * k * D + 60 * k * D * rnd(i), v); h = y + 3 * D + Math.sin(Math.PI * v) * (H * (.05 + .13 * rnd(i * 7))) + Math.sin(t * 1.4 + i) * 1.6 * D; a = v > .97 ? (1 - v) / .03 * .85 : .95; shine(x, h + 3 * D, 5 * D, 22 * D, .4 * a, t + i) } else shine(x, y + 3 * D, 4 * D, 30 * D, .3, t + i);
      if (a <= 0) continue; glow(x, h, 13 * D, .5 * a); g.fillStyle = `rgba(255,226,170,${a})`; g.beginPath(); g.arc(x, h, 1.7 * D, 0, 7); g.fill() } }
  function water(t, hit) { const y = shore(); g.lineWidth = D; for (let i = 0; i < 64; i++) { const u = rnd(i * 3) ** 1.6, Y = y + 5 * D + u * (H - y) * .62, w = (10 + 90 * u) * D * (.5 + rnd(i * 5)), x = ((rnd(i) * W * 1.3 - (calm ? 0 : t * (2 + 9 * u) * D)) % (W * 1.3) + W * 1.3) % (W * 1.3) - W * .15, a = (.05 + .1 * (1 - u)) * (.6 + .4 * Math.sin(t * .8 + i)) + .05 * hit; g.strokeStyle = `rgba(150,196,190,${a})`; g.beginPath(); g.moveTo(x - w / 2, Y); g.quadraticCurveTo(x, Y - 2.4 * D * (1 + u), x + w / 2, Y); g.stroke() } }
  function stones(t, from) { const [bx] = boat(t), y0 = deck() + H * .02, y1 = shore() + 9 * D;
    for (const [a, d, high, way, lean] of C.notes) { const age = t - a; if (age < 0 || age > d + 2.4) continue; const x = mix(from + W * .05, bx - W * .03, .08 + .9 * way), y = mix(y0, y1, .25 + .68 * high), r = (7 + 11 * lean + 30 * Math.min(age, 2.4)) * D * mix(1.25, .6, high), v = Math.max(0, 1 - Math.max(0, age - d * .6) / 2);
      for (let j = 0; j < 2 + lean; j++) { const q = r * (1 - .3 * j); g.strokeStyle = `rgba(255,220,160,${.42 * v * (1 - .22 * j)})`; g.lineWidth = (1 + .8 * lean) * D; g.beginPath(); g.ellipse(x, y, q, q * .24, 0, 0, 7); g.stroke() }
      if (age < d) { glow(x, y - 2 * D, (16 + 14 * lean) * D, .5); g.fillStyle = '#fff4dc'; g.beginPath(); g.arc(x, y - 2 * D, (1.6 + 1.1 * lean) * D, 0, 7); g.fill() } } }
  function pier(t) { const y = deck(), x = herX(), end = x + (gone(C.stand) - gone(t)) * step() + 16 * D, off = gone(t) * step(), gap = 9 * D, post = 74 * D, right = Math.min(W + gap, end);
    g.fillStyle = '#050b0f'; for (let p = Math.floor(off / post) * post; p - off + x < right + post; p += post) for (const q of [p - off + x - Math.ceil(x / post) * post, p - off + x]) if (q < right - 6 * D && q > -20) { g.fillRect(q, y, 6 * D, H - y); g.fillRect(q - 26 * D, y + 20 * D, 58 * D, 3 * D) }
    for (let p = -(((off % gap) + gap) % gap); p < right; p += gap) { const w = Math.min(gap - 1.6 * D, right - p); g.fillStyle = '#0b171d'; g.fillRect(p, y - 1 * D, w, 7 * D); g.fillStyle = 'rgba(160,190,180,.2)'; g.fillRect(p, y - 1 * D, w, 1.2 * D) } return end }
  function her(t) { const jump = (t - C.jump) / (C.beat * 1.5), y = deck(), x = herX(), s = D * (wide() ? 1.25 : 1.1);
    if (jump >= 0) { const swim = ease((t - C.jump) / (C.end - C.jump)), [bx] = boat(t), X = mix(x + 60 * D, bx - W * .1, swim), Y = mix(y + H * .03, shore() + H * .06, swim);
      if (jump < 1) { const a = x + 90 * D * jump, b = y - 20 * D - Math.sin(Math.PI * Math.min(1, jump * 1.2)) * 46 * D + jump * jump * 66 * D; body(a, b, s, 0, 1, t) } else { const r = Math.max(0, 1 - (jump - 1) / 3); for (let i = 0; i < 4; i++) { g.strokeStyle = `rgba(230,245,235,${.55 * r})`; g.lineWidth = 1.6 * D; g.beginPath(); g.ellipse(x + 90 * D, y + H * .035, (jump - 1) * (30 + 26 * i) * D, (jump - 1) * (7 + 6 * i) * D, 0, 0, 7); g.stroke() } glow(X, Y, 24 * D, .55); shine(X, Y + 4 * D, 9 * D, 26 * D, .5, t); g.fillStyle = '#fff4dc'; g.beginPath(); g.arc(X, Y + (calm ? 0 : Math.sin(t * 2.4) * 1.6 * D), 3 * D, 0, 7); g.fill() } return X }
    if (t > C.far - .4) { const on = running(t) && t > C.run; body(x, y, s, on ? (t - C.zero) / C.beat : 0, on ? 1 : 0, t) } return x }
  function body(x, y, s, b, go, t) { const a = go ? Math.sin(b * Math.PI) : .16, lift = go && !calm ? Math.abs(Math.cos(b * Math.PI)) * 3 : 0, flap = calm ? 3 : Math.sin(t * 7) * 2 + (go ? 9 : 2);
    g.save(); g.translate(x, y - 1); g.scale(s, s); g.translate(0, -lift); g.strokeStyle = '#04090c'; g.fillStyle = '#04090c'; g.lineCap = 'round'; g.lineWidth = 3.4; for (const k of [1, -1]) { g.beginPath(); g.moveTo(0, -15); g.quadraticCurveTo(k * a * 7 + 2 * go, -9, k * a * 10 - (go ? 3 : 0), 0); g.stroke() }
    g.beginPath(); g.moveTo(-3.5, -33); g.lineTo(4.5, -33); g.lineTo(5, -14); g.quadraticCurveTo(-2, -12, -6 - flap, -12 - flap * .25); g.lineTo(-4.4, -24); g.fill(); g.lineWidth = 2.8; g.beginPath(); g.moveTo(1, -30); g.lineTo(8 + 3 * go, -27 - 7 * go - a * 3); g.stroke(); g.beginPath(); g.arc(2 + go, -38, 4.6, 0, 7); g.fill(); g.beginPath(); g.moveTo(-1, -41); g.quadraticCurveTo(-6 - flap * .5, -40, -8 - flap * .6, -36); g.lineTo(-1, -36); g.fill();
    g.strokeStyle = 'rgba(255,214,150,.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(5, -32); g.lineTo(5.4, -15); g.stroke(); g.beginPath(); g.arc(2 + go, -38, 4.6, -1.1, 1); g.stroke(); g.restore() }
  return (canvas, w_, h_, t, beat, cue, still) => { g = canvas; C = cue; calm = still; if (w_ !== W || h_ !== H) { W = w_; H = h_; size() }
    const b = Math.max(0, (t - C.zero) / C.beat), big = C.big.some(([a, z]) => t >= a && t < z), hit = beat && big && !calm ? Math.exp(-(b % 2) * 2.2) : 0, call = C.call.some(([a, z]) => t >= a && t < z) ? .6 + .4 * Math.sin(t * 5) : 0;
    g.drawImage(sky, 0, 0); if (big) glow(W * .6, shore(), Math.max(W, H) * .5, .1 + .07 * hit); water(t, hit); harbour(t); ship(t, Math.max(call, .5 * hit)); const x = t < C.jump ? herX() : her(t); stones(t, x); pier(t); if (t < C.jump || t < C.jump + C.beat * 1.5) her(t);
    const k = g.createLinearGradient(0, H * .8, 0, H); k.addColorStop(0, 'rgba(10,21,28,0)'); k.addColorStop(.75, 'rgba(10,21,28,.88)'); k.addColorStop(1, '#0a151c'); g.fillStyle = k; g.fillRect(0, H * .8, W, H * .2) };
})();
