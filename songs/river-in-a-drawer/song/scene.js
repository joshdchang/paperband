// A kitchen drawer pulled out in the dark, with a river in it. Two pairs of hands above it, one from each side; every clap on the page is a clap here.
// The water rises a little every round. At the miss the hands on the right are not there any more.
const scene = (() => {
  let g, C, W, H, D, i0 = 0;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, u) => a + (b - a) * u, ease = u => (u = clamp(u), u * u * (3 - 2 * u));
  function last(t) { // the clap just gone and the next one
    if (i0 >= C.claps.length || C.claps[i0][0] > t) i0 = 0;
    while (i0 + 1 < C.claps.length && C.claps[i0 + 1][0] <= t) i0++;
    return [C.claps[i0], C.claps[i0 + 1]];
  }
  function palm(x, y, s, side, bend, light) { // one open hand seen from its edge, fingers up
    g.save(); g.translate(x, y); g.scale(side * s, s); g.rotate(-.16 + bend);
    const k = g.createLinearGradient(-14, 0, 14, 0); k.addColorStop(0, `rgba(58,48,42,1)`); k.addColorStop(1, `rgba(${150 + 90 * light},${118 + 72 * light},${92 + 52 * light},1)`); g.fillStyle = k;
    g.beginPath(); g.moveTo(-10, 60); g.quadraticCurveTo(-13, 24, -11, 4); g.quadraticCurveTo(-11, -30, -6, -52); g.quadraticCurveTo(-1, -61, 3, -52); g.quadraticCurveTo(7, -26, 9, -4); g.quadraticCurveTo(12, 14, 8, 30); g.quadraticCurveTo(7, 46, 9, 60); g.fill();
    g.beginPath(); g.moveTo(6, 22); g.quadraticCurveTo(17, 8, 15, -10); g.quadraticCurveTo(12, -17, 8, -9); g.lineTo(5, 6); g.fill();
    g.fillRect(-10, 58, 19, 150); g.restore();
  }
  function drawer(t, beat) {
    const w = Math.min(W * .8, H * 1.05), x = W / 2, y = H * .6, h = H * .15, inn = w * .42, u = clamp((t - C.fall) / (C.miss - C.fall)), open = ease((t - C.fall + .25) / .6);
    g.fillStyle = '#15120f'; g.beginPath(); g.moveTo(x - inn, y); g.lineTo(x + inn, y); g.lineTo(x + w / 2, y + h); g.lineTo(x - w / 2, y + h); g.fill();
    if (open > 0) { // the river
      const top = mix(y + h * .5, y + h * .04, u), k = g.createLinearGradient(0, y, 0, y + h); k.addColorStop(0, `rgba(96,132,136,${.75 * open})`); k.addColorStop(1, `rgba(14,30,36,${open})`); g.save(); g.beginPath(); g.moveTo(x - inn + 6 * D, top); g.lineTo(x + inn - 6 * D, top); g.lineTo(x + w / 2 - 9 * D, y + h); g.lineTo(x - w / 2 + 9 * D, y + h); g.clip(); g.fillStyle = k; g.fillRect(0, y, W, h);
      g.lineWidth = 1.2 * D;
      for (let i = 0; i < 26; i++) { const v = (i * .618) % 1, Y = mix(top, y + h, v * v), X = x + ((((i * 137 + t * (16 + 46 * u) * (1 + v)) % 200) / 200) - .5) * w, L = (8 + 46 * v) * D; g.strokeStyle = `rgba(210,232,226,${.1 + .22 * v * open})`; g.beginPath(); g.moveTo(X - L, Y); g.quadraticCurveTo(X, Y - 3 * D, X + L, Y); g.stroke() }
      for (const [a, d, p] of C.notes) { const q = t - a; if (q < 0 || q > d + 1.6) continue; const r = (6 + 46 * q) * D, X = x + (p - 69) / 17 * inn * 1.2, f = clamp(1 - q / (d + 1.6)); g.strokeStyle = `rgba(250,226,184,${.6 * f})`; g.beginPath(); g.ellipse(X, y + h * .6, r, r * .22, 0, 0, 7); g.stroke() }
      g.restore() }
    const f = y + h, wood = g.createLinearGradient(0, f, 0, f + H * .2); wood.addColorStop(0, '#4a3a2c'); wood.addColorStop(.08, '#32271e'); wood.addColorStop(1, '#0d0c0c'); g.fillStyle = wood; g.fillRect(x - w / 2 - 6 * D, f, w + 12 * D, H * .2);
    g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = D; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(x - w / 2, f + (12 + i * 17) * D); g.bezierCurveTo(x - w * .2, f + (6 + i * 18) * D, x + w * .2, f + (20 + i * 16) * D, x + w / 2, f + (11 + i * 17) * D); g.stroke() }
    g.fillStyle = '#b08d5c'; g.beginPath(); g.ellipse(x, f + H * .055, 13 * D, 7 * D, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(255,240,210,.4)'; g.fillRect(x - 6 * D, f + H * .055 - 4 * D, 12 * D, 1.4 * D);
  }
  return (canvas, w_, h_, t, beat, cue, calm) => {
    g = canvas; C = cue; if (w_ !== W || h_ !== H) { W = w_; H = h_; D = Math.min(2, devicePixelRatio || 1) }
    g.fillStyle = '#0b0d10'; g.fillRect(0, 0, W, H);
    const [a, b] = last(t), since = t - a[0], till = b ? b[0] - t : 9, gap = b ? b[0] - a[0] : 1, hit = t >= a[0] ? Math.exp(-since * 11) : 0;
    const k = g.createRadialGradient(W / 2, H * .3, 0, W / 2, H * .3, H * .6); k.addColorStop(0, `rgba(216,185,138,${.13 + (calm ? 0 : .16 * hit)})`); k.addColorStop(1, 'rgba(216,185,138,0)'); g.fillStyle = k; g.fillRect(0, 0, W, H);
    drawer(t, beat);
    const y = H * .36, s = Math.min(H / 520, W / 420) * 1.1, near = calm ? .5 : Math.max(t >= a[0] ? 1 - ease(since / Math.min(.3, gap * .5)) : 0, b ? 1 - ease(till / Math.min(.24, gap * .45)) : 0);
    const kind = since < gap / 2 && t >= a[0] ? a[1] : b ? b[1] : a[1], gone = t >= C.miss, own = 'OA'.includes(kind) || gone, apart = 92 * s;
    const hand = (cx, half, bend) => { palm(cx - half, y, s, 1, bend, hit); palm(cx + half, y, s, -1, bend, hit) };
    if (own) { hand(W / 2 - apart, mix(30, 9, near) * s, 0); if (!gone) hand(W / 2 + apart, mix(30, 9, near) * s, 0) }
    else { const low = kind === 'T' ? 50 * s * near : 0, d = kind === 'T' ? apart : mix(apart, 9 * s, near), two = kind === 'B'; g.save(); g.translate(0, low);
      palm(W / 2 - d, y, s, 1, 0, hit); palm(W / 2 + d, y, s, -1, 0, hit); palm(W / 2 - (two ? d + 24 * s : apart + 34 * s), y + 14 * s, s, 1, 0, hit * .5); palm(W / 2 + (two ? d + 24 * s : apart + 34 * s), y + 14 * s, s, -1, 0, hit * .5); g.restore() }
    const e = g.createLinearGradient(0, H * .78, 0, H); e.addColorStop(0, 'rgba(11,13,16,0)'); e.addColorStop(.7, '#0b0d10'); g.fillStyle = e; g.fillRect(0, H * .78, W, H * .22);
  };
})();
