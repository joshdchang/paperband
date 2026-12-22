// Telephone wires at dusk. The tune runs along them: each sung syllable is a drop of honey at the height of its note.
const scene = (() => {
  let g, CUE, calm;
  const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) };
  let W, H, D, sky, blades;
  function size() { D = Math.min(2, devicePixelRatio || 1);
    sky = document.createElement('canvas'); sky.width = W; sky.height = H; const q = sky.getContext('2d'), k = q.createLinearGradient(0, 0, 0, H * .8); [['#0f1a2b', 0], ['#1d2b41', .38], ['#48475c', .66], ['#8c5f5a', .84], ['#c98a5c', 1]].forEach(([v, p]) => k.addColorStop(p, v)); q.fillStyle = k; q.fillRect(0, 0, W, H);
    for (let i = 0; i < 130; i++) { const y = rnd(i + 5) ** 1.5 * H * .5; q.fillStyle = `rgba(240,236,220,${(.75 - y / H) * (.25 + .6 * rnd(i * 3))})`; const s = D * (.6 + 1.1 * rnd(i * 7)); q.beginPath(); q.arc(rnd(i) * W, y, s, 0, 7); q.fill() }
    q.fillStyle = '#2b2f3c'; q.beginPath(); q.moveTo(0, H); for (let x = 0; x <= W + 8; x += 8) q.lineTo(x, H * (.735 + .022 * Math.sin(x / W * 5 + 1) + .012 * Math.sin(x / W * 13))); q.lineTo(W, H); q.fill();
    const n = Math.round(W / D / 3.2); blades = [...Array(n)].map((_, i) => [rnd(i + 2) * W, H * (.05 + .15 * rnd(i * 5) ** 1.4), rnd(i * 9), rnd(i * 11)]) }
  const inside = (l, t) => l.some(([s, e]) => t >= s && t < e), gap = () => CUE.beat * 16, near = () => W / (W > H * 1.1 ? 8.5 : 5.2), here = () => W * .42;
  function hang(t, x, i) { const span = near() * CUE.beat * 8, off = ((x - here() + t * near()) / span % 1 + 1) % 1, sag = H * (.052 + .006 * i); return H * (.2 + .062 * i) + sag * 4 * off * (1 - off) }
  const wireAt = m => (75 - m) / 17 * 4;
  let warm = 0;
  function field(t) {
    const b = Math.max(0, (t - CUE.start) / CUE.beat), hit = !calm && inside(CUE.kick, t) ? Math.exp(-(b % 1) * 2.8) : 0; let big = 0; for (const [s, e, v] of CUE.big) if (t >= s && t < e) big = v; warm += (big - warm) * .05;
    g.drawImage(sky, 0, 0); g.globalCompositeOperation = 'lighter'; const k = g.createRadialGradient(W * .5, H * .78, 0, W * .5, H * .78, Math.max(W, H) * .62); k.addColorStop(0, `rgba(236,140,70,${.1 + .3 * warm + .06 * hit * (warm + .3)})`); k.addColorStop(1, 'rgba(120,60,50,0)'); g.fillStyle = k; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
    const span = near() * CUE.beat * 8, first = Math.floor((t * near() - here()) / span) - 1; g.fillStyle = '#12161d';
    for (let i = first; i < first + W / span + 3; i++) { const x = here() - t * near() + i * span, w = 5 * D; g.fillRect(x - w / 2, H * .13, w, H * .8); for (let j = 0; j < 5; j += 2) g.fillRect(x - 17 * D, H * (.2 + .062 * j) - 1.5 * D, 34 * D, 3 * D) }
    for (let i = 0; i < 5; i++) { g.beginPath(); for (let x = 0; x <= W + 10; x += 10) g.lineTo(x, hang(t, x, i)); g.lineWidth = 1.3 * D; g.strokeStyle = `rgba(${18 + 190 * warm},${22 + 120 * warm},${30 + 40 * warm},${.85 - .25 * warm})`; g.stroke() }
    for (const [a, m, d, lean, far] of CUE.notes) { const x = here() + (a - t) * near(), end = x + d * near(); if (end < -30 || x > W + 30) continue; const i = wireAt(m), sung = t >= a, now = sung && t < a + d;
      const y = X => { const f = Math.floor(i), u = i - f; return hang(t, X, Math.min(4, f)) * (1 - u) + hang(t, X, Math.min(4, f + 1)) * u }; const s = (lean ? 4.6 : 3) * D, v = far ? .45 : 1;
      g.lineCap = 'round'; g.beginPath(); for (let X = x; X <= Math.max(x + .1, end - s * 1.6); X += 6) g.lineTo(X, y(X)); g.lineWidth = s * 1.25; g.strokeStyle = sung ? `rgba(240,182,88,${v * (now ? 1 : .55)})` : `rgba(247,239,223,${.2 * v})`; g.stroke();
      if (now) { const X = here(), Y = y(X), q = g.createRadialGradient(X, Y, 0, X, Y, 30 * D); q.addColorStop(0, `rgba(255,214,130,${.75 * v})`); q.addColorStop(1, 'rgba(255,180,80,0)'); g.fillStyle = q; g.fillRect(X - 30 * D, Y - 30 * D, 60 * D, 60 * D); g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(X, Y, s * .95, 0, 7); g.fill() }
      else if (sung && lean && !calm) { const age = t - a - d, X = here() - (t - a - Math.min(d, .2)) * near(), fall = age * age * H * .16; if (age < 1.6) { g.fillStyle = `rgba(240,182,88,${.8 * v * (1 - age / 1.6)})`; g.beginPath(); g.ellipse(X, y(X) + fall, s * .5, s * (.6 + age * .5), 0, 0, 7); g.fill() } } }
    if (!calm && t > CUE.rain[0] && t < CUE.rain[1]) { const v = Math.min(1, (t - CUE.rain[0]) / 5); g.strokeStyle = `rgba(200,215,225,${.3 * v})`; g.lineWidth = D; g.beginPath(); for (let i = 0; i < 90 * v; i++) { const x = rnd(i) * W * 1.1, y = ((rnd(i * 3) + t * (1.3 + .5 * rnd(i * 5))) % 1) * H * .95; g.moveTo(x, y); g.lineTo(x - 3 * D, y + 17 * D) } g.stroke() }
    const rings = inside(CUE.ring, t), px = W * (W > H * 1.1 ? .8 : .86), py = H * (W > H * 1.1 ? .86 : .8); if (rings) { const u = (t * 1.6) % 1; for (let j = 0; j < 3; j++) { const v = (u + j / 3) % 1; g.strokeStyle = `rgba(247,220,160,${.5 * (1 - v)})`; g.lineWidth = 1.5 * D; g.beginPath(); g.arc(px, py - 8 * D, (12 + 62 * v) * D, Math.PI * 1.1, Math.PI * 1.9); g.stroke() } }
    const jig = rings && !calm ? Math.sin(t * 95) * 1.2 * D : 0; g.save(); g.translate(px + jig, py); g.scale(D, D); g.fillStyle = '#0a0d10'; g.beginPath(); g.moveTo(-17, 14); g.lineTo(-11, -4); g.lineTo(11, -4); g.lineTo(17, 14); g.fill(); g.lineWidth = 7; g.lineCap = 'round'; g.strokeStyle = '#0a0d10'; g.beginPath(); g.moveTo(-17, -7); g.quadraticCurveTo(0, -17, 17, -7); g.stroke(); g.fillStyle = rings ? '#eab25a' : '#39444b'; g.beginPath(); g.arc(0, 5, 4.4, 0, 7); g.fill(); g.restore();
    g.strokeStyle = '#0b1013'; for (const [x, h, u, v] of blades) { const sway = calm ? u * 8 : Math.sin(t * (.7 + .3 * v) + x / W * 7) * 7 + hit * 3 + (u - .5) * 16; g.lineWidth = (1.1 + 1.6 * v) * D; g.beginPath(); g.moveTo(x, H * 1.01); g.quadraticCurveTo(x, H - h * .55, x + sway * D, H - h); g.stroke() }
    const s = g.createLinearGradient(0, H * .8, 0, H); s.addColorStop(0, 'rgba(16,22,28,0)'); s.addColorStop(.7, 'rgba(16,22,28,.8)'); s.addColorStop(1, '#10161c'); g.fillStyle = s; g.fillRect(0, H * .8, W, H * .2) }
  return (canvas, w_, h_, t, beat, cue, still) => { g = canvas; CUE = cue; calm = still; if (w_ !== W || h_ !== H) { W = w_; H = h_; size() } field(t) };
})();
