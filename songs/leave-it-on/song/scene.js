// A building across the road. One window is on a timer. It breathes with the track, goes dark when the timer clicks, and the last time it does not.
const scene = (() => {
  let g, CUE, calm;
  const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) };
  let W, H, wall, w, h, gx, gy, cols, rows_, ox, oy, one;
  function size() { 
    h = H * .118; w = h * .62; gx = w * 2.15; gy = h * 1.62; cols = Math.ceil(W / gx) + 2; rows_ = 5; ox = W / 2 - Math.floor(cols / 2) * gx - w / 2; oy = H * .02; one = [Math.floor(cols / 2) + (W > H ? 2 : 1), 2];
    wall = document.createElement('canvas'); wall.width = W; wall.height = H; const q = wall.getContext('2d'); q.fillStyle = '#101116'; q.fillRect(0, 0, W, H);
    for (let y = 0; y < rows_; y++) { q.fillStyle = '#15161c'; q.fillRect(0, oy + y * gy + h * 1.2, W, h * .05); for (let x = 0; x < cols; x++) { const X = ox + x * gx, Y = oy + y * gy; q.fillStyle = '#1b1d24'; q.fillRect(X - w * .07, Y - w * .07, w * 1.14, h + w * .14); const k = q.createLinearGradient(X, Y, X + w, Y + h); const v = 9 + 5 * rnd(x * 7 + y * 31); k.addColorStop(0, `rgb(${v + 6},${v + 8},${v + 15})`); k.addColorStop(1, `rgb(${v},${v + 1},${v + 5})`); q.fillStyle = k; q.fillRect(X, Y, w, h); q.fillStyle = '#1b1d24'; q.fillRect(X + w * .48, Y, w * .04, h); if (rnd(x * 3 + y * 17) > .55) { q.fillStyle = 'rgba(120,125,140,.07)'; q.fillRect(X, Y, w, h * (.2 + .6 * rnd(x + y * 5))) } } } }
  const ramp = (t, x, d) => Math.max(0, Math.min(1, (t - x) / d));
  function light(t) { for (let i = 0; i < CUE.off.length; i++) if (t >= CUE.off[i] && t < CUE.on[i]) return .04; return .35 + .65 * ramp(t, CUE.lit, 9) }
  function street(t) {
    const L = light(t), b = Math.max(0, (t - CUE.start) / CUE.beat), hit = CUE.kick.some(([s, e]) => t >= s && t < e) ? Math.exp(-(b % 1) * 2.6) : 0; let big = 0; for (const [s, e, v] of CUE.big) if (t >= s && t < e) big = v;
    g.drawImage(wall, 0, 0); const X = ox + one[0] * gx, Y = oy + one[1] * gy, cx = X + w / 2, cy = Y + h / 2, glow = L * (.5 + .22 * hit * (calm ? 0 : 1) + .5 * big);
    g.globalCompositeOperation = 'lighter'; const R = h * (2.4 + 3.4 * big), k = g.createRadialGradient(cx, cy, 0, cx, cy, R); k.addColorStop(0, `rgba(240,170,85,${.42 * glow})`); k.addColorStop(.35, `rgba(200,115,50,${.15 * glow})`); k.addColorStop(1, 'rgba(160,80,30,0)'); g.fillStyle = k; g.fillRect(cx - R, cy - R, 2 * R, 2 * R); g.globalCompositeOperation = 'source-over';
    const f = g.createLinearGradient(0, Y, 0, Y + h); f.addColorStop(0, `rgba(255,214,140,${L})`); f.addColorStop(1, `rgba(222,140,66,${L})`); g.fillStyle = f; g.fillRect(X, Y, w, h); g.fillStyle = `rgba(74,42,20,${.9 * L})`; g.fillRect(X + w * .48, Y, w * .04, h); g.fillStyle = `rgba(70,36,14,${.34 * L})`; for (let i = 0; i < 9; i++) g.fillRect(X, Y + h * (.02 + i * .062), w, h * .026);
    if (!calm && t > 0) { const pass = (t / (CUE.beat * 32)) % 1; if (pass < .16) { const x = (pass / .16 * 1.5 - .25) * W, q = g.createLinearGradient(x - W * .2, 0, x + W * .2, 0); q.addColorStop(0, 'rgba(190,200,225,0)'); q.addColorStop(.5, 'rgba(190,200,225,.075)'); q.addColorStop(1, 'rgba(190,200,225,0)'); g.fillStyle = q; g.fillRect(0, 0, W, H) } }
    const s = g.createLinearGradient(0, H * .66, 0, H); s.addColorStop(0, 'rgba(11,12,15,0)'); s.addColorStop(.55, 'rgba(11,12,15,.86)'); s.addColorStop(1, '#0b0c0f'); g.fillStyle = s; g.fillRect(0, H * .66, W, H * .34) }
  return (canvas, w_, h_, t, beat, cue, still) => { g = canvas; CUE = cue; calm = still; if (w_ !== W || h_ !== H) { W = w_; H = h_; size() } street(t) };
})();
