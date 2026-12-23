// Six houses on a street at night, and six people who wake in a different one every row the bells ring: this is the method itself, row by row, not a picture of it.
// A window is lit as its bell strikes. Hers is gold, the other's is green; everybody else is a lamp somebody left on. When the two are next door the wall between them lights.
function scene(g, W, H, t, beat, cue, calm) {
  const px = W / 1000, road = H * .74, rows = cue.rows, small = W < 600;
  const sky = g.createLinearGradient(0, 0, 0, road); sky.addColorStop(0, '#101417'); sky.addColorStop(1, '#2b3334');
  g.fillStyle = sky; g.fillRect(0, 0, W, H);
  g.fillStyle = '#14181a'; g.fillRect(0, road, W, H - road);
  let k = -1; while (k + 1 < rows.length && rows[k + 1][0] <= t) k++;
  const now = k < 0 ? [0, [1, 2, 3, 4, 5, 6]] : rows[k], was = k < 1 ? now : rows[k - 1];
  const span = W * (small ? .92 : .72), w = span / 6, left = (W - span) / 2, h = Math.min(H * .34, w * 1.35), top = road - h;
  // the tower at the end of the street, on the right, where it sounds from
  g.fillStyle = '#0c0f11'; const tw = w * .62, tx = left + span + (small ? -tw * .75 : w * .3); g.fillRect(tx, road - h * 2.1, tw, h * 2.1);
  for (let i = 0; i < 4; i++) g.fillRect(tx + i * tw / 3.5, road - h * 2.1 - 8 * px, tw / 7, 9 * px);
  const place = b => { // where a person is: the walk from the house they had to the house they have takes one blow
    const a = was[1].indexOf(b), z = now[1].indexOf(b), u = calm ? 1 : Math.min(1, Math.max(0, (t - now[0]) / ((now[2] || cue.beat) * 1.6)));
    return a + (z - a) * u * u * (3 - 2 * u);
  };
  for (let i = 0; i < 6; i++) {
    const x = left + i * w;
    g.fillStyle = i % 2 ? '#1b2123' : '#1f2628'; g.fillRect(x + 1, top, w - 2, h);
    g.beginPath(); g.moveTo(x - w * .03, top + 1); g.lineTo(x + w / 2, top - w * .34); g.lineTo(x + w * 1.03, top + 1); g.fillStyle = '#0e1214'; g.fill();
    g.fillRect(x + w * .72, top - w * .36, w * .1, w * .25);
    g.fillStyle = '#0d1113'; g.fillRect(x + w * .62, road - h * .42, w * .22, h * .42);
    g.fillStyle = '#0a0d0f'; g.fillRect(x + w * .16, top + h * .2, w * .36, h * .3);
  }
  const me = place(3), you = place(5), fired = cue.fire.filter(q => q <= t).pop(), all = fired === undefined ? 0 : Math.exp(-(t - fired) / .7); // all six at once
  for (const b of [1, 2, 4, 6, 5, 3]) {
    const q = place(b), i = now[1].indexOf(b), hit = now[0] + i * (now[2] || cue.beat), since = t - hit;
    const ring = Math.max(all, k < 0 ? 0 : since >= 0 ? Math.exp(-since / .55) : 0), steady = b === 3 || b === 5 ? .62 : .1;
    const c = b === 3 ? '243,201,105' : b === 5 ? '143,214,178' : '214,205,184', x = left + (q + .34) * w, y = top + h * .35, a = Math.min(1, steady + ring * (b === 3 || b === 5 ? .4 : .42));
    const glow = g.createRadialGradient(x, y, 0, x, y, w * (.55 + .3 * ring)); glow.addColorStop(0, `rgba(${c},${a * .34})`); glow.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = glow; g.fillRect(x - w, y - w, 2 * w, 2 * w);
    g.fillStyle = `rgba(${c},${a})`; g.fillRect(x - w * .18, y - h * .15, w * .36, h * .3);
    g.fillStyle = '#14191b'; g.fillRect(x - 1, y - h * .15, 2, h * .3); g.fillRect(x - w * .18, y - 1, w * .36, 2);
    g.fillStyle = `rgba(${c},${a * .16})`; g.beginPath(); g.moveTo(x - w * .16, road); g.lineTo(x + w * .16, road); g.lineTo(x + w * .3, road + h * .3); g.lineTo(x - w * .3, road + h * .3); g.fill();
  }
  if (Math.abs(me - you) < 1.02 && t > cue.near[0] - .2 && t < cue.near[1]) { // the one time
    const x = left + (Math.max(me, you)) * w, l = g.createLinearGradient(x - w * .3, 0, x + w * .3, 0);
    l.addColorStop(0, 'rgba(255,240,200,0)'); l.addColorStop(.5, 'rgba(255,240,200,.5)'); l.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = l; g.fillRect(x - w * .3, top, w * .6, h);
  }
}
