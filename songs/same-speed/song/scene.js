// The view from our window at night: their train beside us. Its speed against ours is the song. Level, its windows stand still and only the ground runs.
function scene(g, W, H, t, beat, cue, calm) {
  const cl = x => Math.max(0, Math.min(1, x)), ease = x => { x = cl(x); return x * x * (3 - 2 * x) }, mix = (a, b, x) => a + (b - a) * x, rnd = (i, n) => { const v = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v) };
  const phone = W < H * 1.05, u = Math.min(W, H * 1.7) / 100, run = calm ? 20 : t;
  const home = cue.home.reduce((m, [a, z]) => Math.max(m, ease((t - a) / .5) * (1 - ease((t - z) / .8))), 0);
  const inT = t >= cue.tunnel && t < cue.clear, knock = Math.exp(-(((t - cue.zero) % cue.beat + cue.beat) % cue.beat) / .12);
  // night, a low hill, far lamps
  const sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, '#081020'); sky.addColorStop(.62, '#13233f'); sky.addColorStop(1, '#0a1220'); g.fillStyle = sky; g.fillRect(0, 0, W, H);
  const hy = H * .56;
  if (!inT) {
    for (let i = 0; i < 34; i++) { g.fillStyle = `rgba(220,230,255,${.15 + .35 * rnd(i, 2)})`; g.fillRect(rnd(i, 0) * W, rnd(i, 1) * hy * .8, u * .14, u * .14) }
    g.fillStyle = '#0a1526'; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W + 8; x += 8) { const w = (x + run * u * 5) / u; g.lineTo(x, hy - u * (2.2 + 1.8 * Math.sin(w * .06) + 1.1 * Math.sin(w * .17 + 1))) } g.lineTo(W, H); g.fill();
    for (let i = 0; i < 9; i++) { const x = ((rnd(i, 5) * W * 1.3 - run * u * 7) % (W * 1.3) + W * 1.3) % (W * 1.3) - W * .15; g.fillStyle = `rgba(240,165,82,${.35 + .4 * rnd(i, 6)})`; g.beginPath(); g.arc(x, hy + u * (1 + 2 * rnd(i, 7)), u * .22, 0, 7); g.fill() }
  }
  // their train: where it is against us
  const slide = t < cue.near ? mix(1.45, 0, ease((t - cue.zero) / (cue.near - cue.zero))) : t > cue.out ? -1.9 * Math.pow(cl((t - cue.out) / (cue.end - cue.out)), 1.7) : 0;
  const sway = calm ? 0 : Math.sin(t * 1.1) * u * .25 * (1 - .6 * home), x0 = W * .5 + slide * W + sway, top = H * (phone ? .33 : .27) - knock * u * .12, tall = H * (phone ? .25 : .34), ww = tall * .95, gap = tall * .34;
  if (!inT) {
    g.fillStyle = '#16233a'; g.fillRect(x0 - W * 1.1, top - tall * .3, W * 2.2, tall * 1.85); g.fillStyle = '#c9703a'; g.fillRect(x0 - W * 1.1, top + tall * 1.2, W * 2.2, tall * .05);
    for (let i = -4; i <= 4; i++) {
      const x = x0 + i * (ww + gap) - ww / 2; if (x > W || x + ww < 0) continue; const lit = i === 0;
      g.fillStyle = lit ? '#f3b765' : i % 3 === 0 ? '#22324d' : '#1b2942'; g.beginPath(); g.roundRect(x, top, ww, tall, tall * .09); g.fill();
      if (!lit) continue;
      const glow = g.createRadialGradient(x + ww / 2, top + tall / 2, 0, x + ww / 2, top + tall / 2, tall * (1.4 + .5 * home)); glow.addColorStop(0, `rgba(255,200,120,${.28 + .25 * home})`); glow.addColorStop(1, 'rgba(255,170,90,0)'); g.fillStyle = glow; g.fillRect(x - tall * 1.5, top - tall * 1.5, ww + tall * 3, tall * 4);
      g.save(); g.beginPath(); g.roundRect(x, top, ww, tall, tall * .09); g.clip();
      const cx = x + ww * .5, up = ease((home - .1) / .5); g.fillStyle = '#5a2f22'; g.beginPath(); g.ellipse(cx, top + tall * 1.04, ww * .36, tall * .36, 0, 0, 7); g.fill(); g.fillRect(cx - ww * .06, top + tall * .55, ww * .12, tall * .2); g.beginPath(); g.ellipse(cx, top + tall * .42, ww * .145, tall * .185, 0, 0, 7); g.fill();
      if (t >= cue.orange[0] && t < cue.orange[1]) { const o = ease((t - cue.orange[0]) / 1); g.fillStyle = '#ff7a1e'; g.beginPath(); g.arc(cx + ww * .24, top + tall * mix(1.1, .72, o), tall * .075, 0, 7); g.fill() }
      hand(g, cx + ww * .27, top + tall * mix(1.35, .52, up), tall * .2, '#5a2f22', -1); g.restore();
    }
  }
  // ground and rails, running
  const gy = H * (phone ? .74 : .8); g.fillStyle = inT ? '#05080f' : '#0a111d'; g.fillRect(0, gy, W, H - gy);
  for (let i = 0; i < 26; i++) { const x = ((i / 26 * W * 1.2 - run * u * 46) % (W * 1.2) + W * 1.2) % (W * 1.2) - W * .1; g.fillStyle = 'rgba(143,162,196,.16)'; g.fillRect(x, gy + (H - gy) * .3, u * 3.6, u * .5) }
  g.fillStyle = 'rgba(143,162,196,.35)'; g.fillRect(0, gy + (H - gy) * .22, W, u * .22);
  if (inT) { // the wall, its lamps, and only our own face
    g.fillStyle = '#070b14'; g.fillRect(0, 0, W, gy); const p = W * .55;
    for (let i = 0; i < 4; i++) { const x = ((i * p - run * u * 90) % (p * 4) + p * 4) % (p * 4) - p; const l = g.createLinearGradient(x, 0, x + u * 16, 0); l.addColorStop(0, 'rgba(240,165,82,0)'); l.addColorStop(.5, 'rgba(240,165,82,.42)'); l.addColorStop(1, 'rgba(240,165,82,0)'); g.fillStyle = l; g.fillRect(x, H * .16, u * 16, u * .7) }
    const a = .30 + .16 * knock, cx = W * .5, cy = H * (phone ? .42 : .42); g.fillStyle = `rgba(143,162,196,${a})`; g.beginPath(); g.ellipse(cx, cy, tall * .16, tall * .215, 0, 0, 7); g.fill(); g.fillRect(cx - tall * .06, cy + tall * .19, tall * .12, tall * .15); g.beginPath(); g.ellipse(cx, cy + tall * .66, tall * .37, tall * .34, 0, Math.PI, 0); g.fill();
  }
  // our glass: a frame, some breath, our hand
  const ours = Math.max(home, inT ? .5 : 0); if (ours > .01) hand(g, W * .5 + ww * .27, top + tall * .52 + H * .9 * (1 - ease(ours * (inT ? 2 : 1))), tall * .235, `rgba(217,226,243,${inT ? .34 : .5})`, 1);
  if (inT || t < cue.near || home) { const f = g.createRadialGradient(W * .5, H * .5, H * .2, W * .5, H * .5, Math.max(W, H) * .7); f.addColorStop(0, 'rgba(0,0,0,0)'); f.addColorStop(1, 'rgba(3,6,12,.55)'); g.fillStyle = f; g.fillRect(0, 0, W, H) }
}
function hand(g, x, y, s, c, side) { // a palm flat on the glass
  g.save(); g.translate(x, y); g.scale(side, 1); g.fillStyle = c; g.beginPath(); g.roundRect(-s * .36, -s * .3, s * .72, s * .78, s * .26);
  [[-.27, .62, -.10], [-.09, .74, -.03], [.09, .70, .04], [.26, .54, .12]].forEach(([a, l, r]) => { const w = s * .088; g.moveTo(0, 0); const m = new DOMMatrix().translate(a * s, -s * .2).rotate(r * 57); const p = new Path2D(); p.roundRect(-w, -l * s, w * 2, l * s + s * .1, w); const q = new Path2D(); q.addPath(p, m); g.fill(q) });
  g.fill(); g.rotate(.95); g.beginPath(); g.roundRect(s * .08, -s * .56, s * .19, s * .56, s * .095); g.fill(); g.restore();
}
