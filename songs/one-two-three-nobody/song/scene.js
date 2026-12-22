// A kitchen rail with four hooks and three spoons. Each beat kicks its own spoon. The fourth hook is bare until Four comes in from the snow, and then the whole rail jumps.
function scene(g, W, H, t, beat, cue, calm) {
  const phone = W < H * 1.05, mix = (a, b, x) => a + (b - a) * x, cl = x => Math.max(0, Math.min(1, x)), rnd = (i, n) => { const v = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v) };
  let here = 0, since = 99; for (const [a, z] of cue.home) { if (t >= a) { here = Math.max(here, cl((t - a) / .06) * (1 - cl((t - z) / .25))); if (t < z) since = Math.min(since, t - a) } }
  const again = t >= cue.last ? 1 : 0, land = Math.exp(-since / .5), show4 = Math.max(here, again);
  g.fillStyle = '#17245a'; g.fillRect(0, 0, W, H);
  const cx = phone ? W * .5 : W * .5, cy = H * .42, far = Math.max(W, H);
  // rays behind the rail while Four is home
  if (here > .01) { g.save(); g.translate(cx, cy); g.rotate(calm ? 0 : t * .12); for (let i = 0; i < 18; i++) { g.rotate(Math.PI / 9); g.fillStyle = `rgba(255,143,69,${here * (.10 + .10 * land)})`; g.beginPath(); g.moveTo(0, 0); g.lineTo(far, -far * .085); g.lineTo(far, far * .085); g.fill() } g.restore() }
  const lamp = g.createRadialGradient(cx, cy, 0, cx, cy, far * .6); lamp.addColorStop(0, `rgba(255,170,90,${.16 + .30 * here + .2 * land})`); lamp.addColorStop(1, 'rgba(255,143,69,0)'); g.fillStyle = lamp; g.fillRect(0, 0, W, H);
  // the snow Four shakes out of its hair
  if (here > .01 || again) for (let i = 0; i < 60; i++) { const v = calm ? .4 : ((t * (.10 + .12 * rnd(i, 1)) + rnd(i, 2)) % 1); g.fillStyle = `rgba(240,246,255,${.7 * show4 * (1 - v)})`; g.beginPath(); g.arc(rnd(i, 3) * W, v * H, H * (.002 + .004 * rnd(i, 4)), 0, 7); g.fill() }
  const span = phone ? W * .74 : Math.min(W * .46, H * .95), x0 = phone ? W * .13 : cx - span * .5, len = Math.min(H * .38, span * .52), gap = span / 3;
  const ry = (phone ? H * .46 : H * .36) - (calm ? 0 : len * .05 * land);
  g.lineCap = 'round'; g.strokeStyle = '#ffd98a'; g.lineWidth = len * .035; g.beginPath(); g.moveTo(x0 - gap * .4, ry); g.lineTo(x0 + span + gap * .4, ry); g.stroke();
  const paint = [[255, 209, 77], [255, 122, 92], [103, 222, 190], [244, 248, 255]];
  for (let i = 0; i < 4; i++) {
    const x = x0 + gap * i; let last = -99; for (const [q, n] of cue.ticks) { if (q > t) break; if (n === i) last = q }
    const ago = t - last, hit = Math.exp(-ago / .18), swing = calm || ago > 6 ? 0 : Math.sin(ago * 11) * (.22 + .14 * here) * Math.exp(-ago / .7);
    g.strokeStyle = '#ffd98a'; g.lineWidth = len * .025; g.beginPath(); g.arc(x, ry + len * .05, len * .045, -Math.PI / 2, Math.PI * .75); g.stroke();
    const show = i < 3 ? 1 : show4;
    if (show < .01) { g.setLineDash([len * .03, len * .05]); g.strokeStyle = 'rgba(230,235,255,.32)'; g.lineWidth = len * .012; g.beginPath(); g.ellipse(x, ry + len * .83, len * .105, len * .165, 0, 0, 7); g.moveTo(x, ry + len * .15); g.lineTo(x, ry + len * .64); g.stroke(); g.setLineDash([]); continue }
    g.save(); g.globalAlpha = show; g.translate(x, ry + len * .09); g.rotate(swing); const big = 1 + .10 * hit * (calm ? 0 : 1); g.scale(big, big);
    g.strokeStyle = g.fillStyle = `rgb(${paint[i].map(v => Math.round(mix(v * .82, Math.min(255, v * 1.12), hit)))})`; g.lineWidth = len * .034; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, len * .6); g.stroke();
    g.beginPath(); g.ellipse(0, len * .74, len * .115, len * .175, 0, 0, 7); g.fill();
    g.fillStyle = 'rgba(23,36,90,.28)'; g.beginPath(); g.ellipse(len * .012, len * .75, len * .075, len * .128, 0, 0, 7); g.fill();
    g.restore();
  }
}
