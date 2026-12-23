// The lake from high up, at night. Two people with one lamp each, ten feet apart, and every crack in the song leaves its line. They only come together lying down. At the end no new line comes, and one of them stands up.
function scene(g, W, H, t, beat, cue, calm) {
  const st = getComputedStyle(document.documentElement), m = Math.min(W, H);
  const rnd = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const sky = g.createRadialGradient(W * .5, H * .5, m * .05, W * .5, H * .5, Math.max(W, H) * .7);
  sky.addColorStop(0, '#13212c'); sky.addColorStop(1, st.getPropertyValue('--ground'));
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(190,215,230,.05)';
  for (let i = 0; i < 60; i++) { g.beginPath(); g.ellipse(rnd(i) * W, rnd(i + 99) * H, m * (.02 + .07 * rnd(i + 7)), m * (.006 + .02 * rnd(i + 31)), rnd(i + 3) * 3, 0, 7); g.fill(); }
  g.lineCap = 'round'; g.lineJoin = 'round';
  cue.hits.forEach(([at, hard, kind], i) => {
    const age = t - at; if (age < 0) return;
    const run = calm ? 1 : Math.min(1, age / (kind === 2 ? .5 : .18)), fresh = Math.exp(-age * (kind === 2 ? .8 : 2.4));
    const a = kind === 2 ? (at < 20 ? .06 : 2.9) : rnd(i * 3 + 1) * Math.PI * 2, steps = kind === 2 ? 60 : kind ? 16 : 6;
    const len = kind === 2 ? W * 1.15 : m * (kind ? .16 + .3 * rnd(i + 5) : .05);
    let x = kind === 2 ? (at < 20 ? -W * .05 : W * 1.05) : W * (.5 + (rnd(i * 5 + 2) - .5) * .9), y = kind === 2 ? H * (at < 20 ? .4 : .36) : H * (.5 + (rnd(i * 7 + 4) - .5) * .7), dir = a;
    g.beginPath(); g.moveTo(x, y);
    for (let k = 0; k < steps * run; k++) { dir = a + (rnd(i * 31 + k) - .5) * 1.3; x += Math.cos(dir) * len / steps; y += Math.sin(dir) * len / steps; g.lineTo(x, y); }
    g.strokeStyle = `rgba(205,232,250,${Math.min(1, (kind ? .13 : .05) + .8 * fresh * Math.min(1, hard))})`; g.lineWidth = m * (kind === 2 ? .0035 : .0018) * (1 + 1.5 * fresh); g.stroke();
  });
  const near = Math.max(0, Math.min(1, (t - cue.near) / 6)), ease = near * near * (3 - 2 * near), up = t >= cue.step;
  const gap = m * (.24 - .205 * ease), quiet = t > cue.gone ? Math.max(.45, 1 - (t - cue.gone) / 14) : 1;
  [[-1, '255,214,150'], [1, '196,222,255']].forEach(([s, c], i) => {
    const x = W * .5 + s * gap / 2 + (up && i ? m * .02 : 0), y = H * .5, lie = t > cue.near && !(up && i);
    const glow = g.createRadialGradient(x, y, 0, x, y, m * .17); glow.addColorStop(0, `rgba(${c},${.34 * quiet})`); glow.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = glow; g.beginPath(); g.arc(x, y, m * .17, 0, 7); g.fill();
    g.fillStyle = '#05080b';
    if (lie) { g.beginPath(); g.ellipse(x, y, m * .009, m * .034, s * .06, 0, 7); g.fill(); g.beginPath(); g.arc(x, y - m * .039, m * .0085, 0, 7); g.fill(); }
    else { g.beginPath(); g.ellipse(x, y + m * .03, m * .006, m * .034, 0, 0, 7); g.globalAlpha = .55; g.fill(); g.globalAlpha = 1; g.beginPath(); g.arc(x, y, m * .012, 0, 7); g.fill(); }
    g.fillStyle = `rgba(${c},${.95 * quiet})`; g.beginPath(); g.arc(x + s * m * .016, y - m * .004, m * .0042, 0, 7); g.fill();
  });
}
