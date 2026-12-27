"""Windows and their spectra."""

from __future__ import annotations

import numpy as np

from .fourier import fft_radix2

Array = np.ndarray
_COSINES = {"rectangular": (1.0,), "hann": (0.5, 0.5), "hamming": (0.54, 0.46), "blackman": (0.42, 0.5, 0.08)}
NAMES = tuple(_COSINES)


def window(name: str, n: int) -> Array:
    """Symmetric window of n samples."""
    if name not in _COSINES:
        raise ValueError(f"unknown window {name}, choose from {', '.join(NAMES)}")
    if n == 1:
        return np.ones(1)
    k = 2 * np.pi * np.arange(n) / (n - 1)
    return sum((-1) ** i * a * np.cos(i * k) for i, a in enumerate(_COSINES[name]))


def response(h: Array, f: Array) -> Array:
    """H at the frequencies f, where 1 is half of the sampling frequency."""
    return np.exp(-1j * np.pi * np.outer(np.atleast_1d(f), np.arange(len(h)))) @ np.asarray(h)


def shape(w: Array, size: int = 1 << 18) -> dict[str, float]:
    """Width of the main lobe (at -3 dB and between the zeros) and height of the highest side lobe in dB.

    The window is continued with zeros up to size samples, so its spectrum is read on a fine grid.
    """
    mag = np.abs(fft_radix2(np.pad(w, (0, size - len(w))))[: size // 2 + 1]) / abs(np.sum(w))
    f = np.arange(len(mag)) / (size / 2)
    level = np.sqrt(0.5)
    after = int(np.argmax(mag < level))
    share = (mag[after - 1] - level) / (mag[after - 1] - mag[after])
    turn = int(np.argmax(np.diff(mag) > 0))
    return {
        "width_3db": 2 * float(f[after - 1] + share * f[1]),
        "width_zeros": 2 * float(f[turn]),
        "side_lobe_db": 20 * float(np.log10(mag[turn:].max())),
    }
