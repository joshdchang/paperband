//! Small offline stereo DSP kernel. FFI buffers use native-endian f32 at 48 kHz.
#![deny(unsafe_op_in_unsafe_fn)]
mod filter;
mod lay;
mod modal;
mod string;
mod wire;
use std::{f32::consts::TAU, slice};
const RATE: f32 = 48000.0;
pub const API: i32 = 4;
#[no_mangle]
pub extern "C" fn paperband_api() -> i32 {
    API
}
#[inline(always)]
fn cubic(a: f32, b: f32, c: f32, d: f32, x: f32) -> f32 {
    b + 0.5 * x * ((c - a) + x * ((2. * a - 5. * b + 4. * c - d) + x * (3. * (b - c) + d - a)))
}
/// Add a mono voice at pitches given by a control-rate playback ratio curve.
/// The caller bandlimits sources before high transpositions. A double-precision
/// playhead is important over long held notes with fractional detuning.
/// # Safety
/// The two immutable inputs have lengths n and 2*k. Output is unique, allocated
/// for frames mono samples. Controls are interleaved rate and gain pairs.
#[no_mangle]
pub unsafe extern "C" fn snd_play(
    src: *const f32,
    n: usize,
    ctrl: *const f32,
    k: usize,
    step: usize,
    out: *mut f32,
    frames: usize,
    start: f64,
) -> i32 {
    if src.is_null()
        || ctrl.is_null()
        || out.is_null()
        || n < 4
        || k < 2
        || step == 0
        || frames > (k - 1).saturating_mul(step)
        || start < 0.
        || !start.is_finite()
    {
        return -1;
    }
    let (s, ctl, y) = unsafe {
        (
            slice::from_raw_parts(src, n),
            slice::from_raw_parts(ctrl, 2 * k),
            slice::from_raw_parts_mut(out, frames),
        )
    };
    if ctl
        .as_chunks::<2>()
        .0
        .iter()
        .any(|p| !p[0].is_finite() || p[0] <= 0. || p[0] > 16. || !p[1].is_finite())
    {
        return -2;
    }
    let mut pos = start;
    for (i, chunk) in y.chunks_mut(step).enumerate() {
        let mut rate = ctl[2 * i] as f64;
        let dr = (ctl[2 * i + 2] as f64 - rate) / step as f64;
        let gain = ctl[2 * i + 1];
        let dg = (ctl[2 * i + 3] - gain) / step as f32;
        for (j, o) in chunk.iter_mut().enumerate() {
            if pos >= n as f64 {
                return 0;
            }
            let p = pos as usize;
            let v = cubic(
                s[p.saturating_sub(1)],
                s[p],
                s[(p + 1).min(n - 1)],
                s[(p + 2).min(n - 1)],
                (pos - p as f64) as f32,
            );
            *o += v * (gain + j as f32 * dg);
            pos += rate;
            rate += dr;
        }
    }
    0
}

