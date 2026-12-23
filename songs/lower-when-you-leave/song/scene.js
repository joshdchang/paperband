// A row of houses under snow, one street, and a lit window that goes by. The van's light on the snow is what moves; at the end it stops in front of you.
function scene(g, W, H, t, beat, cue, calm) {
  const px = W / 1000, road = H * .70, S = Math.min(1, H / W * 1.4);
  const sky = g.createLinearGradient(0, 0, 0, road); sky.addColorStop(0, '#0a0f1b'); sky.addColorStop(1, '#1b2740');
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  // where it is, in screen widths from the middle; it goes by every time round
  const lap = 25.2, v = .42;
  let x;
  if (t >= cue.near) { const left = cue.stop - t; x = left > 0 ? -Math.min(1.6, .00115 * left * left + .012 * left) : 0; }
  else if (t < cue.passed + 5) x = (t - cue.passed) * v;
  else if (t < cue.back) { const u = (t - cue.passed + 5) % lap - 5; x = u * v * .8; }
  else x = -3;
  const on = t < cue.off;
  const vx = W * (.5 + x), vw = 190 * px * (W < 600 ? 1.7 : 1), vh = vw * .62, near = Math.max(0, 1 - Math.abs(x) * 1.1);
  // houses
  let r = 7; const next = () => (r = (r * 16807) % 2147483647) / 2147483647;
  for (let i = 0, hx = -20 * px; hx < W; i++) {
    const w = (95 + 60 * next()) * px * (W < 600 ? 1.8 : 1), h = H * (.2 + .13 * next()), top = road - h;
    g.fillStyle = '#121a2b'; g.fillRect(hx, top, w - 3, h);
    g.beginPath(); g.moveTo(hx - 4, top); g.lineTo(hx + w / 2, top - w * .3); g.lineTo(hx + w, top); g.fill();
    g.strokeStyle = 'rgba(214,226,244,.55)'; g.lineWidth = 3 * px + 1; g.beginPath(); g.moveTo(hx - 4, top); g.lineTo(hx + w / 2, top - w * .3); g.lineTo(hx + w, top); g.stroke();
    for (let k = 0; k < 2; k++) { g.fillStyle = next() > .86 ? 'rgba(255,210,122,.35)' : 'rgba(160,180,215,.07)'; g.fillRect(hx + w * (.18 + .4 * k), top + h * .25, w * .2, h * .2); }
    hx += w;
  }
  // the street
  const snow = g.createLinearGradient(0, road, 0, H); snow.addColorStop(0, '#33425f'); snow.addColorStop(1, '#151d2f');
  g.fillStyle = snow; g.fillRect(0, road, W, H - road);
  if (vx > -W && vx < 2 * W) {
    if (on) {
      const L = g.createRadialGradient(vx, road + vh * .2, 0, vx, road + vh * .2, vw * 2.6);
      L.addColorStop(0, `rgba(255,210,122,${.34 + .1 * near})`); L.addColorStop(1, 'rgba(255,210,122,0)');
      g.fillStyle = L; g.fillRect(0, 0, W, H);
    }
    const y = road + vh * .22;
    g.fillStyle = '#0a0f1a'; g.beginPath(); g.roundRect(vx - vw / 2, y - vh, vw, vh * .86, vh * .12); g.fill();
    g.fillStyle = 'rgba(226,236,250,.8)'; g.fillRect(vx - vw * .46, y - vh - 3 * px, vw * .92, 4 * px + 1); // snow on its roof
    g.fillStyle = '#0a0f1a'; g.beginPath(); g.moveTo(vx + vw * .1, y - vh - 4 * px); g.lineTo(vx + vw * .3, y - vh * 1.2); g.lineTo(vx + vw * .3, y - vh * .98); g.fill(); // the horn
    g.fillStyle = on ? '#ffd27a' : 'rgba(255,210,122,.10)'; g.fillRect(vx - vw * .3, y - vh * .78, vw * .42, vh * .3); // the hatch: nobody in it
    g.fillStyle = 'rgba(150,175,215,.18)'; g.fillRect(vx + vw * .26, y - vh * .74, vw * .17, vh * .26);
    for (const q of [-.3, .3]) { g.fillStyle = '#05080f'; g.beginPath(); g.arc(vx + vw * q, y - vh * .12, vh * .15, 0, 7); g.fill(); }
  }
  // snow falling, slower than the song
  const T = calm ? 0 : t; r = 11;
  for (let i = 0; i < 130; i++) {
    const z = .4 + next(), sx = (next() * W + Math.sin(T * .4 + i) * 14 * px + W) % W, sy = (next() * H + T * 26 * z * px * 1.6) % H;
    const lit = on ? Math.max(0, 1 - Math.hypot(sx - vx, sy - road + vh * .4) / (vw * 1.9)) : 0;
    g.fillStyle = `rgba(${225 + 30 * lit | 0},${233 - 10 * lit | 0},${246 - 110 * lit | 0},${.22 + .6 * lit})`;
    g.beginPath(); g.arc(sx, sy, 1.5 * z * (px + .4), 0, 7); g.fill();
  }
}
