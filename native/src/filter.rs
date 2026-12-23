//! Filters as a row of second-order sections, over a whole sound at once and all its channels side by side. The same sums in the same order as scipy's sosfilt and sosfiltfilt, so the same samples.
use std::{ops, slice};

pub trait Num: Copy + Default + ops::Add<Output = Self> + ops::Sub<Output = Self> + ops::Mul<Output = Self> {
    fn from(x: f64) -> Self;
    fn wide(self) -> f64;
}
impl Num for f32 {
    fn from(x: f64) -> f32 {
        x as f32
    }
    fn wide(self) -> f64 {
        self as f64
    }
}
impl Num for f64 {
    fn from(x: f64) -> f64 {
        x
    }
    fn wide(self) -> f64 {
        self
    }
}

/// One section after another, and what each of them remembers of every channel.
struct Row<T, const C: usize> {
    sos: Vec<[T; 5]>,
    z: Vec<[[T; C]; 2]>,
}

impl<T: Num, const C: usize> Row<T, C> {
    fn new(sos: &[f64]) -> Self {
        let sos: Vec<_> = sos.chunks_exact(6).map(|s| [s[0], s[1], s[2], s[4], s[5]].map(T::from)).collect();
        let z = vec![[[T::default(); C]; 2]; sos.len()];
        Row { sos, z }
    }
    /// As if this value had been going in for ever.
    fn settle(&mut self, zi: &[f64], x: [T; C]) {
        for (z, w) in self.z.iter_mut().zip(zi.chunks_exact(2)) {
            for c in 0..C {
                z[0][c] = T::from(w[0]) * x[c];
                z[1][c] = T::from(w[1]) * x[c];
            }
        }
    }
    #[inline(always)]
    fn step(&mut self, mut x: [T; C]) -> [T; C] {
        for (&[b0, b1, b2, a1, a2], z) in self.sos.iter().zip(&mut self.z) {
            let mut y = [T::default(); C];
            for c in 0..C {
                y[c] = b0 * x[c] + z[0][c];
                z[0][c] = b1 * x[c] - a1 * y[c] + z[1][c];
                z[1][c] = b2 * x[c] - a2 * y[c];
            }
            x = y;
        }
        x
    }
}

/// A sound as it lies in memory: from sample to sample and from channel to channel it is so many numbers further.
struct Sound<X> {
    x: *const X,
    hop: isize,
    apart: isize,
    frames: usize,
}

impl<X: Num> Sound<X> {
    #[inline(always)]
    fn at<const C: usize>(&self, i: usize) -> [X; C] {
        debug_assert!(i < self.frames);
        std::array::from_fn(|c| unsafe { *self.x.offset(i as isize * self.hop + c as isize * self.apart) })
    }
    /// Past an end: turned upside down round its last sample.
    #[inline(always)]
    fn turned<const C: usize>(&self, end: usize, i: usize) -> [X; C] {
        let (end, x) = (self.at::<C>(end), self.at::<C>(i));
        std::array::from_fn(|c| X::from(2.) * end[c] - x[c])
    }
}

/// Where it goes: one whole channel after the other, as scipy leaves it, so that whatever is added up afterwards is added up in the same order.
fn out<const C: usize>(y: &mut [f32]) -> [&mut [f32]; C] {
    let mut parts = y.chunks_exact_mut(y.len() / C);
    std::array::from_fn(|_| parts.next().unwrap())
}

fn forward<T: Num, X: Num, const C: usize>(sos: &[f64], x: &Sound<X>, y: &mut [f32]) {
    let (mut row, y) = (Row::<T, C>::new(sos), out::<C>(y));
    for i in 0..x.frames {
        let got = row.step(x.at::<C>(i).map(|v| T::from(v.wide())));
        for c in 0..C {
            y[c][i] = got[c].wide() as f32;
        }
    }
}

/// Forwards, then backwards over that, so nothing is late. Each end is made longer by `edge` samples turned upside down, so that it starts and stops quietly.
fn both<X: Num, const C: usize>(sos: &[f64], zi: &[f64], edge: usize, x: &Sound<X>, y: &mut [f32]) {
    let (n, y) = (x.frames, out::<C>(y));
    let long = n + 2 * edge;
    let mut mid = Vec::<[f64; C]>::with_capacity(long);
    let mut row = Row::<f64, C>::new(sos);
    row.settle(zi, x.turned::<C>(0, edge).map(X::wide));
    mid.extend((0..edge).map(|i| row.step(x.turned(0, edge - i).map(X::wide))));
    mid.extend((0..n).map(|i| row.step(x.at(i).map(X::wide))));
    mid.extend((0..edge).map(|i| row.step(x.turned(n - 1, n - 2 - i).map(X::wide))));
    let mut row = Row::<f64, C>::new(sos);
    row.settle(zi, mid[long - 1]);
    for i in (edge..long).rev() {
        let got = row.step(mid[i]);
        if i < n + edge {
            for c in 0..C {
                y[c][i - edge] = got[c] as f32;
            }
        }
    }
}

/// How it is to be done: which way, and in how many bits.
struct How {
    twice: bool,
    exact: bool,
    edge: usize,
}

fn filter<X: Num>(how: How, sos: &[f64], zi: &[f64], x: Sound<X>, y: &mut [f32], channels: usize) {
    match (how.twice, how.exact, channels) {
        (true, _, 1) => both::<X, 1>(sos, zi, how.edge, &x, y),
        (true, _, _) => both::<X, 2>(sos, zi, how.edge, &x, y),
        (_, true, 1) => forward::<f64, X, 1>(sos, &x, y),
        (_, true, _) => forward::<f64, X, 2>(sos, &x, y),
        (_, _, 1) => forward::<f32, X, 1>(sos, &x, y),
        _ => forward::<f32, X, 2>(sos, &x, y),
    }
}

/// x (f64 if wide, else f32) through the sections into y, one channel after the other. twice: backwards too, with zi and edge as scipy has them. exact: worked out in 64 bits, as it always is with twice.
/// # Safety
/// sos holds 6 * sections f64, zi 2 * sections; sample i of channel c is at x + i * hop + c * apart, counted in numbers, for all frames and channels; y holds frames * channels f32, and they do not overlap.
#[no_mangle]
pub unsafe extern "C" fn snd_filter(
    sos: *const f64,
    zi: *const f64,
    sections: usize,
    edge: usize,
    x: *const u8,
    hop: isize,
    apart: isize,
    y: *mut f32,
    frames: usize,
    channels: usize,
    wide: i32,
    exact: i32,
    twice: i32,
) -> i32 {
    if frames == 0 {
        return 0;
    }
    if sos.is_null() || zi.is_null() || x.is_null() || y.is_null() || sections == 0 || sections > 64 || !(1..=2).contains(&channels) || frames > isize::MAX as usize / 64 {
        return -1;
    }
    if twice != 0 && frames <= edge {
        return -2;
    }
    let how = How { twice: twice != 0, exact: exact != 0, edge };
    let (sos, zi) = unsafe { (slice::from_raw_parts(sos, sections * 6), slice::from_raw_parts(zi, sections * 2)) };
    let y = unsafe { slice::from_raw_parts_mut(y, frames * channels) };
    if wide != 0 {
        filter(how, sos, zi, Sound { x: x as *const f64, hop, apart, frames }, y, channels);
    } else {
        filter(how, sos, zi, Sound { x: x as *const f32, hop, apart, frames }, y, channels);
    }
    0
}
