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
  function palm(x, y, s, side, bend, light) { // one open hand seen from its edge, and the arm it comes in on, from low down at her side of the table
    g.save(); g.translate(x, y); g.scale(side * s, s);
    const lit = 118 + 100 * light, k = g.createLinearGradient(-22, 0, 12, 0); k.addColorStop(0, '#1d1815'); k.addColorStop(1, `rgb(${lit + 40},${lit},${lit * .76})`);
    const a = g.createLinearGradient(-130, 120, 0, 40); a.addColorStop(0, '#0d0e10'); a.addColorStop(.55, '#2a221d'); a.addColorStop(1, `rgb(${lit * .95},${lit * .7},${lit * .53})`);
    g.fillStyle = a; g.beginPath(); g.moveTo(-9, 38); g.bezierCurveTo(-24, 66, -70, 118, -190, 215); g.lineTo(-150, 262); g.bezierCurveTo(-52, 150, -8, 100, 9, 44); g.fill(); // forearm
    g.fillStyle = '#14181c'; g.beginPath(); g.moveTo(-62, 106); g.quadraticCurveTo(-40, 122, -32, 142); g.lineTo(-170, 290); g.lineTo(-230, 236); g.fill(); // sleeve
    g.rotate(-.05 + bend); g.fillStyle = k;
    g.beginPath(); g.moveTo(-10, 42); g.bezierCurveTo(-16, 24, -13, 8, -11, -6); g.bezierCurveTo(-11, -26, -8, -42, -4, -56); g.quadraticCurveTo(0, -64, 3, -55); g.bezierCurveTo(6, -36, 6, -20, 6, -6); g.bezierCurveTo(12, 6, 13, 24, 9, 44); g.quadraticCurveTo(2, 60, -10, 42); g.fill(); // heel to fingertips
    g.beginPath(); g.moveTo(-3, 24); g.bezierCurveTo(6, 10, 9, -4, 13, -17); g.quadraticCurveTo(18, -22, 19, -14); g.bezierCurveTo(18, 4, 14, 20, 6, 32); g.fill(); // thumb
    g.strokeStyle = 'rgba(12,9,8,.5)'; g.lineWidth = 1; g.beginPath(); g.moveTo(-6, -48); g.quadraticCurveTo(-8, -26, -6, -4); g.moveTo(-1, -50); g.quadraticCurveTo(0, -28, -1, -6); g.stroke();
    g.restore();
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
    const y = H * .36, s = Math.min(H / 520, W / 420) * 1.1, near = calm ? .5 : Math.max(t >= a[0] ? 1 - ease(since / Math.min(.3, gap * .5)) : 0, b ? 1 - ease(till / Math.min(.24, gap * .45)) : 0);
    const kind = since < gap / 2 && t >= a[0] ? a[1] : b ? b[1] : a[1], gone = t >= C.miss, own = 'OA'.includes(kind) || gone, apart = 92 * s;
    const hand = (cx, half, bend) => { palm(cx - half, y, s, 1, bend, hit); palm(cx + half, y, s, -1, bend, hit) };
    if (own) { hand(W / 2 - apart, mix(30, 9, near) * s, 0); if (!gone) hand(W / 2 + apart, mix(30, 9, near) * s, 0) }
    else { const low = kind === 'T' ? 50 * s * near : 0, d = kind === 'T' ? apart : mix(apart, 9 * s, near), two = kind === 'B'; g.save(); g.translate(0, low);
      palm(W / 2 - d, y, s, 1, 0, hit); palm(W / 2 + d, y, s, -1, 0, hit); palm(W / 2 - (two ? d + 24 * s : apart + 34 * s), y + 14 * s, s, 1, 0, hit * .5); palm(W / 2 + (two ? d + 24 * s : apart + 34 * s), y + 14 * s, s, -1, 0, hit * .5); g.restore() }
    drawer(t, beat);
    const e = g.createLinearGradient(0, H * .78, 0, H); e.addColorStop(0, 'rgba(11,13,16,0)'); e.addColorStop(.7, '#0b0d10'); g.fillStyle = e; g.fillRect(0, H * .78, W, H * .22);
  };
})();
