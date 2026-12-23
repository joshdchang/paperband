//! One sound added into another, in place; and a slow control made as fine as the sound it moves.
use std::slice;

trait Sample: Copy {
    /// `to` with this much of the sample in it, rounded where numpy rounds: once in the sample's own width, once into the f32 it lands in.
    fn into(self, gain: f64, to: f32) -> f32;
}
impl Sample for f32 {
    #[inline(always)]
    fn into(self, gain: f64, to: f32) -> f32 {
        to + self * gain as f32
    }
}
impl Sample for f64 {
    #[inline(always)]
    fn into(self, gain: f64, to: f32) -> f32 {
        (to as f64 + self * gain) as f32
    }
}

fn lay<S: Sample>(dst: &mut [f32], src: &[S], one: bool, gain: [f64; 2]) {
    let frames = dst.as_chunks_mut::<2>().0;
    if one {
        for ([l, r], &s) in frames.iter_mut().zip(src) {
            (*l, *r) = (s.into(gain[0], *l), s.into(gain[1], *r));
        }
    } else {
        for ([l, r], &[a, b]) in frames.iter_mut().zip(src.as_chunks::<2>().0) {
            (*l, *r) = (a.into(gain[0], *l), b.into(gain[1], *r));
        }
    }
}

/// # Safety
/// dst holds 2 * frames f32; src holds frames * channels samples, f64 if `wide` and f32 if not. They must not overlap.
#[no_mangle]
pub unsafe extern "C" fn snd_lay(dst: *mut f32, src: *const u8, frames: usize, channels: usize, wide: i32, left: f64, right: f64) -> i32 {
    if dst.is_null() || src.is_null() || !(1..=2).contains(&channels) || frames > isize::MAX as usize / 16 {
        return -1;
    }
    let (n, one) = (frames * channels, channels == 1);
    unsafe {
        let out = slice::from_raw_parts_mut(dst, 2 * frames);
        if wide != 0 {
            lay(out, slice::from_raw_parts(src.cast::<f64>(), n), one, [left, right]);
        } else {
            lay(out, slice::from_raw_parts(src.cast::<f32>(), n), one, [left, right]);
        }
    }
    0
}

/// Straight lines between points `step` samples apart; the last one is held. Only the `count` stretches from point `first` on are written.
/// # Safety
/// x holds n f64; dst holds count * step f32.
#[no_mangle]
pub unsafe extern "C" fn snd_stretch(x: *const f64, n: usize, first: usize, count: usize, step: usize, dst: *mut f32) -> i32 {
    if x.is_null() || dst.is_null() || step == 0 || n > isize::MAX as usize / 16 / step || first > n || count > n - first {
        return -1;
    }
    let (x, out) = unsafe { (slice::from_raw_parts(x, n), slice::from_raw_parts_mut(dst, count * step)) };
    for (j, part) in (first..).zip(out.chunks_exact_mut(step)) {
        let here = x[j];
        let slope = x.get(j + 1).map_or(0., |next| next - here);
        for (i, y) in part.iter_mut().enumerate() {
            let at = (j * step + i) as f64 / step as f64;
            *y = (slope * (at - j as f64) + here) as f32;
        }
    }
    0
}
