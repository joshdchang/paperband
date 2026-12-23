//! One sound added into another, in place.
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