#[inline(always)]
fn scatter(x: [f32; 8]) -> [f32; 8] {
    // Orthogonal scattering conserves energy. Loss only occurs in the air filters.
    let mut z = x;
    for jump in [1, 2, 4] {
        for i in 0..8 {
            if i & jump == 0 {
                let (a, b) = (z[i], z[i + jump]);
                z[i] = a + b;
                z[i + jump] = a - b;
            }
        }
    }
    z.map(|v| v * 0.35355338)
}
fn room(x: &[f32], out: &mut [f32], rt: f32, size: f32, hz: f32) {
    const R: usize = 8192;
    let base = [1187., 1399., 1663., 1867., 2179., 2423., 2801., 3137.];
    let periods = base.map(|n: f32| ((n * size) as usize) | 1);
    let dec = periods.map(|n| 10.0f32.powf(-3. * n as f32 / (RATE * rt)));
    let mut lines = vec![0.0; 8 * R];
    let mut lp = [0.0f32; 8];
    let k = 1. - (-TAU * hz / RATE).exp();
    let mut osc = [0.0f64; 8];
    let mut speed = [0.0f64; 8];
    for i in 0..8 {
        osc[i] = ((i + 1) * 23) as f64;
        speed[i] = (0.27 + i as f64 * 0.061) * std::f64::consts::TAU / RATE as f64;
    }
    let mut pos = [0.0f32; 8];
    let mut delta = [0.0f32; 8];
    // Calculate modulation only at control rate. Line taps never reach the write head.
    for (t, (a, b)) in x
        .as_chunks::<2>()
        .0
        .iter()
        .zip(out.as_chunks_mut::<2>().0.iter_mut())
        .enumerate()
    {
        if t & 127 == 0 {
            for j in 0..8 {
                if t == 0 {
                    pos[j] = 3.6 + 3.3 * osc[j].sin() as f32;
                }
                osc[j] += speed[j] * 128.;
                delta[j] = (3.6 + 3.3 * osc[j].sin() as f32 - pos[j]) / 128.;
            }
        }
        let here = t & (R - 1);
        let mut wet = [0.0; 8];
        for j in 0..8 {
            let d = pos[j] as usize;
            let offset = (here + R - periods[j] - d) & (R - 1);
            let y = lines[j * R + offset];
            let z = y + (pos[j] - d as f32) * (lines[j * R + ((offset + R - 1) & (R - 1))] - y);
            pos[j] += delta[j];
            lp[j] += k * (z - lp[j]);
            wet[j] = lp[j] * dec[j];
        }
        let v = scatter(wet);
        let l = a[0] * 0.5;
        let r = a[1] * 0.5;
        let drive = [l, r, -r, l, r, -l, l, r];
        for j in 0..8 {
            lines[j * R + here] = v[j] + drive[j];
        }
        b[0] = (wet[0] + wet[1] - wet[3] + wet[4] - wet[5] + wet[7]) * 0.47;
        b[1] = (wet[0] - wet[1] + wet[2] + wet[3] + wet[6] + wet[7]) * 0.47;
    }
}
/// # Safety
/// src and dst must be disjoint buffers of 2*frames samples, interleaved stereo.
#[no_mangle]
pub unsafe extern "C" fn snd_space(
    src: *const f32,
    dst: *mut f32,
    frames: usize,
    rt: f32,
    size: f32,
    hz: f32,
) -> i32 {
    if src.is_null()
        || dst.is_null()
        || !(0.15..=12.).contains(&rt)
        || !(0.25..=2.4).contains(&size)
        || !(500.0..=20000.).contains(&hz)
    {
        return -1;
    }
    let (x, out) = unsafe {
        (
            slice::from_raw_parts(src, frames * 2),
            slice::from_raw_parts_mut(dst, frames * 2),
        )
    };
    room(x, out, rt, size, hz);
    0
}
/// Linked feed-forward peak limiter with a sliding-window maximum and a linear
/// gain smoother. The window includes the current sample for the entire smooth
/// interval, so a transient is bounded without rearranging the stereo image.
/// # Safety
/// dst is writable and unique for 2*frames interleaved floats.
#[no_mangle]
pub unsafe extern "C" fn snd_limit(
    dst: *mut f32,
    frames: usize,
    ceiling: f32,
    look: usize,
    release: f32,
) -> i32 {
    if dst.is_null()
        || frames == 0
        || !(1..=4800).contains(&look)
        || !(0.01..=1.).contains(&ceiling)
        || !(0.01..=2.).contains(&release)
    {
        return -1;
    }
    let buf = unsafe { slice::from_raw_parts_mut(dst, frames * 2) };
    let mut q = std::collections::VecDeque::<(usize, f32)>::with_capacity(2 * look + 2);
    let mut trail = vec![1.0f32; look];
    let mut sum = look as f64;
    let mut gain = 1.0f32;
    let rate = 1. - (-1. / (release * RATE)).exp();
    for t in 0..frames + look {
        let peak = if t < frames {
            buf[2 * t].abs().max(buf[2 * t + 1].abs())
        } else {
            0.
        };
        while q.back().is_some_and(|p| p.1 <= peak) {
            q.pop_back();
        }
        q.push_back((t, peak));
        while q.front().is_some_and(|p| p.0 + 2 * look < t) {
            q.pop_front();
        }
        let m = q[0].1;
        let next = if m > ceiling { ceiling / m } else { 1. };
        gain = (gain + rate * (1. - gain)).min(next);
        sum += gain as f64 - trail[t % look] as f64;
        trail[t % look] = gain;
        if t >= look {
            let v = (sum / look as f64).min(1.) as f32;
            buf[2 * (t - look)] *= v;
            buf[2 * (t - look) + 1] *= v;
        }
    }
    0
}
/// Widen an interleaved stereo buffer, preserving the mid channel. Avoid
/// allocating four full-song scratch buffers for each bus.
/// # Safety
/// The input and output must be disjoint and valid for 2 * frames samples.
#[no_mangle]
pub unsafe extern "C" fn snd_width(
    src: *const f32,
    dst: *mut f32,
    frames: usize,
    width: f32,
) -> i32 {
    if src.is_null()
        || dst.is_null()
        || !width.is_finite()
        || frames > (isize::MAX as usize) / (2 * size_of::<f32>())
    {
        return -1;
    }
    let (input, output) = unsafe {
        (
            slice::from_raw_parts(src, 2 * frames),
            slice::from_raw_parts_mut(dst, 2 * frames),
        )
    };
    let gain = 0.5 * width;
    for (&[a, b], frame) in input
        .as_chunks::<2>()
        .0
        .iter()
        .zip(output.as_chunks_mut::<2>().0)
    {
        let mid = (a + b) * 0.5;
        let side = (a - b) * gain;
        *frame = [mid + side, mid - side];
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn width_keeps_mid_and_rejects_invalid_gains() {
        let a = [0.5, 0.25, 0.25, -0.25];
        let mut b = [0.; 4];
        assert_eq!(unsafe { snd_width(a.as_ptr(), b.as_mut_ptr(), 2, 1.5) }, 0);
        assert_eq!(b, [0.5625, 0.1875, 0.375, -0.375]);
        assert_eq!(
            unsafe { snd_width(a.as_ptr(), b.as_mut_ptr(), 2, f32::NAN) },
            -1
        );
        assert_eq!(b, [0.5625, 0.1875, 0.375, -0.375]);
    }
    #[test]
    fn pitch_integrates_without_position_error() {
        let a: Vec<f32> = (0..100).map(|n| n as f32).collect();
        let c = [0.5, 0.5, 0.5, 0.5];
        let mut out = [0.0; 100];
        assert_eq!(
            unsafe {
                snd_play(
                    a.as_ptr(),
                    100,
                    c.as_ptr(),
                    2,
                    100,
                    out.as_mut_ptr(),
                    100,
                    2.,
                )
            },
            0
        );
        for (i, v) in out.iter().enumerate() {
            assert!((v - (1. + i as f32 * 0.25)).abs() < 1e-5);
        }
    }
    #[test]
    fn bad_controls_do_not_write() {
        let c = [1., 1., f32::NAN, 1.];
        let mut o = [0.; 4];
        assert_eq!(
            unsafe { snd_play(c.as_ptr(), 4, c.as_ptr(), 2, 4, o.as_mut_ptr(), 4, 0.) },
            -2
        );
        assert_eq!(o, [0.; 4])
    }
    #[test]
    fn scattering_is_orthogonal() {
        let a = [0.1, -0.4, 0.25, 0.37, -0.6, 0.3, -0.56, 0.37];
        for (p, q) in a.iter().zip(scatter(scatter(a))) {
            assert!((p - q).abs() < 1e-6)
        }
    }
    #[test]
    fn room_has_decay_and_no_direct_path() {
        let mut src = vec![0.; 288000];
        src[0] = 1.;
        let mut out = vec![0.; src.len()];
        room(&src, &mut out, 0.75, 0.8, 4500.);
        let energy = |x: &[f32]| x.iter().map(|z| z * z).sum::<f32>();
        assert_eq!(energy(&out[..1024]), 0.);
        assert!(energy(&out[..50000]) > 0.02);
        assert!(energy(&out[200000..]) < 1e-11);
    }
    #[test]
    fn peak_control_is_linked_even_at_edges() {
        for len in [1, 10, 1001, 12345] {
            let mut a = Vec::new();
            for i in 0..len {
                let v = if i == 0 || i == len - 1 || i == 777 {
                    2.7
                } else {
                    0.14
                };
                a.extend([v, -0.2 * v]);
            }
            assert_eq!(
                unsafe { snd_limit(a.as_mut_ptr(), len, 0.82, 128, 0.031) },
                0
            );
            for pair in a.as_chunks::<2>().0 {
                assert!(pair[0] <= 0.820001);
                assert!((pair[0] * 0.2 + pair[1]).abs() < 1e-6)
            }
        }
    }
}
