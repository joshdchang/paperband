//! One guitar string as its own modes, in both directions it can swing, with a finger that really holds it, pulls it aside and lets it slip.
//! Nothing starts or stops a note: the string is one state from the first bar to the last. A finger that lands on a ringing string quietens it
//! by touching it, a fret that goes down cuts the moving shape to its new length, and a hard pluck stretches the string so its pitch settles.
use std::f64::consts::PI;
use std::slice;

const MAX: usize = 128;
const STEP: usize = 16;

struct Side {
    q: [f32; MAX],
    p: [f32; MAX],
    c: [f32; MAX],
    s: [f32; MAX],
}

/// The string between the bridge and `a`, seen by the modes of a string of length `b`. A finger that makes it shorter carries it down to the fret,
/// the whole of it leaning after; cut off where it happened to be, it would be left with a corner that rings 30 dB too bright.
fn reshape(q: &[f32; MAX], p: &[f32; MAX], w0: &[f64], w1: &[f64], a: f64, b: f64) -> ([f32; MAX], [f32; MAX]) {
    let m = a.min(b);
    let (mut x, mut v) = ([0f32; MAX], [0f32; MAX]);
    let (mut high, mut fast) = (0f64, 0f64); // where the string is, and how fast, over the fret
    if b < a {
        for k in 0..w0.len() {
            let s = ((k + 1) as f64 * PI * b / a).sin();
            high += s * q[k] as f64;
            fast += s * p[k] as f64 * w0[k];
        }
    }
    for j in 0..w1.len() {
        let kj = (j + 1) as f64 * PI / b;
        let (mut sq, mut sv) = (0f64, 0f64);
        for k in 0..w0.len() {
            let kk = (k + 1) as f64 * PI / a;
            let (d, s) = (kj - kk, kj + kk);
            let near = if d.abs() < 1e-9 { m } else { (d * m).sin() / d };
            let g = (near - (s * m).sin() / s) / b;
            sq += g * q[k] as f64;
            sv += g * p[k] as f64 * w0[k];
        }
        let lean = 2. / ((j + 1) as f64 * PI) * if j % 2 == 0 { 1. } else { -1. };
        x[j] = (sq - high * lean) as f32;
        v[j] = ((sv - fast * lean) / w1[j]) as f32;
    }
    (x, v)
}

