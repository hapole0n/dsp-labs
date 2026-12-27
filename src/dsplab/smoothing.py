"""Smoothing filters of lab 5."""

from __future__ import annotations

import numpy as np

from .convolution import convolve_fft

Array = np.ndarray


def rectangular(n: int) -> Array:
    return np.full(n, 1 / n)


def triangular(n: int) -> Array:
    """The same shape as triang(n) in MATLAB, sum 1."""
    k = np.arange(1, n + 1)
    h = np.minimum(k, k[::-1]).astype(float)
    if n % 2 == 0:
        h -= 0.5
    return h / h.sum()


def gaussian(n: int, alpha: float = 2.5) -> Array:
    """The same shape as gausswin(n) in MATLAB, sum 1."""
    k = np.arange(n) - (n - 1) / 2
    h = np.exp(-0.5 * (alpha * k / ((n - 1) / 2)) ** 2)
    return h / h.sum()


def savitzky_golay(n: int, degree: int) -> Array:
    """Weights that give the middle value of the best polynomial through n neighbours."""
    if n % 2 == 0 or degree >= n:
        raise ValueError("n has to be odd and larger than the degree")
    k = np.arange(n) - n // 2
    powers = np.vander(k / max(1, n // 2), degree + 1, increasing=True)
    return np.linalg.pinv(powers)[0]


def filter_causal(h: Array, x: Array) -> Array:
    """y[n] from x[n], x[n-1], ... : what filter(h, 1, x) does."""
    return convolve_fft(x, h)[: len(x)]


def filter_centred(h: Array, x: Array) -> Array:
    """The kernel sits around the sample, so nothing is shifted. The ends are continued by reflection."""
    half = len(h) // 2
    if len(h) % 2 == 0:
        raise ValueError("a centred kernel needs an odd length")
    return convolve_fft(np.pad(x, half, mode="reflect"), h)[2 * half : -2 * half]


def exponential(x: Array, a: float, start: float = 0.0) -> Array:
    """y[n] = a x[n] + (1 - a) y[n-1]."""
    if not 0 < a <= 1:
        raise ValueError("a has to be between 0 and 1")
    out, y = np.empty(len(x)), start
    for i, value in enumerate(np.asarray(x, float)):
        y = a * value + (1 - a) * y
        out[i] = y
    return out


def there_and_back(run, x: Array) -> Array:
    """Filter forward, then the reversed result once more: no delay, the attenuation counts twice (idea of filtfilt)."""
    return run(run(np.asarray(x, float))[::-1])[::-1]


def median(x: Array, n: int) -> Array:
    """Middle value of n neighbours (n odd). It is not linear, so it has no impulse response."""
    if n % 2 == 0:
        raise ValueError("n has to be odd")
    padded = np.pad(np.asarray(x, float), n // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(padded, n), axis=1)


def noise_gain(h: Array) -> float:
    """Deviation of white noise after the filter divided by the deviation before."""
    return float(np.sqrt(np.sum(np.asarray(h) ** 2)))


def exponential_noise_gain(a: float) -> float:
    return float(np.sqrt(a / (2 - a)))
