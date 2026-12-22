// The end of a street at sundown. The sky is the record and the sun is its label. It keeps going down and the needle keeps hopping it back up, so it never gets dark.
// Only at "ready" does it set; then the windows light, the porch light holds and everyone runs in.
function scene(g, W, H, t, beat, cue, calm) {
  const cl = x => Math.max(0, Math.min(1, x)), ease = x => { x = cl(x); return x * x * (3 - 2 * x) }, mix = (a, b, x) => a + (b - a) * x, rnd = (i, n) => { const v = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v) };
  const rgb = (a, b, x) => 'rgb(' + a.map((v, i) => Math.round(mix(v, b[i], cl(x)))).join() + ')', three = (a, b, c, x) => x < .5 ? rgb(a, b, x * 2) : rgb(b, c, x * 2 - 1);
  const phone = W < H * 1.05, u = Math.min(W, H * 1.55) / 100, gy = H * (phone ? .8 : .815), cx = W * (phone ? .5 : .56), R = u * (phone ? 21 : 17.5);
  const inside = l => l.some(([a, z]) => t >= a && t < z), big = inside(cue.big), verse = t >= cue.verse[0] && t < cue.verse[1] || t >= cue.verse[2] && t < cue.verse[3];
  const pulse = beat && !calm ? Math.exp(-((t - 2) % beat) / .11) : 0;
  // where the sun is: it sinks through one bar, then hops back
  let i = -1; while (i + 1 < cue.hops.length && cue.hops[i + 1] <= t) i++;
  const high = gy - R * 1.62, stuckAt = gy - R * .92, set = gy + R * 1.35, wound = ease((t - cue.spring) / 13) * (1 - ease((t - cue.wind) / 4.6)), gone = ease((t - cue.home) / 9);
  let y = mix(high, stuckAt, cl(t / cue.drop)), turn = t < cue.home ? t : cue.home + (t - cue.home) * (1 - .35 * ease((t - cue.end) / 6)), hop = 0;
  if (i >= 0 && t < cue.spring || t >= cue.last && t < cue.home) {
    const h = cue.hops[i], span = Math.min(1.5, (cue.hops[i + 1] || cue.home) - h), p = cl((t - h) / span), jump = R * .3 * Math.min(1, span / 1.1);
    hop = calm ? 0 : Math.exp(-(t - h) / .09); y = stuckAt + (calm ? 0 : jump * (ease(p * 1.05) - .28 * Math.sin(Math.min(1, p * 5) * Math.PI)));
  } else if (t >= cue.spring && t < cue.last) y = stuckAt + R * .62 * wound; else if (t >= cue.home) y = mix(stuckAt, set, gone);
  const late = t < cue.drop ? 0 : mix(.12, .62, cl((t - cue.drop) / (cue.home - cue.drop))), dusk = cl(late + .22 * wound + .5 * gone), glow = 1 - .35 * wound - .85 * gone;
  // sky
  const sky = g.createLinearGradient(0, 0, 0, gy); sky.addColorStop(0, three([92, 78, 150], [46, 38, 104], [12, 12, 38], dusk)); sky.addColorStop(.55, three([233, 120, 112], [142, 62, 122], [32, 28, 76], dusk)); sky.addColorStop(1, three([255, 204, 112], [255, 138, 84], [70, 52, 112], dusk));
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  // stars, in the order they come out
  for (let k = 0; k < 46; k++) { const a = cl((dusk - .45 - rnd(k, 3) * .4) * 5); if (a > 0) { g.fillStyle = `rgba(255,246,228,${a * (.35 + .5 * rnd(k, 4))})`; const s = u * (.16 + .2 * rnd(k, 5)); g.beginPath(); g.arc(rnd(k, 0) * W, rnd(k, 1) * gy * .7, s, 0, 7); g.fill() } }
  // the grooves, and the two bright fans that stand still on a turning record
  g.save(); g.translate(cx, y); const far = Math.hypot(W, H); g.lineWidth = Math.max(1, u * .16);
  for (let r = R * 1.22, k = 0; r < far; r += u * (1.7 + .035 * k), k++) { const wob = calm ? 0 : Math.sin(t * 8.4 + k * .5) * u * .08; g.strokeStyle = k % 7 === 0 ? `rgba(20,14,50,${.26 * (1 - .5 * gone)})` : `rgba(255,236,200,${(.13 + .1 * pulse * (big ? 1 : .3)) * (1 - .6 * gone)})`; g.beginPath(); g.arc(0, 0, r + wob, 0, 7); g.stroke() }
  for (const s of [-1, 1]) { const f = g.createConicGradient(-Math.PI / 2 + s * .95 - .3, 0, 0); f.addColorStop(0, 'rgba(255,240,205,0)'); f.addColorStop(.047, `rgba(255,240,205,${.24 * glow + .1 * pulse * (big ? 1 : 0)})`); f.addColorStop(.095, 'rgba(255,240,205,0)'); f.addColorStop(1, 'rgba(255,240,205,0)'); g.fillStyle = f; g.beginPath(); g.arc(0, 0, far, 0, 7); g.arc(0, 0, R * 1.12, 0, 7, true); g.fill() }
  // the sun: the label
  const halo = g.createRadialGradient(0, 0, R * .9, 0, 0, R * 2.7); halo.addColorStop(0, `rgba(255,190,90,${.55 * glow + .16 * hop})`); halo.addColorStop(1, 'rgba(255,170,80,0)'); g.fillStyle = halo; g.beginPath(); g.arc(0, 0, R * 2.7, 0, 7); g.fill();
  const sun = g.createLinearGradient(0, -R, 0, R); sun.addColorStop(0, rgb([255, 214, 108], [255, 158, 92], dusk)); sun.addColorStop(1, rgb([255, 126, 62], [226, 58, 74], dusk)); g.fillStyle = sun; g.beginPath(); g.arc(0, 0, R * (1 + .02 * pulse * (big ? 1 : .4)), 0, 7); g.fill();
  g.strokeStyle = 'rgba(120,28,48,.5)'; g.lineWidth = u * .22; g.beginPath(); g.arc(0, 0, R * .9, 0, 7); g.stroke();
  g.save(); g.rotate(calm ? -.2 : (turn - 2) / .75 * Math.PI * 2 * (1 - .92 * wound)); g.fillStyle = 'rgba(110,22,46,.78)'; g.font = `700 ${R * .19}px ${getComputedStyle(document.documentElement).getPropertyValue('--title')}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const say = "SUPPER'S ALMOST · "; for (let k = 0; k < say.length; k++) { g.save(); g.rotate(k / say.length * Math.PI * 2); g.fillText(say[k], 0, -R * .72); g.restore() } g.restore();
  g.fillStyle = 'rgba(70,20,50,.85)'; g.beginPath(); g.arc(0, 0, R * .055, 0, 7); g.fill(); g.restore();
  // the needle, riding one groove out from the label; it hops when the sun does
  const nr = mix(2.9, 1.42, cl(t / cue.drop)) * R + hop * u * 1.4 - ease((t - cue.home) / 2.5) * R * .16, na = -1.02, nx = cx + Math.cos(na) * nr, ny = y + Math.sin(na) * nr - hop * u * 1.6, px = Math.min(W * .97, cx + u * 62), py = -u * 5, lift = ease((t - cue.end) / 3) * u * 22;
  g.strokeStyle = '#1b1738'; g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = u * 1.25; g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo(px + u * 1, ny - u * 13 - lift, nx + u * 7, ny - u * 5.6 - lift); g.stroke();
  g.fillStyle = '#1b1738'; g.beginPath(); g.ellipse(nx + u * 3.7, ny - u * 4 - lift, u * 4, u * 3.2, -.55, 0, 7); g.fill(); g.strokeStyle = '#ffe2a8'; g.lineWidth = u * .28; g.beginPath(); g.ellipse(nx + u * 3.7, ny - u * 4 - lift, u * 2.5, u * 1.9, -.55, 0, 7); g.stroke(); g.lineWidth = u * .36; g.strokeStyle = '#1b1738'; g.beginPath(); g.moveTo(nx + u * 1.4, ny - u * 2 - lift); g.lineTo(nx, ny - lift); g.stroke();
  // a swallow, then the bats
  const wing = (x, y, s, f) => { g.beginPath(); g.moveTo(x - s, y - s * .5 * f); g.quadraticCurveTo(x - s * .4, y - s * .35 * f, x, y); g.quadraticCurveTo(x + s * .4, y - s * .35 * f, x + s, y - s * .5 * f); g.stroke() };
  g.strokeStyle = '#1b1738'; g.lineWidth = u * .5; const b = (t - cue.bird) / 3; if (b > 0 && b < 1) wing(W * (1.05 - 1.1 * b), H * (.34 + .1 * Math.sin(b * 9)), u * 2.4, Math.sin(t * 14));
  for (const [a, z] of [[cue.bats[0], cue.bats[1]], [cue.bats[2], cue.bats[3]]]) if (t > a && t < z) for (let k = 0; k < 9; k++) { const q = (t - a) * (.5 + .3 * rnd(k, 1)) + k * 2; g.lineWidth = u * .42; wing(cx + Math.sin(q * 1.3 + k) * u * (18 + 26 * rnd(k, 2)), H * .3 + Math.sin(q * 2.1 + k * 2) * u * 9, u * (1 + rnd(k, 3)), Math.sin(t * 22 + k)) }
  // the street: roofs either side, the sun at the end of it
  const ink = rgb([44, 32, 78], [18, 16, 44], dusk), light = (k) => t >= cue.home ? ease((t - cue.home - .75 * k) / .25) : (cue.lit[k] ? ease((t - cue.lit[k]) / .3) : 0), lamp = on => `rgba(255,196,96,${on})`;
  g.fillStyle = ink; g.fillRect(0, gy, W, H - gy);
  const house = (x, w, h, n, seed) => { const lx = x, top = gy - h; g.fillStyle = ink; g.fillRect(lx, top, w, h + 1); g.beginPath(); g.moveTo(lx - w * .09, top); g.lineTo(lx + w * .5, top - w * .42); g.lineTo(lx + w * 1.09, top); g.fill(); g.fillRect(lx + w * .7, top - w * .42, w * .11, w * .34);
    for (let k = 0; k < 2; k++) { const on = light(n + k * 3), s = w * .2, wx = lx + w * (.18 + .44 * k), wy = top + h * .2; g.fillStyle = on > 0 ? lamp(.95 * on) : 'rgba(255,220,180,.08)'; g.fillRect(wx, wy, s, s * 1.15); if (on > 0) { g.fillStyle = ink; g.fillRect(wx + s * .46, wy, s * .08, s * 1.15); g.fillRect(wx, wy + s * .5, s, s * .08) } } };
  const hw = u * (phone ? 21 : 19); if (!phone) { house(cx - u * 88, hw, u * 15, 4); house(cx - u * 66, hw * .95, u * 18, 2) } house(cx - u * (phone ? 47 : 43.5), hw, u * (phone ? 19 : 17), 1); house(cx + u * (phone ? 27 : 25), hw * .95, u * 15, 3); if (!phone) { house(cx + u * 47, hw * 1.05, u * 18, 5); house(cx + u * 70, hw, u * 14.5, 6) }
  // our house: the porch, its light and the open door
  const ox = cx - u * (phone ? 47 : 43.5), dx = ox + hw * .78, dw = hw * .2, dh = u * 8.4, call = t >= cue.porch && t < cue.home ? (Math.sin((t - cue.porch) * 19) > -.2 && t < cue.porch + 1.1 ? 1 : .55) : 0, on = Math.max(call, ease((t - cue.home) / .15)), shut = ease((t - cue.end - .2) / .25);
  if (on > 0) { const p = g.createRadialGradient(dx + dw * 1.6, gy - dh * 1.2, 0, dx + dw * 1.6, gy - dh * 1.2, u * 17); p.addColorStop(0, lamp(.75 * on)); p.addColorStop(1, 'rgba(255,180,80,0)'); g.fillStyle = p; g.fillRect(dx - u * 18, gy - u * 28, u * 42, u * 29); g.fillStyle = '#fff0c8'; g.beginPath(); g.arc(dx + dw * 1.6, gy - dh * 1.2, u * .75, 0, 7); g.fill() }
  if (t >= cue.home) { g.fillStyle = lamp(.95 * (1 - .9 * shut)); g.fillRect(dx, gy - dh, dw, dh) }
  // telephone wires, a tree
  const tx = cx + u * (phone ? 24 : 22); g.fillStyle = ink; g.fillRect(tx, gy - u * 33, u * .9, u * 33); g.fillRect(tx - u * 3.4, gy - u * 31, u * 7.7, u * .7); g.strokeStyle = ink; g.lineWidth = u * .2; for (const s of [-3, 3.6]) { g.beginPath(); g.moveTo(tx + u * s, gy - u * 31); g.quadraticCurveTo(tx + u * 34, gy - u * 20, tx + u * 78, gy - u * 34); g.stroke(); g.beginPath(); g.moveTo(tx + u * s, gy - u * 31); g.quadraticCurveTo(tx - u * 42, gy - u * 17, tx - u * 92, gy - u * 33); g.stroke() }
  // three of us, still out
  const B = beat ? (t - 2) / beat : 0, body = '#120f2e', up = q => Math.abs(Math.sin(q * Math.PI)), runIn = k => ease((t - cue.home - .4 - k * .9) / 3.4), awake = beat && !calm ? 1 - .85 * wound : 0;
  const kid = (x, y, s, legs, arms, lean, k) => { g.save(); g.translate(x, y); g.rotate(lean || 0); g.strokeStyle = body; g.fillStyle = body; g.lineCap = 'round'; g.lineWidth = s * .105; const hip = -s * .4, neck = -s * .76;
    for (const a of legs) { g.beginPath(); g.moveTo(0, hip); g.lineTo(Math.sin(a) * s * .2, hip + s * .2); g.lineTo(Math.sin(a) * s * .34 - (a < 0 ? s * .08 : 0), 0); g.stroke() }
    g.lineWidth = s * .17; g.beginPath(); g.moveTo(0, hip); g.lineTo(0, neck + s * .08); g.stroke(); g.lineWidth = s * .08; if (k !== 1) { g.beginPath(); g.moveTo(-s * .07, neck); g.lineTo(s * .07, neck); g.lineTo(s * (k ? .16 : .24), hip + s * (k ? .06 : .14)); g.lineTo(-s * (k ? .16 : .24), hip + s * (k ? .06 : .14)); g.fill() } for (const [ax, ay] of arms) { g.beginPath(); g.moveTo(0, neck + s * .06); g.lineTo(ax * s, neck + ay * s); g.stroke() } const hy = neck - s * .14, r = s * .135, fly = calm ? .3 : Math.min(1, Math.abs(lean || 0) * 5 + .35 * pulse); g.beginPath(); g.arc(0, hy, r, 0, 7); g.fill();
    if (k === 0) for (const e of [-1, 1]) { g.lineWidth = s * .06; g.beginPath(); g.moveTo(e * r * .8, hy); g.quadraticCurveTo(e * r * 1.7, hy - r * fly, e * r * 1.9, hy + r * (1.1 - 1.4 * fly)); g.stroke() } else if (k === 1) { g.fillRect(-r * 1.02, hy - r * .95, r * 2.04, r * .55); g.fillRect(0, hy - r * .55, r * 1.75, r * .26) } else { for (let j = -2; j <= 2; j++) { g.beginPath(); g.moveTo(j * r * .38 - r * .3, hy - r * .6); g.lineTo(j * r * .52, hy - r * 1.55); g.lineTo(j * r * .38 + r * .3, hy - r * .6); g.fill() } } g.restore() };
  const who = [[-13, 9.4], [0, 8.2], [13.5, 10]], foot = gy + u * 1.2;
  who.forEach(([kx, s], k) => { let x = cx + u * kx * (phone ? 1.05 : 1), sz = u * s, y = foot; const go = t >= cue.home ? runIn(k) : 0; if (go >= .995) return;
    if (go > 0) { x = mix(x, dx + dw * .5, go); const q = t * 11 + k; kid(x, y - (calm ? 0 : up(q / 3) * u * .8), sz * mix(1, .86, go), [Math.sin(q), -Math.sin(q)], [[-.28, .1 + .1 * Math.sin(q)], [.25, .22]], -.14, k); return }
    if (big) { const j = awake * up(B / 1 + k * .0) * u * (k === 1 ? 3.4 : 2.6); kid(x, y - j, sz, [.45, -.45], [[-.3, -.34 - .05 * k], [.3, -.36]], calm ? 0 : Math.sin(B * Math.PI + k) * .07, k); return }
    if (k === 1) { const j = awake * up(B / 1) * u * 2; kid(x, y - j, sz, [.16, -.16], [[-.27, .3], [.27, .3]], 0, k); if (t > cue.drop && !wound || calm) { const a = calm ? 1.2 : B * Math.PI, ry = Math.cos(a) * sz * .82; g.strokeStyle = '#ffd98a'; g.lineWidth = u * .3; g.beginPath(); g.moveTo(x - sz * .27, y - sz * .5); g.bezierCurveTo(x - sz * .75, y - sz * .5 + ry, x + sz * .75, y - sz * .5 + ry, x + sz * .27, y - sz * .5); g.stroke() } return }
    kid(x, y, sz, [.22, -.22], k ? [[-.33, .1], [.2, .3]] : [[.33, .1], [-.22, .3]], (k ? -1 : 1) * .05, k) });
  if (!big && t < cue.home && t > cue.drop) { const q = calm || wound > .5 ? .5 : B / 4 % 2, d = q < 1 ? q : 2 - q, x = mix(cx - u * 10, cx + u * 10, d), h = Math.abs(Math.cos(d * Math.PI)) * u * 6; g.fillStyle = '#fff3d6'; g.beginPath(); g.arc(x, foot - u * 1.1 - h, u * 1.2, 0, 7); g.fill(); g.strokeStyle = body; g.lineWidth = u * .28; g.stroke() }
}
