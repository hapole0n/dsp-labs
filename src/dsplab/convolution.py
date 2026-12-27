"""Convolution and autocorrelation."""

from __future__ import annotations

import numpy as np

from .fourier import fft_radix2, ifft

Array = np.ndarray


def convolve_direct(x: Array, h: Array) -> Array:
    """Every sample of x starts a scaled copy of h, the copies are added."""
    x, h = np.asarray(x, float), np.asarray(h, float)
    out = np.zeros(len(x) + len(h) - 1)
    for i, value in enumerate(x):
        out[i : i + len(h)] += value * h
    return out


def convolve_fft(x: Array, h: Array) -> Array:
    """The same through the spectrum. Zeros at the end keep the result from wrapping around."""
    x, h = np.asarray(x, float), np.asarray(h, float)
    n = len(x) + len(h) - 1
    size = 1 << (n - 1).bit_length()
    a, b = np.pad(x, (0, size - len(x))), np.pad(h, (0, size - len(h)))
    return ifft(fft_radix2(a) * fft_radix2(b)).real[:n]


def autocorrelation(x: Array, unbiased: bool = False, remove_mean: bool = False) -> tuple[Array, Array]:
    """Shifts and values, like xcorr(x, x) in MATLAB.

    unbiased divides every value by the number of samples that overlap at that shift.
    """
    x = np.asarray(x, float)
    if remove_mean:
        x = x - x.mean()
    n = len(x)
    lags = np.arange(-n + 1, n)
    r = convolve_fft(x, x[::-1])
    return lags, r / (n - np.abs(lags)) if unbiased else r
