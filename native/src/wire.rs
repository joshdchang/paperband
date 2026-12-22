//! One continuous delay line per string. The bridge sees the traveling wave
//! after dispersion, loss and the return from the nut. No sample bank.
use std::slice;
const CAP: usize = 2048;
const MASK: usize = CAP - 1;
#[inline(always)]
fn read(x: &[f32], i: usize, d: f32) -> f32 {
    let k = d.floor() as usize;
    let j = (i + CAP - k) & MASK;
    let f = d - k as f32;
    let (a, b, c, e) = (
        x[(j + 1) & MASK],
        x[j],
        x[(j + MASK) & MASK],
        x[(j + MASK - 1) & MASK],
    );
    // Cubic Lagrange fractional delay. Magnitude <= 1 on the unit circle.
    b + f
        * ((-2. * a - 3. * b + 6. * c - e) / 6.
            + f * ((a - 2. * b + c) / 2. + f * ((-a + 3. * b - 3. * c + e) / 6.)))
}
/// # Safety
/// drive and out point at distinct buffers of n samples. Control rows contain
/// a period in samples, loop loss, a symmetric FIR coefficient, and pickup position.
#[no_mangle]
pub unsafe extern "C" fn snd_wire(
    drive: *const f32,
    out: *mut f32,
    n: usize,
    params: *const f32,
    rows: usize,
    step: usize,
    dispersion: f32,
    magnetic: i32,
) -> i32 {
    if drive.is_null()
        || out.is_null()
        || params.is_null()
        || n == 0
        || n > 48_000 * 600
        || step == 0
        || step > 1024
        || rows != n.div_ceil(step) + 1
        || dispersion.abs() >= 0.91
        || !dispersion.is_finite()
    {
        return -1;
    }
    let (drive, out, ctl) = unsafe {
        (
            slice::from_raw_parts(drive, n),
            slice::from_raw_parts_mut(out, n),
            slice::from_raw_parts(params, 4 * rows),
        )
    };
    for b in ctl.chunks_exact(4) {
        if !(13.0..=2020.).contains(&b[0])
            || !(0.0..=0.99997).contains(&b[1])
            || !(0.0..=0.249).contains(&b[2])
            || !(0.0..=0.49).contains(&b[3])
        {
            return -2;
        }
    }
    let mut line = [0f32; CAP];
    let (mut prev, mut old) = (0., 0.);
    let mut z = [0f32; 3];
    let a = dispersion;
    let inv = 1. / (step as f32);
    for m in 0..rows - 1 {
        let c = &ctl[4 * m..4 * m + 8];
        let mut d = [c[0], c[1], c[2], c[3]];
        let dc = [
            (c[4] - c[0]) * inv,
            (c[5] - c[1]) * inv,
            (c[6] - c[2]) * inv,
            (c[7] - c[3]) * inv,
        ];
        for j in m * step..n.min((m + 1) * step) {
            let i = j & MASK;
            let th = std::f32::consts::PI / d[0];
            // Phase delay of the three string-stiffness allpasses at the fundamental.
            let h = (1. - a) / (1. + a);
            let phase = 3. * h * (1. + (1. - h * h) * th * th / 3.);
            let mut v = read(&line, i, d[0] - 1. - phase);
            for s in &mut z {
                let p = a * v + *s;
                *s = v - a * p;
                v = p;
            }
            let w = (prev + d[2] * (old + v - 2. * prev)) * d[1];
            old = prev;
            prev = v;
            line[i] = drive[j] + w;
            if magnetic == 1 {
                // Difference of the displacements on the two sides of the pickup.
                let p = 0.5 * d[3] * d[0];
                out[j] = read(&line, i, p) - read(&line, i, d[0] - p);
            } else {
                out[j] = line[i]
            }
            for k in 0..4 {
                d[k] += dc[k]
            }
            if j & 4095 == 0 && (line[i].abs() > 400. || !line[i].is_finite()) {
                return -3;
            }
        }
    }
    0
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn decays_and_retains_tuning() {
        let n = 48000;
        let mut x = vec![0f32; n];
        let mut y = x.clone();
        x[0] = 1.;
        let pitch = 48000. / 196.;
        let d = [pitch, 0.992, 0.11, 0.15].repeat(n / 48 + 1);
        let r = unsafe {
            snd_wire(
                x.as_ptr(),
                y.as_mut_ptr(),
                n,
                d.as_ptr(),
                n / 48 + 1,
                48,
                -0.38,
                0,
            )
        };
        assert_eq!(r, 0);
        let e = |s: &[f32]| s.iter().map(|f| f * f).sum::<f32>();
        assert!(e(&y[0..24000]) > 4. * e(&y[24000..]));
        let p = (200..300).max_by(|a, b| y[*a].total_cmp(&y[*b])).unwrap();
        assert!(p.abs_diff(245) < 3)
    }
}
