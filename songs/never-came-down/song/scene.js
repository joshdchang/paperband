// The playground at dusk. The swing keeps the song's own time: there on one bar, back on the next. At the bridge the whole world goes over the bar.
const mixc = (a, b, k) => 'rgb(' + a.map((v, i) => Math.round(v + (b[i] - v) * k)).join() + ')', soft = x => (x = Math.max(0, Math.min(1, x))) * x * (3 - 2 * x);
const rnd = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x) };
function scene(g, W, H, t, beat, cue, calm) {
  const B = cue.t, n = B.length - 1; let i = 0; while (i < n - 1 && t >= B[i + 1]) i++;
  const bar = t < B[0] ? (t - B[0]) / (B[1] - B[0]) : i + Math.min(1.8, (t - B[i]) / (B[i + 1] - B[i]));
  const ease = (a, b) => soft((t - a) / (b - a)), over = t >= cue.hang && t < cue.hook3;
  // how high she is going
  const pts = [[0, .16], [cue.verse, .62], [cue.hook - 3, .66], [cue.hook, .95], [cue.ohs, 1], [cue.two, .72], [cue.pre, .85], [cue.hook2, 1.1], [cue.push, 1.15], [cue.hang, 1.75], [cue.hook3, 1.2], [cue.coda, 1.3], [cue.end, .62], [cue.land, .2], [1e4, .1]];
  let A = pts[0][1]; for (let k = 1; k < pts.length; k++) if (t >= pts[k - 1][0]) A = pts[k - 1][1] + (pts[k][1] - pts[k - 1][1]) * Math.max(0, Math.min(1, (t - pts[k - 1][0]) / (pts[k][0] - pts[k - 1][0])));
  let th = -A * Math.cos(Math.PI * bar), turn = 0;
  if (t >= cue.hang && t < cue.inside) { const k = ease(cue.hang, cue.inside); th = 1.75 + (Math.PI * 2 - 1.75 - .9) * k; turn = Math.PI * k }
  else if (t >= cue.inside && t < cue.spiral) { th = -.9 * Math.cos(Math.PI * (bar - i % 1)) * .9; turn = Math.PI }
  else if (t >= cue.spiral && t < cue.hook3) { const k = (t - cue.spiral) / (cue.hook3 - cue.spiral); th = -.9 - Math.PI * 2 * 5 * k * k; turn = Math.PI + Math.PI * 3 * k * k * k }
  if (calm) turn = 0;
  const night = Math.max(ease(cue.hang, cue.inside) * (t < cue.hook3 ? 1 : 0), .75 * ease(cue.hook, cue.hang) * (t < cue.hook3 ? 1 : 0), t >= cue.hook3 ? .8 : 0), u = Math.min(W, H * 1.5) / 100;
  g.fillStyle = '#0b0e1a'; g.fillRect(0, 0, W, H);
  g.translate(W / 2, H / 2); g.rotate(turn); const big = 1 + .35 * Math.abs(Math.sin(turn)); g.scale(big, big); g.translate(-W / 2, -H / 2);
  const X = -W * .5, WW = W * 2, Y = -H * .6;
  const sky = g.createLinearGradient(0, Y + H * .4, 0, H * .8);
  sky.addColorStop(0, mixc([34, 56, 92], [9, 12, 34], night)); sky.addColorStop(.62, mixc([122, 92, 118], [28, 30, 72], night)); sky.addColorStop(1, mixc([240, 150, 92], [96, 66, 108], night));
  g.fillStyle = sky; g.fillRect(X, Y, WW, H * 2);
  for (let k = 0; k < 150; k++) { const y = rnd(k) * H * .95 - H * .3, v = (night * 1.3 + .1 - rnd(k + 400)) * (calm ? .8 : .7 + .3 * Math.sin(t * (1 + rnd(k + 9)) + k)); if (v > 0) { g.globalAlpha = Math.min(.9, v); g.fillStyle = '#fff3dc'; const r = u * (.1 + .16 * rnd(k + 70)); g.fillRect(X + rnd(k + 200) * WW, y, r, r) } } g.globalAlpha = 1;
  // the moon, and a shoe going round it
  const inside = t >= cue.inside && t < cue.hook3, mx = W * (W > H ? .8 : .76), my = H * .3, mr = u * (6.4 + (over ? 5 * ease(cue.hang, cue.inside) : 0));
  g.fillStyle = mixc([255, 226, 190], [255, 246, 224], night); g.beginPath(); g.arc(mx, my, mr, 0, 7); g.fill();
  g.fillStyle = 'rgba(190,150,130,.22)'; for (const [a, b, c] of [[-.3, -.2, .22], [.28, .25, .3], [.1, -.5, .13], [-.4, .42, .14]]) { g.beginPath(); g.arc(mx + a * mr, my + b * mr, c * mr, 0, 7); g.fill() }
  const px = W * (W > H ? .5 : .46), py = H * .27, L = H * .4, floor = H * .8, dark = mixc([28, 26, 44], [8, 9, 22], night);
  const shoe = (x, y, s, r) => { g.save(); g.translate(x, y); g.rotate(r); g.scale(s, s); g.fillStyle = '#d9483b'; g.beginPath(); g.moveTo(-1.5, -1.1); g.lineTo(-.3, -1.1); g.quadraticCurveTo(.1, -.4, 1.2, -.2); g.quadraticCurveTo(1.9, 0, 1.8, .5); g.lineTo(-1.5, .5); g.closePath(); g.fill(); g.fillStyle = '#fff6e6'; g.fillRect(-1.55, .45, 3.4, .32); g.restore() };
  const front = Math.sin(t * .8) > 0, orbit = () => shoe(mx + Math.cos(t * .8) * mr * 1.75, my + Math.sin(t * .8) * mr * .42, u * .75 * (1 + .25 * Math.sin(t * .8)), t * 1.7);
  if (t > cue.hook && t < cue.land - .6 && !inside) { if (!front) { orbit(); g.fillStyle = mixc([255, 226, 190], [255, 246, 224], night); g.beginPath(); g.arc(mx, my, mr * .999, Math.PI, 7 + 0); g.fill() } else orbit() }
  // houses and trees, a long way back
  g.fillStyle = mixc([84, 62, 88], [22, 22, 50], night); g.fillRect(X, floor - H * .022, WW, H * 2);
  for (let k = 0; k < 74; k++) { const x = X + WW * (k + .6 * rnd(k + 11)) / 74, h = H * (.05 + .075 * rnd(k)), w = u * (2.4 + 2.2 * rnd(k + 5)); g.beginPath();
    if (rnd(k + 31) > .4) { g.ellipse(x, floor - h * .62, w * .8, h * .5, 0, 0, 7); g.ellipse(x + w * .7, floor - h * .4, w * .7, h * .36, 0, 0, 7); g.rect(x - w * .12, floor - h * .3, w * .24, h * .3) }
    else { const e = u * 3.4, r = u * 2.6, q = u * 3; g.moveTo(x - e, floor); g.lineTo(x - e, floor - r); g.lineTo(x - e * 1.18, floor - r); g.lineTo(x, floor - r - q); g.lineTo(x + e * 1.18, floor - r); g.lineTo(x + e, floor - r); g.lineTo(x + e, floor); if (rnd(k + 3) > .5) g.rect(x + e * .35, floor - r - q * .95, u * .8, q) }
    g.fill() }
  for (let k = 0; k < 14; k++) if (rnd(k + 90) < .35 + night * .5) { g.fillStyle = 'rgba(255,196,110,.8)'; g.fillRect(X + rnd(k + 60) * WW, floor - H * (.02 + .02 * rnd(k)), u * .5, u * .7) }
  g.fillStyle = dark; g.fillRect(X, floor, WW, H * 2);
  // the slide that the dark comes out from under, and the lamp the moths go to
  const line = (w, ...p) => { g.lineWidth = w; g.beginPath(); p.forEach(([x, y], k) => k ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke() };
  g.strokeStyle = g.fillStyle = dark; g.lineCap = g.lineJoin = 'round'; const sx = W * (W > H ? .16 : .1);
  line(u * .8, [sx, floor], [sx, floor - u * 17], [sx + u * 4, floor - u * 17], [sx + u * 17, floor - u * 2], [sx + u * 20, floor - u * 2]); line(u * .5, [sx + u * 3.5, floor], [sx + u * 3.5, floor - u * 17]); for (let k = 1; k < 7; k++) line(u * .35, [sx, floor - k * u * 2.4], [sx + u * 3.5, floor - k * u * 2.4]);
  const lx = W * .93, ly = floor - u * 30, lit = ease(cue.two - 1, cue.two + .6); line(u * .6, [lx, floor], [lx, ly], [lx - u * 4, ly - u]);
  if (lit > 0) { const glow = g.createRadialGradient(lx - u * 4, ly, 0, lx - u * 4, ly, u * 17); glow.addColorStop(0, `rgba(255,220,150,${.7 * lit})`); glow.addColorStop(1, 'rgba(255,220,150,0)'); g.fillStyle = glow; g.fillRect(lx - u * 21, ly - u * 17, u * 34, u * 34); g.fillStyle = '#fff1d2'; for (let k = 0; k < 9; k++) { const q = t * (calm ? .3 : 2 + rnd(k) * 2) + k * 9; g.fillRect(lx - u * 4 + Math.sin(q) * u * (2 + 5 * rnd(k + 5)), ly + Math.cos(q * 1.31) * u * (1 + 4 * rnd(k + 8)), u * .35, u * .3) } }
  // the frame
  g.strokeStyle = g.fillStyle = dark; const fw = u * 17, jolt = t > cue.hook2 - 2.4 && t < cue.hook2 - 1.4 ? -Math.abs(Math.sin((t - cue.hook2) * 6)) * u * .9 : 0;
  line(u * 1.1, [px - fw - u * 7, floor + jolt], [px - fw, py + jolt], [px - fw + u * 7, floor + jolt]); line(u * 1.1, [px + fw - u * 7, floor + jolt], [px + fw, py + jolt], [px + fw + u * 7, floor + jolt]); line(u * 1.3, [px - fw, py + jolt], [px + fw, py + jolt]);
  // the swing, and who is on it
  const empty = t < cue.t[0] - .1 || t >= cue.end; g.save(); g.translate(px, py + jolt); g.rotate(-th);
  const m = u * 1.05, slack = t > cue.hang - 1.5 && t < cue.hang + .8 ? Math.sin((t - cue.hang + 1.5) * 2) * u * 3 : 0; g.lineWidth = u * .35; g.beginPath(); g.moveTo(-u * .2, 0); g.quadraticCurveTo(slack, L / 2, 0, L); g.stroke(); line(u * .9, [-u * 2.1, L], [u * 2.1, L]);
  if (!empty) { const k = .5 + .5 * Math.cos(Math.PI * bar + Math.PI), at = (x, y) => [m * x, L + m * y];  // k: legs out on the way up, tucked on the way back
    const hip = at(-.3, -1), neck = at(-.5 - 1.5 * k, -5.5), knee = at(3.1, -1.2 - .3 * k), foot = at(2.3 + 3.9 * k, 2.4 - 3 * k), other = at(1.8 + 3.9 * k, 2.8 - 2.2 * k), head = at(-.5 - 2.1 * k, -7.7);
    line(m * 2, hip, neck); line(m * 1.25, hip, knee, foot); line(m * 1.15, hip, at(2.9, -.7), other); line(m * .75, [neck[0], neck[1] + m * .7], at(-.5 - .3 * k, -3.6 + .3 * k), at(0, -5)); g.beginPath(); g.arc(head[0], head[1], m * 1.5, 0, 7); g.fill();
    const hx = head[0] - m * 1.1, hy = head[1] - m * .4; g.lineWidth = m * .8; g.beginPath(); g.moveTo(hx, hy); g.quadraticCurveTo(hx - m * 1.5, hy + m * (.2 - .9 * k), hx - m * 2.1, hy + m * (2.2 - 2.6 * k)); g.stroke();
    if (t < cue.shoe) shoe(other[0] + m * .5, other[1] + m * .3, m * .7, -1.1 * k); if (!inside) shoe(foot[0] + m * .5, foot[1] + m * .1, m * .7, -1.1 * k) }
  g.restore();
  if (t >= cue.shoe && t < cue.shoe + 3.2) { const k = (t - cue.shoe) / 3.2; shoe(px + u * 20 + (mx - px - u * 20) * k, H * .62 - (H * .62 - my) * Math.sin(k * Math.PI / 2), u * (1 - .55 * k), t * 7) }
  if (t >= cue.land - .55) { const k = Math.min(1, (t - cue.land + .55) / .55); shoe(px + u * 26, floor - u * .6 - (1 - k * k) * H, u * .95, (1 - k) * 6) }
}
