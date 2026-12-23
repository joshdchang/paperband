// The hotel cut in half: a shaft up the middle, four floors of rooms on each side. A window is lit while that person plays. The fan is at the bottom of the shaft and turns as fast as it sounds.
// g: canvas context, W H: its size in pixels, t: seconds into the song, beat: seconds per beat (0 while nothing plays), cue: CUE from song/page.py, calm: the reader has asked for less motion.
function scene(g, W, H, t, beat, cue, calm) {
  const css = getComputedStyle(document.documentElement), ground = css.getPropertyValue('--ground');
  const clamp = x => Math.max(0, Math.min(1, x)), S = scene;
  const speed = u => { let v = 0; for (const [on, up, off, down] of cue.fan) { if (u < on) continue; const r = up ? Math.min(1, (1 - Math.exp(-(u - on) / (up / 4.2))) / .985) : 1, f = u < off ? 1 : Math.pow(clamp(1 - (u - off) / down), 1.6); v = Math.max(v, r * f); } return v; };
  const v = speed(t), glad = clamp((t - cue.glad[0]) / 1.4) * (1 - clamp((t - cue.glad[1]) / 6)) + clamp((t - cue.together[0]) / .3) * (1 - clamp((t - cue.together[1]) / 4)) + clamp((t - cue.fan[1][2]) / 2);
  const last = S.t ?? t; S.t = t; S.a = (S.a || 0) + (Math.abs(t - last) < .5 ? (t - last) * v * 15 : 0);
  g.fillStyle = ground; g.fillRect(0, 0, W, H);
  const top = H * .2, h = H * .66, w = Math.min(W * .86, h * 1.5), x0 = (W - w) / 2, sh = w * .13, rw = (w - sh) / 4, rh = h / 4, line = Math.max(1, W / 900);
  // where each of them lives: column 0 to 3, floor 0 (top) to 3
  const seats = [[1, 1], [2, 1], [3, 2], [0, 3], [0, 1], [1, 0], [2, 3], [3, 0]];
  const warm = [255, 207, 135], cold = [126, 158, 205], mix = q => warm.map((c, i) => Math.round(cold[i] + (c - cold[i]) * clamp(q)));
  const col = mix(glad), rgba = a => `rgba(${col[0]},${col[1]},${col[2]},${a})`;
  const all = t > cue.together[0] && t < cue.together[1];
  g.lineWidth = line;
  for (let c = 0; c < 4; c++) for (let f = 0; f < 4; f++) {
    const x = x0 + c * rw + (c > 1 ? sh : 0), y = top + f * rh, k = seats.findIndex(q => q[0] === c && q[1] === f), pad = rw * .08;
    let on = 0;
    if (k >= 0) for (const [a, z] of cue.rooms[k]) if (t >= a - .03 && t < z + .5) on = Math.max(on, t < z ? 1 : 1 - (t - z) / .5);
    if (k < 0 && all) on = .55 * clamp((t - cue.together[0] - (c + f) * .4) / .8);
    const hit = k >= 0 && !calm && on ? .12 * Math.max(0, 1 - ((t - cue.zero) / cue.beat % 1) * 2.5) : 0;
    g.fillStyle = on ? rgba(.1 + (.62 + hit) * on) : 'rgba(255,255,255,.022)'; g.fillRect(x + pad, y + pad, rw - 2 * pad, rh - 2 * pad);
    g.strokeStyle = 'rgba(255,255,255,.10)'; g.strokeRect(x + pad, y + pad, rw - 2 * pad, rh - 2 * pad);
    const singing = k < 0 && all && t > cue.voices[0] + (c + f) * .15 && t < cue.voices[1];
    if ((k >= 0 && on > .02) || singing) {  // somebody, against their own lamp, and what they play
      const px = x + rw * (singing ? .5 : c > 1 ? .62 : .38), py = y + rh - pad, s = Math.min(rh * .62, rw * .74), d = c > 1 ? -1 : 1, sway = calm ? 0 : Math.sin((t - cue.zero) / cue.beat * Math.PI + k) * .03;
      g.save(); g.beginPath(); g.rect(x + pad, y + pad, rw - 2 * pad, rh - 2 * pad); g.clip(); g.translate(px, py); g.scale(d * s, s);
      g.fillStyle = g.strokeStyle = `rgba(20,19,20,${singing ? 1 : on > .98 ? 1 : on * .8})`; g.lineCap = 'round'; g.lineJoin = 'round';
      const box = (a, b, w_, h_) => g.fillRect(a, b, w_, h_), limb = (w_, ...q) => { g.lineWidth = w_; g.beginPath(); q.forEach(([a, b], i) => i ? g.lineTo(a, b) : g.moveTo(a, b)); g.stroke(); };
      const sit = k === 0 || k === 4 || k === 2, up = sit ? .16 : 0;
      g.rotate(sway); g.beginPath(); g.arc(0, -.98 + up, .1, 0, 7); g.fill(); limb(.2, [0, -.74 + up], [0, -.46 + up]);  // head, body
      if (sit) { limb(.1, [0, -.36], [.24, -.34], [.24, 0]); limb(.05, [-.12, -.28], [.1, -.28], [.1, 0]); limb(.05, [-.12, -.28], [-.12, 0]); } else limb(.1, [-.05, -.46], [-.07, 0]), limb(.1, [.05, -.46], [.09, 0]);
      if (k === 0) { limb(.06, [.02, -.64], [.36, -.5]); box(.36, -.78, .26, .78); box(.3, -.5, .1, .07); }
      if (k === 1) { limb(.06, [.03, -.76], [.2, -.7], [.13, -.93]); box(.07, -.97, .16, .055); }
      if (k === 2) { const o = calm ? .1 : .1 + .06 * Math.sin((t - cue.zero) / cue.beat * Math.PI / 2); for (let i = 0; i < 5; i++) box(-.02 + i * o * .7, -.66, .045, .3); box(-.12, -.68, .1, .34); box(o * 3.3, -.68, .1, .34); }
      if (k === 3) { limb(.06, [.03, -.7], [.24, -.86]); limb(.045, [.1, -.93], [.56, -.93], [.56, -.8], [.24, -.8], [.24, -.93]); g.beginPath(); g.moveTo(.54, -.95); g.lineTo(.74, -1.06); g.lineTo(.74, -.8); g.fill(); }
      if (k === 4 || k === 7) { const q = k === 4 ? .1 : 0; g.beginPath(); g.ellipse(.06, -.5 + q, .17, .12, -.35, 0, 7); g.fill(); limb(.05, [.1, -.52 + q], [.62, -.72 + q]); limb(.055, [.02, -.76 + q], [.36, -.64 + q]); }
      if (k === 5) { const b_ = calm ? 0 : Math.abs(Math.sin((t - cue.zero) / cue.beat * Math.PI / 2)); limb(.06, [0, -.76], [.2, -.7 - .1 * b_], [.1, -.9]); limb(.06, [0, -.76], [-.2, -.7 - .1 * b_], [.06, -.92]); }
      if (k === 6) { g.beginPath(); g.ellipse(.26, -.34, .16, .3, 0, 0, 7); g.fill(); limb(.05, [.26, -.5], [.24, -1.2]); limb(.055, [.02, -.76], [.24, -.92]); limb(.055, [.02, -.7], [.22, -.52]); }
      g.restore();
    }
  }
  // the shaft
  const cx = W / 2, sx = cx - sh / 2, gr = g.createLinearGradient(0, top, 0, top + h);
  gr.addColorStop(0, `rgba(126,158,205,${.02 + .05 * v})`); gr.addColorStop(1, `rgba(126,158,205,${.06 + .26 * v})`);
  g.fillStyle = gr; g.fillRect(sx, top, sh, h); g.strokeStyle = 'rgba(255,255,255,.16)'; g.strokeRect(sx, top, sh, h);
  if (all || (t > cue.glad[0] && t < cue.glad[1])) {  // what goes up the shaft while they can hear each other: one line of light a beat
    g.strokeStyle = rgba(.28); for (let i = 0; i < 7; i++) { const p = calm ? i / 7 : ((t - cue.zero) / cue.beat / 8 + i / 7) % 1, y = top + h * (1 - p); g.beginPath(); g.moveTo(sx + sh * .2, y); g.lineTo(sx + sh * .8, y); g.stroke(); }
  }
  const r = sh * .42, cy = top + h - r * 1.25; g.save(); g.translate(cx, cy);
  g.fillStyle = ground; g.beginPath(); g.arc(0, 0, r * 1.08, 0, 7); g.fill(); g.strokeStyle = 'rgba(255,255,255,.35)'; g.stroke();
  g.rotate(calm ? 0 : S.a); for (let i = 0; i < 6; i++) { g.rotate(Math.PI / 3); g.fillStyle = `rgba(200,212,232,${(.62 - .34 * v) * (i ? 1 : 1.3)})`; g.beginPath(); g.moveTo(r * .14, 0); g.quadraticCurveTo(r * .5, -r * .34, r * .97, -r * .12); g.quadraticCurveTo(r * .7, r * .16, r * .14, 0); g.fill(); }
  g.restore();
}
