// A road, a hill, one house with a window, and a car at the bottom with its lights on. Snow falls through the lights at the speed of the song.
// On "stay" the lights reach further. When the static takes the song they go out and only the radio dial is left. Her steps go up the hill, ten of
// them, and come back.
const FLAKES = Array.from({ length: 260 }, (_, i) => { const r = n => { const x = Math.sin(i * 91.7 + n * 47.3) * 43758.5; return x - Math.floor(x) }; return [r(1), r(2), .35 + r(3) ** 2 * 1.5, r(4) * 6.28] });
function scene(g, W, H, t, beat, cue, calm) {
  const m = Math.min(W, H * 1.6) * (W > H * 1.15 ? 1 : 1.3), clamp = x => Math.max(0, Math.min(1, x)), ease = x => { x = clamp(x); return x * x * (3 - 2 * x) }, U = cue.v1 ? 60 / 168 : .357;
  const wide = W > H * 1.15, lost = Math.max(...cue.lost.map(([a, z]) => ease((t - a) / .35) * (1 - ease((t - z) / .12))));
  const all = ease((t - cue.all) / .4) * (1 - ease((t - cue.home) / 8)), quiet = ease((t - cue.bridge) / 2) * (1 - ease((t - cue.c3) / .15));
  let reach = 0; for (const a of cue.stay) if (t >= a) reach = Math.max(reach, Math.exp(-(t - a) / 1.5) * ease((t - a) / .18));
  const on = ease((t - 3) / 8) * (1 - .97 * lost) * (1 - .75 * quiet) * (1 - ease((t - cue.end) / 3) * .8), lamp = on * (.62 + .38 * reach + .25 * all);
  // sky and the two hills
  let s = g.createLinearGradient(0, 0, 0, H); s.addColorStop(0, '#0b1120'); s.addColorStop(.62, '#1c2944'); s.addColorStop(1, '#141d33'); g.fillStyle = s; g.fillRect(0, 0, W, H);
  const far = x => H * (.56 - .1 * Math.sin(x / W * 2.4 + .5) - .03 * Math.sin(x / W * 9)), hill = x => H * (.83 - (wide ? .36 : .3) * ease((x / W - .3) / .72));
  const land = (f, c) => { g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W + 8; x += 8) g.lineTo(x, f(x)); g.lineTo(W, H); g.closePath(); g.fillStyle = c; g.fill() };
  land(far, '#1a2640');
  for (let i = 0; i < 46; i++) { const x = W * ((i * .618) % 1), h = m * (.02 + .022 * ((i * .37) % 1)), y = far(x) + 2; g.fillStyle = '#121b30'; g.beginPath(); g.moveTo(x - h * .3, y); g.lineTo(x, y - h * 1.6); g.lineTo(x + h * .3, y); g.fill() }
  s = g.createLinearGradient(0, H * .45, 0, H); s.addColorStop(0, '#5a6d92'); s.addColorStop(1, '#33425f'); land(hill, s);
  // the house at the top; its light comes on in the bridge
  const hx = W * (wide ? .87 : .82), hy = hill(hx) + m * .008, k = m * .052, glow = .25 + .75 * ease((t - cue.bridge) / 1.5) * (1 - .4 * ease((t - cue.end) / 3));
  g.fillStyle = '#0c1322'; g.fillRect(hx - k, hy - k * 1.05, k * 2, k * 1.1); g.beginPath(); g.moveTo(hx - k * 1.25, hy - k); g.lineTo(hx, hy - k * 1.95); g.lineTo(hx + k * 1.25, hy - k); g.fill();
  g.fillStyle = '#c5d2e8'; g.beginPath(); g.moveTo(hx - k * 1.25, hy - k); g.lineTo(hx, hy - k * 1.95); g.lineTo(hx + k * 1.25, hy - k); g.lineTo(hx, hy - k * 1.74); g.fill();
  g.fillStyle = `rgba(255,205,115,${glow})`; g.fillRect(hx - k * .55, hy - k * .72, k * .42, k * .46);
  if (glow > .3) { g.fillStyle = `rgba(255,205,115,${(glow - .25) * .42})`; g.beginPath(); g.moveTo(hx - k * .9, hy + k * .3); g.lineTo(hx - k * .1, hy + k * .3); g.lineTo(hx - k * .75, hy + k * 1.15); g.lineTo(hx - k * 1.75, hy + k * 1.15); g.fill() }
  // the car
  const cx = W * (wide ? .2 : .24), cy = hill(cx) + m * .035, c = m * .075, L = [cx + c * 1.02, cy - c * .36];
  g.save(); g.globalCompositeOperation = 'screen';
  const len = m * (.42 + .3 * reach + .2 * all), up = -.2, open = .15 + .05 * reach;
  s = g.createRadialGradient(L[0], L[1], 0, L[0], L[1], len); s.addColorStop(0, `rgba(255,222,150,${.95 * lamp})`); s.addColorStop(.25, `rgba(255,208,122,${.45 * lamp})`); s.addColorStop(1, 'rgba(255,200,110,0)');
  g.fillStyle = s; g.beginPath(); g.moveTo(...L); g.arc(L[0], L[1], len, up - open, up + open); g.fill();
  s = g.createRadialGradient(L[0], L[1], 0, L[0], L[1], c * 1.6); s.addColorStop(0, `rgba(255,236,190,${.9 * lamp})`); s.addColorStop(1, 'rgba(255,210,130,0)'); g.fillStyle = s; g.fillRect(L[0] - c * 2, L[1] - c * 2, c * 4, c * 4); g.restore();
  g.fillStyle = 'rgba(8,13,25,.5)'; g.beginPath(); g.ellipse(cx, cy + c * .1, c * 1.25, c * .13, 0, 0, 7); g.fill();
  g.fillStyle = '#7b2b2e'; g.beginPath(); g.roundRect(cx - c * 1.05, cy - c * .56, c * 2.1, c * .46, c * .12); g.fill();
  g.beginPath(); g.moveTo(cx - c * .74, cy - c * .54); g.lineTo(cx - c * .46, cy - c * .98); g.lineTo(cx + c * .3, cy - c * .98); g.lineTo(cx + c * .62, cy - c * .54); g.fill();
  const cab = .3 + .5 * lost; g.fillStyle = `rgba(${lost > .1 ? '255,170,80' : '150,175,215'},${cab})`; g.beginPath(); g.moveTo(cx - c * .6, cy - c * .56); g.lineTo(cx - c * .4, cy - c * .9); g.lineTo(cx - c * .08, cy - c * .9); g.lineTo(cx - c * .08, cy - c * .56); g.moveTo(cx + c * .02, cy - c * .56); g.lineTo(cx + c * .02, cy - c * .9); g.lineTo(cx + c * .26, cy - c * .9); g.lineTo(cx + c * .49, cy - c * .56); g.fill();
  g.fillStyle = '#dfe8f7'; g.beginPath(); g.roundRect(cx - c * .48, cy - c * 1.05, c * .8, c * .1, c * .05); g.fill();
  for (const x of [-.6, .6]) { g.fillStyle = '#0a101d'; g.beginPath(); g.arc(cx + c * x, cy - c * .1, c * .22, 0, 7); g.fill(); g.fillStyle = '#5d6b86'; g.beginPath(); g.arc(cx + c * x, cy - c * .1, c * .1, 0, 7); g.fill() }
  g.fillStyle = `rgba(255,240,205,${.35 + .65 * Math.min(1, lamp)})`; g.beginPath(); g.arc(L[0] - c * .04, L[1], c * .085, 0, 7); g.fill(); g.fillStyle = '#d0453f'; g.fillRect(cx - c * 1.05, cy - c * .46, c * .07, c * .14);
  // her steps: ten up the hill, and the same ten back
  const foot = (j, a) => { const f = .1 + j * .052, x = cx + c * 1.5 + (hx - k * 1.6 - cx - c * 1.5) * (f / .62) * .94, y = hill(x) + m * (.03 + (j % 2 ? .011 : 0)); g.fillStyle = `rgba(16,25,46,${.75 * a})`; g.beginPath(); g.ellipse(x, y, m * .0085, m * .0042, -.32, 0, 7); g.fill(); return [x, y] };
  let at = null; cue.steps.forEach((a, j) => { if (t >= a) { const p = foot(j, ease((t - a) / .1) * (1 - .55 * ease((t - cue.bridge) / 20))); if (t < cue.lamps + 1) at = p } });
  if (t >= cue.count && t < cue.c3) cue.back.forEach((a, j) => { if (t >= a && j < 10) at = foot(9 - j, 1) });
  if (t >= cue.v2 && t < cue.steps[0]) at = [cx + c * 1.5, hill(cx + c * 1.5) + m * .03];
  if (at) { const h = m * .062, b = beat && !calm ? Math.sin(t * Math.PI / (1.5 * U)) * h * .02 : 0, [x, y] = at; g.fillStyle = '#0b1221'; g.beginPath(); g.moveTo(x - h * .2, y); g.bezierCurveTo(x - h * .2, y - h * .4, x - h * .19, y - h * .74 + b, x, y - h * .78 + b); g.bezierCurveTo(x + h * .19, y - h * .74 + b, x + h * .2, y - h * .4, x + h * .2, y); g.fill(); g.beginPath(); g.arc(x, y - h * .84 + b, h * .13, 0, 7); g.fill(); g.fillStyle = '#d0453f'; g.beginPath(); g.roundRect(x - h * .125, y - h * .79 + b, h * .25, h * .08, h * .03); g.fill(); g.fillRect(x - h * .12, y - h * .74 + b, h * .06, h * .2) }
  // snow: slow, and gold where the lights catch it
  const T = calm ? 40 : t; for (const [a, b, z, p] of FLAKES) {
    const x = ((a + T * .006 * z + .012 * Math.sin(T * .5 + p)) % 1) * W, y = ((b + T * (.022 + .012 * all) * z) % 1) * H, d = Math.hypot(x - L[0], y - L[1]), an = Math.atan2(y - L[1], x - L[0]), lit = d < len && Math.abs(an - up) < open ? lamp * (1 - d / len) : 0, r = Math.max(.7, m * .0016 * z);
    g.fillStyle = lit > .03 ? `rgba(255,232,180,${Math.min(1, .5 + lit)})` : `rgba(205,218,242,${.22 + .22 * z})`; g.beginPath(); g.arc(x, y, r * (1 + lit), 0, 7); g.fill() }
  // out of range: a dial, and a needle that has lost the station
  if (lost > .01) { const q = Math.min(W * .56, m * .5), x = W / 2 - q / 2, y = H * (wide ? .5 : .33); g.globalAlpha = lost; g.fillStyle = 'rgba(8,12,22,.72)'; g.beginPath(); g.roundRect(x - q * .06, y - q * .07, q * 1.12, q * .2, q * .03); g.fill(); g.strokeStyle = '#ffb45c'; g.lineWidth = Math.max(1, q * .003);
    for (let i = 0; i <= 40; i++) { const h = q * (i % 5 ? .018 : .038); g.globalAlpha = lost * (i % 5 ? .5 : .95); g.beginPath(); g.moveTo(x + q * i / 40, y); g.lineTo(x + q * i / 40, y + h); g.stroke() }
    const [a] = cue.lost.find(([a, z]) => t >= a - .1 && t < z + .3) || [t], w = clamp((t - a) / 4.4), n = x + q * (.62 + .2 * w + (calm ? 0 : .012 * w * Math.sin(t * 9) + .008 * w * Math.sin(t * 23))); g.globalAlpha = lost; g.strokeStyle = '#ff5a45'; g.lineWidth = Math.max(2, q * .006); g.beginPath(); g.moveTo(n, y - q * .035); g.lineTo(n, y + q * .085); g.stroke(); g.globalAlpha = 1 }
  s = g.createLinearGradient(0, H * .76, 0, H); s.addColorStop(0, 'rgba(15,22,38,0)'); s.addColorStop(.75, 'rgba(15,22,38,.86)'); s.addColorStop(1, 'rgba(15,22,38,1)'); g.fillStyle = s; g.fillRect(0, H * .76, W, H * .24);
}
