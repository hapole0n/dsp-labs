"""Discrete Fourier transform: from the definition, radix 2, and any length with Bluestein's method."""

from __future__ import annotations

import numpy as np

Array = np.ndarray


def dft(x: Array) -> Array:
    """The sum from the definition, N * N multiplications."""
    x = np.asarray(x, complex)
    n = np.arange(len(x))
    return np.exp(-2j * np.pi * (np.outer(n, n) % len(x)) / len(x)) @ x


def bit_reversed(n: int) -> Array:
    """Order in which a radix 2 transform of length n reads its input."""
    order = np.zeros(1, int)
    while len(order) < n:
        order = np.concatenate([2 * order, 2 * order + 1])
    return order


def fft_radix2(x: Array) -> Array:
    """Iterative Cooley-Tukey transform, the length has to be a power of two."""
    x = np.asarray(x, complex)
    n = len(x)
    if n == 0 or n & (n - 1):
        raise ValueError(f"length {n} is not a power of two")
    out = x[bit_reversed(n)]
    half = 1
    while half < n:
        twiddle = np.exp(-1j * np.pi * np.arange(half) / half)
        blocks = out.reshape(-1, 2 * half)
        low, high = blocks[:, :half].copy(), blocks[:, half:] * twiddle
        blocks[:, :half], blocks[:, half:] = low + high, low - high
        half *= 2
    return out


def fft(x: Array) -> Array:
    """Any length: radix 2 when possible, otherwise Bluestein (a convolution with a chirp of a longer, even length)."""
    x = np.asarray(x, complex)
    n = len(x)
    if n and not n & (n - 1):
        return fft_radix2(x)
    k = np.arange(n)
    chirp = np.exp(-1j * np.pi * (k * k % (2 * n)) / n)
    size = 1 << (2 * n - 1).bit_length()
    a, b = np.zeros(size, complex), np.zeros(size, complex)
    a[:n] = x * chirp
    b[:n] = chirp.conj()
    b[size - n + 1 :] = chirp[1:].conj()[::-1]
    return ifft(fft_radix2(a) * fft_radix2(b))[:n] * chirp


def ifft(spectrum: Array) -> Array:
    spectrum = np.asarray(spectrum, complex)
    return fft(spectrum.conj()).conj() / len(spectrum)


def spectrum(x: Array) -> Array:
    """|X| / N, the scale of all plots in the reports: a sine of amplitude 1 has two lines of 0.5."""
    return np.abs(fft(x)) / len(x)


def multiplications(n: int) -> tuple[int, int]:
    """Complex multiplications for length n (a power of two): definition, radix 2."""
    return n * n, n // 2 * (n.bit_length() - 1)


def keep_low(x: Array, bins: int) -> Array:
    """The signal with only the bins 0 .. bins - 1 and their mirror images left, as in labs 7a and 7b (a = bins)."""
    full = fft(x)
    full[bins : len(full) - bins + 1] = 0
    return ifft(full).real
