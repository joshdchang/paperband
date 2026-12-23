// A dark bedroom seen from the pillow: the window, the hill outside it, and sixty lanterns. They come over the hill, down the lane, put themselves out when she says so, and then they are all round the bed.
// They dip on the big drums. On the last breath they go out, one after another.
const scene = (() => {
  const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x) }, mix = (a, b, u) => a + (b - a) * u, ease = u => (u = Math.max(0, Math.min(1, u)), u * u * (3 - 2 * u));
  let g;
  function glow(x, y, r, a) { const k = g.createRadialGradient(x, y, 0, x, y, r); k.addColorStop(0, `rgba(255,190,98,${a})`); k.addColorStop(.4, `rgba(255,170,80,${a * .28})`); k.addColorStop(1, 'rgba(255,170,80,0)'); g.fillStyle = k; g.fillRect(x - r, y - r, 2 * r, 2 * r) }
  function lamp(x, y, s, a) { glow(x, y, 13 * s, .55 * a); g.fillStyle = `rgba(255,236,200,${a})`; g.beginPath(); g.arc(x, y, Math.max(.8, 1.25 * s), 0, 7); g.fill() }
  return (canvas, W, H, t, beat, C, calm) => {
    g = canvas; const D = Math.min(2, devicePixelRatio || 1), wide = W > H * 1.1, wx = W * (wide ? .3 : .12), ww = W * (wide ? .4 : .76), wy = H * .17, wh = H * (wide ? .46 : .4), hill = wy + wh * .52, bed = H * .79;
    const inside = t >= C.door, last = [...C.big].reverse().find(b => b <= t), dip = last === undefined || calm ? 0 : Math.exp(-(t - last) * 9), walk = calm || !beat ? 0 : t / C.beat * Math.PI;
    g.fillStyle = '#0b0d14'; g.fillRect(0, 0, W, H);
    g.save(); g.beginPath(); g.rect(wx, wy, ww, wh); g.clip();
    let k = g.createLinearGradient(0, wy, 0, wy + wh); k.addColorStop(0, '#111a30'); k.addColorStop(.55, '#26344d'); k.addColorStop(1, '#0e1420'); g.fillStyle = k; g.fillRect(wx, wy, ww, wh);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(220,228,245,${.1 + .5 * rnd(i * 3) ** 2})`; g.beginPath(); g.arc(wx + rnd(i) * ww, wy + rnd(i + 7) * wh * .5, D * (.4 + .6 * rnd(i * 5)), 0, 7); g.fill() }
    g.fillStyle = '#0c1119'; g.beginPath(); g.moveTo(wx, wy + wh); g.lineTo(wx, hill + wh * .06); g.quadraticCurveTo(wx + ww * .3, hill - wh * .12, wx + ww * .62, hill); g.quadraticCurveTo(wx + ww * .85, hill + wh * .08, wx + ww, hill - wh * .02); g.lineTo(wx + ww, wy + wh); g.fill();
    if (t > C.answer && t < C.stairs + 1) for (let i = 0; i < 60; i++) { // where on the road each one is: 0 the crest, 1 the gate
      const p = ease((t - C.answer - 2) / (C.stairs - C.answer - 2)) * 1.12 - .16 * rnd(i * 11), u = Math.max(0, Math.min(1, p)), s = D * mix(.3, 2.3, u ** 2.2), side = (rnd(i) - .5) * ww * mix(.13, .95, u ** 1.8), road = Math.sin(u * 5) * ww * .13 * (1 - u);
      const x = wx + ww * mix(.44, .5, u) + road + side, y = mix(hill - wh * .045, wy + wh * .94, u ** 1.25) - (i % 5) * wh * .05 * u + Math.sin(walk + i) * 1.6 * s + dip * 3 * s, a = Math.min(1, (t - C.answer) / 1.2) * (t > C.stairs ? Math.max(0, 1 - (t - C.stairs)) : 1) * (1 - .86 * ease((t - C.dark - .05 * i * rnd(i * 17)) / .5)); lamp(x, y, s, a * (.6 + .4 * rnd(i * 9))) }
    g.restore();
    g.strokeStyle = '#1c2130'; g.lineWidth = 5 * D; g.strokeRect(wx, wy, ww, wh); g.lineWidth = 3 * D; g.beginPath(); g.moveTo(wx + ww / 2, wy); g.lineTo(wx + ww / 2, wy + wh); g.moveTo(wx, wy + wh * .5); g.lineTo(wx + ww, wy + wh * .5); g.stroke();
    if (t > C.stairs && !inside) { const u = (t - C.stairs) / (C.door - C.stairs), y = bed - 2 * D; const l = g.createLinearGradient(W * .8, 0, W, 0); l.addColorStop(0, 'rgba(255,190,98,0)'); l.addColorStop(1, `rgba(255,190,98,${.12 + .6 * u})`); g.fillStyle = l; g.fillRect(W * .8, y - 3 * D, W * .2, 2.5 * D) } // the light under the door
    if (inside) { const warm = t < C.out ? 1 : Math.max(0, 1 - (t - C.out) / 1.6); k = g.createRadialGradient(W / 2, H * .55, 0, W / 2, H * .55, Math.max(W, H) * .7); k.addColorStop(0, `rgba(255,176,88,${(.13 + .08 * dip) * warm})`); k.addColorStop(1, 'rgba(255,150,60,0)'); g.fillStyle = k; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 60; i++) { const a = Math.PI * (1.04 - 1.08 * (i + .5 * rnd(i)) / 60), r = .82 + .34 * rnd(i * 3), x = W / 2 + Math.cos(a) * W * .5 * r, still = t > C.stop, y = bed - Math.sin(a) * H * .62 * r - H * .02 + (still ? Math.sin(t * 1.5 + i * 2) * 1.2 * D * (t > C.hold && t < C.out ? 0 : 1) : Math.sin(walk + i) * 2.4 * D + dip * 7 * D), off = t < C.out ? 1 : Math.max(0, 1 - Math.max(0, t - C.out - .8 * rnd(i * 13)) * 3); if (off > 0) lamp(x, y, D * (1.7 + 1.6 * rnd(i * 7)), off * (.65 + .35 * rnd(i))) } }
    const head = (x, turn) => { g.beginPath(); g.ellipse(x, bed - 12 * D, 25 * D, 20 * D, turn, 0, 7); g.fill() }, near = D * 1.15; g.fillStyle = '#1b2031'; g.beginPath(); g.ellipse(W / 2, bed + 16 * D, 118 * near, 26 * D, 0, 0, 7); g.fill(); g.fillStyle = '#05070b'; head(W / 2 - 29 * D, -.12); const moved = ease((t - C.tap) / .5) * 5 * D; head(W / 2 + 29 * D - moved, .12); g.fillRect(0, bed + 22 * D, W, H);
    for (const q of C.taps) { const age = t - q; if (age < 0 || age > 1.4) continue; const x = W / 2 + (q > C.stay ? 78 : -78) * D; for (let j = 0; j < 2; j++) { g.strokeStyle = `rgba(255,236,200,${.7 * (1 - age / 1.4)})`; g.lineWidth = 1.4 * D; g.beginPath(); g.ellipse(x, bed + 2 * D, (6 + 40 * age - 7 * j) * D * (age * 40 > 7 * j ? 1 : 0), (2 + 11 * age) * D, 0, 0, 7); g.stroke() } }
    k = g.createLinearGradient(0, H * .84, 0, H * .92); k.addColorStop(0, 'rgba(11,13,20,0)'); k.addColorStop(1, '#0b0d14'); g.fillStyle = k; g.fillRect(0, H * .84, W, H * .16);
  };
})();
