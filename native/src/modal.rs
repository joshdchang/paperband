//! A vibrating string is a superposition of modes. The player supplies modal
//! frequencies (stiffness included), bridge forces, phase and loss coefficients.
//! The shared log-pitch trajectory bends the string without moving its release.
use super::RATE;
use std::{f64::consts::TAU, slice};

/// # Safety
/// Caller provides a modes x 4 matrix of f64 [Hz, initial force, decay/s, phase],
/// a positive array of frequency ratios and a unique output of n f32 samples.
/// Entries after the last used ratio need not be provided.
#[no_mangle]
pub unsafe extern "C" fn snd_modes(
    modes: *const f64,
    count: usize,
    curve: *const f64,
    len: usize,
    step: usize,
    dst: *mut f32,
    n: usize,
) -> i32 {
    if count == 0
        || count > 512
        || modes.is_null()
        || curve.is_null()
        || dst.is_null()
        || n == 0
        || n > 48_000 * 40
        || step == 0
        || step > 2048
        || len != n.div_ceil(step)
    {
        return -1;
    }
    let (table, pitch, y) = unsafe {
        (
            slice::from_raw_parts(modes, 4 * count),
            slice::from_raw_parts(curve, len),
            slice::from_raw_parts_mut(dst, n),
        )
    };
    if pitch.iter().any(|v| !v.is_finite() || *v <= 0. || *v > 5.)
        || table.iter().any(|v| !v.is_finite())
    {
        return -2;
    }
    for m in table.chunks_exact(4) {
        let (freq, force, damping, phase) = (m[0], m[1], m[2], m[3]);
        if !(8.0..23000.).contains(&freq) || !(0.0..=800.0).contains(&damping) || force.abs() > 200.
        {
            return -3;
        }
        let angle = TAU * freq / RATE as f64;
        let rad = (-damping / RATE as f64).exp();
        let (s, c) = phase.sin_cos();
        let (mut re, mut im) = (force * c, force * s);
        for (&k, b) in pitch.iter().zip(y.chunks_mut(step)) {
            if re * re + im * im < 1e-16 {
                break;
            }
            let (s, c) = (angle * k).sin_cos();
            let (a, h) = (rad * c, rad * s);
            let weight = (11.75 - freq * k / 2000.).clamp(0., 1.) as f32;
            for z in b {
                *z += weight * re as f32;
                (re, im) = (re * a - im * h, im * a + re * h);
            }
        }
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn ring_down_and_phase() {
        let m = [440.0, 1.0, 3.0, 0.0, 880.3, 0.31, 12., 0.2];
        let f = [1.0; 1500];
        let mut y = vec![0f32; 48000];
        assert_eq!(
            unsafe {
                snd_modes(
                    m.as_ptr(),
                    2,
                    f.as_ptr(),
                    f.len(),
                    32,
                    y.as_mut_ptr(),
                    y.len(),
                )
            },
            0
        );
        for (i, v) in y.iter().enumerate().step_by(29) {
            let t = i as f64 / 48000.;
            let reference = (-3. * t).exp() * (TAU * 440. * t).cos()
                + 0.31 * (-12. * t).exp() * (TAU * 880.3 * t + 0.2).cos();
            assert!((*v as f64 - reference).abs() < 2e-7);
        }
        assert_ne!(
            unsafe { snd_modes(m.as_ptr(), 2, f.as_ptr(), 1, 32, y.as_mut_ptr(), y.len()) },
            0
        );
    }
}
