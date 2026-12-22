// The film: a yard at dusk and a sprinkler. The arm turns with the beat; when the band freezes, so does the water.
const scene = (() => {
  let g, W, H;
  const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) };
  function yard(t, frozen, tape, dark) {
    const jit = frozen ? 0 : Math.sin(t * 5.1) * .0012 * H; g.setTransform(1, 0, 0, 1, 0, jit);
    let k = g.createLinearGradient(0, 0, 0, H); const late = Math.min(1, t / 150);
    k.addColorStop(0, `hsl(${205 + 12 * late} ${26 + 8 * late}% ${30 - 14 * late}%)`); k.addColorStop(.46, `hsl(${28 - 14 * late} ${56}% ${64 - 24 * late}%)`); k.addColorStop(.47, `hsl(138 20% ${23 - 9 * late}%)`); k.addColorStop(1, `hsl(150 24% ${13 - 4 * late}%)`);
    g.fillStyle = k; g.fillRect(0, -9, W, H + 18);
    g.fillStyle = `hsl(200 14% ${15 - 5 * late}%)`; g.fillRect(W * .62, H * .24, W * .3, H * .26); g.beginPath(); g.moveTo(W * .59, H * .25); g.lineTo(W * .77, H * .1); g.lineTo(W * .95, H * .25); g.fill();
    g.fillStyle = `hsl(40 88% ${60 + 6 * late}%)`; g.fillRect(W * .67, H * .31, W * .045, H * .085); g.fillStyle = `hsl(36 70% ${46 + 16 * late}%)`; g.fillRect(W * .81, H * .31, W * .042, H * .19);
    g.fillStyle = `hsl(160 18% ${11 - 3 * late}%)`; g.fillRect(0, H * .445, W, H * .008); for (let i = 0; i < 74; i++) { const x = i / 74 * W, w = W * .0095, y = H * .417; g.beginPath(); g.moveTo(x, y + H * .012); g.lineTo(x + w / 2, y); g.lineTo(x + w, y + H * .012); g.lineTo(x + w, H * .487); g.lineTo(x, H * .487); g.fill() }
    const beats = t / BEAT, turn = z => { const w = (z / 32) % 1; return w < .93 ? -1 + 2 * w / .93 : 1 - 2 * (w - .93) / .07 }, X = W * .34, Y = H * .73, R = 150, life = 2.6, last = Math.floor(beats * R);
    for (let j = 0; j < R * life; j++) { const n = last - j; if (n < 0) break; const born = n / R; if ((born * 2) % 1 > .5) continue;
      const age = (beats - born) / life, side = turn(born) + (rnd(n) - .5) * .16, far = .8 + .35 * rnd(n * 3.1), d = age * far;
      const x = X + side * d * W * .3, y = Y - H * .05 - Math.sin(Math.PI * Math.min(1, age * 1.02)) * H * .2 * far + age * H * (.1 + .05 * (1 - Math.abs(side)));
      g.fillStyle = `rgba(255,244,214,${.75 * (1 - age) ** .7})`; const q = W * (.0012 + .0012 * rnd(n * 7.7)); g.fillRect(x, y, q, q) }
    g.fillStyle = '#121a17'; g.fillRect(X - W * .003, Y - H * .004, W * .006, H * .05);
    if (frozen) { const y = H * (.62 + .02 * Math.sin(Math.floor(performance.now() / 416) * 2.1)); for (let i = 0; i < 5; i++) { g.fillStyle = `rgba(255,248,230,${.09 + .1 * rnd(i + Math.floor(performance.now() / 70))})`; g.fillRect(0, y + i * H * .012, W, H * .004); g.drawImage(g.canvas, 0, y + i * H * .012, W, H * .012, (rnd(i + Math.floor(performance.now() / 90)) - .5) * W * .025, y + i * H * .012, W, H * .012) } }
    if (tape) { g.fillStyle = 'rgba(20,14,8,.35)'; g.fillRect(0, -9, W, H + 18); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,240,210,${.05 * rnd(i + Math.floor(t * 12))})`; g.fillRect(0, H * rnd(i * 7 + Math.floor(t * 12)), W, H * .004) } }
    if (dark) { g.fillStyle = `rgba(8,11,11,${dark})`; g.fillRect(0, -9, W, H + 18) } }
  return (canvas, w, h, t, beat, cue, calm) => {
    g = canvas; W = w; H = h; const f = cue.freeze.find(([x, y]) => t >= x && t < y), shown = f ? f[0] : t, over = t > cue.tape[1][1];
    yard(calm ? Math.floor(shown / 4) * 4 : shown, !!f, cue.tape.some(([x, y]) => t >= x && t < y), over ? .86 : 0);
    if (over) return;
    const s = Math.floor(shown), size = Math.round(Math.min(W, H * 1.4) * .026); g.setTransform(1, 0, 0, 1, 0, 0); g.font = `${size}px ui-monospace, Menlo, Consolas, monospace`; g.fillStyle = 'rgba(255,248,230,.86)'; g.textAlign = 'right';
    g.fillText(f ? 'PAUSE' : t > .1 ? 'PLAY' : 'STOP', W - size * 1.4, size * 2.4); g.fillText(`PM 7:${41 + Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`, W - size * 1.4, size * 3.9); g.fillText('JUL 9 1994', W - size * 1.4, size * 5.4) };
})();