/// spans: [start sample, length (1 is the open string), modes] and, for each, `MAX` rows of [Hz, loss across, loss along, how far out of tune along] in `table`.
/// touches: [lands, pulls, lets go, seconds to slip, place from the bridge (of the open string), width, across, along, force, how much it damps, rub, seed]
/// weight: half the string's mass in kg. base: the bridge's own movement in metres, or null. stretch: how much the pitch rises with movement.
/// out: n rows of [force on the bridge across the top, along it, stretching]. Newtons.
/// # Safety
/// Every pointer covers what is said above.
#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn snd_string(
    n: usize,
    spans: *const f64,
    ns: usize,
    table: *const f64,
    touches: *const f64,
    nt: usize,
    weight: f64,
    stretch: f64,
    base: *const f32,
    out: *mut f32,
) -> i32 {
    if spans.is_null() || table.is_null() || out.is_null() || ns == 0 || n == 0 || weight <= 0. || (nt > 0 && touches.is_null()) {
        return -1;
    }
    let (spans, table, out) = unsafe { (slice::from_raw_parts(spans, 3 * ns), slice::from_raw_parts(table, 4 * MAX * ns), slice::from_raw_parts_mut(out, 3 * n)) };
    let touches = if nt > 0 { unsafe { slice::from_raw_parts(touches, 12 * nt) } } else { &[] };
    let base = if base.is_null() { None } else { Some(unsafe { slice::from_raw_parts(base, n) }) };
    let dt = 1. / 48000f64;
    let mut side: [Side; 2] = std::array::from_fn(|_| Side { q: [0.; MAX], p: [0.; MAX], c: [0.; MAX], s: [0.; MAX] });
    let (mut span, mut count, mut long) = (usize::MAX, 0usize, 1f64);
    let mut w: Vec<f64> = vec![];
    let (mut ec, mut es) = ([[0f64; MAX]; 2], [[0f64; MAX]; 2]);
    let mut shape = [0f32; MAX];
    let mut kick = [0f32; MAX]; // dt / (w m)
    let mut pull = [0f32; MAX]; // force on the bridge of each mode
    let mut omega = [0f32; MAX];
    let mut touch = 0usize;
    let (mut held, mut known) = (usize::MAX, usize::MAX);
    let (mut stiff, mut drag, mut give, mut gy, mut gv) = (0f64, 0f64, 0f64, 0f64, 0f64);
    let mut seed = 1u32;
    let mut rub = 0f64;
    let mut yf_last = 0f64;
    let mut rest = [0f64; 2];
    for m in 0..n.div_ceil(STEP) {
        let at = m * STEP;
        // A new length, or new losses.
        let next = if span == usize::MAX { 0 } else { span + 1 };
        if next < ns && spans[3 * next] <= at as f64 {
            let mut to = next;
            while to + 1 < ns && spans[3 * (to + 1)] <= at as f64 {
                to += 1
            }
            let l1 = spans[3 * to + 1];
            let k1 = spans[3 * to + 2] as usize;
            if k1 == 0 || k1 > MAX || !(0.1..=1.01).contains(&l1) {
                return -2;
            }
            let t = &table[4 * MAX * to..4 * MAX * (to + 1)];
            let w1: Vec<f64> = (0..k1).map(|k| 2. * PI * t[4 * k]).collect();
            if span != usize::MAX && (l1 - long).abs() > 1e-6 {
                for s in side.iter_mut() {
                    let (q, p) = reshape(&s.q, &s.p, &w, &w1, long, l1);
                    s.q = q;
                    s.p = p;
                }
            } else {
                for s in side.iter_mut() {
                    for k in k1..MAX {
                        s.q[k] = 0.;
                        s.p[k] = 0.
                    }
                }
            }
            for d in 0..2 {
                for k in 0..k1 {
                    let f = t[4 * k];
                    if !(20. ..23000.).contains(&f) {
                        return -3;
                    }
                    let e = (-t[4 * k + 1 + d] * dt).exp();
                    // The two directions are never quite in tune: that is the slow beating.
                    let tune = if d == 0 { 1. } else { 1. + t[4 * k + 3] };
                    ec[d][k] = e * (w1[k] * tune * dt).cos();
                    es[d][k] = e * (w1[k] * tune * dt).sin();
                }
            }
            let tension = 2. * weight * (2. * t[0]).powi(2); // for a string of the open length, times its length
            for k in 0..k1 {
                kick[k] = (dt / (w1[k] * weight * l1)) as f32;
                pull[k] = (tension * l1 * PI * (k + 1) as f64) as f32;
                omega[k] = w1[k] as f32;
            }
            span = to;
            count = k1;
            long = l1;
            w = w1;
            held = usize::MAX;
        }
        // How far it is stretched now sets its pitch for the next moment.
        let mut far = 0f64;
        for s in &side {
            for k in 0..count {
                let a = (k + 1) as f64;
                far += a * a * (s.q[k] as f64 * s.q[k] as f64 + s.p[k] as f64 * s.p[k] as f64) * 0.5
            }
        }
        let up = (stretch * far / (long * long)).min(0.03);
        for d in 0..2 {
            for k in 0..count {
                let a = w[k] * dt * up;
                side[d].c[k] = (ec[d][k] * (1. - 0.5 * a * a) - es[d][k] * a) as f32;
                side[d].s[k] = (es[d][k] * (1. - 0.5 * a * a) + ec[d][k] * a) as f32;
            }
        }
        for i in at..n.min(at + STEP) {
            let t = i as f64 * dt;
            while touch < nt && t > touches[12 * touch + 2] + touches[12 * touch + 3] {
                touch += 1;
            }
            let on = touch < nt && t >= touches[12 * touch];
            if on && held != touch {
                let e = &touches[12 * touch..12 * touch + 12];
                let place = (e[4] / long).min(0.96);
                let (mut c, mut y, mut v) = (0f64, 0f64, 0f64);
                for k in 0..count {
                    let a = (k + 1) as f64 * PI;
                    let b = a * e[5] / long;
                    // On 375 real notes the overtones that should be missing were 19 dB down and scattered, not gone: nothing touches a string at a point.
                    let c0 = (a * place).sin();
                    let f = c0.signum() * (c0 * c0 + 0.05).sqrt() * if b > 1e-6 { b.sin() / b } else { 1. } * (-(b * 0.35).powi(2)).exp();
                    shape[k] = f as f32;
                    c += f * f / (w[k] * w[k] * weight * long);
                    y += f * f * kick[k] as f64 * es[0][k];
                    v += f * f * kick[k] as f64 * w[k]; // felt before the string moves on: taken after, a finger would feed what is over 12 kHz
                }
                give = c;
                gy = y;
                gv = v;
                stiff = 2.5 / c;
                drag = e[9] * 8. * w[0] / (2. * PI) * weight * long;
                if known != touch {
                    for (d, r) in rest.iter_mut().enumerate() {
                        *r = (0..count).map(|k| (shape[k] * side[d].q[k]) as f64).sum::<f64>()
                    }
                    yf_last = 0.;
                    seed = e[11] as u32 | 1;
                    rub = 0.;
                }
                held = touch;
                known = touch;
            }
            let mut force = [0f32; 2];
            if on {
                let e = &touches[12 * touch..12 * touch + 12];
                let x = ((t - e[1]) / (e[2] - e[1]).max(1e-4)).clamp(0., 1.);
                // Flesh settles on a string and gathers it; a pick strikes it and is at full speed at once, which is the tick before the note.
                let hard = ((0.0005 - e[3]) / 0.0003).clamp(0., 1.);
                let land = ((t - e[0]) / (0.0025 - 0.0023 * hard)).clamp(0., 1.);
                let left = 1. - ((t - e[2]) / e[3].max(1e-5)).clamp(0., 1.);
                let grip = left * left * (3. - 2. * left);
                let yf = e[8] * (give + 1. / stiff) * (x * x * (1.6 - 0.6 * x) * (1. - hard) + x * hard);
                let vf = (yf - yf_last) / dt;
                yf_last = yf;
                seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
                rub += 0.45 * ((seed >> 8) as f64 / 8388608. - 1. - rub);
                let noise = rub * e[10] * e[8] * (x * (1. - x) * 0.6 + if t > e[2] { grip * (1. - grip) * 5. } else { 0. });
                let (k, r) = (stiff * grip * land * if x > 0. || e[8] == 0. { 1. } else { 0.25 }, drag * grip * land);
                for d in 0..2 {
                    let s = &side[d];
                    let (mut y, mut v) = (0f32, 0f32);
                    for j in 0..count {
                        let q = s.q[j] * s.c[j] + s.p[j] * s.s[j];
                        y += shape[j] * q;
                        v += shape[j] * s.p[j] * omega[j];
                    }
                    rest[d] *= 0.9985;
                    let goal = rest[d] + yf * e[6 + d];
                    force[d] = ((k * (goal - y as f64) + r * (vf * e[6 + d] - v as f64)) / (1. + k * gy + r * gv) + noise * e[6 + d]) as f32;
                }
            }
            let mut got = [0f32; 2];
            let mut taut = 0f32;
            let moved = base.map_or(0., |b| b[i]);
            for d in 0..2 {
                let s = &mut side[d];
                let u = if d == 0 { moved } else { 0. };
                let f = force[d];
                let (mut sum, mut sq) = (0f32, 0f32);
                for j in 0..count {
                    let p0 = s.p[j] + kick[j] * (shape[j] * f + pull[j] * u);
                    let q0 = s.q[j];
                    let q = q0 * s.c[j] + p0 * s.s[j];
                    let p = p0 * s.c[j] - q0 * s.s[j];
                    s.p[j] = p;
                    s.q[j] = q;
                    let g = pull[j] * q;
                    sum += g;
                    sq += g * g;
                }
                got[d] = sum;
                taut += sq;
            }
            if !got[0].is_finite() || got[0].abs() > 1e6 {
                return -4;
            }
            out[3 * i] = got[0];
            out[3 * i + 1] = got[1];
            out[3 * i + 2] = taut;
        }
    }
    0
}
