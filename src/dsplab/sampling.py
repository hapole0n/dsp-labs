"""Sampling, folding and the way back with sinc."""

from __future__ import annotations

import numpy as np

Array = np.ndarray


def alias(f: float, fs: float) -> float:
    """Frequency that the samples show, with its sign: between -fs/2 and fs/2. Negative means it turns backwards."""
    return float((f + fs / 2) % fs - fs / 2)


def folded(f: float, fs: float) -> float:
    """The same for a real signal, where the sign cannot be seen: between 0 and fs/2."""
    return abs(alias(f, fs))


def tone(f: float, t: Array, phase: float = 0.0) -> Array:
    return np.cos(2 * np.pi * f * np.asarray(t, float) + phase)


def sample_times(fs: float, n: int) -> Array:
    return np.arange(n) / fs


def reconstruct(samples: Array, fs: float, t: Array) -> Array:
    """Whittaker-Shannon: one sinc for every sample. Exact only for infinitely many samples, so look at the middle."""
    n = np.arange(len(samples))
    return np.sinc(np.asarray(t, float)[:, None] * fs - n) @ np.asarray(samples, float)
