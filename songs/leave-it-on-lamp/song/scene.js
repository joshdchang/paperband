// The street. Two paintings of the same house, one with the porch light off and one with it on; the light decides how much of the second you see.
const scene = (() => {
  let g, CUE, calm;
  const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) };
  let W, H, u, ox, gy, cold, warm;
  const X = v => ox + v * u, Y = v => gy - v * u;  /* house units: feet, from the middle of the front door and the ground */
  const WIN = [[-15.5, 4.2, 5, 5], [9.6, 4.2, 5, 5], [-10.5, 13.6, 4, 4.4], [6.6, 13.6, 4, 4.4]];
  function box(q, x, y, w, h, f) { q.fillStyle = f; q.fillRect(X(x), Y(y + h), w * u, h * u) }
  function house(q, lit) {
    const s = (a, b) => lit ? b : a, poly = (f, ...p) => { q.fillStyle = f; q.beginPath(); p.forEach(([x, y], i) => q[i ? 'lineTo' : 'moveTo'](X(x), Y(y))); q.fill() };
    let k = q.createLinearGradient(0, 0, 0, gy); k.addColorStop(0, '#0b1120'); k.addColorStop(1, '#25304a'); q.fillStyle = k; q.fillRect(0, 0, W, gy + 2);
    for (let i = 0; i < 60; i++) { q.fillStyle = `rgba(210,222,245,${.12 + .4 * rnd(i + 3)})`; const z = Math.max(1, W * .0009 * (1 + rnd(i * 5))); q.fillRect(rnd(i) * W, rnd(i * 3.3) * gy * .5, z, z) }
    for (let i = 0; i < 26; i++) { const x = -90 + i * 7.4 + 3 * rnd(i), r = 5 + 7 * rnd(i * 2.2), away = Math.abs(x) < 24 ? 0 : 1; q.fillStyle = '#141c2c'; q.beginPath(); q.ellipse(X(x), Y(5 + r * .7 + 5 * away * rnd(i * 9)), r * u, r * 1.15 * u, 0, 0, 7); q.fill(); q.fillRect(X(x - r), Y(5 + r * .7 + 5 * away * rnd(i * 9)), 2 * r * u, gy - Y(5 + r * .7 + 5 * away * rnd(i * 9))) }
    k = q.createLinearGradient(0, gy, 0, H); k.addColorStop(0, s('#18222b', '#6b7443')); k.addColorStop(.45, s('#121a22', '#39452e')); k.addColorStop(1, '#0c1118'); q.fillStyle = k; q.fillRect(0, gy, W, H - gy);
    box(q, -19, 0, 38, 20, s('#2c3850', '#d9b98a'));
    for (let i = 1; i < 25; i++) box(q, -19, i * .8, 38, .07, s('#232d42', '#b4925f'));
    poly(s('#1a2234', '#5d4636'), [-21, 19.6], [-13, 28], [13, 28], [21, 19.6]); box(q, 9, 24, 2.6, 6.5, s('#1f283a', '#6b4a3a'));
    for (const [x, y, w, h] of WIN) { box(q, x - .45, y - .45, w + .9, h + .9, s('#46536d', '#f3e0bd')); box(q, x, y, w, h, '#121a29'); box(q, x + w / 2 - .12, y, .24, h, s('#46536d', '#f3e0bd')); box(q, x, y + h / 2 - .12, w, .24, s('#46536d', '#f3e0bd')) }
    box(q, -2.5, 1.2, 5, 8.6, s('#46536d', '#f6e3bf')); box(q, -1.9, 1.2, 3.8, 7.9, s('#1f3a35', '#3f8a63')); for (const [x, y] of [[-1.4, 2], [.25, 2], [-1.4, 5.4], [.25, 5.4]]) box(q, x, y, 1.15, 2.8, s('#1a322e', '#357553')); box(q, 1.2, 4.7, .3, .3, s('#5a6680', '#ffe6a8'));
    box(q, -8, 0, 16, 1.2, s('#36435c', '#c9a675')); box(q, -3.2, -.7, 6.4, .8, s('#313d55', '#b99568')); box(q, -3.8, -1.4, 7.6, .8, s('#2a354b', '#a48258'));
    for (const x of [-7.6, 7]) box(q, x, 1.2, .65, 10, s('#46536d', '#f3dcb2')); poly(s('#1d2639', '#715443'), [-9, 11.2], [-7, 13.2], [7, 13.2], [9, 11.2]); box(q, -8.4, 10.7, 16.8, .6, s('#46536d', '#f6e0b8'));
    poly(s('#1c2530', '#8d805f'), [-1.9, -1.4], [1.9, -1.4], [5.2, -9], [-3.2, -9]);
    /* the bike on its side */
    q.strokeStyle = s('#46546e', '#e4b27a'); q.lineWidth = .22 * u; const wheel = (x, y) => { q.beginPath(); q.ellipse(X(x), Y(y), 1.5 * u, .62 * u, -.15, 0, 7); q.stroke() }; wheel(-15.6, -3.2); wheel(-11.2, -3.7);
    q.beginPath(); [[-15.6, -3.2], [-13.9, -2.3], [-11.9, -2.7], [-13.3, -3.6], [-13.9, -2.3], [-13.3, -3.6], [-15.6, -3.2]].forEach(([x, y], i) => q[i ? 'lineTo' : 'moveTo'](X(x), Y(y))); q.moveTo(X(-11.2), Y(-3.7)); q.lineTo(X(-12.1), Y(-2.2)); q.lineTo(X(-11.3), Y(-1.8)); q.stroke();
  }
  function size() { u = Math.min(W / 43, H / 45); ox = W > H * 1.2 ? W * .5 : W / 2; gy = H * .73;
    const sheet = () => { const s = document.createElement('canvas'); s.width = W; s.height = H; return s };
    cold = sheet(); house(cold.getContext('2d'), false); warm = sheet(); const q = warm.getContext('2d'); house(q, true);
    q.globalCompositeOperation = 'destination-in'; const k = q.createRadialGradient(X(0), Y(9.6), 0, X(0), Y(9.6), 25 * u); k.addColorStop(0, 'rgba(0,0,0,1)'); k.addColorStop(.25, 'rgba(0,0,0,.82)'); k.addColorStop(.6, 'rgba(0,0,0,.3)'); k.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = k; q.fillRect(0, 0, W, H) }
  const ramp = (t, x, d) => Math.max(0, Math.min(1, (t - x) / d));
  function porch(t) { if (t >= CUE.end) return 0; let on = -1, off = -1; for (const x of CUE.on) if (t >= x) on = x; for (const x of CUE.off) if (t >= x) off = x; return on < 0 ? 0 : off > on ? Math.exp(-(t - off) / .05) : 1 - .35 * Math.exp(-(t - on) / .12) }
  function street(t) {
    const L = porch(t); g.drawImage(cold, 0, 0); g.globalAlpha = L; g.drawImage(warm, 0, 0); g.globalAlpha = 1;
    WIN.forEach(([x, y, w, h], i) => { const [s, e] = CUE.windows[i], v = ramp(t, s, .3) * (1 - ramp(t, e, .2)); if (!v) return; g.globalAlpha = v; const k = g.createLinearGradient(0, Y(y + h), 0, Y(y)); k.addColorStop(0, '#f8c675'); k.addColorStop(1, '#d98f45'); g.fillStyle = k; g.fillRect(X(x), Y(y + h), w * u, h * u); box(g, x + w / 2 - .12, y, .24, h, '#5b4630'); box(g, x, y + h / 2 - .12, w, .24, '#5b4630'); g.globalAlpha = 1 });
    const open = ramp(t, CUE.door[0], 2.2) * (1 - ramp(t, CUE.door[1], .5)); if (open) { box(g, -1.9, 1.2, 3.8 * open, 7.9, '#ffd891'); g.globalAlpha = .5 * open; const k = g.createLinearGradient(0, Y(-1), 0, Y(-9)); k.addColorStop(0, '#ffd891'); k.addColorStop(1, 'rgba(255,216,145,0)'); g.fillStyle = k; g.beginPath(); g.moveTo(X(-1.9), Y(-1)); g.lineTo(X(1.9), Y(-1)); g.lineTo(X(5), Y(-9)); g.lineTo(X(-5), Y(-9)); g.fill(); g.globalAlpha = 1 }
    box(g, -.45, 9.9, .9, .9, `rgb(${70 + 185 * L},${82 + 160 * L},${105 + 95 * L})`);
    if (L > .01) { const beat = ((t - CUE.start) / CUE.beat) % 1, r = (5.4 + .5 * (1 - beat) ** 2) * u, k = g.createRadialGradient(X(0), Y(10.3), 0, X(0), Y(10.3), r); k.addColorStop(0, `rgba(255,236,190,${.85 * L})`); k.addColorStop(.18, `rgba(255,206,133,${.4 * L})`); k.addColorStop(1, 'rgba(255,206,133,0)'); g.fillStyle = k; g.fillRect(X(0) - r, Y(10.3) - r, 2 * r, 2 * r);
      if (!calm) for (let i = 0; i < 7; i++) { const w = t * (.7 + rnd(i)) + i * 9, x = Math.sin(w * 1.7) * (1.2 + 2 * rnd(i * 4)), y = 9.8 + Math.cos(w * 2.3 + i) * (1 + 1.4 * rnd(i * 6)); g.fillStyle = `rgba(255,240,205,${.8 * L})`; g.fillRect(X(x), Y(y), .16 * u, .16 * u) } }
    const wet = Math.min(ramp(t, CUE.rain[0] - 1, 3), 1 - ramp(t, CUE.rain[1], 2)); if (wet > 0) { g.strokeStyle = `rgba(190,208,238,${.34 * wet})`; g.lineWidth = Math.max(1, W * .0009); g.beginPath(); for (let i = 0; i < 150; i++) { const s = calm ? .3 : t * (1.1 + .7 * rnd(i * 2)), y = ((rnd(i) + s) % 1.1) * H, x = rnd(i * 3.7 + Math.floor(rnd(i) + s)) * W; g.moveTo(x, y); g.lineTo(x - H * .004, y + H * .035) } g.stroke() }
    const k = g.createLinearGradient(0, H * .8, 0, H); k.addColorStop(0, 'rgba(14,20,32,0)'); k.addColorStop(.6, 'rgba(14,20,32,.82)'); k.addColorStop(1, '#0e1420'); g.fillStyle = k; g.fillRect(0, H * .8, W, H * .2) }
  return (canvas, w_, h_, t, beat, cue, still) => { g = canvas; CUE = cue; calm = still; if (w_ !== W || h_ !== H) { W = w_; H = h_; size() } street(t) };
})();
