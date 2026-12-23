// The square from above. Three benches of people, warm; on the right, chairs. What sings under the floor lights the boards from below.
// The arms go down and up with the feet. At the end the sides go dark one after the other, and the right fills.
function scene(g, W, H, t, beat, cue, calm) {
  const S = Math.min(W, H), warm = [240, 179, 90], cold = [96, 168, 190], ink = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${Math.max(0, Math.min(1, a))})`;
  // the last thing in a list at or before now, by halves: the lists are long
  const at = (list, key) => { let a = 0, z = list.length; while (a < z) { const m = (a + z) >> 1; key(list[m]) <= t ? a = m + 1 : z = m; } return a - 1; };
  const note = (list) => { const i = at(list, n => n[0]); if (i < 0) return [0, 0]; const [s, d, p] = list[i], u = t - s; return [Math.min(1, u / .03) * (u < d ? 1 : Math.exp(-(u - d) / .25)), p]; };
  const hit = (list, k) => { const i = at(list, n => n); return i < 0 ? 0 : Math.exp(-(t - list[i]) / k); };
  const foot = hit(cue.feet, .16), under = Math.max(hit(cue.below, .3), 0), chop = hit(cue.brk, .07), stab = hit(cue.stab, .12);
  const [low, pitch] = note(cue.sub);
  g.fillStyle = '#17120e'; g.fillRect(0, 0, W, H);
  const cx = W / 2, cy = H * .53, R = Math.min(W * .4, H * .26), n = 26, gap = Math.max(W, H) / n, shake = calm ? 0 : 1;
  // floorboards, and the light that comes up between them
  for (let i = -1; i <= n; i++) {
    const y = i * gap + gap / 2, near = Math.exp(-(((y - cy) / (R * 1.3)) ** 2));
    const wave = shake * low * 2.2 * Math.sin(i * .9 + t * (pitch - 20) * 1.1) * S / 900;
    g.strokeStyle = 'rgba(0,0,0,.55)'; g.lineWidth = Math.max(1, S / 420); g.beginPath(); g.moveTo(0, y + wave); g.lineTo(W, y + wave); g.stroke();
    const a = (low * .55 + under * .5) * near;
    if (a > .01) { const s = g.createLinearGradient(0, 0, W, 0); s.addColorStop(0, ink(cold, 0)); s.addColorStop(.45, ink(cold, a * .35)); s.addColorStop(.74, ink(cold, a)); s.addColorStop(1, ink(cold, 0)); g.strokeStyle = s; g.lineWidth = S / 260 * (1 + low); g.beginPath(); g.moveTo(0, y + wave); g.lineTo(W, y + wave); g.stroke(); }
    if (chop > .02) { const k = (i * 7 + Math.max(0, at(cue.brk, n => n)) * 5) % n; g.fillStyle = `rgba(255,240,215,${chop * .1})`; if (k % 5 == 0) g.fillRect(((k * 37) % n) * W / n, y, W / 5, gap); }
  }
  // a side: rows of people, or of chairs with nobody on them
  const side = (turn, name, people) => {
    const [on] = note(cue[name]), rows = 3, end = cue[name][cue[name].length - 1], gone = people ? Math.min(1, Math.max(0, (t - end[0] - end[1]) / 1.5)) : 0;
    g.save(); g.translate(cx, cy); g.rotate(turn);
    for (let r = 0; r < rows; r++) for (let i = 0; i < 5 + r; i++) {
      const m = 5 + r, x = (i - (m - 1) / 2) * R * .235, y = R * (.62 + r * .2), k = Math.sin(i * 12.9 + r * 78.2) * .5 + .5, s = R * .062;
      g.strokeStyle = people ? 'rgba(255,240,215,.13)' : ink(cold, .3 + .7 * low); g.lineWidth = Math.max(1, R / 160);
      g.strokeRect(x - s, y - s, 2 * s, 2 * s); g.beginPath(); g.moveTo(x - s, y + s * 1.25); g.lineTo(x + s, y + s * 1.25); g.stroke();
      const full = people || (t > cue.sit && r == 0 && i == 2) || on > .02;
      if (!full) continue;
      const a = people ? (.34 + .66 * on) * (1 - .9 * gone) : t > cue.sit && r == 0 && i == 2 ? .8 : on, arm = shake * (1 - gone) * (1 - foot) * R * .035 * (k * .4 + .8);
      g.fillStyle = ink(warm, a * .22); g.beginPath(); g.arc(x, y, s * (1.2 + on * .9), 0, 7); g.fill();
      g.fillStyle = ink(warm, a); g.beginPath(); g.arc(x, y - s * .1, s * (.52 + .2 * k), 0, 7); g.fill();
      g.strokeStyle = ink(warm, a * .8); g.lineWidth = R / 60; g.beginPath(); g.moveTo(x + s * .5, y - s * .4); g.lineTo(x + s * .62, y - s * .7 - arm); g.stroke();
    }
    g.restore();
  };
  side(Math.PI / 2, 'treble', true); side(Math.PI, 'alto', true); side(0, 'tenor', true); side(-Math.PI / 2, 'basses', false);
  // whoever is standing in the middle, and the ring their foot makes
  g.strokeStyle = ink(warm, foot * .5); g.lineWidth = S / 300; g.beginPath(); g.arc(cx, cy, R * (.1 + .32 * (1 - foot)), 0, 7); g.stroke();
  if (under > .02) { g.strokeStyle = ink(cold, under * .8); g.beginPath(); g.arc(cx + R * .1, cy, R * (.1 + .9 * (1 - under)), 0, 7); g.stroke(); }
  g.fillStyle = ink([255, 248, 234], .75 + .25 * stab); g.beginPath(); g.arc(cx, cy, R * .05 * (1 + .25 * stab), 0, 7); g.fill();
}
