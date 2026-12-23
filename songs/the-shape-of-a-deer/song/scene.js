// Through the windscreen, at night. The joints in the concrete come at you and pass under the wheels when you hear them. On the right, in the passenger seat, a table lamp with the belt on.
const scene = (() => {
  let g, W, H, C, D, calm;
  const mix = (a, b, u) => a + (b - a) * u, clip = u => Math.max(0, Math.min(1, u)), ease = u => (u = clip(u), u * u * (3 - 2 * u)), rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) };
  const sky = () => H * .44, dash = () => H * .74;
  // slabs driven: each joint is a whole number at the second it is heard
  function slabs(t) { const j = C.joints, n = j.length; if (t <= j[0]) return (t - j[0]) / (j[1] - j[0]); if (t >= C.still) return n - 1 + .94;
    if (t >= j[n - 1]) { const u = (t - j[n - 1]) / (C.still - j[n - 1]); return n - 1 + .94 * (1 - (1 - u) ** 2) } let a = 0, b = n - 1; while (b - a > 1) { const m = (a + b) >> 1; j[m] <= t ? a = m : b = m } return a + (t - j[a]) / (j[b] - j[a]) }
  // z slabs ahead: how far down the screen, and how wide the road is there
  const NEAR = .16, down = z => NEAR / (z + NEAR), Y = z => mix(sky(), H * .8, down(z)), half = z => W * (W > H ? .5 : .95) * down(z), X = (side, z) => W * .5 + side * half(z);
  function glow(x, y, r, a, hue) { const k = g.createRadialGradient(x, y, 0, x, y, r); k.addColorStop(0, `rgba(${hue},${a})`); k.addColorStop(1, `rgba(${hue},0)`); g.fillStyle = k; g.fillRect(x - r, y - r, 2 * r, 2 * r) }
  function deer(x, y, s, a, lit) { g.save(); g.translate(x, y); g.scale(s, s); const v = .25 + .75 * lit, tint = (r, q, b) => `rgba(${Math.round(r * v)},${Math.round(q * v)},${Math.round(b * v)},${a})`; g.fillStyle = tint(150, 122, 88); g.beginPath();
    g.moveTo(-26, 0); g.lineTo(-24, -34); g.quadraticCurveTo(-32, -44, -27, -56); g.quadraticCurveTo(-10, -62, 10, -58); g.lineTo(17, -78); g.quadraticCurveTo(12, -84, 8, -91); g.quadraticCurveTo(15, -92, 19, -88); g.quadraticCurveTo(24, -90, 29, -88); g.quadraticCurveTo(34, -93, 40, -91); g.quadraticCurveTo(37, -84, 31, -79);
    g.quadraticCurveTo(29, -68, 27, -66); g.quadraticCurveTo(28, -48, 21, -35); g.lineTo(22, 0); g.lineTo(18, 0); g.lineTo(15, -32); g.lineTo(11, 0); g.lineTo(7, 0); g.lineTo(8, -34); g.lineTo(-13, -34); g.lineTo(-15, 0); g.lineTo(-19, 0); g.lineTo(-18, -30); g.lineTo(-22, 0); g.closePath(); g.fill();
    g.lineWidth = 1.6; g.lineCap = 'round'; g.strokeStyle = tint(110, 90, 66); for (const q of [-1, 1]) { g.beginPath(); g.moveTo(24 + 3 * q, -89); g.quadraticCurveTo(24 + 13 * q, -98, 24 + 9 * q, -112); g.moveTo(24 + 9 * q, -98); g.lineTo(24 + 16 * q, -106); g.stroke() } g.restore(); glow(x + 20.5 * s, y - 82 * s, 6 * s, .95 * a, '225,255,225'); glow(x + 28 * s, y - 82 * s, 6 * s, .95 * a, '225,255,225') }
  function lamp(x, y, s, lit) { if (lit > .02) glow(x, y - 62 * s, 190 * s, .42 * lit, '255,206,128'); g.fillStyle = '#0b0c0f'; g.fillRect(x - 3 * s, y - 42 * s, 6 * s, 50 * s); g.beginPath(); g.ellipse(x, y - 14 * s, 15 * s, 21 * s, 0, 0, 7); g.fill();
    const c = u => Math.round(mix(26, u, lit)); g.fillStyle = `rgb(${c(255)},${c(214)},${c(142)})`; g.beginPath(); g.moveTo(x - 20 * s, y - 88 * s); g.lineTo(x + 20 * s, y - 88 * s); g.lineTo(x + 36 * s, y - 38 * s); g.lineTo(x - 36 * s, y - 38 * s); g.closePath(); g.fill();
    g.strokeStyle = '#1d2127'; g.lineWidth = 7 * s; g.beginPath(); g.moveTo(x + 46 * s, y - 70 * s); g.lineTo(x - 22 * s, y + 14 * s); g.stroke() }
  return (canvas, w, h, t, beat, cue, still) => { g = canvas; W = w; H = h; C = cue; calm = still; D = Math.min(W, H) / 420;
    const d = slabs(t), dark = t < C.dark || t >= C.lit ? 0 : ease((t - C.dark) / .25) * (1 - ease((t - C.lit + .06) / .06)), off = t > C.still ? ease((t - C.still) / 1.2) : 0, head = (1 - dark) * (1 - .55 * off), opened = ease((t - C.lock) / .5);
    const big = C.big.some(([a, z]) => t >= a && t < z), b = C.joints.filter(q => q <= t).pop(), hit = b !== undefined && !calm ? Math.exp(-(t - b) * 7) : 0;
    let k = g.createLinearGradient(0, 0, 0, sky()); k.addColorStop(0, '#05070c'); k.addColorStop(1, dark > .5 ? '#1b2736' : '#141b26'); g.fillStyle = k; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(225,230,240,${(.1 + .5 * rnd(i * 3) ** 2) * (1 + .8 * dark)})`; g.fillRect(rnd(i) * W, rnd(i + 9) * sky() * .95, 1.3 * D, 1.3 * D) }
    glow(W * .8, H * .17, 60 * D, .25 + .15 * dark, '220,228,240'); g.fillStyle = '#e4e8ea'; g.beginPath(); g.arc(W * .8, H * .17, 11 * D, 0, 7); g.fill();
    g.fillStyle = '#080b0e'; g.beginPath(); g.moveTo(0, sky()); for (let i = 0; i <= 40; i++) g.lineTo(W * i / 40, sky() - (4 + 11 * rnd(i + 40)) * D); g.lineTo(W, sky()); g.lineTo(W, H); g.lineTo(0, H); g.fill();
    // the road, slab by slab; the headlights reach about three of them
    const first = Math.ceil(d); for (let i = first + 26; i >= first - 1; i--) { const a = Math.max(0, i - d), z = i + 1 - d; if (z <= 0) continue; const l = head * Math.exp(-a / (1.5 + .8 * opened)) * (.8 + .2 * rnd(i)), v = Math.round(16 + 118 * l + 14 * dark); g.fillStyle = `rgb(${v},${Math.round(v * .97)},${Math.round(v * .88)})`; g.beginPath(); g.moveTo(X(-1, z), Y(z)); g.lineTo(X(1, z), Y(z)); g.lineTo(X(1, a), Y(a)); g.lineTo(X(-1, a), Y(a)); g.fill();
      g.strokeStyle = `rgba(0,0,0,${.55 + .4 * l})`; g.lineWidth = Math.max(.6, 9 * D * down(a)); g.beginPath(); g.moveTo(X(-1, a), Y(a)); g.lineTo(X(1, a), Y(a)); g.stroke(); g.fillStyle = `rgba(255,250,230,${.75 * l + .05})`; const p = a + .08, q = a + .42; g.beginPath(); g.moveTo(X(-.02, p), Y(p)); g.lineTo(X(.02, p), Y(p)); g.lineTo(X(.02, q), Y(q)); g.lineTo(X(-.02, q), Y(q)); g.fill() }
    if (big && !dark) glow(W * .5, sky(), Math.max(W, H) * .42, .1 + .08 * hit, '255,214,140');
    if (t >= C.deer[0]) { const n = C.joints.length - 1 + .94 + .5, z = Math.max(.02, n - d); deer(W * .5 - 22 * D, Y(z), D * Math.min(1.55, 6 * down(z)), clip(1.9 - z * .16), 1 - .8 * off) }
    // the car
    const jolt = hit * 2.2 * D, y = dash() + jolt; g.fillStyle = '#050608'; g.beginPath(); g.moveTo(0, y + 14 * D); g.quadraticCurveTo(W * .5, y - 16 * D, W, y + 14 * D); g.lineTo(W, H); g.lineTo(0, H); g.fill();
    g.strokeStyle = '#11151a'; g.lineWidth = 9 * D; g.beginPath(); g.arc(W * (W > H ? .27 : .24), y + 66 * D, 62 * D, Math.PI * 1.08, Math.PI * 1.92); g.stroke();
    const sung = C.notes.some(([a, l, v]) => v && t >= a && t < a + l), lit = t > C.last ? 1 - .4 * ease((t - C.last - 1) / 3) : big ? .55 + .3 * sung : 0; lamp(W * (W > H ? .73 : .78), y + 26 * D, D * 1.05, lit);
    if (off) { g.fillStyle = `rgba(3,4,6,${.45 * off * (t > C.last ? .4 : 1)})`; g.fillRect(0, 0, W, H) }
    k = g.createLinearGradient(0, H * .8, 0, H); k.addColorStop(0, 'rgba(7,9,13,0)'); k.addColorStop(.7, 'rgba(7,9,13,.9)'); k.addColorStop(1, '#07090d'); g.fillStyle = k; g.fillRect(0, H * .8, W, H * .2) };
})();
